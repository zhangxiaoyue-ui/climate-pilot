"""Daily aggregated stats model — SQLAlchemy ORM."""

from datetime import date

from sqlalchemy import Date, Integer, Float
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class DailyStats(Base):
    __tablename__ = "daily_stats"

    date: Mapped[date] = mapped_column(Date, primary_key=True)
    total_requests: Mapped[int] = mapped_column(Integer, default=0)
    avg_latency: Mapped[float] = mapped_column(Float, default=0.0)
    avg_confidence: Mapped[float] = mapped_column(Float, default=0.0)
    avg_rating: Mapped[float] = mapped_column(Float, default=0.0)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    error_count: Mapped[int] = mapped_column(Integer, default=0)
