"""Eval runner: executes test cases against the orchestrator and scores results."""

import uuid
import time
from typing import Any

from app.agents.orchestrator import AgentOrchestrator
from app.eval.test_cases import SMOKE_TESTS, FULL_TESTS
from app.eval.scorer import score_result


def run_eval(test_suite: str = "smoke") -> dict:
    """Run eval suite and return results."""
    tests = SMOKE_TESTS if test_suite == "smoke" else FULL_TESTS
    orchestrator = AgentOrchestrator(enable_critic=False)
    results = []

    for test in tests:
        try:
            result = orchestrator.run(
                user_id=f"eval-{uuid.uuid4().hex[:8]}",
                lat=0,
                lng=0,
                date="2026-06-13",
                city=test.get("weather", {}).get("condition", "评测"),
                fast_mode=False,
                weather_override=test.get("weather"),  # Inject test weather directly
            )

            # Override weather data with test weather for scoring
            test_weather = test["weather"]
            score = score_result(test, result, test_weather)
            passed = score >= 60

            results.append({
                "test_case": test["name"],
                "score": score,
                "passed": passed,
                "details": {
                    "description": test["description"],
                    "outfit": result.get("outfit_advice", {}),
                    "confidence": result.get("confidence", 0),
                    "degraded": result.get("degraded", False),
                },
            })
        except Exception as e:
            results.append({
                "test_case": test["name"],
                "score": 0,
                "passed": False,
                "details": {"error": str(e)},
            })

    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    avg_score = sum(r["score"] for r in results) / total if total > 0 else 0

    return {
        "run_id": str(uuid.uuid4()),
        "total": total,
        "passed": passed,
        "avg_score": round(avg_score, 1),
        "results": results,
    }
