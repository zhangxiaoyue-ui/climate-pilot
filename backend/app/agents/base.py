import json
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from openai import OpenAI

from app.config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL, AGENT_TIMEOUT_MS, AGENT_MAX_RETRIES


@dataclass
class AgentResult:
    success: bool
    data: dict = field(default_factory=dict)
    error: str = ""
    model: str = ""
    token_input: int = 0
    token_output: int = 0
    latency_ms: int = 0
    fallback_used: bool = False


class BaseAgent(ABC):
    """Abstract base for all agents in the pipeline."""

    name: str = "base"
    model: str = OPENAI_MODEL
    temperature: float = 0.1
    max_retries: int = AGENT_MAX_RETRIES
    timeout_ms: int = AGENT_TIMEOUT_MS

    def __init__(self):
        self._client: OpenAI | None = None

    @property
    def client(self) -> OpenAI:
        if self._client is None:
            kwargs = {"api_key": OPENAI_API_KEY}
            if OPENAI_BASE_URL:
                kwargs["base_url"] = OPENAI_BASE_URL
            self._client = OpenAI(**kwargs)
        return self._client

    @abstractmethod
    def build_prompt(self, input_data: dict) -> list[dict]:
        """Build messages list for LLM call."""

    @abstractmethod
    def fallback(self, input_data: dict) -> dict:
        """Fallback when LLM call fails. Must never fail."""

    def run(self, input_data: dict) -> AgentResult:
        """Execute agent with retry and fallback."""
        start = time.time()

        # Skip LLM if no API key configured
        if not OPENAI_API_KEY or OPENAI_API_KEY.startswith("sk-your-"):
            return self._use_fallback(input_data, start, "No API key configured")

        for attempt in range(self.max_retries + 1):
            try:
                messages = self.build_prompt(input_data)
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    timeout=self.timeout_ms / 1000,
                    response_format={"type": "json_object"},
                )
                elapsed_ms = int((time.time() - start) * 1000)
                content = response.choices[0].message.content or "{}"
                data = json.loads(content)
                return AgentResult(
                    success=True,
                    data=data,
                    model=self.model,
                    token_input=response.usage.prompt_tokens if response.usage else 0,
                    token_output=response.usage.completion_tokens if response.usage else 0,
                    latency_ms=elapsed_ms,
                )
            except Exception as e:
                if attempt < self.max_retries:
                    continue
                # All retries exhausted, use fallback
                elapsed_ms = int((time.time() - start) * 1000)
                try:
                    fallback_data = self.fallback(input_data)
                    return AgentResult(
                        success=True,
                        data=fallback_data,
                        error=str(e),
                        latency_ms=elapsed_ms,
                        fallback_used=True,
                    )
                except Exception as fb_e:
                    return AgentResult(
                        success=False,
                        error=f"LLM: {e}, Fallback: {fb_e}",
                        latency_ms=elapsed_ms,
                    )

    def _use_fallback(self, input_data: dict, start: float, error: str) -> AgentResult:
        """Skip LLM and use fallback directly."""
        elapsed_ms = int((time.time() - start) * 1000)
        try:
            fallback_data = self.fallback(input_data)
            return AgentResult(
                success=True,
                data=fallback_data,
                error=error,
                latency_ms=elapsed_ms,
                fallback_used=True,
            )
        except Exception as fb_e:
            return AgentResult(
                success=False,
                error=f"Fallback failed: {fb_e}",
                latency_ms=elapsed_ms,
            )

    def run_fast(self, input_data: dict) -> AgentResult:
        """Fast mode: no retry, straight to fallback on failure."""
        start = time.time()

        # Skip LLM if no API key configured
        if not OPENAI_API_KEY or OPENAI_API_KEY.startswith("sk-your-"):
            return self._use_fallback(input_data, start, "No API key configured")

        try:
            messages = self.build_prompt(input_data)
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                timeout=5,
                response_format={"type": "json_object"},
            )
            elapsed_ms = int((time.time() - start) * 1000)
            content = response.choices[0].message.content or "{}"
            data = json.loads(content)
            return AgentResult(
                success=True,
                data=data,
                model=self.model,
                token_input=response.usage.prompt_tokens if response.usage else 0,
                token_output=response.usage.completion_tokens if response.usage else 0,
                latency_ms=elapsed_ms,
            )
        except Exception as e:
            elapsed_ms = int((time.time() - start) * 1000)
            try:
                fallback_data = self.fallback(input_data)
                return AgentResult(
                    success=True,
                    data=fallback_data,
                    error=str(e),
                    latency_ms=elapsed_ms,
                    fallback_used=True,
                )
            except Exception as fb_e:
                return AgentResult(
                    success=False,
                    error=f"LLM: {e}, Fallback: {fb_e}",
                    latency_ms=elapsed_ms,
                )
