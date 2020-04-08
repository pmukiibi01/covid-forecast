"""
Test configuration and fixtures
"""

import pytest
import asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

# Test database configuration
TEST_DATABASE_URL = "sqlite:///./test.db"

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
def test_engine():
    """Create test database engine"""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    return engine

@pytest.fixture(scope="session")
def test_session_factory(test_engine):
    """Create test session factory"""
    return sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture
def test_db(test_session_factory):
    """Create test database session"""
    session = test_session_factory()
    try:
        yield session
    finally:
        session.close()

@pytest.fixture
def test_client():
    """Create test client for FastAPI app"""
    from api.main import app
    from api.database import get_db, Base
    
    # Create test database
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    
    def override_get_db():
        try:
            db = sessionmaker(autocommit=False, autoflush=False, bind=engine)()
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as client:
        yield client
    
    # Clean up
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def sample_case_data():
    """Sample case report data for testing"""
    return {
        "case_id": "TEST001",
        "district": "Kampala",
        "subcounty": "Central",
        "parish": "Kampala Central",
        "village": "Nakasero",
        "age_group": "25-34",
        "gender": "male",
        "case_status": "active",
        "test_type": "PCR",
        "test_result": "positive",
        "symptom_onset_date": "2023-01-01",
        "test_date": "2023-01-02",
        "report_date": "2023-01-03",
        "outcome": "active"
    }

@pytest.fixture
def sample_facility_data():
    """Sample facility capacity data for testing"""
    return {
        "facility_id": "FAC001",
        "facility_name": "Test Hospital",
        "district": "Kampala",
        "facility_type": "Hospital",
        "total_beds": 100,
        "occupied_beds": 50,
        "icu_beds": 10,
        "icu_occupied": 5,
        "oxygen_plants": 2,
        "oxygen_capacity": 1000.0,
        "pulse_oximeters": 50,
        "staff_count": 200,
        "report_date": "2023-01-01"
    }

@pytest.fixture
def sample_vaccination_data():
    """Sample vaccination data for testing"""
    return {
        "vaccine_id": "VAC001",
        "person_id": "PERSON001",
        "district": "Kampala",
        "vaccine_type": "Pfizer",
        "dose_number": 1,
        "vaccination_date": "2023-01-01",
        "age_group": "25-34",
        "gender": "male",
        "facility_name": "Test Hospital"
    }

@pytest.fixture
def sample_alert_data():
    """Sample alert data for testing"""
    return {
        "alert_id": "ALERT001",
        "district": "Kampala",
        "alert_type": "daily_cases",
        "severity": "high",
        "message": "Daily cases exceeded threshold",
        "threshold_value": 50.0,
        "current_value": 75.0,
        "status": "active"
    }

@pytest.fixture
def sample_allocation_data():
    """Sample resource allocation data for testing"""
    return {
        "allocation_id": "ALLOC001",
        "district": "Kampala",
        "resource_type": "oxygen",
        "quantity": 100,
        "allocation_date": "2023-01-01",
        "status": "pending"
    }

@pytest.fixture
def sample_time_series_data():
    """Sample time series data for forecasting tests"""
    import pandas as pd
    import numpy as np
    
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
    # Create synthetic COVID-19 case data with trend and seasonality
    trend = np.linspace(10, 100, len(dates))
    seasonality = 20 * np.sin(2 * np.pi * np.arange(len(dates)) / 365.25)
    noise = np.random.normal(0, 5, len(dates))
    cases = np.maximum(0, trend + seasonality + noise).astype(int)
    
    return pd.DataFrame({
        'cases': cases
    }, index=dates)

@pytest.fixture
def mock_redis():
    """Mock Redis for testing"""
    class MockRedis:
        def __init__(self):
            self.data = {}
        
        def ping(self):
            return True
        
        def get(self, key):
            return self.data.get(key)
        
        def set(self, key, value):
            self.data[key] = value
        
        def delete(self, key):
            if key in self.data:
                del self.data[key]
    
    return MockRedis()

@pytest.fixture
def mock_mlflow():
    """Mock MLflow for testing"""
    class MockMLflow:
        def __init__(self):
            self.experiments = {}
            self.runs = {}
        
        def create_experiment(self, name):
            exp_id = f"exp_{len(self.experiments)}"
            self.experiments[exp_id] = {"name": name}
            return exp_id
        
        def start_run(self, experiment_id=None):
            run_id = f"run_{len(self.runs)}"
            self.runs[run_id] = {"experiment_id": experiment_id}
            return run_id
        
        def log_metric(self, key, value, step=None):
            pass
        
        def log_param(self, key, value):
            pass
        
        def log_artifact(self, local_path, artifact_path=None):
            pass
    
    return MockMLflow()

# Pytest configuration
def pytest_configure(config):
    """Configure pytest"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )

def pytest_collection_modifyitems(config, items):
    """Modify test collection"""
    for item in items:
        # Mark slow tests
        if "performance" in item.nodeid or "large" in item.nodeid:
            item.add_marker(pytest.mark.slow)
        
        # Mark integration tests
        if "test_api" in item.nodeid:
            item.add_marker(pytest.mark.integration)
        
        # Mark unit tests
        if "test_models" in item.nodeid or "test_data_pipeline" in item.nodeid:
            item.add_marker(pytest.mark.unit)