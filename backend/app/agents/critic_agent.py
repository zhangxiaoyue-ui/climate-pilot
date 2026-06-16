from app.agents.base import BaseAgent
from app.prompts.critic import CRITIC_SYSTEM_PROMPT, build_critic_user_prompt


class CriticAgent(BaseAgent):
    name = "critic_agent"
    temperature = 0.0

    def build_prompt(self, input_data: dict) -> list[dict]:
        weather_data = input_data.get("weather_data", {})
        risk_tags = input_data.get("risk_tags", {})
        user_context = input_data.get("user_context", {})
        outfit_advice = input_data.get("outfit_advice", {})

        return [
            {"role": "system", "content": CRITIC_SYSTEM_PROMPT},
            {"role": "user", "content": build_critic_user_prompt(
                weather_data, risk_tags, user_context, outfit_advice
            )},
        ]

    def fallback(self, input_data: dict) -> dict:
        """If critic fails, assume it's OK and skip validation."""
        return {
            "is_consistent": True,
            "conflicts": [],
            "confidence": 70,
            "explanation": "校验跳过（降级模式）",
        }
