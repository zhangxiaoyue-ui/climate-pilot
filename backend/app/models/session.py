"""Session model — SQLAlchemy ORM."""

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import String, Float, Integer, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True, nullable=False)
    city: Mapped[str] = mapped_column(String(50), default="")
    lat: Mapped[float] = mapped_column(Float, default=0.0)
    lng: Mapped[float] = mapped_column(Float, default=0.0)
    date: Mapped[str] = mapped_column(String(10), default="")
    weather_raw: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    weather_data: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    risk_tags: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    outfit_advice: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    travel_advice: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    risk_alert: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    explanation: Mapped[str] = mapped_column(String(500), default="")
    confidence: Mapped[int] = mapped_column(Integer, default=0)
    model_used: Mapped[str] = mapped_column(String(50), default="")
    tokens_used: Mapped[int] = mapped_column(Integer, default=0)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    success: Mapped[bool] = mapped_column(Boolean, default=True)
    degraded: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
