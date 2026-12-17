from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class OverviewKPIs(BaseModel):
    totalComplaints: int
    pendingComplaints: int
    resolvedComplaints: int
    highPriorityComplaints: int
    resolutionRate: float
    avgResolutionTimeHours: float
    prevWeekComparison: Dict[str, str]

class AnalyticsOverviewResponse(BaseModel):
    kpis: OverviewKPIs
    volumeTrends: List[Dict[str, Any]]
    sentimentDistribution: List[Dict[str, Any]]
    categoryDistribution: List[Dict[str, Any]]
    statusDistribution: List[Dict[str, Any]]
    resolutionPerformance: List[Dict[str, Any]]
    repeatPatterns: List[Dict[str, Any]]

class VoCResponse(BaseModel):
    isSimulated: bool = True
    modelDescriptor: str
    lastAggregated: str
    sentimentSnapshot: Dict[str, Any]
    frequentKeywords: List[Dict[str, Any]]
    trendingTopics: List[Dict[str, Any]]
    dissatisfactionPatterns: List[Dict[str, Any]]
    aiExecutiveSummary: Dict[str, Any]
