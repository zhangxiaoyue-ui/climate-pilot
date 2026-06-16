from typing import Optional

from pydantic import BaseModel, Field


class WeatherSummary(BaseModel):
    condition: str = ""
    temperature: float = 0
    temperature_range: str = ""
    feels_like: float = 0
    humidity: int = 0
    wind_speed: float = 0
    wind_direction: str = ""
    precipitation_prob: int = 0
    uv_index: float = 0
    visibility: float = 0


class OutfitAdvice(BaseModel):
    top: str = ""
    bottom: str = ""
    outerwear: Optional[str] = None
    shoes: str = ""
    accessories: list[str] = Field(default_factory=list)
    carry: list[str] = Field(default_factory=list)
    reasoning: str = ""


class RiskItem(BaseModel):
    type: str
    severity: int = Field(..., ge=1, le=5)
    description: str
    time_window: str = "all_day"


class RiskAlert(BaseModel):
    level: str = "low"  # low | medium | high | severe
    items: list[RiskItem] = Field(default_factory=list)


class TravelAdvice(BaseModel):
    suitable: bool = True
    precautions: list[str] = Field(default_factory=list)
    best_times: list[str] = Field(default_factory=list)
    commute_tips: str = ""


class ModelInfo(BaseModel):
    model: str = ""
    total_tokens: int = 0
    latency_ms: int = 0


class AdviceResponse(BaseModel):
    session_id: str
    city: str = ""
    weather_summary: WeatherSummary
    outfit_advice: OutfitAdvice
    travel_advice: TravelAdvice
    risk_alert: RiskAlert
    explanation: str = ""
    confidence: int = 0
    model_info: ModelInfo
    degraded: bool = False


class UserProfile(BaseModel):
    user_id: str
    gender: str = "other"
    city: str = ""
    cold_tolerance: str = "medium"
    dress_style: str = "casual"
    commute_type: str = "subway"
    activity: str = "office"
    created_at: str = ""
    updated_at: str = ""


class UserProfileResponse(BaseModel):
    user_id: str
    profile: UserProfile
    updated_at: str = ""


class FeedbackResponse(BaseModel):
    feedback_id: str
    received: bool = True


class HistoryItem(BaseModel):
    session_id: str
    date: str
    city: str
    weather_summary: WeatherSummary
    outfit_advice: OutfitAdvice
    confidence: int
    rating: Optional[int] = None
    created_at: str = ""


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
    total: int
    limit: int
    offset: int


class HealthResponse(BaseModel):
    status: str  # healthy | degraded | down
    db: str = "unknown"
    weather_api: str = "unknown"
    openai_api: str = "unknown"
    cache_hit_rate: float = 0
    avg_latency_ms: int = 0


class ErrorResponse(BaseModel):
    error: str
    message: str
    degraded: bool = False
    cached_at: Optional[str] = None


class EvalResultItem(BaseModel):
    test_case: str
    score: int
    passed: bool
    details: dict = Field(default_factory=dict)


class EvalRunResponse(BaseModel):
    run_id: str
    total: int
    passed: int
    avg_score: float
    results: list[EvalResultItem]
