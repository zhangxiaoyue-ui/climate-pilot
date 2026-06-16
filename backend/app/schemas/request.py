from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class AdviceRequest(BaseModel):
    user_id: str = Field(..., description="User ID (device ID for anonymous users)")
    lat: float = Field(..., ge=-90, le=90, description="Latitude")
    lng: float = Field(..., ge=-180, le=180, description="Longitude")
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="Target date YYYY-MM-DD")
    city: str = Field(default="", description="City name in Chinese (empty = auto-detect from coordinates)")


class UserProfileRequest(BaseModel):
    user_id: str
    gender: str = Field("other", pattern=r"^(male|female|other)$")
    city: str = ""
    cold_tolerance: str = Field("medium", pattern=r"^(low|medium|high)$")
    dress_style: str = Field("casual", pattern=r"^(casual|street|business|minimalist|sporty)$")
    commute_type: str = Field("subway", pattern=r"^(walking|subway|driving|biking)$")
    activity: str = Field("office", pattern=r"^(office|outdoor|mixed|social)$")


class FeedbackRequest(BaseModel):
    session_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: str = ""


class EvalRunRequest(BaseModel):
    test_suite: str = Field("smoke", pattern=r"^(smoke|full|custom)$")
