from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any

from .engine import triage_email
from .llm_client import triage_email_llm
from .schema import validate_triage_result


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate Mumzworld email triage")
    parser.add_argument("--cases", type=Path, default=Path("data/eval_cases.json"))
    parser.add_argument("--provider", choices=["offline", "groq", "huggingface"], default="offline")
    parser.add_argument("--model")
    args = parser.parse_args()

    cases = json.loads(args.cases.read_text(encoding="utf-8"))
    rows = []

    for case in cases:
        result = triage_email(case["email"]) if args.provider == "offline" else triage_email_llm(args.provider, case["email"], args.model)
        payload = result.to_dict()
        json_valid = _is_valid(payload)
        rows.append(
            {
                "id": case["id"],
                "intent_ok": payload["intent"] == case["expected_intent"],
                "urgency_ok": payload["urgency"] == case["expected_urgency"],
                "json_valid": json_valid,
                "confidence": payload["confidence"],
                "expected_intent": case["expected_intent"],
                "predicted_intent": payload["intent"],
                "expected_urgency": case["expected_urgency"],
                "predicted_urgency": payload["urgency"],
            }
        )

    print(json.dumps(_metrics(rows), indent=2))
    print("\nCase details:")
    for row in rows:
        print(
            f"{row['id']}: intent {row['predicted_intent']} "
            f"(expected {row['expected_intent']}), urgency {row['predicted_urgency']} "
            f"(expected {row['expected_urgency']}), confidence {row['confidence']}"
        )

    return 0


def _is_valid(payload: dict[str, Any]) -> bool:
    try:
        validate_triage_result(payload)
    except ValueError:
        return False
    return True


def _metrics(rows: list[dict[str, Any]]) -> dict[str, float]:
    return {
        "case_count": float(len(rows)),
        "intent_accuracy": mean(row["intent_ok"] for row in rows),
        "urgency_accuracy": mean(row["urgency_ok"] for row in rows),
        "json_validity": mean(row["json_valid"] for row in rows),
        "average_confidence": round(mean(row["confidence"] for row in rows), 3),
        "high_confidence_accuracy": mean(
            (row["intent_ok"] and row["urgency_ok"]) for row in rows if row["confidence"] >= 0.7
        ),
    }


if __name__ == "__main__":
    raise SystemExit(main())
