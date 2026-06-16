"""User profile CRUD."""

from fastapi import APIRouter, HTTPException

from app.schemas.request import UserProfileRequest
from app.schemas.response import UserProfileResponse, UserProfile
from app.database import user_store
from datetime import datetime, timezone

router = APIRouter()


@router.get("/user/profile", response_model=UserProfileResponse)
async def get_profile(user_id: str):
    """Get user profile by user_id."""
    record = user_store.find_one("id", user_id)
    if not record:
        raise HTTPException(status_code=404, detail="User not found")
    # Map DB "id" to schema "user_id"
    profile_data = {**record, "user_id": record.get("id", user_id)}
    return UserProfileResponse(
        user_id=user_id,
        profile=UserProfile(**profile_data),
        updated_at=record.get("updated_at", record.get("created_at", "")),
    )


@router.put("/user/profile", response_model=UserProfileResponse)
async def update_profile(req: UserProfileRequest):
    """Create or update user profile."""
    now = datetime.now(timezone.utc)
    record = {
        "id": req.user_id,
        "gender": req.gender,
        "city": req.city,
        "cold_tolerance": req.cold_tolerance,
        "dress_style": req.dress_style,
        "commute_type": req.commute_type,
        "activity": req.activity,
        "updated_at": now,
    }
    user_store.upsert("id", req.user_id, record)
    saved = user_store.find_one("id", req.user_id)
    profile_data = {**(saved or record), "user_id": req.user_id}
    return UserProfileResponse(
        user_id=req.user_id,
        profile=UserProfile(**profile_data),
        updated_at=now,
    )
