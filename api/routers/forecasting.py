"""
Forecasting endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime, timedelta
import logging

from ..database import get_db
from ..models import ModelPrediction, ModelPerformance
from ..services.forecasting_service import ForecastingService

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/models")
async def get_available_models():
    """Get list of available forecasting models"""
    return {
        "models": [
            {
                "name": "prophet",
                "description": "Facebook Prophet for time series forecasting",
                "parameters": ["trend", "seasonality", "holidays"]
            },
            {
                "name": "lstm",
                "description": "LSTM neural network for sequence prediction",
                "parameters": ["sequence_length", "hidden_units", "dropout"]
            },
            {
                "name": "arima",
                "description": "ARIMA model for autoregressive forecasting",
                "parameters": ["p", "d", "q"]
            },
            {
                "name": "xgboost",
                "description": "XGBoost for gradient boosting regression",
                "parameters": ["n_estimators", "max_depth", "learning_rate"]
            }
        ]
    }

@router.post("/predict")
async def generate_predictions(
    model_name: str,
    district: str,
    forecast_horizon: int = 14,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """Generate predictions for a specific district"""
    try:
        forecasting_service = ForecastingService(db)
        
        # Run prediction in background
        background_tasks.add_task(
            forecasting_service.generate_predictions,
            model_name=model_name,
            district=district,
            forecast_horizon=forecast_horizon
        )
        
        return {
            "message": f"Prediction task started for {district} using {model_name}",
            "model": model_name,
            "district": district,
            "forecast_horizon": forecast_horizon
        }
    except Exception as e:
        logger.error(f"Error starting prediction task: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/predictions")
async def get_predictions(
    model_name: Optional[str] = None,
    district: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get stored predictions"""
    query = db.query(ModelPrediction)
    
    if model_name:
        query = query.filter(ModelPrediction.model_name == model_name)
    
    if district:
        query = query.filter(ModelPrediction.district == district)
    
    if start_date:
        query = query.filter(ModelPrediction.prediction_date >= start_date)
    
    if end_date:
        query = query.filter(ModelPrediction.prediction_date <= end_date)
    
    predictions = query.offset(offset).limit(limit).all()
    total = query.count()
    
    return {
        "predictions": predictions,
        "total": total,
        "offset": offset,
        "limit": limit
    }

@router.get("/predictions/latest")
async def get_latest_predictions(
    district: Optional[str] = None,
    model_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get latest predictions for all districts or specific district"""
    query = db.query(ModelPrediction)
    
    if district:
        query = query.filter(ModelPrediction.district == district)
    
    if model_name:
        query = query.filter(ModelPrediction.model_name == model_name)
    
    # Get latest prediction for each district
    latest_predictions = query.order_by(
        ModelPrediction.district,
        ModelPrediction.prediction_date.desc()
    ).all()
    
    # Group by district and get the latest for each
    district_latest = {}
    for pred in latest_predictions:
        if pred.district not in district_latest:
            district_latest[pred.district] = pred
    
    return {
        "latest_predictions": list(district_latest.values())
    }

@router.get("/performance")
async def get_model_performance(
    model_name: Optional[str] = None,
    district: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Get model performance metrics"""
    query = db.query(ModelPerformance)
    
    if model_name:
        query = query.filter(ModelPerformance.model_name == model_name)
    
    if district:
        query = query.filter(ModelPerformance.district == district)
    
    if start_date:
        query = query.filter(ModelPerformance.evaluation_date >= start_date)
    
    if end_date:
        query = query.filter(ModelPerformance.evaluation_date <= end_date)
    
    performance_data = query.all()
    
    return {"performance": performance_data}

@router.get("/performance/summary")
async def get_performance_summary(
    model_name: Optional[str] = None,
    district: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get aggregated performance summary"""
    query = db.query(ModelPerformance)
    
    if model_name:
        query = query.filter(ModelPerformance.model_name == model_name)
    
    if district:
        query = query.filter(ModelPerformance.district == district)
    
    performance_data = query.all()
    
    if not performance_data:
        return {"message": "No performance data available"}
    
    # Calculate averages
    avg_mae = sum(p.mae for p in performance_data if p.mae) / len([p for p in performance_data if p.mae])
    avg_rmse = sum(p.rmse for p in performance_data if p.rmse) / len([p for p in performance_data if p.rmse])
    avg_mape = sum(p.mape for p in performance_data if p.mape) / len([p for p in performance_data if p.mape])
    avg_r2 = sum(p.r2_score for p in performance_data if p.r2_score) / len([p for p in performance_data if p.r2_score])
    
    return {
        "summary": {
            "average_mae": avg_mae,
            "average_rmse": avg_rmse,
            "average_mape": avg_mape,
            "average_r2_score": avg_r2,
            "total_evaluations": len(performance_data)
        }
    }

@router.post("/train")
async def train_model(
    model_name: str,
    district: Optional[str] = None,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """Train a forecasting model"""
    try:
        forecasting_service = ForecastingService(db)
        
        # Run training in background
        background_tasks.add_task(
            forecasting_service.train_model,
            model_name=model_name,
            district=district
        )
        
        return {
            "message": f"Training started for {model_name}",
            "model": model_name,
            "district": district
        }
    except Exception as e:
        logger.error(f"Error starting training task: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status")
async def get_forecasting_status():
    """Get current status of forecasting system"""
    return {
        "status": "operational",
        "models_available": ["prophet", "lstm", "arima", "xgboost"],
        "last_update": datetime.now().isoformat()
    }