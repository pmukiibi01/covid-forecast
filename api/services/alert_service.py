"""
Alert service for threshold monitoring and alert generation
"""

from datetime import datetime, date, timedelta
from typing import Dict, List, Optional
import logging
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from ..models import Alert, CaseReport, FacilityCapacity, ModelPrediction

logger = logging.getLogger(__name__)

class AlertService:
    """Service for managing alerts and threshold monitoring"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_all_thresholds(self):
        """Check all configured thresholds and generate alerts"""
        try:
            logger.info("Starting threshold checking...")
            
            # Check case threshold alerts
            self._check_case_thresholds()
            
            # Check facility capacity alerts
            self._check_capacity_thresholds()
            
            # Check forecast alerts
            self._check_forecast_alerts()
            
            logger.info("Threshold checking completed")
            
        except Exception as e:
            logger.error(f"Error in threshold checking: {e}")
            raise
    
    def _check_case_thresholds(self):
        """Check case count thresholds"""
        # Define thresholds (these would typically come from configuration)
        thresholds = {
            'daily_cases': 50,  # Alert if daily cases > 50
            'weekly_cases': 200,  # Alert if weekly cases > 200
            'case_fatality_rate': 5.0  # Alert if CFR > 5%
        }
        
        # Get all districts
        districts = self.db.query(CaseReport.district).distinct().all()
        
        for district_tuple in districts:
            district = district_tuple[0]
            
            # Check daily cases
            today = date.today()
            daily_cases = self.db.query(func.count(CaseReport.id)).filter(
                and_(
                    CaseReport.district == district,
                    CaseReport.report_date == today
                )
            ).scalar() or 0
            
            if daily_cases > thresholds['daily_cases']:
                self._create_alert(
                    district=district,
                    alert_type='daily_cases',
                    severity='high' if daily_cases > thresholds['daily_cases'] * 2 else 'medium',
                    message=f"Daily cases ({daily_cases}) exceeded threshold ({thresholds['daily_cases']})",
                    threshold_value=thresholds['daily_cases'],
                    current_value=daily_cases
                )
            
            # Check weekly cases
            week_start = today - timedelta(days=7)
            weekly_cases = self.db.query(func.count(CaseReport.id)).filter(
                and_(
                    CaseReport.district == district,
                    CaseReport.report_date >= week_start,
                    CaseReport.report_date <= today
                )
            ).scalar() or 0
            
            if weekly_cases > thresholds['weekly_cases']:
                self._create_alert(
                    district=district,
                    alert_type='weekly_cases',
                    severity='high' if weekly_cases > thresholds['weekly_cases'] * 1.5 else 'medium',
                    message=f"Weekly cases ({weekly_cases}) exceeded threshold ({thresholds['weekly_cases']})",
                    threshold_value=thresholds['weekly_cases'],
                    current_value=weekly_cases
                )
            
            # Check case fatality rate
            total_cases = self.db.query(func.count(CaseReport.id)).filter(
                CaseReport.district == district
            ).scalar() or 0
            
            deaths = self.db.query(func.count(CaseReport.id)).filter(
                and_(
                    CaseReport.district == district,
                    CaseReport.outcome == 'death'
                )
            ).scalar() or 0
            
            if total_cases > 0:
                cfr = (deaths / total_cases) * 100
                if cfr > thresholds['case_fatality_rate']:
                    self._create_alert(
                        district=district,
                        alert_type='case_fatality_rate',
                        severity='critical',
                        message=f"Case fatality rate ({cfr:.1f}%) exceeded threshold ({thresholds['case_fatality_rate']}%)",
                        threshold_value=thresholds['case_fatality_rate'],
                        current_value=cfr
                    )
    
    def _check_capacity_thresholds(self):
        """Check facility capacity thresholds"""
        # Define capacity thresholds
        thresholds = {
            'bed_occupancy': 80.0,  # Alert if bed occupancy > 80%
            'icu_occupancy': 90.0,  # Alert if ICU occupancy > 90%
            'oxygen_shortage': 20.0  # Alert if oxygen capacity < 20%
        }
        
        # Get all facilities
        facilities = self.db.query(FacilityCapacity).all()
        
        for facility in facilities:
            # Check bed occupancy
            if facility.total_beds and facility.total_beds > 0:
                occupancy_rate = (facility.occupied_beds / facility.total_beds) * 100
                if occupancy_rate > thresholds['bed_occupancy']:
                    self._create_alert(
                        district=facility.district,
                        alert_type='bed_occupancy',
                        severity='high' if occupancy_rate > 95 else 'medium',
                        message=f"Bed occupancy ({occupancy_rate:.1f}%) exceeded threshold at {facility.facility_name}",
                        threshold_value=thresholds['bed_occupancy'],
                        current_value=occupancy_rate
                    )
            
            # Check ICU occupancy
            if facility.icu_beds and facility.icu_beds > 0:
                icu_occupancy_rate = (facility.icu_occupied / facility.icu_beds) * 100
                if icu_occupancy_rate > thresholds['icu_occupancy']:
                    self._create_alert(
                        district=facility.district,
                        alert_type='icu_occupancy',
                        severity='critical',
                        message=f"ICU occupancy ({icu_occupancy_rate:.1f}%) exceeded threshold at {facility.facility_name}",
                        threshold_value=thresholds['icu_occupancy'],
                        current_value=icu_occupancy_rate
                    )
            
            # Check oxygen capacity
            if facility.oxygen_capacity and facility.oxygen_capacity < thresholds['oxygen_shortage']:
                self._create_alert(
                    district=facility.district,
                    alert_type='oxygen_shortage',
                    severity='critical',
                    message=f"Oxygen capacity ({facility.oxygen_capacity}) below threshold at {facility.facility_name}",
                    threshold_value=thresholds['oxygen_shortage'],
                    current_value=facility.oxygen_capacity
                )
    
    def _check_forecast_alerts(self):
        """Check forecast-based alerts"""
        # Get latest predictions
        latest_predictions = self.db.query(ModelPrediction).filter(
            ModelPrediction.prediction_date >= date.today()
        ).all()
        
        for prediction in latest_predictions:
            # Alert if predicted cases exceed threshold
            if prediction.predicted_cases > 100:  # Threshold for predicted cases
                severity = 'critical' if prediction.predicted_cases > 200 else 'high'
                self._create_alert(
                    district=prediction.district,
                    alert_type='forecast_surge',
                    severity=severity,
                    message=f"Predicted surge: {prediction.predicted_cases} cases in {prediction.forecast_horizon} days",
                    threshold_value=100,
                    current_value=prediction.predicted_cases
                )
    
    def _create_alert(
        self,
        district: str,
        alert_type: str,
        severity: str,
        message: str,
        threshold_value: float,
        current_value: float
    ):
        """Create a new alert"""
        try:
            # Check if similar alert already exists and is active
            existing_alert = self.db.query(Alert).filter(
                and_(
                    Alert.district == district,
                    Alert.alert_type == alert_type,
                    Alert.status == 'active'
                )
            ).first()
            
            if existing_alert:
                # Update existing alert
                existing_alert.current_value = current_value
                existing_alert.message = message
                existing_alert.updated_at = datetime.now()
                logger.info(f"Updated existing alert for {district} - {alert_type}")
            else:
                # Create new alert
                alert = Alert(
                    alert_id=f"ALERT_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    district=district,
                    alert_type=alert_type,
                    severity=severity,
                    message=message,
                    threshold_value=threshold_value,
                    current_value=current_value,
                    status='active'
                )
                
                self.db.add(alert)
                logger.info(f"Created new alert for {district} - {alert_type}")
            
            self.db.commit()
            
        except Exception as e:
            logger.error(f"Error creating alert: {e}")
            self.db.rollback()
            raise
    
    def get_alert_summary(self, district: Optional[str] = None) -> Dict:
        """Get alert summary statistics"""
        query = self.db.query(Alert)
        
        if district:
            query = query.filter(Alert.district == district)
        
        total_alerts = query.count()
        active_alerts = query.filter(Alert.status == 'active').count()
        resolved_alerts = query.filter(Alert.status == 'resolved').count()
        
        # Severity breakdown
        severity_breakdown = {}
        for severity in ['low', 'medium', 'high', 'critical']:
            count = query.filter(
                and_(
                    Alert.severity == severity,
                    Alert.status == 'active'
                )
            ).count()
            severity_breakdown[severity] = count
        
        return {
            'total_alerts': total_alerts,
            'active_alerts': active_alerts,
            'resolved_alerts': resolved_alerts,
            'severity_breakdown': severity_breakdown
        }