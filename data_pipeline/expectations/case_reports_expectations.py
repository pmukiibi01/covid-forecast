"""
Great Expectations suite for case reports data quality
"""

from great_expectations.core import ExpectationSuite
from great_expectations.core.expectation_configuration import ExpectationConfiguration

def create_case_reports_expectations():
    """Create expectations for case reports data"""
    suite = ExpectationSuite(
        expectation_suite_name="case_reports_suite"
    )
    
    # Basic data quality expectations
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_to_exist",
            kwargs={"column": "case_id"}
        )
    )
    
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_to_exist",
            kwargs={"column": "district"}
        )
    )
    
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_to_exist",
            kwargs={"column": "report_date"}
        )
    )
    
    # Uniqueness expectations
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_values_to_be_unique",
            kwargs={"column": "case_id"}
        )
    )
    
    # Not null expectations
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_values_to_not_be_null",
            kwargs={"column": "case_id"}
        )
    )
    
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_values_to_not_be_null",
            kwargs={"column": "district"}
        )
    )
    
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_values_to_not_be_null",
            kwargs={"column": "report_date"}
        )
    )
    
    # Value set expectations
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_values_to_be_in_set",
            kwargs={
                "column": "gender",
                "value_set": ["male", "female", "other", "unknown"]
            }
        )
    )
    
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_values_to_be_in_set",
            kwargs={
                "column": "test_result",
                "value_set": ["positive", "negative", "pending", "inconclusive"]
            }
        )
    )
    
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_values_to_be_in_set",
            kwargs={
                "column": "outcome",
                "value_set": ["recovered", "death", "active", "unknown"]
            }
        )
    )
    
    # Date range expectations
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_values_to_be_between",
            kwargs={
                "column": "report_date",
                "min_value": "2020-01-01",
                "max_value": "2025-12-31"
            }
        )
    )
    
    # Age group expectations
    suite.add_expectation(
        ExpectationConfiguration(
            expectation_type="expect_column_values_to_be_in_set",
            kwargs={
                "column": "age_group",
                "value_set": ["0-4", "5-14", "15-24", "25-34", "35-44", "45-54", "55-64", "65+"]
            }
        )
    )
    
    return suite