from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Optional

ALLOWED_INTENTS = {
    "refund_request",
    "return_request",
    "replacement_request",
    "delivery_issue",
    "wrong_item_received",
    "product_issue",
    "general_inquiry",
    "cancel_order",
}

ALLOWED_CATEGORIES = {
    "refund_return",
    "product_issue",
    "delivery_issue",
    "order_issue",
    "general_inquiry",
}

ALLOWED_URGENCIES = {"low", "medium", "high"}


@dataclass(frozen=True)
class TriageResult:
    intent: Optional[str]
    category: Optional[str]
    urgency: Optional[str]
    confidence: float
    reasoning: str
    suggested_reply_en: str
    suggested_reply_ar: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


TRIAGE_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "intent",
        "category",
        "urgency",
        "confidence",
        "reasoning",
        "suggested_reply_en",
        "suggested_reply_ar",
    ],
    "properties": {
        "intent": {"type": ["string", "null"], "enum": sorted(ALLOWED_INTENTS) + [None]},
        "category": {"type": ["string", "null"], "enum": sorted(ALLOWED_CATEGORIES) + [None]},
        "urgency": {"type": ["string", "null"], "enum": sorted(ALLOWED_URGENCIES) + [None]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "reasoning": {"type": "string"},
        "suggested_reply_en": {"type": "string"},
        "suggested_reply_ar": {"type": "string"},
    },
}


def validate_triage_result(payload: dict[str, Any]) -> TriageResult:
    expected_fields = set(TRIAGE_JSON_SCHEMA["required"])
    actual_fields = set(payload)
    missing = expected_fields - actual_fields
    extra = actual_fields - expected_fields

    if missing:
        raise ValueError(f"Missing required fields: {sorted(missing)}")
    if extra:
        raise ValueError(f"Unexpected fields: {sorted(extra)}")

    intent = payload["intent"]
    category = payload["category"]
    urgency = payload["urgency"]
    confidence = payload["confidence"]

    if intent is not None and intent not in ALLOWED_INTENTS:
        raise ValueError(f"Invalid intent: {intent}")
    if category is not None and category not in ALLOWED_CATEGORIES:
        raise ValueError(f"Invalid category: {category}")
    if urgency is not None and urgency not in ALLOWED_URGENCIES:
        raise ValueError(f"Invalid urgency: {urgency}")
    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
        raise ValueError("Confidence must be a number")
    if not 0 <= float(confidence) <= 1:
        raise ValueError("Confidence must be between 0 and 1")

    for field in ["reasoning", "suggested_reply_en", "suggested_reply_ar"]:
        if not isinstance(payload[field], str) or not payload[field].strip():
            raise ValueError(f"{field} must be a non-empty string")

    return TriageResult(
        intent=intent,
        category=category,
        urgency=urgency,
        confidence=round(float(confidence), 2),
        reasoning=payload["reasoning"].strip(),
        suggested_reply_en=payload["suggested_reply_en"].strip(),
        suggested_reply_ar=payload["suggested_reply_ar"].strip(),
    )
