"""Weather cache with Redis (primary) and in-memory fallback."""

import json
import os
import time
from datetime import datetime, timezone
from typing import Any

from app.config import WEATHER_CACHE_TTL, WEATHER_CACHE_FALLBACK_TTL

REDIS_URL = os.getenv("REDIS_URL", "")

_redis_client = None
if REDIS_URL:
    try:
        import redis
        _redis_client = redis.from_url(REDIS_URL, socket_connect_timeout=3)
        _redis_client.ping()
    except Exception:
        _redis_client = None

# In-memory fallback
_memory_cache: dict[str, dict] = {}


def _redis_key(location_key: str) -> str:
    return f"weather:{location_key}"


def get_cached_weather(location_key: str, max_age_s: int = WEATHER_CACHE_FALLBACK_TTL) -> dict | None:
    """Get cached weather data for a location if not expired."""
    # Try Redis first
    if _redis_client:
        try:
            raw = _redis_client.get(_redis_key(location_key))
            if raw:
                data = json.loads(raw)
                return data.get("weather_data")
            return None
        except Exception:
            pass

    # Memory fallback
    entry = _memory_cache.get(location_key)
    if entry:
        now = time.time()
        if entry.get("expires_at", 0) > now:
            return entry.get("weather_data")
        if now - entry.get("cached_at", 0) < max_age_s:
            return entry.get("weather_data")
    return None


def set_cached_weather(location_key: str, weather_data: dict, ttl_s: int = WEATHER_CACHE_TTL):
    """Cache weather data with TTL."""
    now = time.time()
    payload = {
        "weather_data": weather_data,
        "cached_at": now,
        "expires_at": now + ttl_s,
    }

    # Try Redis first
    if _redis_client:
        try:
            _redis_client.setex(
                _redis_key(location_key),
                ttl_s,
                json.dumps(payload, ensure_ascii=False),
            )
            return
        except Exception:
            pass

    # Memory fallback
    _memory_cache[location_key] = payload


def cache_stats() -> dict:
    """Return cache stats for health check."""
    if _redis_client:
        return {"backend": "redis", "keys": _redis_client.dbsize()}
    return {"backend": "memory", "keys": len(_memory_cache)}
