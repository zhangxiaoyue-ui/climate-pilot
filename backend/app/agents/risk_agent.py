from app.agents.base import BaseAgent
from app.prompts.risk import RISK_SYSTEM_PROMPT, build_risk_user_prompt
from app.prompts.fallback_rules import rule_based_risk


class RiskAgent(BaseAgent):
    name = "risk_agent"
    temperature = 0.1

    def build_prompt(self, input_data: dict) -> list[dict]:
        weather_data = input_data.get("weather_data", {})
        return [
            {"role": "system", "content": RISK_SYSTEM_PROMPT},
            {"role": "user", "content": build_risk_user_prompt(weather_data)},
        ]

    def fallback(self, input_data: dict) -> dict:
        weather_data = input_data.get("weather_data", {})
        return rule_based_risk(weather_data)
