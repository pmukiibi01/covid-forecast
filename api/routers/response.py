"""
Response coordination endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime
import logging

from ..database import get_db
from ..models import Alert, ResourceAllocation
from ..services.alert_service import AlertService

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/alerts")
async def get_alerts(
    district: Optional[str] = None,
    alert_type: Optional[str] = None,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get alerts with optional filtering"""
    query = db.query(Alert)
    
    if district:
        query = query.filter(Alert.district == district)
    
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    if status:
        query = query.filter(Alert.status == status)
    
    alerts = query.offset(offset).limit(limit).all()
    total = query.count()
    
    return {
        "alerts": alerts,
        "total": total,
        "offset": offset,
        "limit": limit
    }

@router.get("/alerts/active")
async def get_active_alerts(
    district: Optional[str] = None,
    severity: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get active alerts"""
    query = db.query(Alert).filter(Alert.status == 'active')
    
    if district:
        query = query.filter(Alert.district == district)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    alerts = query.all()
    
    return {"active_alerts": alerts}

@router.post("/alerts")
async def create_alert(
    district: str,
    alert_type: str,
    severity: str,
    message: str,
    threshold_value: float,
    current_value: float,
    db: Session = Depends(get_db)
):
    """Create a new alert"""
    try:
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
        
        db.add(alert)
        db.commit()
        db.refresh(alert)
        
        return {"message": "Alert created successfully", "alert": alert}
    except Exception as e:
        logger.error(f"Error creating alert: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: str,
    db: Session = Depends(get_db)
):
    """Resolve an alert"""
    alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = 'resolved'
    alert.resolved_at = datetime.now()
    
    db.commit()
    
    return {"message": "Alert resolved successfully", "alert": alert}

@router.get("/resource-allocations")
async def get_resource_allocations(
    district: Optional[str] = None,
    resource_type: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get resource allocations"""
    query = db.query(ResourceAllocation)
    
    if district:
        query = query.filter(ResourceAllocation.district == district)
    
    if resource_type:
        query = query.filter(ResourceAllocation.resource_type == resource_type)
    
    if status:
        query = query.filter(ResourceAllocation.status == status)
    
    allocations = query.offset(offset).limit(limit).all()
    total = query.count()
    
    return {
        "allocations": allocations,
        "total": total,
        "offset": offset,
        "limit": limit
    }

@router.post("/resource-allocations")
async def create_resource_allocation(
    district: str,
    resource_type: str,
    quantity: int,
    allocation_date: date,
    db: Session = Depends(get_db)
):
    """Create a new resource allocation"""
    try:
        allocation = ResourceAllocation(
            allocation_id=f"ALLOC_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            district=district,
            resource_type=resource_type,
            quantity=quantity,
            allocation_date=allocation_date,
            status='pending'
        )
        
        db.add(allocation)
        db.commit()
        db.refresh(allocation)
        
        return {"message": "Resource allocation created successfully", "allocation": allocation}
    except Exception as e:
        logger.error(f"Error creating resource allocation: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/resource-allocations/{allocation_id}/approve")
async def approve_allocation(
    allocation_id: str,
    db: Session = Depends(get_db)
):
    """Approve a resource allocation"""
    allocation = db.query(ResourceAllocation).filter(
        ResourceAllocation.allocation_id == allocation_id
    ).first()
    
    if not allocation:
        raise HTTPException(status_code=404, detail="Resource allocation not found")
    
    allocation.status = 'approved'
    db.commit()
    
    return {"message": "Resource allocation approved successfully", "allocation": allocation}

@router.get("/dashboard")
async def get_response_dashboard(
    district: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get response dashboard data"""
    # Get active alerts
    alerts_query = db.query(Alert).filter(Alert.status == 'active')
    if district:
        alerts_query = alerts_query.filter(Alert.district == district)
    active_alerts = alerts_query.count()
    
    # Get pending allocations
    allocations_query = db.query(ResourceAllocation).filter(ResourceAllocation.status == 'pending')
    if district:
        allocations_query = allocations_query.filter(ResourceAllocation.district == district)
    pending_allocations = allocations_query.count()
    
    # Get alert severity breakdown
    severity_breakdown = {}
    for severity in ['low', 'medium', 'high', 'critical']:
        count = alerts_query.filter(Alert.severity == severity).count()
        severity_breakdown[severity] = count
    
    # Get resource type breakdown
    resource_breakdown = {}
    resource_types = db.query(ResourceAllocation.resource_type).distinct().all()
    for resource_type in resource_types:
        count = allocations_query.filter(ResourceAllocation.resource_type == resource_type[0]).count()
        resource_breakdown[resource_type[0]] = count
    
    return {
        "summary": {
            "active_alerts": active_alerts,
            "pending_allocations": pending_allocations
        },
        "alert_severity_breakdown": severity_breakdown,
        "resource_type_breakdown": resource_breakdown
    }

@router.post("/check-thresholds")
async def check_thresholds(
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """Check all thresholds and generate alerts if needed"""
    try:
        alert_service = AlertService(db)
        
        # Run threshold checking in background
        background_tasks.add_task(alert_service.check_all_thresholds)
        
        return {"message": "Threshold checking started"}
    except Exception as e:
        logger.error(f"Error starting threshold checking: {e}")
        raise HTTPException(status_code=500, detail=str(e))