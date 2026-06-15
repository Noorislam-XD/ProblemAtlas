from pydantic import BaseModel, Field
from typing import Optional, List


class RawPost(BaseModel):
    id: str
    source: str
    title: str
    body: str
    url: str
    upvotes: int = 0
    comments: int = 0
    tags: List[str] = []


class PainPoint(BaseModel):
    title: str
    description: str
    severity: float = Field(ge=0, le=10)
    category: str
    quotes: List[str] = []
    sources: List[str] = []


class TrendSignal(BaseModel):
    direction: str  # rising | stable | declining
    momentum_score: float = Field(ge=0, le=10)
    keywords: List[str] = []


class CompetitorInfo(BaseModel):
    name: str
    url: str = ""
    description: str = ""
    weaknesses: List[str] = []
    market_position: str  # dominant | fragmented | absent


class MarketEstimate(BaseModel):
    tam_estimate: str
    willingness_to_pay: str
    target_segments: List[str] = []
    revenue_potential: float = Field(ge=0, le=10)


class MVPSuggestion(BaseModel):
    title: str
    description: str
    core_features: List[str] = []
    tech_stack: List[str] = []
    time_to_mvp: str


class RiskFlag(BaseModel):
    risks: List[str] = []
    assumptions: List[str] = []
    bear_score: float = Field(ge=0, le=10)


class OpportunityScores(BaseModel):
    final: float = Field(ge=0, le=10)
    frequency: float = Field(ge=0, le=10)
    severity: float = Field(ge=0, le=10)
    market: float = Field(ge=0, le=10)
    trend: float = Field(ge=0, le=10)
    competition: float = Field(ge=0, le=10)
    feasibility: float = Field(ge=0, le=10)


class Opportunity(BaseModel):
    id: str
    title: str
    summary: str
    category: str = ""
    scores: OpportunityScores
    pain_points: List[PainPoint] = []
    trend: Optional[TrendSignal] = None
    market: Optional[MarketEstimate] = None
    competitors: List[CompetitorInfo] = []
    mvp: Optional[MVPSuggestion] = None
    risks: Optional[RiskFlag] = None


class ContributionMeta(BaseModel):
    query: str
    category: str
    contributor: str
    date: str  # YYYY-MM
    sources: List[str]
    pipeline_version: str = "0.2.0"
    post_count: int = 0
    notes: str = ""


class ContributionFile(BaseModel):
    meta: ContributionMeta
    opportunities: List[Opportunity]
