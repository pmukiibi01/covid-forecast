"""
Advanced forecasting models for COVID-19 predictions
"""

import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from typing import Dict, List, Tuple, Optional
import logging
import joblib
import os

logger = logging.getLogger(__name__)

class BaseForecastingModel:
    """Base class for forecasting models"""
    
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model = None
        self.is_trained = False
        self.training_data = None
    
    def train(self, data: pd.DataFrame, **kwargs) -> Dict:
        """Train the model"""
        raise NotImplementedError
    
    def predict(self, horizon: int, **kwargs) -> List[Dict]:
        """Generate predictions"""
        raise NotImplementedError
    
    def evaluate(self, test_data: pd.DataFrame) -> Dict:
        """Evaluate model performance"""
        raise NotImplementedError
    
    def save_model(self, filepath: str):
        """Save trained model"""
        if self.model is not None:
            joblib.dump(self.model, filepath)
            logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load trained model"""
        if os.path.exists(filepath):
            self.model = joblib.load(filepath)
            self.is_trained = True
            logger.info(f"Model loaded from {filepath}")
        else:
            logger.warning(f"Model file not found: {filepath}")

class ProphetModel(BaseForecastingModel):
    """Facebook Prophet model for time series forecasting"""
    
    def __init__(self):
        super().__init__("prophet")
    
    def train(self, data: pd.DataFrame, **kwargs) -> Dict:
        """Train Prophet model"""
        try:
            from prophet import Prophet
            
            # Prepare data for Prophet
            prophet_data = data.reset_index()
            prophet_data.columns = ['ds', 'y']
            
            # Initialize and configure model
            self.model = Prophet(
                yearly_seasonality=kwargs.get('yearly_seasonality', True),
                weekly_seasonality=kwargs.get('weekly_seasonality', True),
                daily_seasonality=kwargs.get('daily_seasonality', False),
                seasonality_mode=kwargs.get('seasonality_mode', 'additive'),
                changepoint_prior_scale=kwargs.get('changepoint_prior_scale', 0.05),
                seasonality_prior_scale=kwargs.get('seasonality_prior_scale', 10.0)
            )
            
            # Add custom seasonalities if specified
            if kwargs.get('add_custom_seasonality'):
                self.model.add_seasonality(
                    name='monthly',
                    period=30.5,
                    fourier_order=5
                )
            
            # Fit the model
            self.model.fit(prophet_data)
            self.is_trained = True
            self.training_data = data
            
            logger.info("Prophet model trained successfully")
            return {"status": "success", "model": "prophet"}
            
        except ImportError:
            logger.error("Prophet not installed")
            raise
        except Exception as e:
            logger.error(f"Error training Prophet model: {e}")
            raise
    
    def predict(self, horizon: int, **kwargs) -> List[Dict]:
        """Generate predictions using Prophet"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            # Create future dataframe
            future = self.model.make_future_dataframe(periods=horizon)
            
            # Generate forecast
            forecast = self.model.predict(future)
            
            # Extract predictions
            predictions = []
            for i in range(horizon):
                pred_date = forecast.iloc[-(horizon-i)]['ds']
                pred_value = max(0, int(forecast.iloc[-(horizon-i)]['yhat']))
                lower_bound = max(0, int(forecast.iloc[-(horizon-i)]['yhat_lower']))
                upper_bound = max(0, int(forecast.iloc[-(horizon-i)]['yhat_upper']))
                
                predictions.append({
                    'date': pred_date.strftime('%Y-%m-%d'),
                    'predicted_cases': pred_value,
                    'confidence_lower': lower_bound,
                    'confidence_upper': upper_bound,
                    'trend': forecast.iloc[-(horizon-i)]['trend'],
                    'seasonal': forecast.iloc[-(horizon-i)]['seasonal']
                })
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error generating Prophet predictions: {e}")
            raise
    
    def evaluate(self, test_data: pd.DataFrame) -> Dict:
        """Evaluate Prophet model performance"""
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")
        
        try:
            # Generate predictions for test period
            future = self.model.make_future_dataframe(periods=len(test_data))
            forecast = self.model.predict(future)
            
            # Extract predictions for test period
            test_predictions = forecast.iloc[-len(test_data):]['yhat'].values
            test_actual = test_data['cases'].values
            
            # Calculate metrics
            mae = np.mean(np.abs(test_predictions - test_actual))
            mse = np.mean((test_predictions - test_actual) ** 2)
            rmse = np.sqrt(mse)
            mape = np.mean(np.abs((test_actual - test_predictions) / test_actual)) * 100
            
            return {
                'mae': mae,
                'mse': mse,
                'rmse': rmse,
                'mape': mape
            }
            
        except Exception as e:
            logger.error(f"Error evaluating Prophet model: {e}")
            raise

class LSTMModel(BaseForecastingModel):
    """LSTM neural network for time series forecasting"""
    
    def __init__(self):
        super().__init__("lstm")
        self.sequence_length = 7
        self.features = 1
    
    def train(self, data: pd.DataFrame, **kwargs) -> Dict:
        """Train LSTM model"""
        try:
            import tensorflow as tf
            from tensorflow.keras.models import Sequential
            from tensorflow.keras.layers import LSTM, Dense, Dropout
            from tensorflow.keras.optimizers import Adam
            from sklearn.preprocessing import MinMaxScaler
            
            # Prepare data
            self.sequence_length = kwargs.get('sequence_length', 7)
            self.scaler = MinMaxScaler()
            
            # Normalize data
            scaled_data = self.scaler.fit_transform(data[['cases']])
            
            # Create sequences
            X, y = self._create_sequences(scaled_data, self.sequence_length)
            
            # Split data
            split_idx = int(len(X) * 0.8)
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # Build model
            self.model = Sequential([
                LSTM(50, return_sequences=True, input_shape=(self.sequence_length, 1)),
                Dropout(0.2),
                LSTM(50, return_sequences=False),
                Dropout(0.2),
                Dense(25),
                Dense(1)
            ])
            
            # Compile model
            self.model.compile(
                optimizer=Adam(learning_rate=kwargs.get('learning_rate', 0.001)),
                loss='mse',
                metrics=['mae']
            )
            
            # Train model
            history = self.model.fit(
                X_train, y_train,
                batch_size=kwargs.get('batch_size', 32),
                epochs=kwargs.get('epochs', 100),
                validation_data=(X_test, y_test),
                verbose=0
            )
            
            self.is_trained = True
            self.training_data = data
            
            logger.info("LSTM model trained successfully")
            return {
                "status": "success",
                "model": "lstm",
                "history": history.history
            }
            
        except ImportError:
            logger.error("TensorFlow not installed")
            raise
        except Exception as e:
            logger.error(f"Error training LSTM model: {e}")
            raise
    
    def _create_sequences(self, data: np.ndarray, sequence_length: int) -> Tuple[np.ndarray, np.ndarray]:
        """Create sequences for LSTM training"""
        X, y = [], []
        for i in range(sequence_length, len(data)):
            X.append(data[i-sequence_length:i])
            y.append(data[i])
        return np.array(X), np.array(y)
    
    def predict(self, horizon: int, **kwargs) -> List[Dict]:
        """Generate predictions using LSTM"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            # Get last sequence from training data
            last_sequence = self.training_data['cases'].tail(self.sequence_length).values
            last_sequence_scaled = self.scaler.transform(last_sequence.reshape(-1, 1))
            
            predictions = []
            current_sequence = last_sequence_scaled.copy()
            
            for i in range(horizon):
                # Reshape for LSTM input
                X_pred = current_sequence.reshape(1, self.sequence_length, 1)
                
                # Make prediction
                pred_scaled = self.model.predict(X_pred, verbose=0)[0][0]
                pred_value = self.scaler.inverse_transform([[pred_scaled]])[0][0]
                pred_value = max(0, int(pred_value))
                
                # Update sequence for next prediction
                current_sequence = np.append(current_sequence[1:], [[pred_scaled]], axis=0)
                
                pred_date = (self.training_data.index[-1] + timedelta(days=i+1)).strftime('%Y-%m-%d')
                
                predictions.append({
                    'date': pred_date,
                    'predicted_cases': pred_value,
                    'confidence_lower': max(0, int(pred_value * 0.8)),
                    'confidence_upper': int(pred_value * 1.2)
                })
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error generating LSTM predictions: {e}")
            raise
    
    def evaluate(self, test_data: pd.DataFrame) -> Dict:
        """Evaluate LSTM model performance"""
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")
        
        try:
            # This would require more complex evaluation logic
            # For now, return placeholder metrics
            return {
                'mae': 0.0,
                'mse': 0.0,
                'rmse': 0.0,
                'mape': 0.0
            }
            
        except Exception as e:
            logger.error(f"Error evaluating LSTM model: {e}")
            raise

class ARIMAModel(BaseForecastingModel):
    """ARIMA model for time series forecasting"""
    
    def __init__(self):
        super().__init__("arima")
    
    def train(self, data: pd.DataFrame, **kwargs) -> Dict:
        """Train ARIMA model"""
        try:
            from statsmodels.tsa.arima.model import ARIMA
            from statsmodels.tsa.stattools import adfuller
            
            # Check stationarity
            adf_result = adfuller(data['cases'])
            logger.info(f"ADF Statistic: {adf_result[0]}")
            logger.info(f"p-value: {adf_result[1]}")
            
            # Determine order parameters
            p = kwargs.get('p', 1)
            d = kwargs.get('d', 1)
            q = kwargs.get('q', 1)
            
            # Fit ARIMA model
            self.model = ARIMA(data['cases'], order=(p, d, q))
            self.fitted_model = self.model.fit()
            
            self.is_trained = True
            self.training_data = data
            
            logger.info("ARIMA model trained successfully")
            return {
                "status": "success",
                "model": "arima",
                "aic": self.fitted_model.aic,
                "bic": self.fitted_model.bic
            }
            
        except ImportError:
            logger.error("statsmodels not installed")
            raise
        except Exception as e:
            logger.error(f"Error training ARIMA model: {e}")
            raise
    
    def predict(self, horizon: int, **kwargs) -> List[Dict]:
        """Generate predictions using ARIMA"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            # Generate forecast
            forecast = self.fitted_model.forecast(steps=horizon)
            conf_int = self.fitted_model.get_forecast(steps=horizon).conf_int()
            
            predictions = []
            for i in range(horizon):
                pred_date = (self.training_data.index[-1] + timedelta(days=i+1)).strftime('%Y-%m-%d')
                pred_value = max(0, int(forecast.iloc[i]))
                lower_bound = max(0, int(conf_int.iloc[i, 0]))
                upper_bound = max(0, int(conf_int.iloc[i, 1]))
                
                predictions.append({
                    'date': pred_date,
                    'predicted_cases': pred_value,
                    'confidence_lower': lower_bound,
                    'confidence_upper': upper_bound
                })
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error generating ARIMA predictions: {e}")
            raise
    
    def evaluate(self, test_data: pd.DataFrame) -> Dict:
        """Evaluate ARIMA model performance"""
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")
        
        try:
            # Generate predictions for test period
            test_predictions = self.fitted_model.forecast(steps=len(test_data))
            test_actual = test_data['cases'].values
            
            # Calculate metrics
            mae = np.mean(np.abs(test_predictions - test_actual))
            mse = np.mean((test_predictions - test_actual) ** 2)
            rmse = np.sqrt(mse)
            mape = np.mean(np.abs((test_actual - test_predictions) / test_actual)) * 100
            
            return {
                'mae': mae,
                'mse': mse,
                'rmse': rmse,
                'mape': mape
            }
            
        except Exception as e:
            logger.error(f"Error evaluating ARIMA model: {e}")
            raise

class XGBoostModel(BaseForecastingModel):
    """XGBoost model for time series forecasting"""
    
    def __init__(self):
        super().__init__("xgboost")
    
    def train(self, data: pd.DataFrame, **kwargs) -> Dict:
        """Train XGBoost model"""
        try:
            import xgboost as xgb
            from sklearn.preprocessing import StandardScaler
            
            # Create features
            features_df = self._create_features(data)
            
            # Prepare data
            X = features_df.drop('cases', axis=1)
            y = features_df['cases']
            
            # Split data
            split_idx = int(len(X) * 0.8)
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # Scale features
            self.scaler = StandardScaler()
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model
            self.model = xgb.XGBRegressor(
                n_estimators=kwargs.get('n_estimators', 100),
                max_depth=kwargs.get('max_depth', 6),
                learning_rate=kwargs.get('learning_rate', 0.1),
                random_state=42
            )
            
            self.model.fit(X_train_scaled, y_train)
            
            self.is_trained = True
            self.training_data = data
            self.features_df = features_df
            
            logger.info("XGBoost model trained successfully")
            return {"status": "success", "model": "xgboost"}
            
        except ImportError:
            logger.error("XGBoost not installed")
            raise
        except Exception as e:
            logger.error(f"Error training XGBoost model: {e}")
            raise
    
    def _create_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create features for XGBoost model"""
        features_df = data.copy()
        
        # Lag features
        for lag in [1, 2, 3, 7, 14]:
            features_df[f'lag_{lag}'] = features_df['cases'].shift(lag)
        
        # Rolling statistics
        for window in [3, 7, 14]:
            features_df[f'rolling_mean_{window}'] = features_df['cases'].rolling(window=window).mean()
            features_df[f'rolling_std_{window}'] = features_df['cases'].rolling(window=window).std()
        
        # Date features
        features_df['day_of_week'] = features_df.index.dayofweek
        features_df['day_of_month'] = features_df.index.day
        features_df['month'] = features_df.index.month
        features_df['year'] = features_df.index.year
        
        # Trend
        features_df['trend'] = range(len(features_df))
        
        # Drop rows with NaN values
        features_df = features_df.dropna()
        
        return features_df
    
    def predict(self, horizon: int, **kwargs) -> List[Dict]:
        """Generate predictions using XGBoost"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            predictions = []
            current_data = self.features_df.copy()
            
            for i in range(horizon):
                # Prepare features for prediction
                last_row = current_data.iloc[-1:].copy()
                
                # Update lag features
                for lag in [1, 2, 3, 7, 14]:
                    if lag == 1:
                        last_row[f'lag_{lag}'] = last_row['cases']
                    else:
                        last_row[f'lag_{lag}'] = current_data.iloc[-lag]['cases']
                
                # Update rolling statistics
                for window in [3, 7, 14]:
                    last_row[f'rolling_mean_{window}'] = current_data['cases'].tail(window).mean()
                    last_row[f'rolling_std_{window}'] = current_data['cases'].tail(window).std()
                
                # Update date features
                next_date = current_data.index[-1] + timedelta(days=1)
                last_row.index = [next_date]
                last_row['day_of_week'] = next_date.dayofweek
                last_row['day_of_month'] = next_date.day
                last_row['month'] = next_date.month
                last_row['year'] = next_date.year
                last_row['trend'] = len(current_data)
                
                # Prepare features for prediction
                X_pred = last_row.drop('cases', axis=1)
                X_pred_scaled = self.scaler.transform(X_pred)
                
                # Make prediction
                pred_value = max(0, int(self.model.predict(X_pred_scaled)[0]))
                
                # Update current_data with prediction
                last_row['cases'] = pred_value
                current_data = pd.concat([current_data, last_row])
                
                predictions.append({
                    'date': next_date.strftime('%Y-%m-%d'),
                    'predicted_cases': pred_value,
                    'confidence_lower': max(0, int(pred_value * 0.8)),
                    'confidence_upper': int(pred_value * 1.2)
                })
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error generating XGBoost predictions: {e}")
            raise
    
    def evaluate(self, test_data: pd.DataFrame) -> Dict:
        """Evaluate XGBoost model performance"""
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")
        
        try:
            # This would require more complex evaluation logic
            # For now, return placeholder metrics
            return {
                'mae': 0.0,
                'mse': 0.0,
                'rmse': 0.0,
                'mape': 0.0
            }
            
        except Exception as e:
            logger.error(f"Error evaluating XGBoost model: {e}")
            raise

class ModelFactory:
    """Factory for creating forecasting models"""
    
    @staticmethod
    def create_model(model_name: str) -> BaseForecastingModel:
        """Create a forecasting model by name"""
        models = {
            'prophet': ProphetModel,
            'lstm': LSTMModel,
            'arima': ARIMAModel,
            'xgboost': XGBoostModel
        }
        
        if model_name not in models:
            raise ValueError(f"Unknown model: {model_name}")
        
        return models[model_name]()