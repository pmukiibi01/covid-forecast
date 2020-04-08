"""
SQLAlchemy models for the COVID-19 Surveillance System
"""

from sqlalchemy import Column, Integer, String, Date, DateTime, Float, Text, Boolean, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from .database import Base
import uuid

class CaseReport(Base):
    """Case reports model"""
    __tablename__ = "case_reports"
    __table_args__ = {'schema': 'surveillance'}
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String(50), unique=True, nullable=False, index=True)
    district = Column(String(100), nullable=False, index=True)
    subcounty = Column(String(100))
    parish = Column(String(100))
    village = Column(String(100))
    age_group = Column(String(20))
    gender = Column(String(10))
    case_status = Column(String(20))
    test_type = Column(String(20))
    test_result = Column(String(20))
    symptom_onset_date = Column(Date)
    test_date = Column(Date, index=True)
    report_date = Column(Date, index=True)
    outcome = Column(String(20))
    outcome_date = Column(Date)
    location = Column(Geometry('POINT', srid=4326))
    created_at = Column(DateTime, default=func.current_timestamp())
    updated_at = Column(DateTime, default=func.current_timestamp(), onupdate=func.current_timestamp())
    
    # Relationships
    lab_results = relationship("LabResult", back_populates="case_report")

class LabResult(Base):
    """Laboratory results model"""
    __tablename__ = "lab_results"
    __table_args__ = {'schema': 'surveillance'}
    
    id = Column(Integer, primary_key=True, index=True)
    lab_id = Column(String(50), unique=True, nullable=False)
    case_id = Column(String(50), ForeignKey('surveillance.case_reports.case_id'))
    lab_name = Column(String(100))
    test_type = Column(String(50))
    test_result = Column(String(20))
    test_date = Column(DateTime, index=True)
    result_date = Column(DateTime)
    ct_value = Column(Float)
    viral_load = Column(Float)
    variant = Column(String(50))
    created_at = Column(DateTime, default=func.current_timestamp())
    
    # Relationships
    case_report = relationship("CaseReport", back_populates="lab_results")

class VaccinationRecord(Base):
    """Vaccination records model"""
    __tablename__ = "vaccination_records"
    __table_args__ = {'schema': 'surveillance'}
    
    id = Column(Integer, primary_key=True, index=True)
    vaccine_id = Column(String(50), unique=True, nullable=False)
    person_id = Column(String(50))
    district = Column(String(100), index=True)
    vaccine_type = Column(String(50))
    dose_number = Column(Integer)
    vaccination_date = Column(Date, index=True)
    age_group = Column(String(20))
    gender = Column(String(10))
    facility_name = Column(String(100))
    created_at = Column(DateTime, default=func.current_timestamp())

class FacilityCapacity(Base):
    """Facility capacity model"""
    __tablename__ = "facility_capacity"
    __table_args__ = {'schema': 'surveillance'}
    
    id = Column(Integer, primary_key=True, index=True)
    facility_id = Column(String(50), unique=True, nullable=False)
    facility_name = Column(String(100))
    district = Column(String(100), index=True)
    facility_type = Column(String(50))
    total_beds = Column(Integer)
    occupied_beds = Column(Integer)
    icu_beds = Column(Integer)
    icu_occupied = Column(Integer)
    oxygen_plants = Column(Integer)
    oxygen_capacity = Column(Float)
    pulse_oximeters = Column(Integer)
    staff_count = Column(Integer)
    report_date = Column(Date, index=True)
    location = Column(Geometry('POINT', srid=4326))
    created_at = Column(DateTime, default=func.current_timestamp())

class PopulationData(Base):
    """Population data model"""
    __tablename__ = "population_data"
    __table_args__ = {'schema': 'surveillance'}
    
    id = Column(Integer, primary_key=True, index=True)
    district = Column(String(100), index=True)
    subcounty = Column(String(100))
    parish = Column(String(100))
    village = Column(String(100))
    total_population = Column(Integer)
    age_0_4 = Column(Integer)
    age_5_14 = Column(Integer)
    age_15_24 = Column(Integer)
    age_25_34 = Column(Integer)
    age_35_44 = Column(Integer)
    age_45_54 = Column(Integer)
    age_55_64 = Column(Integer)
    age_65_plus = Column(Integer)
    report_date = Column(Date, index=True)
    location = Column(Geometry('POLYGON', srid=4326))
    created_at = Column(DateTime, default=func.current_timestamp())

class MobilityData(Base):
    """Mobility data model"""
    __tablename__ = "mobility_data"
    __table_args__ = {'schema': 'surveillance'}
    
    id = Column(Integer, primary_key=True, index=True)
    district = Column(String(100), index=True)
    mobility_index = Column(Float)
    retail_recreation = Column(Float)
    grocery_pharmacy = Column(Float)
    parks = Column(Float)
    transit_stations = Column(Float)
    workplaces = Column(Float)
    residential = Column(Float)
    report_date = Column(Date, index=True)
    created_at = Column(DateTime, default=func.current_timestamp())

class EnvironmentalData(Base):
    """Environmental data model"""
    __tablename__ = "environmental_data"
    __table_args__ = {'schema': 'surveillance'}
    
    id = Column(Integer, primary_key=True, index=True)
    district = Column(String(100), index=True)
    temperature = Column(Float)
    humidity = Column(Float)
    rainfall = Column(Float)
    wind_speed = Column(Float)
    air_quality_index = Column(Float)
    report_date = Column(Date, index=True)
    location = Column(Geometry('POINT', srid=4326))
    created_at = Column(DateTime, default=func.current_timestamp())

class ModelPrediction(Base):
    """Model predictions model"""
    __tablename__ = "model_predictions"
    __table_args__ = {'schema': 'forecasting'}
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), index=True)
    district = Column(String(100), index=True)
    prediction_date = Column(Date, index=True)
    forecast_horizon = Column(Integer)
    predicted_cases = Column(Integer)
    confidence_lower = Column(Integer)
    confidence_upper = Column(Integer)
    model_version = Column(String(50))
    created_at = Column(DateTime, default=func.current_timestamp())

class ModelPerformance(Base):
    """Model performance model"""
    __tablename__ = "model_performance"
    __table_args__ = {'schema': 'forecasting'}
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), index=True)
    district = Column(String(100), index=True)
    evaluation_date = Column(Date, index=True)
    mae = Column(Float)
    mse = Column(Float)
    rmse = Column(Float)
    mape = Column(Float)
    r2_score = Column(Float)
    created_at = Column(DateTime, default=func.current_timestamp())

class Alert(Base):
    """Alerts model"""
    __tablename__ = "alerts"
    __table_args__ = {'schema': 'response'}
    
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(String(50), unique=True, nullable=False)
    district = Column(String(100), index=True)
    alert_type = Column(String(50))
    severity = Column(String(20))
    message = Column(Text)
    threshold_value = Column(Float)
    current_value = Column(Float)
    status = Column(String(20), default='active')
    created_at = Column(DateTime, default=func.current_timestamp())
    resolved_at = Column(DateTime)

class ResourceAllocation(Base):
    """Resource allocation model"""
    __tablename__ = "resource_allocations"
    __table_args__ = {'schema': 'response'}
    
    id = Column(Integer, primary_key=True, index=True)
    allocation_id = Column(String(50), unique=True, nullable=False)
    district = Column(String(100), index=True)
    resource_type = Column(String(50))
    quantity = Column(Integer)
    allocation_date = Column(Date)
    status = Column(String(20), default='pending')
    created_at = Column(DateTime, default=func.current_timestamp())