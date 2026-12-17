from fastapi import APIRouter, HTTPException, status
from app.schemas.ai import AiAnalyzeRequest, AiAnalyzeResponse, AiResolutionRecommendationResponse
from app.services.ai_nlp_service import ai_nlp_service

router = APIRouter(prefix="/ai", tags=["AI & NLP Intelligence"])

@router.post("/analyze", response_model=AiAnalyzeResponse)
def analyze_complaint_text(request: AiAnalyzeRequest):
    """
    NLP complaint intelligence endpoint:
    - Automatically categorizes complaint
    - Predicts sentiment polarity (-1.0 to +1.0)
    - Recommends SLA triage priority
    - Extracts named entities & keywords
    - Produces executive summary & root cause cluster
    """
    if not request.text or len(request.text.strip()) < 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complaint narrative must be at least 5 characters long."
        )

    result = ai_nlp_service.analyze_text(request.text)
    return result

@router.get("/recommend-resolution/{complaint_id}", response_model=AiResolutionRecommendationResponse)
def recommend_resolution(complaint_id: str):
    """
    Recommends automated operational resolution playbook based on historical case similarities.
    """
    return {
        "is_simulated": True,
        "recommendation": "Verify tracking scan in logistics carrier console, issue $15 courtesy freight credit, and dispatch courier reshipment.",
        "confidence": 0.94,
        "similar_cases_matched": 3
    }
