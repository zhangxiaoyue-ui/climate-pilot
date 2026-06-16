"""Auth router: register, login, me."""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Depends, status

from app.schemas.auth import RegisterRequest, LoginRequest, AuthResponse, UserInfo
from app.auth.jwt import create_access_token
from app.auth.dependencies import get_current_user_id
from app.database import user_store

router = APIRouter()

# Simple password hashing using hash built-in (MVP)
# In production, use passlib with bcrypt
import hashlib


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def _verify_password(password: str, hashed: str) -> bool:
    return _hash_password(password) == hashed


@router.post("/auth/register", response_model=AuthResponse)
def register(req: RegisterRequest):
    """Register a new user."""
    # Check if email already exists
    existing = user_store.find_one("email", req.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该邮箱已注册",
        )

    user_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)

    record = {
        "id": user_id,
        "email": req.email,
        "password_hash": _hash_password(req.password),
        "gender": req.gender,
        "city": req.city,
        "cold_tolerance": req.cold_tolerance,
        "dress_style": req.dress_style,
        "commute_type": req.commute_type,
        "activity": req.activity,
        "created_at": now,
        "updated_at": now,
    }
    user_store.insert(record)

    token = create_access_token(user_id, req.email)
    return AuthResponse(
        access_token=token,
        user_id=user_id,
        email=req.email,
    )


@router.post("/auth/login", response_model=AuthResponse)
def login(req: LoginRequest):
    """Login with email and password."""
    record = user_store.find_one("email", req.email)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误",
        )

    password_hash = record.get("password_hash", "")
    if not _verify_password(req.password, password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误",
        )

    token = create_access_token(record["id"], req.email)
    return AuthResponse(
        access_token=token,
        user_id=record["id"],
        email=req.email,
    )


@router.get("/auth/me", response_model=UserInfo)
def me(user_id: str = Depends(get_current_user_id)):
    """Get current user info."""
    record = user_store.find_one("id", user_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    return UserInfo(
        user_id=record["id"],
        email=record.get("email", ""),
        gender=record.get("gender", "other"),
        city=record.get("city", ""),
        cold_tolerance=record.get("cold_tolerance", "medium"),
        dress_style=record.get("dress_style", "casual"),
        commute_type=record.get("commute_type", "subway"),
        activity=record.get("activity", "office"),
    )
