-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Create schemas
CREATE SCHEMA IF NOT EXISTS surveillance;
CREATE SCHEMA IF NOT EXISTS forecasting;
CREATE SCHEMA IF NOT EXISTS response;

-- Create tables for surveillance data
CREATE TABLE IF NOT EXISTS surveillance.case_reports (
    id SERIAL PRIMARY KEY,
    case_id VARCHAR(50) UNIQUE NOT NULL,
    district VARCHAR(100) NOT NULL,
    subcounty VARCHAR(100),
    parish VARCHAR(100),
    village VARCHAR(100),
    age_group VARCHAR(20),
    gender VARCHAR(10),
    case_status VARCHAR(20),
    test_type VARCHAR(20),
    test_result VARCHAR(20),
    symptom_onset_date DATE,
    test_date DATE,
    report_date DATE,
    outcome VARCHAR(20),
    outcome_date DATE,
    location GEOMETRY(POINT, 4326),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create tables for laboratory data
CREATE TABLE IF NOT EXISTS surveillance.lab_results (
    id SERIAL PRIMARY KEY,
    lab_id VARCHAR(50) UNIQUE NOT NULL,
    case_id VARCHAR(50) REFERENCES surveillance.case_reports(case_id),
    lab_name VARCHAR(100),
    test_type VARCHAR(50),
    test_result VARCHAR(20),
    test_date TIMESTAMP,
    result_date TIMESTAMP,
    ct_value DECIMAL(5,2),
    viral_load DECIMAL(10,2),
    variant VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create tables for vaccination data
CREATE TABLE IF NOT EXISTS surveillance.vaccination_records (
    id SERIAL PRIMARY KEY,
    vaccine_id VARCHAR(50) UNIQUE NOT NULL,
    person_id VARCHAR(50),
    district VARCHAR(100),
    vaccine_type VARCHAR(50),
    dose_number INTEGER,
    vaccination_date DATE,
    age_group VARCHAR(20),
    gender VARCHAR(10),
    facility_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create tables for facility capacity
CREATE TABLE IF NOT EXISTS surveillance.facility_capacity (
    id SERIAL PRIMARY KEY,
    facility_id VARCHAR(50) UNIQUE NOT NULL,
    facility_name VARCHAR(100),
    district VARCHAR(100),
    facility_type VARCHAR(50),
    total_beds INTEGER,
    occupied_beds INTEGER,
    icu_beds INTEGER,
    icu_occupied INTEGER,
    oxygen_plants INTEGER,
    oxygen_capacity DECIMAL(10,2),
    pulse_oximeters INTEGER,
    staff_count INTEGER,
    report_date DATE,
    location GEOMETRY(POINT, 4326),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create tables for population data
CREATE TABLE IF NOT EXISTS surveillance.population_data (
    id SERIAL PRIMARY KEY,
    district VARCHAR(100),
    subcounty VARCHAR(100),
    parish VARCHAR(100),
    village VARCHAR(100),
    total_population INTEGER,
    age_0_4 INTEGER,
    age_5_14 INTEGER,
    age_15_24 INTEGER,
    age_25_34 INTEGER,
    age_35_44 INTEGER,
    age_45_54 INTEGER,
    age_55_64 INTEGER,
    age_65_plus INTEGER,
    report_date DATE,
    location GEOMETRY(POLYGON, 4326),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create tables for mobility data
CREATE TABLE IF NOT EXISTS surveillance.mobility_data (
    id SERIAL PRIMARY KEY,
    district VARCHAR(100),
    mobility_index DECIMAL(5,2),
    retail_recreation DECIMAL(5,2),
    grocery_pharmacy DECIMAL(5,2),
    parks DECIMAL(5,2),
    transit_stations DECIMAL(5,2),
    workplaces DECIMAL(5,2),
    residential DECIMAL(5,2),
    report_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create tables for environmental data
CREATE TABLE IF NOT EXISTS surveillance.environmental_data (
    id SERIAL PRIMARY KEY,
    district VARCHAR(100),
    temperature DECIMAL(5,2),
    humidity DECIMAL(5,2),
    rainfall DECIMAL(8,2),
    wind_speed DECIMAL(5,2),
    air_quality_index DECIMAL(5,2),
    report_date DATE,
    location GEOMETRY(POINT, 4326),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create forecasting tables
CREATE TABLE IF NOT EXISTS forecasting.model_predictions (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(100),
    district VARCHAR(100),
    prediction_date DATE,
    forecast_horizon INTEGER,
    predicted_cases INTEGER,
    confidence_lower INTEGER,
    confidence_upper INTEGER,
    model_version VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS forecasting.model_performance (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(100),
    district VARCHAR(100),
    evaluation_date DATE,
    mae DECIMAL(10,4),
    mse DECIMAL(10,4),
    rmse DECIMAL(10,4),
    mape DECIMAL(5,2),
    r2_score DECIMAL(5,4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create response tables
CREATE TABLE IF NOT EXISTS response.alerts (
    id SERIAL PRIMARY KEY,
    alert_id VARCHAR(50) UNIQUE NOT NULL,
    district VARCHAR(100),
    alert_type VARCHAR(50),
    severity VARCHAR(20),
    message TEXT,
    threshold_value DECIMAL(10,2),
    current_value DECIMAL(10,2),
    status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS response.resource_allocations (
    id SERIAL PRIMARY KEY,
    allocation_id VARCHAR(50) UNIQUE NOT NULL,
    district VARCHAR(100),
    resource_type VARCHAR(50),
    quantity INTEGER,
    allocation_date DATE,
    status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_case_reports_district ON surveillance.case_reports(district);
CREATE INDEX IF NOT EXISTS idx_case_reports_date ON surveillance.case_reports(report_date);
CREATE INDEX IF NOT EXISTS idx_case_reports_location ON surveillance.case_reports USING GIST(location);

CREATE INDEX IF NOT EXISTS idx_lab_results_case_id ON surveillance.lab_results(case_id);
CREATE INDEX IF NOT EXISTS idx_lab_results_date ON surveillance.lab_results(test_date);

CREATE INDEX IF NOT EXISTS idx_vaccination_district ON surveillance.vaccination_records(district);
CREATE INDEX IF NOT EXISTS idx_vaccination_date ON surveillance.vaccination_records(vaccination_date);

CREATE INDEX IF NOT EXISTS idx_facility_capacity_district ON surveillance.facility_capacity(district);
CREATE INDEX IF NOT EXISTS idx_facility_capacity_date ON surveillance.facility_capacity(report_date);

CREATE INDEX IF NOT EXISTS idx_mobility_district ON surveillance.mobility_data(district);
CREATE INDEX IF NOT EXISTS idx_mobility_date ON surveillance.mobility_data(report_date);

CREATE INDEX IF NOT EXISTS idx_predictions_district ON forecasting.model_predictions(district);
CREATE INDEX IF NOT EXISTS idx_predictions_date ON forecasting.model_predictions(prediction_date);

-- Convert tables to hypertables for time-series optimization
SELECT create_hypertable('surveillance.case_reports', 'report_date', if_not_exists => TRUE);
SELECT create_hypertable('surveillance.lab_results', 'test_date', if_not_exists => TRUE);
SELECT create_hypertable('surveillance.vaccination_records', 'vaccination_date', if_not_exists => TRUE);
SELECT create_hypertable('surveillance.facility_capacity', 'report_date', if_not_exists => TRUE);
SELECT create_hypertable('surveillance.mobility_data', 'report_date', if_not_exists => TRUE);
SELECT create_hypertable('surveillance.environmental_data', 'report_date', if_not_exists => TRUE);
SELECT create_hypertable('forecasting.model_predictions', 'prediction_date', if_not_exists => TRUE);