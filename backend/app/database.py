"""Database connection & session management.

Supports SQLite (dev/default) and PostgreSQL (production).
Falls back to JSON file storage if no SQLAlchemy is configured.
"""

import json
import uuid
import os
from datetime import datetime, date, timezone
from pathlib import Path
from typing import Any
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import (
    USERS_FILE,
    SESSIONS_FILE,
    FEEDBACKS_FILE,
    OBSERVABILITY_FILE,
    WEATHER_CACHE_FILE,
    ensure_data_dir,
)

DATABASE_URL = os.getenv("DATABASE_URL", "")

# ── SQLAlchemy setup ────────────────────────────────────────────

if DATABASE_URL:
    # PostgreSQL or explicit SQLite URL
    engine = create_engine(DATABASE_URL, pool_size=5, max_overflow=10)
else:
    # Default: SQLite for development
    ensure_data_dir()
    sqlite_path = Path(__file__).resolve().parent.parent / "data" / "climatepilot.db"
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{sqlite_path}", connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def init_db():
    """Create all tables if they don't exist."""
    # Import all models so they register with Base.metadata
    import app.models.user as _u  # noqa: F401
    import app.models.session as _s  # noqa: F401
    import app.models.feedback as _f  # noqa: F401
    import app.models.observability as _o  # noqa: F401
    import app.models.weather_cache as _wc  # noqa: F401
    import app.models.daily_stats as _ds  # noqa: F401

    Base.metadata.create_all(bind=engine)


@contextmanager
def get_session():
    """Get a SQLAlchemy session. Used internally by SQLStore."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


# ── SQLStore — same interface as JSONStore, backed by SQLAlchemy ─

def _now() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(uuid.uuid4())


class SQLStore:
    """SQLAlchemy-backed store with the same interface as JSONStore."""

    def __init__(self, model_class):
        self.model = model_class
        self._columns = set(model_class.__table__.columns.keys())

    def _filter_record(self, record: dict) -> dict:
        """Keep only keys that match model columns."""
        return {k: v for k, v in record.items() if k in self._columns}

    def find_all(self) -> list[dict]:
        with get_session() as s:
            rows = s.query(self.model).all()
            return [_row_to_dict(r) for r in rows]

    def find_by(self, key: str, value: Any) -> list[dict]:
        with get_session() as s:
            col = getattr(self.model, key, None)
            if col is None:
                return []
            rows = s.query(self.model).filter(col == value).all()
            return [_row_to_dict(r) for r in rows]

    def find_one(self, key: str, value: Any) -> dict | None:
        with get_session() as s:
            col = getattr(self.model, key, None)
            if col is None:
                return None
            row = s.query(self.model).filter(col == value).first()
            return _row_to_dict(row) if row else None

    def insert(self, record: dict) -> dict:
        record.setdefault("id", _new_id())
        if "created_at" in self._columns and "created_at" not in record:
            record["created_at"] = _now()
        if "updated_at" in self._columns and "updated_at" not in record:
            record["updated_at"] = _now()
        filtered = self._filter_record(record)
        with get_session() as s:
            obj = self.model(**filtered)
            s.add(obj)
            s.commit()
            s.refresh(obj)
        return _row_to_dict(obj)

    def update(self, key: str, value: Any, updates: dict) -> dict | None:
        with get_session() as s:
            col = getattr(self.model, key, None)
            if col is None:
                return None
            obj = s.query(self.model).filter(col == value).first()
            if not obj:
                return None
            updates.pop("id", None)
            updates.pop("created_at", None)
            if "updated_at" in self._columns:
                updates["updated_at"] = _now()
            for k, v in updates.items():
                if k in self._columns and hasattr(obj, k):
                    setattr(obj, k, v)
            s.commit()
            s.refresh(obj)
        return _row_to_dict(obj)

    def upsert(self, key: str, value: Any, record: dict) -> dict:
        existing = self.find_one(key, value)
        if existing:
            return self.update(key, value, record) or existing
        record[key] = value
        return self.insert(record)

    def delete(self, key: str, value: Any) -> bool:
        with get_session() as s:
            col = getattr(self.model, key, None)
            if col is None:
                return False
            obj = s.query(self.model).filter(col == value).first()
            if not obj:
                return False
            s.delete(obj)
            s.commit()
        return True

    def count(self) -> int:
        with get_session() as s:
            return s.query(self.model).count()


# ── JSON fallback store ──────────────────────────────────────────

class JSONStore:
    """MVP JSON file-based storage. Used as fallback."""

    def __init__(self, filepath: Path):
        self.filepath = filepath
        ensure_data_dir()
        if not filepath.exists():
            self._write([])

    def _read(self) -> list[dict]:
        with open(self.filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data: list[dict]):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

    def find_all(self) -> list[dict]:
        return self._read()

    def find_by(self, key: str, value: Any) -> list[dict]:
        return [r for r in self._read() if r.get(key) == value]

    def find_one(self, key: str, value: Any) -> dict | None:
        results = self.find_by(key, value)
        return results[0] if results else None

    def insert(self, record: dict) -> dict:
        record.setdefault("id", _new_id())
        record.setdefault("created_at", _now())
        data = self._read()
        data.append(record)
        self._write(data)
        return record

    def update(self, key: str, value: Any, updates: dict) -> dict | None:
        data = self._read()
        for r in data:
            if r.get(key) == value:
                updates.pop("id", None)
                updates.pop("created_at", None)
                updates["updated_at"] = _now()
                r.update(updates)
                self._write(data)
                return r
        return None

    def upsert(self, key: str, value: Any, record: dict) -> dict:
        existing = self.find_one(key, value)
        if existing:
            return self.update(key, value, record)
        record[key] = value
        return self.insert(record)

    def delete(self, key: str, value: Any) -> bool:
        data = self._read()
        new_data = [r for r in data if r.get(key) != value]
        if len(new_data) < len(data):
            self._write(new_data)
            return True
        return False

    def count(self) -> int:
        return len(self._read())


# ── Helpers ──────────────────────────────────────────────────────

def _row_to_dict(row) -> dict:
    """Convert SQLAlchemy model instance to plain dict."""
    result = {}
    for col in row.__table__.columns:
        val = getattr(row, col.name)
        if isinstance(val, datetime):
            val = val.isoformat()
        elif isinstance(val, date):
            val = val.isoformat()
        result[col.name] = val
    return result


# ── Global store instances ───────────────────────────────────────

# Import models for store creation
from app.models.user import User
from app.models.session import Session
from app.models.feedback import Feedback
from app.models.observability import ObservabilityRecord
from app.models.weather_cache import WeatherCache

user_store = SQLStore(User)
session_store = SQLStore(Session)
feedback_store = SQLStore(Feedback)
observability_store = SQLStore(ObservabilityRecord)
weather_cache_db_store = SQLStore(WeatherCache)

# JSON fallback stores (used when DB is unavailable)
user_store_json = JSONStore(USERS_FILE)
session_store_json = JSONStore(SESSIONS_FILE)
feedback_store_json = JSONStore(FEEDBACKS_FILE)
observability_store_json = JSONStore(OBSERVABILITY_FILE)
weather_cache_store = JSONStore(WEATHER_CACHE_FILE)
