"""Session history endpoint."""

from fastapi import APIRouter, Query

from app.schemas.response import HistoryResponse, HistoryItem, WeatherSummary, OutfitAdvice
from app.database import session_store, feedback_store

router = APIRouter()


@router.get("/history", response_model=HistoryResponse)
async def get_history(
    user_id: str = Query(..., description="User ID"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """Get past advice history for a user."""
    all_sessions = session_store.find_by("user_id", user_id)
    all_sessions.sort(key=lambda s: s.get("created_at", ""), reverse=True)
    total = len(all_sessions)

    items = []
    for s in all_sessions[offset:offset + limit]:
        # Find feedback for this session
        fb_list = feedback_store.find_by("session_id", s.get("id", ""))
        rating = fb_list[0].get("rating") if fb_list else None

        items.append(HistoryItem(
            session_id=s.get("id", ""),
            date=s.get("date", ""),
            city=s.get("city", ""),
            weather_summary=WeatherSummary(**s.get("weather_data", {})),
            outfit_advice=OutfitAdvice(**s.get("outfit_advice", {})),
            confidence=s.get("confidence", 0),
            rating=rating,
            created_at=s.get("created_at", ""),
        ))

    return HistoryResponse(items=items, total=total, limit=limit, offset=offset)
