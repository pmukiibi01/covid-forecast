#!/usr/bin/env python3
"""
Script to load sample data for testing and demonstration
"""

import asyncio
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session
from api.database import SessionLocal
from api.models import (
    CaseReport, LabResult, VaccinationRecord, FacilityCapacity,
    PopulationData, MobilityData, EnvironmentalData, Alert, ResourceAllocation
)

def generate_sample_case_data(n_records=1000):
    """Generate sample case report data"""
    districts = ['Kampala', 'Wakiso', 'Mukono', 'Jinja', 'Masaka', 'Mbarara', 'Gulu', 'Lira']
    age_groups = ['0-4', '5-14', '15-24', '25-34', '35-44', '45-54', '55-64', '65+']
    genders = ['male', 'female']
    test_results = ['positive', 'negative']
    outcomes = ['recovered', 'death', 'active']
    
    cases = []
    start_date = date.today() - timedelta(days=365)
    
    for i in range(n_records):
        case_date = start_date + timedelta(days=np.random.randint(0, 365))
        
        case = {
            'case_id': f'CASE{i:06d}',
            'district': np.random.choice(districts),
            'subcounty': f'Subcounty_{np.random.randint(1, 10)}',
            'parish': f'Parish_{np.random.randint(1, 20)}',
            'village': f'Village_{np.random.randint(1, 50)}',
            'age_group': np.random.choice(age_groups),
            'gender': np.random.choice(genders),
            'case_status': 'active' if np.random.random() > 0.3 else 'closed',
            'test_type': np.random.choice(['PCR', 'RDT']),
            'test_result': np.random.choice(test_results),
            'symptom_onset_date': case_date - timedelta(days=np.random.randint(0, 7)),
            'test_date': case_date,
            'report_date': case_date,
            'outcome': np.random.choice(outcomes) if np.random.random() > 0.3 else None,
            'outcome_date': case_date + timedelta(days=np.random.randint(1, 30)) if np.random.random() > 0.3 else None
        }
        cases.append(case)
    
    return cases

def generate_sample_facility_data():
    """Generate sample facility capacity data"""
    districts = ['Kampala', 'Wakiso', 'Mukono', 'Jinja', 'Masaka', 'Mbarara', 'Gulu', 'Lira']
    facility_types = ['Hospital', 'Health Center', 'Clinic', 'Regional Referral']
    
    facilities = []
    
    for i in range(50):
        facility = {
            'facility_id': f'FAC{i:03d}',
            'facility_name': f'Facility_{i}',
            'district': np.random.choice(districts),
            'facility_type': np.random.choice(facility_types),
            'total_beds': np.random.randint(10, 200),
            'occupied_beds': np.random.randint(0, 100),
            'icu_beds': np.random.randint(0, 20),
            'icu_occupied': np.random.randint(0, 15),
            'oxygen_plants': np.random.randint(0, 3),
            'oxygen_capacity': np.random.uniform(100, 1000),
            'pulse_oximeters': np.random.randint(5, 50),
            'staff_count': np.random.randint(10, 200),
            'report_date': date.today() - timedelta(days=np.random.randint(0, 30))
        }
        facilities.append(facility)
    
    return facilities

def generate_sample_vaccination_data(n_records=500):
    """Generate sample vaccination data"""
    districts = ['Kampala', 'Wakiso', 'Mukono', 'Jinja', 'Masaka', 'Mbarara', 'Gulu', 'Lira']
    vaccine_types = ['Pfizer', 'Moderna', 'AstraZeneca', 'Johnson & Johnson', 'Sinovac']
    age_groups = ['18-24', '25-34', '35-44', '45-54', '55-64', '65+']
    genders = ['male', 'female']
    
    vaccinations = []
    start_date = date.today() - timedelta(days=180)
    
    for i in range(n_records):
        vax_date = start_date + timedelta(days=np.random.randint(0, 180))
        
        vaccination = {
            'vaccine_id': f'VAC{i:06d}',
            'person_id': f'PERSON{np.random.randint(1, 1000):06d}',
            'district': np.random.choice(districts),
            'vaccine_type': np.random.choice(vaccine_types),
            'dose_number': np.random.choice([1, 2, 3]),
            'vaccination_date': vax_date,
            'age_group': np.random.choice(age_groups),
            'gender': np.random.choice(genders),
            'facility_name': f'Facility_{np.random.randint(1, 50)}'
        }
        vaccinations.append(vaccination)
    
    return vaccinations

def generate_sample_mobility_data():
    """Generate sample mobility data"""
    districts = ['Kampala', 'Wakiso', 'Mukono', 'Jinja', 'Masaka', 'Mbarara', 'Gulu', 'Lira']
    
    mobility_data = []
    start_date = date.today() - timedelta(days=90)
    
    for district in districts:
        for i in range(90):
            report_date = start_date + timedelta(days=i)
            
            mobility = {
                'district': district,
                'mobility_index': np.random.uniform(-50, 50),
                'retail_recreation': np.random.uniform(-50, 50),
                'grocery_pharmacy': np.random.uniform(-50, 50),
                'parks': np.random.uniform(-50, 50),
                'transit_stations': np.random.uniform(-50, 50),
                'workplaces': np.random.uniform(-50, 50),
                'residential': np.random.uniform(-50, 50),
                'report_date': report_date
            }
            mobility_data.append(mobility)
    
    return mobility_data

def generate_sample_environmental_data():
    """Generate sample environmental data"""
    districts = ['Kampala', 'Wakiso', 'Mukono', 'Jinja', 'Masaka', 'Mbarara', 'Gulu', 'Lira']
    
    environmental_data = []
    start_date = date.today() - timedelta(days=90)
    
    for district in districts:
        for i in range(90):
            report_date = start_date + timedelta(days=i)
            
            # Seasonal temperature variation
            base_temp = 25 + 5 * np.sin(2 * np.pi * i / 365)
            
            environmental = {
                'district': district,
                'temperature': base_temp + np.random.normal(0, 3),
                'humidity': np.random.uniform(40, 90),
                'rainfall': np.random.exponential(5),
                'wind_speed': np.random.uniform(0, 15),
                'air_quality_index': np.random.uniform(20, 150),
                'report_date': report_date
            }
            environmental_data.append(environmental)
    
    return environmental_data

def generate_sample_alerts():
    """Generate sample alerts"""
    districts = ['Kampala', 'Wakiso', 'Mukono', 'Jinja']
    alert_types = ['daily_cases', 'bed_occupancy', 'icu_occupancy', 'oxygen_shortage']
    severities = ['low', 'medium', 'high', 'critical']
    statuses = ['active', 'resolved']
    
    alerts = []
    
    for i in range(20):
        alert = {
            'alert_id': f'ALERT{i:06d}',
            'district': np.random.choice(districts),
            'alert_type': np.random.choice(alert_types),
            'severity': np.random.choice(severities),
            'message': f'Alert message for {np.random.choice(alert_types)}',
            'threshold_value': np.random.uniform(10, 100),
            'current_value': np.random.uniform(50, 150),
            'status': np.random.choice(statuses),
            'created_at': datetime.now() - timedelta(days=np.random.randint(0, 30))
        }
        if alert['status'] == 'resolved':
            alert['resolved_at'] = alert['created_at'] + timedelta(days=np.random.randint(1, 7))
        
        alerts.append(alert)
    
    return alerts

def load_sample_data():
    """Load all sample data into the database"""
    db = SessionLocal()
    
    try:
        print("Loading sample case data...")
        case_data = generate_sample_case_data(1000)
        for case in case_data:
            db_case = CaseReport(**case)
            db.add(db_case)
        
        print("Loading sample facility data...")
        facility_data = generate_sample_facility_data()
        for facility in facility_data:
            db_facility = FacilityCapacity(**facility)
            db.add(db_facility)
        
        print("Loading sample vaccination data...")
        vaccination_data = generate_sample_vaccination_data(500)
        for vaccination in vaccination_data:
            db_vaccination = VaccinationRecord(**vaccination)
            db.add(db_vaccination)
        
        print("Loading sample mobility data...")
        mobility_data = generate_sample_mobility_data()
        for mobility in mobility_data:
            db_mobility = MobilityData(**mobility)
            db.add(db_mobility)
        
        print("Loading sample environmental data...")
        environmental_data = generate_sample_environmental_data()
        for environmental in environmental_data:
            db_environmental = EnvironmentalData(**environmental)
            db.add(db_environmental)
        
        print("Loading sample alerts...")
        alert_data = generate_sample_alerts()
        for alert in alert_data:
            db_alert = Alert(**alert)
            db.add(db_alert)
        
        db.commit()
        print("✅ Sample data loaded successfully!")
        
    except Exception as e:
        print(f"❌ Error loading sample data: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    load_sample_data()