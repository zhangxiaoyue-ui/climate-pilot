from app.agents.base import BaseAgent
from app.prompts.outfit import OUTFIT_SYSTEM_PROMPT, build_outfit_user_prompt
from app.prompts.fallback_rules import rule_based_outfit


class OutfitAgent(BaseAgent):
    name = "outfit_agent"
    temperature = 0.3

    def build_prompt(self, input_data: dict) -> list[dict]:
        weather_data = input_data.get("weather_data", {})
        risk_tags = input_data.get("risk_tags", {})
        user_context = input_data.get("user_context", {})
        conflicts = input_data.get("conflicts", [])

        user_prompt = build_outfit_user_prompt(weather_data, risk_tags, user_context)
        if conflicts:
            user_prompt += f"\n\n## 上次建议的问题（请修正）\n" + "\n".join(f"  - {c}" for c in conflicts)

        return [
            {"role": "system", "content": OUTFIT_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

    def fallback(self, input_data: dict) -> dict:
        weather_data = input_data.get("weather_data", {})
        user_context = input_data.get("user_context", {})
        return rule_based_outfit(weather_data, user_context)
