"""高德地图天气 API 封装."""

import httpx

from app.config import AMAP_API_KEY

AMAP_WEATHER_URL = "https://restapi.amap.com/v3/weather/weatherInfo"
AMAP_GEO_URL = "https://restapi.amap.com/v3/geocode/regeo"


def fetch_weather(lat: float, lng: float) -> dict | None:
    """Fetch weather from 高德地图 API.

    Returns structured weather dict or None on failure.
    """
    if not AMAP_API_KEY:
        return None

    try:
        # Step 1: Reverse geocode to get adcode (city district code)
        with httpx.Client(timeout=10) as client:
            geo_resp = client.get(AMAP_GEO_URL, params={
                "key": AMAP_API_KEY,
                "location": f"{lng},{lat}",
            })
            if geo_resp.status_code != 200:
                return None
            geo_data = geo_resp.json()
            if geo_data.get("status") != "1":
                return None
            adcode = geo_data["regeocode"]["addressComponent"]["adcode"]

            # Step 2: Get weather by adcode
            weather_resp = client.get(AMAP_WEATHER_URL, params={
                "key": AMAP_API_KEY,
                "city": adcode,
                "extensions": "all",  # all = forecast; base = live only
            })
            if weather_resp.status_code != 200:
                return None
            weather_data = weather_resp.json()
            if weather_data.get("status") != "1":
                return None

            return _parse_amap(weather_data)

    except Exception:
        return None


def _parse_amap(data: dict) -> dict:
    """Parse 高德 weather response into standard ClimatePilot format."""
    forecasts = data.get("forecasts", [])
    if not forecasts:
        return None

    forecast = forecasts[0]
    casts = forecast.get("casts", [])
    today = casts[0] if casts else {}

    # Live weather data
    lives = data.get("lives", [])
    live = lives[0] if lives else {}

    # Parse temperature
    daytemp = int(today.get("daytemp", 20))
    nighttemp = int(today.get("nighttemp", 15))
    temperature = int(live.get("temperature", daytemp)) if live else daytemp

    # Parse wind
    daywind = today.get("daywind", "")
    nightwind = today.get("nightwind", "")
    daypower = today.get("daypower", "0")
    wind_speed = _parse_wind_power(daypower)

    return {
        "condition": f"{today.get('dayweather', '晴')}转{today.get('nightweather', '多云')}",
        "temperature": round(float(temperature), 1),
        "temperature_range": f"{nighttemp}-{daytemp}",
        "feels_like": round(float(temperature), 1),  # Amap doesn't provide feels_like
        "humidity": int(live.get("humidity", 50)) if live else 50,
        "wind_speed": round(float(wind_speed), 1),
        "wind_direction": daywind or "无",
        "precipitation_prob": _estimate_rain_prob(today),
        "uv_index": 0.0,  # Amap doesn't provide UV
        "visibility": 10.0,  # Amap doesn't provide visibility directly
    }


def _parse_wind_power(power: str) -> float:
    """Convert 高德 wind power level (1-12) to approximate km/h."""
    try:
        level = int(power)
    except (ValueError, TypeError):
        return 0.0
    # Rough conversion: Beaufort scale to km/h
    beaufort_to_kmh = {
        1: 5, 2: 10, 3: 18, 4: 28, 5: 38, 6: 48, 7: 60, 8: 72, 9: 85, 10: 100, 11: 115, 12: 130,
    }
    return float(beaufort_to_kmh.get(level, level * 10))


def _estimate_rain_prob(today: dict) -> int:
    """Estimate precipitation probability from weather description."""
    day_weather = today.get("dayweather", "")
    night_weather = today.get("nightweather", "")

    rain_keywords = {
        "暴雨": 95, "大雨": 85, "中雨": 75, "小雨": 55,
        "阵雨": 65, "雷阵雨": 75, "雨夹雪": 70,
        "阴": 20, "多云": 10, "晴": 0,
    }

    max_prob = 0
    for keyword, prob in rain_keywords.items():
        if keyword in day_weather or keyword in night_weather:
            max_prob = max(max_prob, prob)

    return max_prob
