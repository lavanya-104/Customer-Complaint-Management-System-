from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.analytics import AnalyticsOverviewResponse, VoCResponse
from app.services.analytics_service import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics & Intelligence"])

@router.get("/overview", response_model=AnalyticsOverviewResponse)
def get_analytics_overview(
    range: str = Query("30d", description="Time window for trends (7d, 30d, 90d, 1y)"),
    db: Session = Depends(get_db)
):
    """
    Fetch comprehensive KPI metrics, volume trends, sentiment distribution, and repeat defect patterns.
    """
    return analytics_service.get_overview(db=db, date_range=range)

@router.get("/voc", response_model=VoCResponse)
def get_voice_of_customer(db: Session = Depends(get_db)):
    """
    Transform raw complaint texts into clustered Voice of Customer (VoC) sentiment insights and trending keywords.
    """
    return analytics_service.get_voc(db=db)
