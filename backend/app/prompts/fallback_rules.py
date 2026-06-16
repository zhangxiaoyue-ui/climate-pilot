"""Rule-based fallback when LLM agents fail. 100% available, no API call needed."""


def rule_based_risk(weather_data: dict) -> dict:
    """Generate risk tags using deterministic rules."""
    risks = []
    temp = weather_data.get("temperature", 20)
    temp_range = weather_data.get("temperature_range", "")
    wind = weather_data.get("wind_speed", 0)
    precip = weather_data.get("precipitation_prob", 0)
    uv = weather_data.get("uv_index", 0)

    # Temperature risks
    if temp < 5:
        risks.append({"type": "low_temp", "severity": 4, "description": "天气寒冷，注意保暖", "time_window": "all_day"})
    elif temp < 10:
        risks.append({"type": "low_temp", "severity": 2, "description": "天气偏冷", "time_window": "morning"})

    if temp > 35:
        risks.append({"type": "high_temp", "severity": 4, "description": "高温炎热，注意防暑", "time_window": "all_day"})
    elif temp > 30:
        risks.append({"type": "high_temp", "severity": 2, "description": "天气较热", "time_window": "afternoon"})

    # Wind risk
    if wind > 30:
        risks.append({"type": "strong_wind", "severity": 4, "description": "风力强劲，注意出行安全", "time_window": "all_day"})
    elif wind > 20:
        risks.append({"type": "strong_wind", "severity": 2, "description": "有风，体感偏凉", "time_window": "all_day"})

    # Rain risk
    if precip >= 60:
        risks.append({"type": "rain", "severity": 4, "description": "大概率降雨，记得带伞", "time_window": "all_day"})
    elif precip >= 30:
        risks.append({"type": "rain", "severity": 2, "description": "可能降雨", "time_window": "afternoon"})

    # UV risk
    if uv > 8:
        risks.append({"type": "uv", "severity": 4, "description": "紫外线很强，做好防晒", "time_window": "afternoon"})
    elif uv > 5:
        risks.append({"type": "uv", "severity": 2, "description": "紫外线较强", "time_window": "afternoon"})

    # Temperature drop
    parts = temp_range.split("-") if temp_range else []
    if len(parts) == 2:
        diff = abs(float(parts[0]) - float(parts[1]))
        if diff > 10:
            risks.append({"type": "temp_drop", "severity": 3, "description": f"昼夜温差{diff:.0f}°C，注意增减衣物", "time_window": "evening"})
        elif diff > 7:
            risks.append({"type": "temp_drop", "severity": 2, "description": f"温差{diff:.0f}°C，晚间略凉", "time_window": "evening"})

    # Determine overall level
    max_severity = max((r["severity"] for r in risks), default=0)
    if max_severity >= 4:
        level = "high"
    elif max_severity >= 2:
        level = "medium"
    else:
        level = "low"

    return {"level": level, "items": risks}


def rule_based_outfit(weather_data: dict, user_context: dict) -> dict:
    """Generate outfit advice using temperature-range lookup tables."""
    temp = weather_data.get("temperature", 20)
    precip = weather_data.get("precipitation_prob", 0)
    wind = weather_data.get("wind_speed", 0)
    profile = user_context.get("profile", {})

    # Adjust temperature by cold tolerance
    tolerance = profile.get("cold_tolerance", "medium")
    tol_adjust = {"low": 4, "medium": 0, "high": -4}.get(tolerance, 0)
    adjusted_temp = temp + tol_adjust

    # Gender
    gender = profile.get("gender", "other")

    # Base outfit by temperature range
    if adjusted_temp < 5:
        outfit = {
            "top": "羽绒服" if gender == "female" else "厚羽绒服",
            "bottom": "加绒牛仔裤" if gender == "female" else "加绒长裤",
            "outerwear": None,
            "shoes": "雪地靴" if gender == "female" else "加绒靴",
            "accessories": ["围巾", "手套"],
            "carry": [],
            "reasoning": "气温低于5°C，需全副武装保暖"
        }
    elif adjusted_temp < 12:
        outfit = {
            "top": "毛衣" if gender == "female" else "卫衣",
            "bottom": "长裤",
            "outerwear": "棉服",
            "shoes": "短靴" if gender == "female" else "运动鞋",
            "accessories": ["围巾"],
            "carry": [],
            "reasoning": "天气偏冷，棉服+毛衣足够御寒"
        }
    elif adjusted_temp < 18:
        outfit = {
            "top": "针织衫" if gender == "female" else "长袖衬衫",
            "bottom": "长裤" if gender == "female" else "休闲裤",
            "outerwear": "薄外套",
            "shoes": "帆布鞋" if gender == "female" else "运动鞋",
            "accessories": [],
            "carry": [],
            "reasoning": "温度适中，薄外套可灵活穿脱"
        }
    elif adjusted_temp < 24:
        outfit = {
            "top": "薄卫衣" if gender == "female" else "T恤",
            "bottom": "长裤" if gender == "female" else "休闲短裤",
            "outerwear": None,
            "shoes": "单鞋" if gender == "female" else "帆布鞋",
            "accessories": [],
            "carry": [],
            "reasoning": "舒适温暖，轻装出行即可"
        }
    elif adjusted_temp < 30:
        outfit = {
            "top": "吊带衫" if gender == "female" else "短袖T恤",
            "bottom": "短裙" if gender == "female" else "短裤",
            "outerwear": None,
            "shoes": "凉鞋",
            "accessories": ["墨镜"],
            "carry": [],
            "reasoning": "天气较热，清凉穿搭"
        }
    else:
        outfit = {
            "top": "背心" if gender == "female" else "速干T恤",
            "bottom": "短裤",
            "outerwear": None,
            "shoes": "凉鞋",
            "accessories": ["墨镜", "遮阳帽"],
            "carry": ["便携风扇"],
            "reasoning": "高温天气，极致清凉+防晒"
        }

    # Rain adjustments
    if precip >= 30:
        if "carry" not in outfit:
            outfit["carry"] = []
        outfit["carry"].append("折叠伞")
        if precip >= 60:
            outfit["shoes"] = "防水鞋" if "防水" not in outfit.get("shoes", "") else outfit["shoes"]
            outfit["reasoning"] += "，降雨概率高请带伞"

    # Wind adjustments
    if wind > 20:
        if outfit["outerwear"] is None:
            outfit["outerwear"] = "防风外套"
        outfit["reasoning"] += "，风力较大注意防风"

    # Style adjustments
    style = profile.get("dress_style", "casual")
    if style == "minimalist":
        for key in ["accessories", "carry"]:
            if outfit.get(key):
                outfit[key] = [item for item in outfit[key] if item in ["折叠伞", "墨镜"]]

    return outfit


def rule_based_travel_advice(weather_data: dict, risk_tags: dict) -> dict:
    """Generate travel advice based on rules."""
    precautions = []
    best_times = []
    temp = weather_data.get("temperature", 20)
    precip = weather_data.get("precipitation_prob", 0)
    wind = weather_data.get("wind_speed", 0)

    suitable = True

    if precip > 60:
        precautions.append("降雨概率高，避免户外活动")
        suitable = False
    elif precip > 30:
        precautions.append("可能有雨，建议携带雨具")

    if wind > 30:
        precautions.append("风力较大，骑行和户外活动需谨慎")
        if "骑行" in precautions[-1]:
            suitable = False

    if temp > 35:
        precautions.append("高温时段避免户外活动")
        best_times.append("06:00-09:00")
        best_times.append("18:00-21:00")
    elif temp < 5:
        precautions.append("天气寒冷，注意保暖")
        best_times.append("10:00-15:00")

    if temp > 30:
        best_times = best_times or ["08:00-11:00", "16:00-19:00"]

    temp_range = weather_data.get("temperature_range", "")
    parts = temp_range.split("-") if temp_range else []
    if len(parts) == 2 and abs(float(parts[0]) - float(parts[1])) > 8:
        precautions.append("昼夜温差大，晚间外出建议加衣")

    commute_tips = ""
    if wind > 20:
        commute_tips = "风大注意安全，骑行请放慢速度"
    elif precip > 30:
        commute_tips = "路面可能湿滑，通勤注意安全"
    elif temp > 35 or temp < 5:
        commute_tips = "极端温度，建议减少户外等待时间"

    return {
        "suitable": suitable,
        "precautions": precautions,
        "best_times": best_times,
        "commute_tips": commute_tips,
    }
