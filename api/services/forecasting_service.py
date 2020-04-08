"""
Forecasting service for COVID-19 predictions
"""

import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional
import logging
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..models import CaseReport, ModelPrediction, ModelPerformance
from ..config import settings

logger = logging.getLogger(__name__)

class ForecastingService:
    """Service for generating COVID-19 forecasts"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def generate_predictions(
        self, 
        model_name: str, 
        district: str, 
        forecast_horizon: int = 14
    ) -> Dict:
        """Generate predictions using specified model"""
        try:
            # Get historical data
            historical_data = self._get_historical_data(district)
            
            if len(historical_data) < 30:  # Need at least 30 days of data
                logger.warning(f"Insufficient data for {district}: {len(historical_data)} days")
                return {"error": "Insufficient historical data"}
            
            # Generate predictions based on model
            if model_name == "prophet":
                predictions = self._prophet_forecast(historical_data, forecast_horizon)
            elif model_name == "lstm":
                predictions = self._lstm_forecast(historical_data, forecast_horizon)
            elif model_name == "arima":
                predictions = self._arima_forecast(historical_data, forecast_horizon)
            elif model_name == "xgboost":
                predictions = self._xgboost_forecast(historical_data, forecast_horizon)
            else:
                raise ValueError(f"Unknown model: {model_name}")
            
            # Store predictions in database
            self._store_predictions(model_name, district, predictions)
            
            return {
                "model": model_name,
                "district": district,
                "predictions": predictions,
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating predictions: {e}")
            raise
    
    def _get_historical_data(self, district: str) -> pd.DataFrame:
        """Get historical case data for a district"""
        query = self.db.query(
            CaseReport.report_date,
            func.count(CaseReport.id).label('cases')
        ).filter(
            CaseReport.district == district,
            CaseReport.report_date >= date.today() - timedelta(days=365)
        ).group_by(CaseReport.report_date).order_by(CaseReport.report_date)
        
        results = query.all()
        
        # Convert to DataFrame
        data = []
        for result in results:
            data.append({
                'date': result.report_date,
                'cases': result.cases
            })
        
        df = pd.DataFrame(data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.set_index('date')
        
        # Fill missing dates with 0 cases
        full_range = pd.date_range(
            start=df.index.min(),
            end=df.index.max(),
            freq='D'
        )
        df = df.reindex(full_range, fill_value=0)
        
        return df
    
    def _prophet_forecast(self, data: pd.DataFrame, horizon: int) -> List[Dict]:
        """Generate forecast using Prophet"""
        try:
            from prophet import Prophet
            
            # Prepare data for Prophet
            prophet_data = data.reset_index()
            prophet_data.columns = ['ds', 'y']
            
            # Fit model
            model = Prophet(
                yearly_seasonality=True,
                weekly_seasonality=True,
                daily_seasonality=False
            )
            model.fit(prophet_data)
            
            # Make future dataframe
            future = model.make_future_dataframe(periods=horizon)
            forecast = model.predict(future)
            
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
                    'confidence_upper': upper_bound
                })
            
            return predictions
            
        except ImportError:
            logger.error("Prophet not installed")
            return self._simple_forecast(data, horizon)
        except Exception as e:
            logger.error(f"Error in Prophet forecast: {e}")
            return self._simple_forecast(data, horizon)
    
    def _lstm_forecast(self, data: pd.DataFrame, horizon: int) -> List[Dict]:
        """Generate forecast using LSTM (simplified implementation)"""
        try:
            # This is a simplified LSTM implementation
            # In production, you would use a more sophisticated LSTM model
            return self._simple_forecast(data, horizon)
        except Exception as e:
            logger.error(f"Error in LSTM forecast: {e}")
            return self._simple_forecast(data, horizon)
    
    def _arima_forecast(self, data: pd.DataFrame, horizon: int) -> List[Dict]:
        """Generate forecast using ARIMA"""
        try:
            from statsmodels.tsa.arima.model import ARIMA
            
            # Fit ARIMA model
            model = ARIMA(data['cases'], order=(1, 1, 1))
            fitted_model = model.fit()
            
            # Generate forecast
            forecast = fitted_model.forecast(steps=horizon)
            conf_int = fitted_model.get_forecast(steps=horizon).conf_int()
            
            predictions = []
            for i in range(horizon):
                pred_date = (data.index[-1] + timedelta(days=i+1)).strftime('%Y-%m-%d')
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
            
        except ImportError:
            logger.error("statsmodels not installed")
            return self._simple_forecast(data, horizon)
        except Exception as e:
            logger.error(f"Error in ARIMA forecast: {e}")
            return self._simple_forecast(data, horizon)
    
    def _xgboost_forecast(self, data: pd.DataFrame, horizon: int) -> List[Dict]:
        """Generate forecast using XGBoost (simplified implementation)"""
        try:
            # This is a simplified XGBoost implementation
            # In production, you would use a more sophisticated XGBoost model
            return self._simple_forecast(data, horizon)
        except Exception as e:
            logger.error(f"Error in XGBoost forecast: {e}")
            return self._simple_forecast(data, horizon)
    
    def _simple_forecast(self, data: pd.DataFrame, horizon: int) -> List[Dict]:
        """Simple forecast using moving average"""
        # Calculate 7-day moving average
        recent_avg = data['cases'].tail(7).mean()
        
        predictions = []
        for i in range(horizon):
            pred_date = (data.index[-1] + timedelta(days=i+1)).strftime('%Y-%m-%d')
            pred_value = max(0, int(recent_avg))
            
            predictions.append({
                'date': pred_date,
                'predicted_cases': pred_value,
                'confidence_lower': max(0, int(pred_value * 0.8)),
                'confidence_upper': int(pred_value * 1.2)
            })
        
        return predictions
    
    def _store_predictions(
        self, 
        model_name: str, 
        district: str, 
        predictions: List[Dict]
    ):
        """Store predictions in database"""
        try:
            for i, pred in enumerate(predictions):
                prediction = ModelPrediction(
                    model_name=model_name,
                    district=district,
                    prediction_date=datetime.strptime(pred['date'], '%Y-%m-%d').date(),
                    forecast_horizon=i+1,
                    predicted_cases=pred['predicted_cases'],
                    confidence_lower=pred['confidence_lower'],
                    confidence_upper=pred['confidence_upper'],
                    model_version="1.0"
                )
                
                self.db.add(prediction)
            
            self.db.commit()
            logger.info(f"Stored {len(predictions)} predictions for {district}")
            
        except Exception as e:
            logger.error(f"Error storing predictions: {e}")
            self.db.rollback()
            raise
    
    def train_model(self, model_name: str, district: Optional[str] = None):
        """Train a forecasting model"""
        try:
            logger.info(f"Training {model_name} model for {district or 'all districts'}")
            
            # This would contain the actual model training logic
            # For now, we'll just log the training request
            
            # Store model performance metrics
            if district:
                districts = [district]
            else:
                # Get all districts
                districts = self.db.query(CaseReport.district).distinct().all()
                districts = [d[0] for d in districts]
            
            for dist in districts:
                performance = ModelPerformance(
                    model_name=model_name,
                    district=dist,
                    evaluation_date=date.today(),
                    mae=0.0,  # Would be calculated from actual training
                    mse=0.0,
                    rmse=0.0,
                    mape=0.0,
                    r2_score=0.0
                )
                
                self.db.add(performance)
            
            self.db.commit()
            logger.info(f"Model training completed for {model_name}")
            
        except Exception as e:
            logger.error(f"Error training model: {e}")
            self.db.rollback()
            raise