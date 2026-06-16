"""User feedback submission."""

from fastapi import APIRouter

from app.schemas.request import FeedbackRequest
from app.schemas.response import FeedbackResponse
from app.database import feedback_store

router = APIRouter()


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(req: FeedbackRequest):
    """Submit rating and optional comment for a session."""
    record = {
        "session_id": req.session_id,
        "user_id": "",  # Will be populated from session lookup
        "rating": req.rating,
        "comment": req.comment,
    }
    saved = feedback_store.insert(record)
    return FeedbackResponse(feedback_id=saved["id"], received=True)
