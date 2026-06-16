# ClimatePilot API 文档

Base URL: `http://localhost:8000/api/v1`

## 端点一览

| Method | Path | Description |
|--------|------|-------------|
| POST | `/advice` | 获取穿搭出行建议 |
| GET | `/user/profile` | 查询用户画像 |
| PUT | `/user/profile` | 创建/更新用户画像 |
| POST | `/feedback` | 提交反馈 |
| GET | `/history` | 历史记录 |
| GET | `/health` | 健康检查 |

## POST /advice

核心接口：根据天气和用户画像生成建议。

**Request:**
```json
{
  "user_id": "user-abc123",
  "lat": 39.9042,
  "lng": 116.4074,
  "date": "2026-06-13",
  "city": "北京"
}
```

**Response (200):**
```json
{
  "session_id": "uuid",
  "weather_summary": {
    "condition": "晴转多云",
    "temperature": 22.0,
    "temperature_range": "18-25",
    "feels_like": 19.0,
    "humidity": 55,
    "wind_speed": 15.0,
    "wind_direction": "北风",
    "precipitation_prob": 10,
    "uv_index": 6.0,
    "visibility": 10.0
  },
  "outfit_advice": {
    "top": "薄卫衣",
    "bottom": "长裤",
    "outerwear": "薄外套",
    "shoes": "运动鞋",
    "accessories": ["墨镜"],
    "carry": ["折叠伞"],
    "reasoning": "今日舒适，但晚间偏凉建议带外套"
  },
  "travel_advice": {
    "suitable": true,
    "precautions": ["晚间降温明显"],
    "best_times": ["10:00-16:00"],
    "commute_tips": "骑行请注意侧风"
  },
  "risk_alert": {
    "level": "low",
    "items": [
      {
        "type": "temp_drop",
        "severity": 2,
        "description": "晚间体感偏低",
        "time_window": "evening"
      }
    ]
  },
  "explanation": "今日白天舒适，但昼夜温差较大...",
  "confidence": 85,
  "model_info": {
    "model": "gpt-4o-mini",
    "total_tokens": 420,
    "latency_ms": 1200
  },
  "degraded": false
}
```

## PUT /user/profile

**Request:**
```json
{
  "user_id": "user-abc123",
  "gender": "female",
  "city": "北京",
  "cold_tolerance": "low",
  "dress_style": "minimalist",
  "commute_type": "subway",
  "activity": "office"
}
```

**Response (200):**
```json
{
  "user_id": "user-abc123",
  "profile": { ... },
  "updated_at": "2026-06-13T10:00:00Z"
}
```

## POST /feedback

**Request:**
```json
{
  "session_id": "uuid",
  "rating": 4,
  "comment": "外套建议很准"
}
```

## GET /health

**Response:**
```json
{
  "status": "healthy",
  "db": "connected",
  "weather_api": "ok",
  "openai_api": "ok",
  "version": "0.1.0"
}
```

## 错误响应格式

```json
{
  "error": "weather_api_unavailable",
  "message": "天气服务暂时不可用，已使用缓存数据",
  "degraded": true,
  "cached_at": "2026-06-13T08:00:00Z"
}
```
