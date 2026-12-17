from pydantic import BaseModel
from typing import Optional, List, Any

class AiAnalyzeRequest(BaseModel):
    text: str

class AiAnalyzeResponse(BaseModel):
    is_simulated: bool = True
    model_origin: str = "ResolveAI NLP Pipeline (Sandbox)"
    suggested_category: str
    sentiment: str
    sentiment_score: float
    predicted_priority: str
    confidence_score: float
    keywords: List[str] = []
    extracted_entities: List[Any] = []
    recommended_resolution: str
    root_cause_cluster: str
    summary: str

class AiResolutionRecommendationResponse(BaseModel):
    is_simulated: bool = True
    recommendation: str
    confidence: float
    similar_cases_matched: int
