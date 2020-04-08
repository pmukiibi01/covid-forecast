"""
API endpoint tests
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date, datetime

from api.main import app
from api.database import get_db, Base
from api.models import CaseReport, FacilityCapacity, Alert

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module")
def client():
    # Create tables
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    # Clean up
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def sample_case_data():
    return {
        "case_id": "TEST001",
        "district": "Kampala",
        "age_group": "25-34",
        "gender": "male",
        "test_result": "positive",
        "report_date": "2023-01-01"
    }

@pytest.fixture
def sample_facility_data():
    return {
        "facility_id": "FAC001",
        "facility_name": "Test Hospital",
        "district": "Kampala",
        "total_beds": 100,
        "occupied_beds": 50,
        "report_date": "2023-01-01"
    }

class TestHealthEndpoints:
    """Test health check endpoints"""
    
    def test_health_check(self, client):
        response = client.get("/health/")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_database_health(self, client):
        response = client.get("/health/database")
        assert response.status_code == 200
        assert "database" in response.json()
    
    def test_full_health(self, client):
        response = client.get("/health/full")
        assert response.status_code == 200
        assert "services" in response.json()

class TestSurveillanceEndpoints:
    """Test surveillance data endpoints"""
    
    def test_get_cases(self, client, sample_case_data):
        # Create test case
        response = client.post("/api/v1/surveillance/cases", json=sample_case_data)
        assert response.status_code == 200
        
        # Get cases
        response = client.get("/api/v1/surveillance/cases")
        assert response.status_code == 200
        assert "cases" in response.json()
    
    def test_get_cases_with_filters(self, client):
        response = client.get("/api/v1/surveillance/cases?district=Kampala&limit=10")
        assert response.status_code == 200
        assert "cases" in response.json()
    
    def test_get_cases_summary(self, client):
        response = client.get("/api/v1/surveillance/cases/summary")
        assert response.status_code == 200
        assert "total_cases" in response.json()
    
    def test_get_daily_cases(self, client):
        response = client.get("/api/v1/surveillance/cases/daily?days=30")
        assert response.status_code == 200
        assert "daily_cases" in response.json()
    
    def test_get_facility_capacity(self, client, sample_facility_data):
        # Create test facility
        response = client.post("/api/v1/surveillance/facility-capacity", json=sample_facility_data)
        assert response.status_code == 200
        
        # Get facility capacity
        response = client.get("/api/v1/surveillance/facility-capacity")
        assert response.status_code == 200
        assert "facilities" in response.json()

class TestForecastingEndpoints:
    """Test forecasting endpoints"""
    
    def test_get_models(self, client):
        response = client.get("/api/v1/forecasting/models")
        assert response.status_code == 200
        assert "models" in response.json()
    
    def test_generate_prediction(self, client):
        response = client.post("/api/v1/forecasting/predict", json={
            "model_name": "prophet",
            "district": "Kampala",
            "forecast_horizon": 14
        })
        assert response.status_code == 200
        assert "message" in response.json()
    
    def test_get_predictions(self, client):
        response = client.get("/api/v1/forecasting/predictions")
        assert response.status_code == 200
        assert "predictions" in response.json()
    
    def test_get_performance(self, client):
        response = client.get("/api/v1/forecasting/performance")
        assert response.status_code == 200
        assert "performance" in response.json()
    
    def test_train_model(self, client):
        response = client.post("/api/v1/forecasting/train", json={
            "model_name": "prophet",
            "district": "Kampala"
        })
        assert response.status_code == 200
        assert "message" in response.json()

class TestResponseEndpoints:
    """Test response coordination endpoints"""
    
    def test_get_alerts(self, client):
        response = client.get("/api/v1/response/alerts")
        assert response.status_code == 200
        assert "alerts" in response.json()
    
    def test_create_alert(self, client):
        alert_data = {
            "district": "Kampala",
            "alert_type": "test_alert",
            "severity": "medium",
            "message": "Test alert message",
            "threshold_value": 50.0,
            "current_value": 75.0
        }
        response = client.post("/api/v1/response/alerts", json=alert_data)
        assert response.status_code == 200
        assert "alert" in response.json()
    
    def test_get_resource_allocations(self, client):
        response = client.get("/api/v1/response/resource-allocations")
        assert response.status_code == 200
        assert "allocations" in response.json()
    
    def test_create_resource_allocation(self, client):
        allocation_data = {
            "district": "Kampala",
            "resource_type": "oxygen",
            "quantity": 100,
            "allocation_date": "2023-01-01"
        }
        response = client.post("/api/v1/response/resource-allocations", json=allocation_data)
        assert response.status_code == 200
        assert "allocation" in response.json()
    
    def test_get_response_dashboard(self, client):
        response = client.get("/api/v1/response/dashboard")
        assert response.status_code == 200
        assert "summary" in response.json()

class TestDataValidation:
    """Test data validation and error handling"""
    
    def test_invalid_case_data(self, client):
        invalid_data = {
            "case_id": "",  # Invalid empty case_id
            "district": "Kampala"
        }
        response = client.post("/api/v1/surveillance/cases", json=invalid_data)
        assert response.status_code == 422  # Validation error
    
    def test_invalid_district_filter(self, client):
        response = client.get("/api/v1/surveillance/cases?district=InvalidDistrict")
        assert response.status_code == 200
        # Should return empty results for invalid district
    
    def test_invalid_date_range(self, client):
        response = client.get("/api/v1/surveillance/cases?start_date=2023-01-01&end_date=2022-01-01")
        assert response.status_code == 200
        # Should handle invalid date range gracefully

class TestPerformance:
    """Test API performance"""
    
    def test_response_time(self, client):
        import time
        start_time = time.time()
        response = client.get("/health/")
        end_time = time.time()
        
        assert response.status_code == 200
        assert (end_time - start_time) < 1.0  # Should respond within 1 second
    
    def test_concurrent_requests(self, client):
        import concurrent.futures
        
        def make_request():
            return client.get("/health/")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            results = [future.result() for future in futures]
        
        # All requests should succeed
        for result in results:
            assert result.status_code == 200