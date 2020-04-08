"""
Test forecasting models
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from models.forecasting_models import (
    ProphetModel, 
    LSTMModel, 
    ARIMAModel, 
    XGBoostModel,
    ModelFactory
)

@pytest.fixture
def sample_time_series_data():
    """Create sample time series data for testing"""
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
def sample_forecast_horizon():
    return 14

class TestProphetModel:
    """Test Prophet forecasting model"""
    
    def test_prophet_initialization(self):
        model = ProphetModel()
        assert model.model_name == "prophet"
        assert not model.is_trained
    
    def test_prophet_training(self, sample_time_series_data):
        model = ProphetModel()
        try:
            result = model.train(sample_time_series_data)
            assert result["status"] == "success"
            assert model.is_trained
        except ImportError:
            pytest.skip("Prophet not installed")
    
    def test_prophet_prediction(self, sample_time_series_data, sample_forecast_horizon):
        model = ProphetModel()
        try:
            model.train(sample_time_series_data)
            predictions = model.predict(sample_forecast_horizon)
            
            assert len(predictions) == sample_forecast_horizon
            assert all('date' in pred for pred in predictions)
            assert all('predicted_cases' in pred for pred in predictions)
            assert all('confidence_lower' in pred for pred in predictions)
            assert all('confidence_upper' in pred for pred in predictions)
        except ImportError:
            pytest.skip("Prophet not installed")
    
    def test_prophet_evaluation(self, sample_time_series_data):
        model = ProphetModel()
        try:
            model.train(sample_time_series_data)
            # Split data for evaluation
            split_idx = int(len(sample_time_series_data) * 0.8)
            test_data = sample_time_series_data.iloc[split_idx:]
            
            metrics = model.evaluate(test_data)
            assert 'mae' in metrics
            assert 'mse' in metrics
            assert 'rmse' in metrics
            assert 'mape' in metrics
        except ImportError:
            pytest.skip("Prophet not installed")

class TestARIMAModel:
    """Test ARIMA forecasting model"""
    
    def test_arima_initialization(self):
        model = ARIMAModel()
        assert model.model_name == "arima"
        assert not model.is_trained
    
    def test_arima_training(self, sample_time_series_data):
        model = ARIMAModel()
        try:
            result = model.train(sample_time_series_data)
            assert result["status"] == "success"
            assert model.is_trained
        except ImportError:
            pytest.skip("statsmodels not installed")
    
    def test_arima_prediction(self, sample_time_series_data, sample_forecast_horizon):
        model = ARIMAModel()
        try:
            model.train(sample_time_series_data)
            predictions = model.predict(sample_forecast_horizon)
            
            assert len(predictions) == sample_forecast_horizon
            assert all('date' in pred for pred in predictions)
            assert all('predicted_cases' in pred for pred in predictions)
        except ImportError:
            pytest.skip("statsmodels not installed")
    
    def test_arima_evaluation(self, sample_time_series_data):
        model = ARIMAModel()
        try:
            model.train(sample_time_series_data)
            # Split data for evaluation
            split_idx = int(len(sample_time_series_data) * 0.8)
            test_data = sample_time_series_data.iloc[split_idx:]
            
            metrics = model.evaluate(test_data)
            assert 'mae' in metrics
            assert 'mse' in metrics
            assert 'rmse' in metrics
            assert 'mape' in metrics
        except ImportError:
            pytest.skip("statsmodels not installed")

class TestLSTMModel:
    """Test LSTM forecasting model"""
    
    def test_lstm_initialization(self):
        model = LSTMModel()
        assert model.model_name == "lstm"
        assert not model.is_trained
        assert model.sequence_length == 7
    
    def test_lstm_training(self, sample_time_series_data):
        model = LSTMModel()
        try:
            result = model.train(sample_time_series_data)
            assert result["status"] == "success"
            assert model.is_trained
        except ImportError:
            pytest.skip("TensorFlow not installed")
    
    def test_lstm_prediction(self, sample_time_series_data, sample_forecast_horizon):
        model = LSTMModel()
        try:
            model.train(sample_time_series_data)
            predictions = model.predict(sample_forecast_horizon)
            
            assert len(predictions) == sample_forecast_horizon
            assert all('date' in pred for pred in predictions)
            assert all('predicted_cases' in pred for pred in predictions)
        except ImportError:
            pytest.skip("TensorFlow not installed")

class TestXGBoostModel:
    """Test XGBoost forecasting model"""
    
    def test_xgboost_initialization(self):
        model = XGBoostModel()
        assert model.model_name == "xgboost"
        assert not model.is_trained
    
    def test_xgboost_training(self, sample_time_series_data):
        model = XGBoostModel()
        try:
            result = model.train(sample_time_series_data)
            assert result["status"] == "success"
            assert model.is_trained
        except ImportError:
            pytest.skip("XGBoost not installed")
    
    def test_xgboost_prediction(self, sample_time_series_data, sample_forecast_horizon):
        model = XGBoostModel()
        try:
            model.train(sample_time_series_data)
            predictions = model.predict(sample_forecast_horizon)
            
            assert len(predictions) == sample_forecast_horizon
            assert all('date' in pred for pred in predictions)
            assert all('predicted_cases' in pred for pred in predictions)
        except ImportError:
            pytest.skip("XGBoost not installed")

class TestModelFactory:
    """Test model factory"""
    
    def test_create_prophet_model(self):
        model = ModelFactory.create_model('prophet')
        assert isinstance(model, ProphetModel)
        assert model.model_name == 'prophet'
    
    def test_create_arima_model(self):
        model = ModelFactory.create_model('arima')
        assert isinstance(model, ARIMAModel)
        assert model.model_name == 'arima'
    
    def test_create_lstm_model(self):
        model = ModelFactory.create_model('lstm')
        assert isinstance(model, LSTMModel)
        assert model.model_name == 'lstm'
    
    def test_create_xgboost_model(self):
        model = ModelFactory.create_model('xgboost')
        assert isinstance(model, XGBoostModel)
        assert model.model_name == 'xgboost'
    
    def test_create_invalid_model(self):
        with pytest.raises(ValueError):
            ModelFactory.create_model('invalid_model')

class TestModelComparison:
    """Test model comparison and selection"""
    
    def test_model_performance_comparison(self, sample_time_series_data):
        """Compare performance of different models"""
        models = ['prophet', 'arima']
        results = {}
        
        for model_name in models:
            try:
                model = ModelFactory.create_model(model_name)
                model.train(sample_time_series_data)
                
                # Split data for evaluation
                split_idx = int(len(sample_time_series_data) * 0.8)
                test_data = sample_time_series_data.iloc[split_idx:]
                
                metrics = model.evaluate(test_data)
                results[model_name] = metrics
            except ImportError:
                continue
        
        # At least one model should have been tested
        assert len(results) > 0
        
        # Check that metrics are reasonable
        for model_name, metrics in results.items():
            assert metrics['mae'] >= 0
            assert metrics['rmse'] >= 0
            assert metrics['mape'] >= 0

class TestDataPreprocessing:
    """Test data preprocessing for models"""
    
    def test_missing_data_handling(self):
        """Test handling of missing data"""
        dates = pd.date_range(start='2023-01-01', end='2023-01-10', freq='D')
        data = pd.DataFrame({
            'cases': [10, 15, np.nan, 20, 25, np.nan, 30, 35, 40, 45]
        }, index=dates)
        
        # Fill missing values
        data_filled = data.fillna(method='ffill')
        assert not data_filled.isnull().any().any()
    
    def test_outlier_detection(self):
        """Test outlier detection and handling"""
        dates = pd.date_range(start='2023-01-01', end='2023-01-10', freq='D')
        data = pd.DataFrame({
            'cases': [10, 15, 20, 25, 1000, 30, 35, 40, 45, 50]  # 1000 is an outlier
        }, index=dates)
        
        # Simple outlier detection using IQR
        Q1 = data['cases'].quantile(0.25)
        Q3 = data['cases'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = data[(data['cases'] < lower_bound) | (data['cases'] > upper_bound)]
        assert len(outliers) == 1
        assert outliers.iloc[0]['cases'] == 1000

class TestModelPersistence:
    """Test model saving and loading"""
    
    def test_model_save_load(self, sample_time_series_data, tmp_path):
        """Test saving and loading models"""
        model = ARIMAModel()
        try:
            model.train(sample_time_series_data)
            
            # Save model
            model_path = tmp_path / "test_model.pkl"
            model.save_model(str(model_path))
            assert model_path.exists()
            
            # Load model
            new_model = ARIMAModel()
            new_model.load_model(str(model_path))
            assert new_model.is_trained
            
        except ImportError:
            pytest.skip("statsmodels not installed")