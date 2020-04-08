"""
Surveillance data endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional
from datetime import date, datetime, timedelta
import logging

from ..database import get_db
from ..models import (
    CaseReport, LabResult, VaccinationRecord, FacilityCapacity,
    PopulationData, MobilityData, EnvironmentalData
)

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/cases")
async def get_cases(
    district: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = Query(100, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get case reports with optional filtering"""
    query = db.query(CaseReport)
    
    if district:
        query = query.filter(CaseReport.district == district)
    
    if start_date:
        query = query.filter(CaseReport.report_date >= start_date)
    
    if end_date:
        query = query.filter(CaseReport.report_date <= end_date)
    
    cases = query.offset(offset).limit(limit).all()
    return {"cases": cases, "total": query.count()}

@router.get("/cases/summary")
async def get_cases_summary(
    district: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Get case summary statistics"""
    query = db.query(CaseReport)
    
    if district:
        query = query.filter(CaseReport.district == district)
    
    if start_date:
        query = query.filter(CaseReport.report_date >= start_date)
    
    if end_date:
        query = query.filter(CaseReport.report_date <= end_date)
    
    total_cases = query.count()
    positive_cases = query.filter(CaseReport.test_result == 'positive').count()
    active_cases = query.filter(CaseReport.case_status == 'active').count()
    recovered_cases = query.filter(CaseReport.outcome == 'recovered').count()
    deaths = query.filter(CaseReport.outcome == 'death').count()
    
    return {
        "total_cases": total_cases,
        "positive_cases": positive_cases,
        "active_cases": active_cases,
        "recovered_cases": recovered_cases,
        "deaths": deaths,
        "case_fatality_rate": (deaths / total_cases * 100) if total_cases > 0 else 0
    }

@router.get("/cases/daily")
async def get_daily_cases(
    district: Optional[str] = None,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get daily case counts"""
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    query = db.query(
        CaseReport.report_date,
        func.count(CaseReport.id).label('total_cases'),
        func.count(CaseReport.id).filter(CaseReport.test_result == 'positive').label('positive_cases')
    ).filter(
        CaseReport.report_date >= start_date,
        CaseReport.report_date <= end_date
    )
    
    if district:
        query = query.filter(CaseReport.district == district)
    
    results = query.group_by(CaseReport.report_date).order_by(CaseReport.report_date).all()
    
    return {
        "daily_cases": [
            {
                "date": str(result.report_date),
                "total_cases": result.total_cases,
                "positive_cases": result.positive_cases
            }
            for result in results
        ]
    }

@router.get("/vaccination")
async def get_vaccination_data(
    district: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = Query(100, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get vaccination records"""
    query = db.query(VaccinationRecord)
    
    if district:
        query = query.filter(VaccinationRecord.district == district)
    
    if start_date:
        query = query.filter(VaccinationRecord.vaccination_date >= start_date)
    
    if end_date:
        query = query.filter(VaccinationRecord.vaccination_date <= end_date)
    
    vaccinations = query.offset(offset).limit(limit).all()
    return {"vaccinations": vaccinations, "total": query.count()}

@router.get("/vaccination/summary")
async def get_vaccination_summary(
    district: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get vaccination summary statistics"""
    query = db.query(VaccinationRecord)
    
    if district:
        query = query.filter(VaccinationRecord.district == district)
    
    total_vaccinations = query.count()
    first_dose = query.filter(VaccinationRecord.dose_number == 1).count()
    second_dose = query.filter(VaccinationRecord.dose_number == 2).count()
    booster_dose = query.filter(VaccinationRecord.dose_number >= 3).count()
    
    return {
        "total_vaccinations": total_vaccinations,
        "first_dose": first_dose,
        "second_dose": second_dose,
        "booster_dose": booster_dose,
        "fully_vaccinated": second_dose
    }

@router.get("/facility-capacity")
async def get_facility_capacity(
    district: Optional[str] = None,
    facility_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get facility capacity data"""
    query = db.query(FacilityCapacity)
    
    if district:
        query = query.filter(FacilityCapacity.district == district)
    
    if facility_type:
        query = query.filter(FacilityCapacity.facility_type == facility_type)
    
    facilities = query.all()
    
    total_beds = sum(f.total_beds or 0 for f in facilities)
    occupied_beds = sum(f.occupied_beds or 0 for f in facilities)
    icu_beds = sum(f.icu_beds or 0 for f in facilities)
    icu_occupied = sum(f.icu_occupied or 0 for f in facilities)
    
    return {
        "facilities": facilities,
        "summary": {
            "total_beds": total_beds,
            "occupied_beds": occupied_beds,
            "available_beds": total_beds - occupied_beds,
            "occupancy_rate": (occupied_beds / total_beds * 100) if total_beds > 0 else 0,
            "icu_beds": icu_beds,
            "icu_occupied": icu_occupied,
            "icu_available": icu_beds - icu_occupied
        }
    }

@router.get("/mobility")
async def get_mobility_data(
    district: Optional[str] = None,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get mobility data"""
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    query = db.query(MobilityData).filter(
        MobilityData.report_date >= start_date,
        MobilityData.report_date <= end_date
    )
    
    if district:
        query = query.filter(MobilityData.district == district)
    
    mobility_data = query.order_by(MobilityData.report_date).all()
    
    return {"mobility_data": mobility_data}

@router.get("/environmental")
async def get_environmental_data(
    district: Optional[str] = None,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get environmental data"""
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    query = db.query(EnvironmentalData).filter(
        EnvironmentalData.report_date >= start_date,
        EnvironmentalData.report_date <= end_date
    )
    
    if district:
        query = query.filter(EnvironmentalData.district == district)
    
    environmental_data = query.order_by(EnvironmentalData.report_date).all()
    
    return {"environmental_data": environmental_data}