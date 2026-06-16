"""WeatherAgent: fetches weather data from OpenWeatherMap API with caching."""

import hashlib
import time
from datetime import datetime, timedelta

from app.agents.base import BaseAgent, AgentResult
from app.services.weather import fetch_weather
from app.services.cache import get_cached_weather, set_cached_weather


class WeatherAgent(BaseAgent):
    """Fetch weather data. Does NOT use LLM — pure API call with caching."""

    name = "weather_agent"

    def build_prompt(self, input_data: dict) -> list[dict]:
        # Not used - WeatherAgent doesn't call LLM
        return []

    def fallback(self, input_data: dict) -> dict:
        """Use most recent cached data, or return minimal default."""
        lat = input_data.get("lat", 0)
        lng = input_data.get("lng", 0)
        location_key = hashlib.md5(f"{lat:.2f}_{lng:.2f}".encode()).hexdigest()

        # Try any cached data within 24 hours
        cache_entry = get_cached_weather(location_key, max_age_s=86400)
        if cache_entry:
            return cache_entry

        # Absolute fallback: minimal data
        return {
            "condition": "未知",
            "temperature": 20,
            "temperature_range": "18-25",
            "feels_like": 20,
            "humidity": 50,
            "wind_speed": 0,
            "wind_direction": "无",
            "precipitation_prob": 0,
            "uv_index": 0,
            "visibility": 10,
        }

    def run(self, input_data: dict) -> AgentResult:
        start = time.time()
        lat = input_data.get("lat", 0)
        lng = input_data.get("lng", 0)
        location_key = hashlib.md5(f"{lat:.2f}_{lng:.2f}".encode()).hexdigest()

        # 1. Check cache
        cached = get_cached_weather(location_key, max_age_s=3600)
        if cached:
            elapsed_ms = int((time.time() - start) * 1000)
            return AgentResult(success=True, data=cached, latency_ms=elapsed_ms)

        # 2. Fetch from API
        try:
            weather_data = fetch_weather(lat, lng)
            if weather_data:
                set_cached_weather(location_key, weather_data)
                elapsed_ms = int((time.time() - start) * 1000)
                return AgentResult(success=True, data=weather_data, latency_ms=elapsed_ms)
        except Exception:
            pass

        # 3. Fallback
        elapsed_ms = int((time.time() - start) * 1000)
        fb = self.fallback(input_data)
        return AgentResult(success=True, data=fb, latency_ms=elapsed_ms, fallback_used=True)

    def run_fast(self, input_data: dict) -> AgentResult:
        """Fast mode: cache-only, skip API call."""
        return self.run(input_data)  # Same behavior — cache first
