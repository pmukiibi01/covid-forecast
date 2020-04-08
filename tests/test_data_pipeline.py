"""
Test data pipeline components
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, date
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Mock database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_pipeline.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def test_db():
    """Create test database"""
    # Create tables (simplified for testing)
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS surveillance_case_reports (
                id INTEGER PRIMARY KEY,
                case_id TEXT,
                district TEXT,
                age_group TEXT,
                gender TEXT,
                test_result TEXT,
                report_date DATE,
                created_at TIMESTAMP
            )
        """))
        conn.commit()
    yield engine
    # Clean up
    with engine.connect() as conn:
        conn.execute(text("DROP TABLE IF EXISTS surveillance_case_reports"))
        conn.commit()

@pytest.fixture
def sample_case_data():
    """Sample case report data"""
    return [
        {
            "case_id": "CASE001",
            "district": "Kampala",
            "age_group": "25-34",
            "gender": "male",
            "test_result": "positive",
            "report_date": "2023-01-01"
        },
        {
            "case_id": "CASE002",
            "district": "Kampala",
            "age_group": "35-44",
            "gender": "female",
            "test_result": "negative",
            "report_date": "2023-01-02"
        },
        {
            "case_id": "CASE003",
            "district": "Wakiso",
            "age_group": "15-24",
            "gender": "male",
            "test_result": "positive",
            "report_date": "2023-01-03"
        }
    ]

class TestDataQuality:
    """Test data quality checks"""
    
    def test_missing_values_detection(self, sample_case_data):
        """Test detection of missing values"""
        df = pd.DataFrame(sample_case_data)
        
        # Add missing values
        df.loc[1, 'district'] = None
        df.loc[2, 'test_result'] = None
        
        missing_values = df.isnull().sum()
        assert missing_values['district'] == 1
        assert missing_values['test_result'] == 1
    
    def test_duplicate_detection(self, sample_case_data):
        """Test detection of duplicate records"""
        df = pd.DataFrame(sample_case_data)
        
        # Add duplicate
        df = pd.concat([df, df.iloc[[0]]], ignore_index=True)
        
        duplicates = df.duplicated(subset=['case_id'])
        assert duplicates.sum() == 1
    
    def test_data_type_validation(self, sample_case_data):
        """Test data type validation"""
        df = pd.DataFrame(sample_case_data)
        
        # Check data types
        assert df['case_id'].dtype == 'object'
        assert df['district'].dtype == 'object'
        assert df['age_group'].dtype == 'object'
        assert df['gender'].dtype == 'object'
        assert df['test_result'].dtype == 'object'
    
    def test_value_range_validation(self, sample_case_data):
        """Test value range validation"""
        df = pd.DataFrame(sample_case_data)
        
        # Check valid values
        valid_genders = ['male', 'female', 'other']
        valid_test_results = ['positive', 'negative', 'pending', 'inconclusive']
        valid_age_groups = ['0-4', '5-14', '15-24', '25-34', '35-44', '45-54', '55-64', '65+']
        
        assert df['gender'].isin(valid_genders).all()
        assert df['test_result'].isin(valid_test_results).all()
        assert df['age_group'].isin(valid_age_groups).all()

class TestDataTransformation:
    """Test data transformation logic"""
    
    def test_age_group_numeric_mapping(self, sample_case_data):
        """Test age group to numeric mapping"""
        df = pd.DataFrame(sample_case_data)
        
        # Create age group mapping
        age_mapping = {
            '0-4': 1, '5-14': 2, '15-24': 3, '25-34': 4,
            '35-44': 5, '45-54': 6, '55-64': 7, '65+': 8
        }
        
        df['age_group_numeric'] = df['age_group'].map(age_mapping)
        
        assert df['age_group_numeric'].tolist() == [4, 5, 3]
    
    def test_boolean_flag_creation(self, sample_case_data):
        """Test creation of boolean flags"""
        df = pd.DataFrame(sample_case_data)
        
        # Create boolean flags
        df['is_positive'] = (df['test_result'] == 'positive').astype(int)
        df['is_male'] = (df['gender'] == 'male').astype(int)
        
        assert df['is_positive'].tolist() == [1, 0, 1]
        assert df['is_male'].tolist() == [1, 0, 1]
    
    def test_date_feature_extraction(self, sample_case_data):
        """Test date feature extraction"""
        df = pd.DataFrame(sample_case_data)
        df['report_date'] = pd.to_datetime(df['report_date'])
        
        # Extract date features
        df['day_of_week'] = df['report_date'].dt.dayofweek
        df['month'] = df['report_date'].dt.month
        df['year'] = df['report_date'].dt.year
        
        assert df['day_of_week'].tolist() == [6, 0, 1]  # Sunday, Monday, Tuesday
        assert df['month'].tolist() == [1, 1, 1]
        assert df['year'].tolist() == [2023, 2023, 2023]

class TestAggregation:
    """Test data aggregation functions"""
    
    def test_daily_aggregation(self, sample_case_data):
        """Test daily case aggregation"""
        df = pd.DataFrame(sample_case_data)
        df['report_date'] = pd.to_datetime(df['report_date'])
        
        # Daily aggregation
        daily_cases = df.groupby('report_date').agg({
            'case_id': 'count',
            'test_result': lambda x: (x == 'positive').sum()
        }).rename(columns={
            'case_id': 'total_cases',
            'test_result': 'positive_cases'
        })
        
        assert len(daily_cases) == 3
        assert daily_cases['total_cases'].sum() == 3
        assert daily_cases['positive_cases'].sum() == 2
    
    def test_district_aggregation(self, sample_case_data):
        """Test district-level aggregation"""
        df = pd.DataFrame(sample_case_data)
        
        # District aggregation
        district_cases = df.groupby('district').agg({
            'case_id': 'count',
            'test_result': lambda x: (x == 'positive').sum()
        }).rename(columns={
            'case_id': 'total_cases',
            'test_result': 'positive_cases'
        })
        
        assert len(district_cases) == 2
        assert district_cases.loc['Kampala', 'total_cases'] == 2
        assert district_cases.loc['Wakiso', 'total_cases'] == 1
    
    def test_demographic_breakdown(self, sample_case_data):
        """Test demographic breakdown"""
        df = pd.DataFrame(sample_case_data)
        
        # Gender breakdown
        gender_breakdown = df.groupby('gender').size()
        assert gender_breakdown['male'] == 2
        assert gender_breakdown['female'] == 1
        
        # Age group breakdown
        age_breakdown = df.groupby('age_group').size()
        assert age_breakdown['25-34'] == 1
        assert age_breakdown['35-44'] == 1
        assert age_breakdown['15-24'] == 1

class TestDataValidation:
    """Test data validation rules"""
    
    def test_case_id_uniqueness(self, sample_case_data):
        """Test case ID uniqueness validation"""
        df = pd.DataFrame(sample_case_data)
        
        # Check uniqueness
        assert df['case_id'].nunique() == len(df)
        
        # Add duplicate case_id
        df_with_duplicate = pd.concat([df, df.iloc[[0]]], ignore_index=True)
        assert df_with_duplicate['case_id'].nunique() < len(df_with_duplicate)
    
    def test_date_validation(self, sample_case_data):
        """Test date validation"""
        df = pd.DataFrame(sample_case_data)
        df['report_date'] = pd.to_datetime(df['report_date'])
        
        # Check date range
        min_date = df['report_date'].min()
        max_date = df['report_date'].max()
        current_date = pd.Timestamp.now()
        
        assert min_date >= pd.Timestamp('2020-01-01')  # COVID-19 start
        assert max_date <= current_date  # Not in future
    
    def test_required_fields_validation(self, sample_case_data):
        """Test required fields validation"""
        df = pd.DataFrame(sample_case_data)
        
        required_fields = ['case_id', 'district', 'report_date']
        
        for field in required_fields:
            assert not df[field].isnull().any(), f"Required field {field} has null values"

class TestDataPipeline:
    """Test end-to-end data pipeline"""
    
    def test_data_ingestion(self, test_db, sample_case_data):
        """Test data ingestion process"""
        df = pd.DataFrame(sample_case_data)
        
        # Simulate data ingestion
        with test_db.connect() as conn:
            for _, row in df.iterrows():
                conn.execute(text("""
                    INSERT INTO surveillance_case_reports 
                    (case_id, district, age_group, gender, test_result, report_date, created_at)
                    VALUES (:case_id, :district, :age_group, :gender, :test_result, :report_date, :created_at)
                """), {
                    'case_id': row['case_id'],
                    'district': row['district'],
                    'age_group': row['age_group'],
                    'gender': row['gender'],
                    'test_result': row['test_result'],
                    'report_date': row['report_date'],
                    'created_at': datetime.now()
                })
            conn.commit()
        
        # Verify data was inserted
        with test_db.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM surveillance_case_reports"))
            count = result.scalar()
            assert count == 3
    
    def test_data_transformation(self, sample_case_data):
        """Test data transformation pipeline"""
        df = pd.DataFrame(sample_case_data)
        
        # Apply transformations
        df['report_date'] = pd.to_datetime(df['report_date'])
        df['age_group_numeric'] = df['age_group'].map({
            '0-4': 1, '5-14': 2, '15-24': 3, '25-34': 4,
            '35-44': 5, '45-54': 6, '55-64': 7, '65+': 8
        })
        df['is_positive'] = (df['test_result'] == 'positive').astype(int)
        df['is_male'] = (df['gender'] == 'male').astype(int)
        
        # Verify transformations
        assert df['age_group_numeric'].notna().all()
        assert df['is_positive'].isin([0, 1]).all()
        assert df['is_male'].isin([0, 1]).all()
    
    def test_data_quality_checks(self, sample_case_data):
        """Test data quality checks"""
        df = pd.DataFrame(sample_case_data)
        
        # Quality checks
        quality_issues = []
        
        # Check for missing values
        if df.isnull().any().any():
            quality_issues.append("Missing values detected")
        
        # Check for duplicates
        if df.duplicated().any():
            quality_issues.append("Duplicate records detected")
        
        # Check data types
        if not df['case_id'].dtype == 'object':
            quality_issues.append("Invalid case_id data type")
        
        # Check value ranges
        valid_genders = ['male', 'female', 'other']
        if not df['gender'].isin(valid_genders).all():
            quality_issues.append("Invalid gender values")
        
        # Should have no quality issues with clean data
        assert len(quality_issues) == 0

class TestPerformance:
    """Test pipeline performance"""
    
    def test_large_dataset_processing(self):
        """Test processing of large datasets"""
        # Create large dataset
        n_records = 10000
        dates = pd.date_range(start='2023-01-01', periods=n_records, freq='D')
        
        data = {
            'case_id': [f'CASE{i:06d}' for i in range(n_records)],
            'district': np.random.choice(['Kampala', 'Wakiso', 'Mukono'], n_records),
            'age_group': np.random.choice(['0-4', '5-14', '15-24', '25-34', '35-44', '45-54', '55-64', '65+'], n_records),
            'gender': np.random.choice(['male', 'female'], n_records),
            'test_result': np.random.choice(['positive', 'negative'], n_records),
            'report_date': dates
        }
        
        df = pd.DataFrame(data)
        
        # Test aggregation performance
        import time
        start_time = time.time()
        
        daily_cases = df.groupby('report_date').agg({
            'case_id': 'count',
            'test_result': lambda x: (x == 'positive').sum()
        })
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Should process within reasonable time
        assert processing_time < 5.0  # Less than 5 seconds
        assert len(daily_cases) == n_records