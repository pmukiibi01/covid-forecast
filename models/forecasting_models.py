# COVID-19 Forecasting Models

This module contains various forecasting models for COVID-19 case prediction.

## Models Available:
- ARIMA: Time series forecasting
- Exponential Smoothing: Trend-based predictions  
- SIR Model: Epidemiological modeling
- Machine Learning: Random Forest and LSTM models

## Usage:
from models.forecasting_models import ARIMAModel, SIRModel

# Initialize and train models
arima = ARIMAModel()
sir = SIRModel()

# Make predictions
forecast = arima.predict(days=14)
epidemic_curve = sir.simulate(beta=0.3, gamma=0.1)
