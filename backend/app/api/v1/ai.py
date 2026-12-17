from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.ai import (
    AiAnalyzeRequest,
    AiAnalyzeResponse,
    AiResolutionRecommendationResponse,
    AiRecommendationDecisionRequest,
)
from app.services.ai_nlp_service import ai_nlp_service
from app.services.complaint_service import complaint_service
from app.utils.deps import get_optional_current_user
from app.models.user import User

router = APIRouter(prefix="/ai", tags=["AI & NLP Intelligence"])

@router.post("/analyze", response_model=AiAnalyzeResponse, summary="Analyze complaint narrative via NLP engine")
async def analyze_complaint_text(
    request: AiAnalyzeRequest,
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """
    NLP complaint intelligence endpoint:
    - Automatically categorizes complaint using local trained ML classifier
    - Predicts sentiment polarity (-1.0 to +1.0)
    - Recommends SLA triage priority
    - Extracts named entities & keywords
    - Produces executive summary & root cause cluster
    - Runs non-blocking on thread pool
    """
    if not request.text or len(request.text.strip()) < 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complaint narrative must be at least 5 characters long."
        )

    result = await ai_nlp_service.analyze_text_async(request.text)
    return result

@router.get(
    "/recommend-resolution/{complaint_id}",
    response_model=AiResolutionRecommendationResponse,
    summary="Case-Based Reasoning resolution recommendation"
)
def recommend_resolution(
    complaint_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Recommends operational resolution playbook based on historical case similarities."""
    res = ai_nlp_service.recommend_resolution(db, complaint_id)
    return res

@router.post(
    "/recommend-resolution/{complaint_id}/decision",
    summary="Record administrator recommendation decision"
)
def record_recommendation_decision(
    complaint_id: str,
    decision_in: AiRecommendationDecisionRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Record admin decision: approve, modify, reject."""
    decision_action = decision_in.decision.lower().strip()
    if decision_action not in ["approve", "modify", "reject"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Decision must be one of: approve, modify, reject"
        )

    note_text = f"AI Recommendation {decision_action.upper()}."
    if decision_in.modified_resolution:
        note_text += f" Modified resolution: {decision_in.modified_resolution}"
    if decision_in.notes:
        note_text += f" Notes: {decision_in.notes}"

    from app.schemas.complaint import NoteCreate, ComplaintUpdate
    admin_name = current_user.full_name if current_user else "Admin User"
    complaint_service.add_note(db, complaint_id, NoteCreate(text=note_text), author=admin_name)

    if decision_action in ["approve", "modify"]:
        final_res = decision_in.modified_resolution or "Approved AI recommended resolution."
        complaint_service.update_complaint(db, complaint_id, ComplaintUpdate(resolution=final_res, status="Resolved"))
        from app.services.complaint_resolution_engine import invalidate_engine_index
        invalidate_engine_index()

    return {
        "success": True,
        "complaint_id": complaint_id,
        "decision": decision_action,
        "recorded_by": admin_name
    }
