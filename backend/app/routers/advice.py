"""POST /api/v1/advice — the core endpoint."""

import json
import httpx

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.schemas.request import AdviceRequest
from app.schemas.response import AdviceResponse, ErrorResponse
from app.agents.orchestrator import AgentOrchestrator
from app.database import session_store
from app.middleware.observability import save_agent_observability
from app.config import AMAP_API_KEY

router = APIRouter()
orchestrator = AgentOrchestrator(enable_critic=True)

AMAP_GEO_URL = "https://restapi.amap.com/v3/geocode/regeo"


def _detect_city(lat: float, lng: float) -> str:
    """Auto-detect city name from coordinates using Amap reverse geocode."""
    if not AMAP_API_KEY:
        return ""
    try:
        with httpx.Client(timeout=5) as client:
            resp = client.get(AMAP_GEO_URL, params={
                "key": AMAP_API_KEY,
                "location": f"{lng},{lat}",
            })
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "1":
                    addr = data["regeocode"]["addressComponent"]
                    return addr.get("city") or addr.get("province") or ""
    except Exception:
        pass
    return ""


@router.post(
    "/advice",
    response_model=AdviceResponse,
    responses={
        200: {"description": "Success"},
        503: {"model": ErrorResponse, "description": "Service degraded"},
    },
)
async def get_advice(req: AdviceRequest):
    """Generate outfit and travel advice based on weather and user profile."""
    city = req.city if req.city else _detect_city(req.lat, req.lng)

    result = orchestrator.run(
        user_id=req.user_id,
        lat=req.lat,
        lng=req.lng,
        date=req.date,
        city=city,
        fast_mode=False,
    )

    # Persist session
    session_data = {
        "id": result["session_id"],
        "user_id": req.user_id,
        "city": city,
        "lat": req.lat,
        "lng": req.lng,
        "date": req.date,
        "weather_data": result["weather_summary"],
        "risk_tags": result["risk_alert"],
        "outfit_advice": result["outfit_advice"],
        "travel_advice": result["travel_advice"],
        "risk_alert": result["risk_alert"],
        "explanation": result["explanation"],
        "confidence": result["confidence"],
        "model_used": result["model_info"]["model"],
        "tokens_used": result["model_info"]["total_tokens"],
        "latency_ms": result["model_info"]["latency_ms"],
        "success": True,
        "degraded": result["degraded"],
    }
    session_store.insert(session_data)

    # Persist observability logs
    save_agent_observability(result.get("_observability", []), result["session_id"])

    return AdviceResponse(
        session_id=result["session_id"],
        city=city,
        weather_summary=result["weather_summary"],
        outfit_advice=result["outfit_advice"],
        travel_advice=result["travel_advice"],
        risk_alert=result["risk_alert"],
        explanation=result["explanation"],
        confidence=result["confidence"],
        model_info=result["model_info"],
        degraded=result["degraded"],
    )


@router.post("/advice/stream")
def get_advice_stream(req: AdviceRequest):
    """Stream outfit advice generation progress via SSE."""
    city = req.city if req.city else _detect_city(req.lat, req.lng)

    def generate():
        for event in orchestrator.run_stream(
            user_id=req.user_id,
            lat=req.lat,
            lng=req.lng,
            date=req.date,
            city=city,
            fast_mode=False,
        ):
            event_type = event["event"]
            data_json = json.dumps(event["data"], ensure_ascii=False)
            yield f"event: {event_type}\ndata: {data_json}\n\n"

            # Persist on final result
            if event_type == "result":
                result = event["data"]
                session_data = {
                    "id": result["session_id"],
                    "user_id": req.user_id,
                    "city": city,
                    "lat": req.lat,
                    "lng": req.lng,
                    "date": req.date,
                    "weather_data": result["weather_summary"],
                    "risk_tags": result["risk_alert"],
                    "outfit_advice": result["outfit_advice"],
                    "travel_advice": result["travel_advice"],
                    "risk_alert": result["risk_alert"],
                    "explanation": result["explanation"],
                    "confidence": result["confidence"],
                    "model_used": result["model_info"]["model"],
                    "tokens_used": result["model_info"]["total_tokens"],
                    "latency_ms": result["model_info"]["latency_ms"],
                    "success": True,
                    "degraded": result["degraded"],
                }
                session_store.insert(session_data)
                save_agent_observability(result.get("_observability", []), result["session_id"])

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
