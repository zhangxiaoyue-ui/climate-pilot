"""User model — SQLAlchemy ORM."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email: Mapped[str] = mapped_column(String(200), unique=True, nullable=True, default=None)
    password_hash: Mapped[str] = mapped_column(String(200), nullable=True, default=None)
    gender: Mapped[str] = mapped_column(String(10), default="other")
    city: Mapped[str] = mapped_column(String(50), default="")
    cold_tolerance: Mapped[str] = mapped_column(String(10), default="medium")
    dress_style: Mapped[str] = mapped_column(String(20), default="casual")
    commute_type: Mapped[str] = mapped_column(String(10), default="subway")
    activity: Mapped[str] = mapped_column(String(10), default="office")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
