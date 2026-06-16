"""MemoryAgent: reads user profile and recent feedback. No LLM — pure DB queries."""

import time

from app.agents.base import BaseAgent, AgentResult
from app.database import user_store, feedback_store, session_store


class MemoryAgent(BaseAgent):
    """Load user context: profile + recent feedback patterns. No LLM needed."""

    name = "memory_agent"

    def build_prompt(self, input_data: dict) -> list[dict]:
        return []

    def fallback(self, input_data: dict) -> dict:
        """Return empty context — non-blocking."""
        return {
            "profile": {},
            "recent_feedback": [],
            "adaptation_hints": [],
        }

    def run(self, input_data: dict) -> AgentResult:
        start = time.time()
        user_id = input_data.get("user_id", "")

        try:
            # Load user profile
            profile = user_store.find_one("id", user_id) or {}

            # Load recent 7 days feedback
            all_feedback = feedback_store.find_by("user_id", user_id)
            recent_feedback = [
                fb for fb in all_feedback
                if fb.get("created_at", "") > ""
            ][-10:]  # Last 10

            # Generate adaptation hints
            hints = self._generate_hints(profile, recent_feedback)

            elapsed_ms = int((time.time() - start) * 1000)
            return AgentResult(
                success=True,
                data={
                    "profile": profile,
                    "recent_feedback": recent_feedback,
                    "adaptation_hints": hints,
                },
                latency_ms=elapsed_ms,
            )
        except Exception as e:
            elapsed_ms = int((time.time() - start) * 1000)
            fb = self.fallback(input_data)
            return AgentResult(
                success=True,
                data=fb,
                error=str(e),
                latency_ms=elapsed_ms,
                fallback_used=True,
            )

    def run_fast(self, input_data: dict) -> AgentResult:
        return self.run(input_data)

    def _generate_hints(self, profile: dict, recent_feedback: list[dict]) -> list[str]:
        hints = []

        cold_tol = profile.get("cold_tolerance", "medium")
        if cold_tol == "low":
            hints.append("用户偏怕冷，建议比标准推荐多一件")
        elif cold_tol == "high":
            hints.append("用户较耐寒，可以比标准推荐略薄")

        style = profile.get("dress_style", "casual")
        if style == "minimalist":
            hints.append("用户喜欢极简风格，避免推荐花哨配饰和复杂搭配")
        elif style == "sporty":
            hints.append("用户偏好运动机能风格，优先功能性面料")

        # Analyze feedback patterns
        if recent_feedback:
            avg_rating = sum(fb.get("rating", 0) for fb in recent_feedback) / len(recent_feedback)
            if avg_rating < 3:
                hints.append("近期反馈评分偏低，建议调整推荐策略")

        return hints
