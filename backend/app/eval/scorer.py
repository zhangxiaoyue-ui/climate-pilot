"""Scoring logic for eval test cases."""


def score_result(expected: dict, actual: dict, weather: dict) -> int:
    """Score a single test result 0-100."""
    scores = {
        "weather_match": _score_weather_match(actual, weather),
        "risk_coverage": _score_risk_coverage(actual, weather),
        "preference_consistency": _score_preference(expected, actual),
        "completeness": _score_completeness(actual),
    }

    weights = {
        "weather_match": 0.35,
        "risk_coverage": 0.30,
        "preference_consistency": 0.20,
        "completeness": 0.15,
    }

    return int(sum(scores[k] * weights[k] for k in weights))


def _score_weather_match(actual: dict, weather: dict) -> float:
    """Check if outfit matches temperature range (35 points)."""
    score = 100.0
    temp = weather.get("temperature", 20)
    outfit = actual.get("outfit_advice", {})
    top = outfit.get("top", "")
    outerwear = outfit.get("outerwear", "")
    bottom = outfit.get("bottom", "")

    cold_keywords = ["羽绒服", "棉服", "厚", "加绒", "毛衣", "雪地靴", "围巾"]
    hot_keywords = ["短袖", "T恤", "背心", "吊带", "凉鞋", "短裤", "短裙"]
    mild_keywords = ["薄", "卫衣", "衬衫", "针织", "外套"]

    if temp < 5:
        if not any(kw in top + (outerwear or "") for kw in cold_keywords):
            score -= 40
    elif temp > 30:
        if not any(kw in top + bottom for kw in hot_keywords):
            score -= 40
    elif 18 <= temp <= 25:
        if any(kw in top for kw in cold_keywords):
            score -= 30
        if any(kw in top for kw in hot_keywords if kw not in ["短袖", "衬衫"]):
            score -= 15

    return max(0, score)


def _score_risk_coverage(actual: dict, weather: dict) -> float:
    """Check if risks are addressed in outfit/carry (30 points)."""
    score = 100.0
    outfit = actual.get("outfit_advice", {})
    carry = outfit.get("carry", [])
    carry_str = " ".join(carry).lower()
    accessories = outfit.get("accessories", [])
    acc_str = " ".join(accessories).lower()
    all_items = carry_str + " " + acc_str

    precip = weather.get("precipitation_prob", 0)
    uv = weather.get("uv_index", 0)
    wind = weather.get("wind_speed", 0)

    if precip > 50 and "伞" not in all_items and "雨" not in all_items:
        score -= 30
    elif precip > 30 and "伞" not in all_items:
        score -= 15

    if uv > 6 and "防晒" not in all_items and "遮阳" not in all_items and "墨镜" not in all_items:
        score -= 20

    if wind > 25 and "防风" not in all_items:
        score -= 10

    return max(0, score)


def _score_preference(expected: dict, actual: dict) -> float:
    """Check basic preference consistency (20 points)."""
    score = 100.0
    outfit = actual.get("outfit_advice", {})
    checks = expected.get("expected", expected)

    # Check expected fields
    for key, keywords in checks.items():
        if key.endswith("_contains") and isinstance(keywords, list):
            field_name = key.replace("_contains", "")
            value = outfit.get(field_name, "")
            if isinstance(value, str) and not any(kw in value for kw in keywords):
                score -= 15
            elif isinstance(value, list):
                all_text = " ".join(value)
                if not any(kw in all_text for kw in keywords):
                    score -= 15

    if checks.get("outerwear_not_null") and not outfit.get("outerwear"):
        score -= 15

    return max(0, score)


def _score_completeness(actual: dict) -> float:
    """Check all required fields are present (15 points)."""
    score = 100.0
    outfit = actual.get("outfit_advice", {})

    required_fields = ["top", "bottom", "shoes"]
    for field in required_fields:
        if not outfit.get(field):
            score -= 20

    # Check top-level response fields
    if not actual.get("weather_summary"):
        score -= 20
    if not actual.get("risk_alert"):
        score -= 10
    if not actual.get("explanation"):
        score -= 10

    return max(0, score)
