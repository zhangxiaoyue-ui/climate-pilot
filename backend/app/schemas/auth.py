"""Auth request/response schemas."""

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: str = Field(..., description="Email address")
    password: str = Field(..., min_length=6, max_length=100, description="Password (6-100 chars)")
    gender: str = Field(default="other", description="male | female | other")
    city: str = Field(default="", description="City name")
    cold_tolerance: str = Field(default="medium", description="low | medium | high")
    dress_style: str = Field(default="casual", description="casual | street | business | minimalist | sporty")
    commute_type: str = Field(default="subway", description="walking | subway | driving | biking")
    activity: str = Field(default="office", description="office | outdoor | mixed | social")


class LoginRequest(BaseModel):
    email: str = Field(..., description="Email address")
    password: str = Field(..., description="Password")


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str


class UserInfo(BaseModel):
    user_id: str
    email: str
    gender: str
    city: str
    cold_tolerance: str
    dress_style: str
    commute_type: str
    activity: str
