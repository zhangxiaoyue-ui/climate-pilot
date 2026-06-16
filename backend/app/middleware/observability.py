"""Observability middleware: logs agent calls and request metrics."""

import time
import uuid
from datetime import datetime, timezone

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.database import observability_store


class ObservabilityMiddleware(BaseHTTPMiddleware):
    """Log request-level metrics for every API call."""

    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())[:8]
        start = time.time()

        response: Response = await call_next(request)
        elapsed_ms = int((time.time() - start) * 1000)

        record = {
            "id": request_id,
            "session_id": "",
            "agent_name": "http_request",
            "latency_ms": elapsed_ms,
            "token_input": 0,
            "token_output": 0,
            "model": "",
            "success": response.status_code < 500,
            "error_msg": "" if response.status_code < 500 else f"HTTP {response.status_code}",
            "created_at": datetime.now(timezone.utc),
        }
        observability_store.insert(record)

        return response


def save_agent_observability(logs: list[dict], session_id: str):
    """Persist agent-level observability records."""
    for log in logs:
        log["session_id"] = session_id
        log.setdefault("created_at", datetime.now(timezone.utc))
        observability_store.insert(log)
