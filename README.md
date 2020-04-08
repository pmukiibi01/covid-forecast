# COVID-19 Integrated Surveillance, Forecasting, and Response System

A comprehensive system for COVID-19 surveillance, forecasting, and response coordination in Uganda. This system integrates case surveillance, laboratory, vaccination, mobility, and facility capacity data to forecast district-level surges 2–6 weeks ahead and coordinate oxygen, IPC supplies, and surge staffing.

## 🎯 Project Overview

This system was developed as part of Project 12 from the PROJECTS.md specification, implementing a full-stack solution for COVID-19 surveillance and response coordination.

### Key Features

- **Real-time Surveillance**: Case reports, laboratory results, vaccination records, and facility capacity monitoring
- **Advanced Forecasting**: Multiple ML models (Prophet, LSTM, ARIMA, XGBoost) for 2-6 week predictions
- **Response Coordination**: Automated alerts, resource allocation, and threshold monitoring
- **Interactive Dashboard**: Web-based visualization and management interface
- **Data Pipeline**: Robust ETL with dbt and Great Expectations for data quality
- **API Integration**: RESTful APIs for data integration with DHIS2 and other systems

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Dashboard │    │   FastAPI API   │    │   Data Pipeline │
│   (React)       │◄──►│   (Python)      │◄──►│   (dbt + GE)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Visualization │    │   ML Models     │    │   PostgreSQL    │
│   (Charts/Maps) │    │   (Forecasting) │    │   (TimescaleDB) │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Git
- Node.js 18+ (for dashboard development)
- Python 3.9+ (for local development)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd covid-forecast-response
   ```

2. **Start the system with Docker Compose**
   ```bash
   docker-compose up -d
   ```

3. **Access the services**
   - **Dashboard**: http://localhost:3000
   - **API**: http://localhost:8000
   - **API Docs**: http://localhost:8000/docs
   - **MLflow**: http://localhost:5000
   - **Grafana**: http://localhost:3001 (admin/admin)

### Initial Setup

1. **Initialize the database**
   ```bash
   docker-compose exec postgres psql -U postgres -d covid_forecast -f /docker-entrypoint-initdb.d/init-db.sql
   ```

2. **Run data pipeline**
   ```bash
   docker-compose exec api python -m data_pipeline.scripts.data_quality_check
   ```

3. **Load sample data** (optional)
   ```bash
   docker-compose exec api python scripts/load_sample_data.py
   ```

## 📊 Data Sources

The system integrates multiple data sources:

- **eIDSR Alerts**: Electronic Integrated Disease Surveillance and Response
- **DHIS2 Line Lists**: District Health Information System
- **Laboratory Feeds**: PCR/RDT test results
- **Vaccination Registry**: By dose, age, and district
- **Facility Capacity**: Beds, ICU, oxygen plants, staff
- **Population Data**: UBOS denominators and UNHCR settlements
- **Mobility Data**: Aggregated movement indices
- **Environmental Data**: Weather and air quality

## 🔮 Forecasting Models

### Available Models

1. **Prophet**: Facebook's time series forecasting
   - Handles seasonality and trends
   - Good for daily case predictions
   - Configurable holidays and events

2. **LSTM**: Long Short-Term Memory neural networks
   - Captures complex temporal patterns
   - Requires more data for training
   - Good for sequence prediction

3. **ARIMA**: AutoRegressive Integrated Moving Average
   - Classical time series model
   - Good baseline performance
   - Interpretable parameters

4. **XGBoost**: Extreme Gradient Boosting
   - Handles multiple features
   - Good for non-linear relationships
   - Feature importance analysis

### Model Training

```python
from models.forecasting_models import ModelFactory

# Create and train a model
model = ModelFactory.create_model('prophet')
model.train(data, yearly_seasonality=True, weekly_seasonality=True)

# Generate predictions
predictions = model.predict(horizon=14)
```

## 🚨 Alert System

### Alert Types

- **Daily Cases**: Exceeded daily case threshold
- **Weekly Cases**: Exceeded weekly case threshold
- **Case Fatality Rate**: CFR above threshold
- **Bed Occupancy**: Hospital capacity exceeded
- **ICU Occupancy**: ICU capacity critical
- **Oxygen Shortage**: Oxygen supply below threshold
- **Forecast Surge**: Predicted case surge

### Alert Severity Levels

- **Critical**: Immediate action required
- **High**: Urgent attention needed
- **Medium**: Monitor closely
- **Low**: Informational

## 📈 Dashboard Features

### Surveillance Dashboard
- Real-time case counts and trends
- Demographic breakdowns
- Geographic distribution
- Facility capacity monitoring
- Vaccination progress

### Forecasting Dashboard
- Model performance metrics
- Prediction visualizations
- Confidence intervals
- Model comparison
- Training status

### Response Dashboard
- Active alerts and severity
- Resource allocation tracking
- Threshold monitoring
- Response coordination

## 🔧 API Endpoints

### Health Checks
- `GET /health/` - Basic health check
- `GET /health/database` - Database connectivity
- `GET /health/redis` - Redis connectivity
- `GET /health/full` - Comprehensive health status

### Surveillance
- `GET /api/v1/surveillance/cases` - Case reports
- `GET /api/v1/surveillance/cases/summary` - Case summary
- `GET /api/v1/surveillance/vaccination` - Vaccination data
- `GET /api/v1/surveillance/facility-capacity` - Facility capacity

### Forecasting
- `GET /api/v1/forecasting/models` - Available models
- `POST /api/v1/forecasting/predict` - Generate predictions
- `GET /api/v1/forecasting/predictions` - Get predictions
- `GET /api/v1/forecasting/performance` - Model performance

### Response
- `GET /api/v1/response/alerts` - Get alerts
- `POST /api/v1/response/alerts` - Create alert
- `GET /api/v1/response/resource-allocations` - Resource allocations
- `POST /api/v1/response/check-thresholds` - Check thresholds

## 🧪 Testing

### Run All Tests
```bash
python tests/run_tests.py
```

### Run Specific Test Types
```bash
# Unit tests only
python tests/run_tests.py --type unit

# Integration tests only
python tests/run_tests.py --type integration

# Performance tests only
python tests/run_tests.py --type performance
```

### Test Coverage
```bash
# With coverage report
pytest --cov=api --cov=models --cov=data_pipeline --cov-report=html
```

## 📊 Data Pipeline

### dbt Models

The system uses dbt for data transformation:

- **Staging Models**: Clean and standardize raw data
- **Mart Models**: Business-ready aggregated data
- **Tests**: Data quality validation

### Great Expectations

Data quality validation:

```python
# Example expectation
expect_column_to_exist("case_id")
expect_column_values_to_be_unique("case_id")
expect_column_values_to_not_be_null("case_id")
```

### Running the Pipeline

```bash
# Run dbt models
docker-compose exec api dbt run

# Run data quality checks
docker-compose exec api python data_pipeline/scripts/data_quality_check.py
```

## 🔒 Security

### Authentication
- JWT tokens for API access
- Role-based access control
- Session management

### Data Protection
- Encrypted data transmission
- Secure database connections
- Audit logging

### Privacy
- Data anonymization
- GDPR compliance
- Consent management

## 🚀 Deployment

### Production Deployment

1. **Environment Variables**
   ```bash
   export DATABASE_URL="postgresql://user:pass@host:port/db"
   export REDIS_URL="redis://host:port"
   export SECRET_KEY="your-secret-key"
   ```

2. **Docker Compose Production**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Kubernetes Deployment**
   ```bash
   kubectl apply -f k8s/
   ```

### Monitoring

- **Health Checks**: Automated service monitoring
- **Metrics**: Prometheus metrics collection
- **Logging**: Centralized log aggregation
- **Alerts**: System health notifications

## 📚 Development

### Local Development Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   cd dashboard && npm install
   ```

2. **Start Development Services**
   ```bash
   # Start database
   docker-compose up postgres redis -d
   
   # Start API
   uvicorn api.main:app --reload
   
   # Start dashboard
   cd dashboard && npm start
   ```

### Code Quality

```bash
# Format code
black api/ models/ data_pipeline/
flake8 api/ models/ data_pipeline/

# Type checking
mypy api/ models/
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Development Guidelines

- Follow PEP 8 for Python code
- Use type hints
- Write comprehensive tests
- Document new features
- Update API documentation

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Documentation
- API Documentation: http://localhost:8000/docs
- Dashboard Guide: See `dashboard/README.md`
- Data Pipeline Guide: See `data_pipeline/README.md`

### Troubleshooting

**Common Issues:**

1. **Database Connection Failed**
   ```bash
   docker-compose logs postgres
   ```

2. **API Not Responding**
   ```bash
   docker-compose logs api
   ```

3. **Dashboard Not Loading**
   ```bash
   docker-compose logs dashboard
   ```

### Getting Help

- Check the logs: `docker-compose logs <service>`
- Review the API documentation
- Check the test suite for examples
- Open an issue on GitHub

## 🗺️ Roadmap

### Phase 1 (Current)
- ✅ Core surveillance system
- ✅ Basic forecasting models
- ✅ Alert system
- ✅ Web dashboard

### Phase 2 (Planned)
- 🔄 Advanced ML models
- 🔄 Real-time streaming
- 🔄 Mobile application
- 🔄 Advanced analytics

### Phase 3 (Future)
- 📋 Multi-disease support
- 📋 International expansion
- 📋 AI-powered insights
- 📋 Blockchain integration

## 📞 Contact

For questions, issues, or contributions:

- **Project Lead**: [Your Name]
- **Email**: [your.email@example.com]
- **GitHub**: [your-github-username]

---

**Note**: This system is designed for COVID-19 surveillance in Uganda. Adapt the configuration and data sources for your specific use case and location.