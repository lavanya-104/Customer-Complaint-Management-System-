from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, model_validator

class AiAnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=5, description="Raw complaint narrative text")

class AiAnalyzeResponse(BaseModel):
    is_simulated: bool = True
    model_origin: str = "ResolveAI NLP Pipeline"
    suggested_category: str
    category: Optional[str] = None
    sentiment: str
    sentiment_score: float
    predicted_priority: str
    priority: Optional[str] = None
    confidence_score: float
    confidence: Optional[float] = None
    keywords: List[str] = []
    extracted_entities: List[Dict[str, Any]] = []
    recommended_resolution: Optional[str] = None
    root_cause_cluster: Optional[str] = None
    summary: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def populate_aliases(cls, data):
        if isinstance(data, dict):
            if "category" not in data or not data["category"]:
                data["category"] = data.get("suggested_category")
            if "priority" not in data or not data["priority"]:
                data["priority"] = data.get("predicted_priority")
            if "confidence" not in data or not data["confidence"]:
                data["confidence"] = data.get("confidence_score")
        return data

class AiResolutionRecommendationResponse(BaseModel):
    is_simulated: bool = False
    model_name: Optional[str] = "GoodSpace Hybrid Complaint Resolution Engine"
    recommendation: Optional[str] = None
    recommended_action: Optional[str] = None
    recommended_resolution: Optional[str] = None
    confidence: Optional[float] = 0.85
    similar_cases_matched: Optional[int] = 0
    similar_complaints: List[str] = []
    complaint: Optional[Dict[str, Any]] = None
    ai_intelligence: Optional[Dict[str, Any]] = None
    resolution_trail: Optional[Dict[str, Any]] = None

    @model_validator(mode="before")
    @classmethod
    def populate_cbr_fields(cls, data):
        if isinstance(data, dict):
            ai_intel = data.get("ai_intelligence") or {}
            if not data.get("recommendation"):
                data["recommendation"] = ai_intel.get("recommended_resolution") or data.get("recommended_resolution") or ""
            if not data.get("recommended_action"):
                data["recommended_action"] = ai_intel.get("recommended_action")
            if not data.get("recommended_resolution"):
                data["recommended_resolution"] = ai_intel.get("recommended_resolution") or data.get("recommendation")
            if not data.get("similar_cases_matched") and "similar_cases_found" in ai_intel:
                data["similar_cases_matched"] = ai_intel["similar_cases_found"]
            if not data.get("similar_complaints") and "similar_cases" in ai_intel:
                data["similar_complaints"] = [sc["complaint_id"] for sc in ai_intel.get("similar_cases", []) if "complaint_id" in sc]
        return data

class AiRecommendationDecisionRequest(BaseModel):
    decision: str = Field(..., description="Action: approve, modify, reject")
    modified_resolution: Optional[str] = None
    notes: Optional[str] = None
