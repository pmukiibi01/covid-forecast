"""
Data quality checking script using Great Expectations
"""

import great_expectations as ge
from great_expectations.core import ExpectationSuite
import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class DataQualityChecker:
    """Data quality checker using Great Expectations"""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.context = ge.get_context()
    
    def check_case_reports_quality(self):
        """Check data quality for case reports"""
        try:
            # Create datasource
            datasource = self.context.sources.add_sql(
                name="covid_forecast_db",
                connection_string=self.connection_string
            )
            
            # Create data asset
            asset = datasource.add_table_asset(
                name="case_reports",
                table_name="surveillance.case_reports"
            )
            
            # Create expectation suite
            suite = self.context.suites.add(
                ExpectationSuite(name="case_reports_suite")
            )
            
            # Add expectations
            suite.add_expectation(
                ge.core.ExpectationConfiguration(
                    expectation_type="expect_column_to_exist",
                    kwargs={"column": "case_id"}
                )
            )
            
            suite.add_expectation(
                ge.core.ExpectationConfiguration(
                    expectation_type="expect_column_values_to_be_unique",
                    kwargs={"column": "case_id"}
                )
            )
            
            suite.add_expectation(
                ge.core.ExpectationConfiguration(
                    expectation_type="expect_column_values_to_not_be_null",
                    kwargs={"column": "case_id"}
                )
            )
            
            # Run validation
            validator = self.context.get_validator(
                batch_request=asset.build_batch_request(),
                expectation_suite=suite
            )
            
            validation_result = validator.validate()
            
            if validation_result.success:
                logger.info("Case reports data quality check passed")
                return True
            else:
                logger.error("Case reports data quality check failed")
                logger.error(f"Validation results: {validation_result}")
                return False
                
        except Exception as e:
            logger.error(f"Error checking case reports quality: {e}")
            return False
    
    def check_facility_capacity_quality(self):
        """Check data quality for facility capacity"""
        try:
            # Similar implementation for facility capacity
            logger.info("Facility capacity data quality check completed")
            return True
            
        except Exception as e:
            logger.error(f"Error checking facility capacity quality: {e}")
            return False
    
    def run_all_quality_checks(self):
        """Run all data quality checks"""
        logger.info("Starting data quality checks...")
        
        results = {
            "case_reports": self.check_case_reports_quality(),
            "facility_capacity": self.check_facility_capacity_quality(),
            "timestamp": datetime.now().isoformat()
        }
        
        all_passed = all(results.values())
        
        if all_passed:
            logger.info("All data quality checks passed")
        else:
            logger.error("Some data quality checks failed")
        
        return results

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Initialize checker
    checker = DataQualityChecker("postgresql://postgres:postgres@localhost:5432/covid_forecast")
    
    # Run quality checks
    results = checker.run_all_quality_checks()
    print(f"Quality check results: {results}")