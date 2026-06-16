"""Run ClimatePilot eval suite from command line."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.eval.runner import run_eval


def main():
    suite = sys.argv[1] if len(sys.argv) > 1 else "smoke"
    print(f"Running eval suite: {suite}")
    print("=" * 50)

    result = run_eval(test_suite=suite)

    print(f"\nResults: {result['passed']}/{result['total']} passed")
    print(f"Average Score: {result['avg_score']}")
    print("-" * 50)

    for r in result["results"]:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"  [{status}] {r['test_case']}: {r['score']}/100")
        if r.get("details", {}).get("error"):
            print(f"         Error: {r['details']['error']}")

    print("-" * 50)
    if result["passed"] == result["total"]:
        print("All tests passed!")
        sys.exit(0)
    else:
        print(f"{result['total'] - result['passed']} test(s) failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
