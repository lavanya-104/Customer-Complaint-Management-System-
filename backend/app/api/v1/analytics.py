from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.analytics_service import analytics_service
from app.services.voice_of_customer_service import voice_of_customer_service
from app.schemas.analytics import AnalyticsOverviewResponse, VoCResponse
from app.utils.deps import get_optional_current_user, require_support_or_admin
from app.models.user import User

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/overview", summary="Complaint management KPIs & analytics overview")
def get_analytics_overview(
    range: Optional[str] = Query("30d", description="Date range: 7d, 30d, 90d"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Retrieve high-level operational KPIs, trend charts, sentiment, and category breakdown."""
    overview = analytics_service.get_overview(db, date_range=range or "30d")
    return overview

@router.get("/voc", summary="Voice of Customer (VoC) analytics and sentiment synthesis")
@router.get("/voice-of-customer", summary="Voice of Customer (VoC) analytics and sentiment synthesis")
def get_voice_of_customer(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Retrieve extracted Voice of Customer keyword clouds, topic trends, and AI synthesis."""
    voc = voice_of_customer_service.get_voc(db)
    return voc

@router.get("/complaints", summary="Complaint analytics drilldown")
def get_complaint_analytics(
    range: Optional[str] = Query("30d"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    overview = analytics_service.get_overview(db, date_range=range or "30d")
    return {
        "kpis": overview["kpis"],
        "volumeTrends": overview["volumeTrends"],
        "statusDistribution": overview["statusDistribution"]
    }

@router.get("/sentiment", summary="Sentiment distribution analytics")
def get_sentiment_analytics(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    overview = analytics_service.get_overview(db)
    return overview["sentimentDistribution"]

@router.get("/categories", summary="Category distribution analytics")
def get_category_analytics(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    overview = analytics_service.get_overview(db)
    return overview["categoryDistribution"]
