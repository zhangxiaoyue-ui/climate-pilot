from app.prompts.risk import RISK_SYSTEM_PROMPT, build_risk_user_prompt
from app.prompts.outfit import OUTFIT_SYSTEM_PROMPT, build_outfit_user_prompt
from app.prompts.critic import CRITIC_SYSTEM_PROMPT, build_critic_user_prompt
from app.prompts.fallback_rules import (
    rule_based_risk,
    rule_based_outfit,
    rule_based_travel_advice,
)
