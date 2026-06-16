"""Agent Orchestrator: coordinates the multi-agent pipeline with fault tolerance."""

import json
import time
import uuid
from typing import Any, Generator

from app.config import (
    ORCHESTRATOR_TIMEOUT_S,
    ORCHESTRATOR_FAST_TIMEOUT_S,
    CRITIC_CONFIDENCE_THRESHOLD,
    CRITIC_MAX_REGENERATIONS,
)
from app.agents.base import AgentResult
from app.agents.weather_agent import WeatherAgent
from app.agents.risk_agent import RiskAgent
from app.agents.memory_agent import MemoryAgent
from app.agents.outfit_agent import OutfitAgent
from app.agents.critic_agent import CriticAgent
from app.prompts.fallback_rules import rule_based_travel_advice

STEP_LABELS = {
    "weather": ("获取天气数据", "天气数据获取完成"),
    "risk": ("分析天气风险", "天气风险分析完成"),
    "memory": ("读取偏好设置", "偏好设置读取完成"),
    "outfit": ("生成穿搭建议", "穿搭建议生成完成"),
    "critic": ("校验建议一致性", "一致性校验完成"),
}


class AgentOrchestrator:
    """Orchestrates the multi-agent pipeline for outfit advice generation."""

    def __init__(self, enable_critic: bool = False):
        self.weather_agent = WeatherAgent()
        self.risk_agent = RiskAgent()
        self.memory_agent = MemoryAgent()
        self.outfit_agent = OutfitAgent()
        self.critic_agent = CriticAgent() if enable_critic else None

    def run(self, user_id: str, lat: float, lng: float, date: str, city: str, fast_mode: bool = False, weather_override: dict | None = None) -> dict:
        """Execute the full agent pipeline.

        If weather_override is provided, the WeatherAgent is skipped and
        the override data is used directly (for eval/testing).
        """
        session_id = str(uuid.uuid4())
        total_start = time.time()
        total_tokens = 0
        degraded = False
        observability_logs: list[dict] = []

        timeout = ORCHESTRATOR_FAST_TIMEOUT_S if fast_mode else ORCHESTRATOR_TIMEOUT_S
        deadline = total_start + timeout

        def _run_agent(agent, input_data: dict, agent_label: str) -> AgentResult:
            nonlocal degraded
            if time.time() > deadline:
                degraded = True
                return AgentResult(success=True, data={}, error="timeout", fallback_used=True)

            if fast_mode:
                result = agent.run_fast(input_data)
            else:
                result = agent.run(input_data)

            if result.fallback_used:
                degraded = True

            observability_logs.append({
                "agent_name": agent.name,
                "latency_ms": result.latency_ms,
                "token_input": result.token_input,
                "token_output": result.token_output,
                "model": result.model,
                "success": result.success,
                "error_msg": result.error,
                "fallback_used": result.fallback_used,
            })
            return result

        # Step 1: Weather
        if weather_override:
            weather_data = weather_override
        else:
            weather_result = _run_agent(
                self.weather_agent,
                {"lat": lat, "lng": lng, "date": date, "city": city},
                "weather"
            )
            weather_data = weather_result.data

        # Step 2: Risk
        risk_result = _run_agent(
            self.risk_agent,
            {"weather_data": weather_data},
            "risk"
        )
        risk_tags = risk_result.data
        if isinstance(risk_tags, list):
            risk_tags = {"level": "medium", "items": risk_tags}
        total_tokens += risk_result.token_input + risk_result.token_output

        # Step 3: Memory (non-blocking)
        memory_result = _run_agent(
            self.memory_agent,
            {"user_id": user_id, "weather_data": weather_data, "risk_tags": risk_tags},
            "memory"
        )
        user_context = memory_result.data

        # Step 4: Outfit
        outfit_result = _run_agent(
            self.outfit_agent,
            {
                "weather_data": weather_data,
                "risk_tags": risk_tags,
                "user_context": user_context,
            },
            "outfit"
        )
        outfit_advice = outfit_result.data
        total_tokens += outfit_result.token_input + outfit_result.token_output

        # Step 5: Critic (optional for MVP)
        confidence = 80  # default if no critic

        if self.critic_agent and not fast_mode:
            for regen_attempt in range(CRITIC_MAX_REGENERATIONS + 1):
                critic_result = _run_agent(
                    self.critic_agent,
                    {
                        "weather_data": weather_data,
                        "risk_tags": risk_tags,
                        "user_context": user_context,
                        "outfit_advice": outfit_advice,
                    },
                    "critic"
                )
                critic_data = critic_result.data
                total_tokens += critic_result.token_input + critic_result.token_output
                confidence = critic_data.get("confidence", 80)

                if confidence >= CRITIC_CONFIDENCE_THRESHOLD:
                    break

                # Regenerate with conflicts
                conflicts = critic_data.get("conflicts", [])
                if conflicts and regen_attempt < CRITIC_MAX_REGENERATIONS:
                    outfit_result = _run_agent(
                        self.outfit_agent,
                        {
                            "weather_data": weather_data,
                            "risk_tags": risk_tags,
                            "user_context": user_context,
                            "conflicts": conflicts,
                        },
                        "outfit"
                    )
                    outfit_advice = outfit_result.data
                    total_tokens += outfit_result.token_input + outfit_result.token_output

            if confidence < CRITIC_CONFIDENCE_THRESHOLD:
                # Final fallback to rule-based
                from app.prompts.fallback_rules import rule_based_outfit
                outfit_advice = rule_based_outfit(weather_data, user_context)
                degraded = True

        # Step 6: Build travel advice (rule-based)
        travel_advice = rule_based_travel_advice(weather_data, risk_tags)

        # Build explanation
        explanation = self._build_explanation(weather_data, risk_tags, outfit_advice, user_context)

        total_latency = int((time.time() - total_start) * 1000)

        # Build response
        return {
            "session_id": session_id,
            "weather_summary": _format_weather_summary(weather_data),
            "outfit_advice": {
                "top": outfit_advice.get("top", ""),
                "bottom": outfit_advice.get("bottom", ""),
                "outerwear": outfit_advice.get("outerwear"),
                "shoes": outfit_advice.get("shoes", ""),
                "accessories": outfit_advice.get("accessories", []),
                "carry": outfit_advice.get("carry", []),
                "reasoning": outfit_advice.get("reasoning", ""),
            },
            "travel_advice": travel_advice,
            "risk_alert": risk_tags,
            "explanation": explanation,
            "confidence": confidence,
            "model_info": {
                "model": self.outfit_agent.model,
                "total_tokens": total_tokens,
                "latency_ms": total_latency,
            },
            "degraded": degraded,
            "_observability": observability_logs,
        }

    def run_stream(self, user_id: str, lat: float, lng: float, date: str, city: str, fast_mode: bool = False, weather_override: dict | None = None) -> Generator[dict, None, None]:
        """Execute the pipeline yielding SSE progress events, then the final result."""
        session_id = str(uuid.uuid4())
        total_start = time.time()
        total_tokens = 0
        degraded = False
        observability_logs: list[dict] = []

        timeout = ORCHESTRATOR_FAST_TIMEOUT_S if fast_mode else ORCHESTRATOR_TIMEOUT_S
        deadline = total_start + timeout

        def _call(agent, input_data: dict, step: str) -> AgentResult:
            nonlocal degraded
            if time.time() > deadline:
                degraded = True
                return AgentResult(success=True, data={}, error="timeout", fallback_used=True)
            if fast_mode:
                result = agent.run_fast(input_data)
            else:
                result = agent.run(input_data)
            if result.fallback_used:
                degraded = True
            observability_logs.append({
                "agent_name": agent.name,
                "latency_ms": result.latency_ms,
                "token_input": result.token_input,
                "token_output": result.token_output,
                "model": result.model,
                "success": result.success,
                "error_msg": result.error,
                "fallback_used": result.fallback_used,
            })
            return result

        def _progress(step: str, status: str, **extra) -> dict:
            label, label_done = STEP_LABELS.get(step, (step, step))
            data = {"step": step, "status": status, "label": label_done if status == "done" else label}
            data.update(extra)
            return {"event": "progress", "data": data}

        # --- Step 1: Weather ---
        if weather_override:
            weather_data = weather_override
            yield _progress("weather", "done", latency_ms=0)
        else:
            yield _progress("weather", "running")
            weather_result = _call(
                self.weather_agent,
                {"lat": lat, "lng": lng, "date": date, "city": city},
                "weather"
            )
            weather_data = weather_result.data
            yield _progress("weather", "done", latency_ms=weather_result.latency_ms)

        # --- Step 2: Risk ---
        yield _progress("risk", "running")
        risk_result = _call(
            self.risk_agent,
            {"weather_data": weather_data},
            "risk"
        )
        risk_tags = risk_result.data
        if isinstance(risk_tags, list):
            risk_tags = {"level": "medium", "items": risk_tags}
        total_tokens += risk_result.token_input + risk_result.token_output
        yield _progress("risk", "done", latency_ms=risk_result.latency_ms)

        # --- Step 3: Memory ---
        yield _progress("memory", "running")
        memory_result = _call(
            self.memory_agent,
            {"user_id": user_id, "weather_data": weather_data, "risk_tags": risk_tags},
            "memory"
        )
        user_context = memory_result.data
        yield _progress("memory", "done", latency_ms=memory_result.latency_ms)

        # --- Step 4: Outfit ---
        yield _progress("outfit", "running")
        outfit_result = _call(
            self.outfit_agent,
            {
                "weather_data": weather_data,
                "risk_tags": risk_tags,
                "user_context": user_context,
            },
            "outfit"
        )
        outfit_advice = outfit_result.data
        total_tokens += outfit_result.token_input + outfit_result.token_output
        yield _progress("outfit", "done", latency_ms=outfit_result.latency_ms)

        # --- Step 5: Critic (optional) ---
        confidence = 80
        if self.critic_agent and not fast_mode:
            yield _progress("critic", "running")
            for regen_attempt in range(CRITIC_MAX_REGENERATIONS + 1):
                critic_result = _call(
                    self.critic_agent,
                    {
                        "weather_data": weather_data,
                        "risk_tags": risk_tags,
                        "user_context": user_context,
                        "outfit_advice": outfit_advice,
                    },
                    "critic"
                )
                critic_data = critic_result.data
                total_tokens += critic_result.token_input + critic_result.token_output
                confidence = critic_data.get("confidence", 80)

                if confidence >= CRITIC_CONFIDENCE_THRESHOLD:
                    break

                conflicts = critic_data.get("conflicts", [])
                if conflicts and regen_attempt < CRITIC_MAX_REGENERATIONS:
                    outfit_result = _call(
                        self.outfit_agent,
                        {
                            "weather_data": weather_data,
                            "risk_tags": risk_tags,
                            "user_context": user_context,
                            "conflicts": conflicts,
                        },
                        "outfit"
                    )
                    outfit_advice = outfit_result.data
                    total_tokens += outfit_result.token_input + outfit_result.token_output

            if confidence < CRITIC_CONFIDENCE_THRESHOLD:
                from app.prompts.fallback_rules import rule_based_outfit
                outfit_advice = rule_based_outfit(weather_data, user_context)
                degraded = True
            yield _progress("critic", "done", latency_ms=critic_result.latency_ms, confidence=confidence)

        # --- Build final response ---
        travel_advice = rule_based_travel_advice(weather_data, risk_tags)
        explanation = self._build_explanation(weather_data, risk_tags, outfit_advice, user_context)
        total_latency = int((time.time() - total_start) * 1000)

        final_response = {
            "session_id": session_id,
            "weather_summary": _format_weather_summary(weather_data),
            "outfit_advice": {
                "top": outfit_advice.get("top", ""),
                "bottom": outfit_advice.get("bottom", ""),
                "outerwear": outfit_advice.get("outerwear"),
                "shoes": outfit_advice.get("shoes", ""),
                "accessories": outfit_advice.get("accessories", []),
                "carry": outfit_advice.get("carry", []),
                "reasoning": outfit_advice.get("reasoning", ""),
            },
            "travel_advice": travel_advice,
            "risk_alert": risk_tags,
            "explanation": explanation,
            "confidence": confidence,
            "model_info": {
                "model": self.outfit_agent.model,
                "total_tokens": total_tokens,
                "latency_ms": total_latency,
            },
            "degraded": degraded,
            "_observability": observability_logs,
        }

        yield {"event": "result", "data": final_response}
        yield {"event": "done", "data": {}}

    def _build_explanation(self, weather: dict, risks: dict, outfit: dict, user: dict) -> str:
        """Build a human-readable explanation in Chinese."""
        temp = weather.get("temperature", 20)
        condition = weather.get("condition", "")
        temp_range = weather.get("temperature_range", "")
        profile = user.get("profile", {})

        parts = [f"今日{condition}，{temp_range}"]

        # Add risk info
        risk_items = risks.get("items", [])
        if risk_items:
            high_risks = [r for r in risk_items if r.get("severity", 0) >= 3]
            if high_risks:
                parts.append("需注意" + "、".join(r["description"] for r in high_risks))

        # Add personalization note
        cold_tol = profile.get("cold_tolerance", "medium")
        if cold_tol == "low":
            parts.append("考虑到您偏怕冷，建议适当多穿")
        elif cold_tol == "high":
            parts.append("您较耐寒，推荐轻薄穿搭")

        return "。".join(parts) + "。"


def _format_weather_summary(data: dict) -> dict:
    return {
        "condition": data.get("condition", ""),
        "temperature": data.get("temperature", 0),
        "temperature_range": data.get("temperature_range", ""),
        "feels_like": data.get("feels_like", 0),
        "humidity": data.get("humidity", 0),
        "wind_speed": data.get("wind_speed", 0),
        "wind_direction": data.get("wind_direction", ""),
        "precipitation_prob": data.get("precipitation_prob", 0),
        "uv_index": data.get("uv_index", 0),
        "visibility": data.get("visibility", 0),
    }
