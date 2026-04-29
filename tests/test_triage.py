from mumzworld_triage.engine import triage_email
from mumzworld_triage.schema import validate_triage_result


def test_damaged_urgent_replacement():
    result = triage_email("I received a damaged stroller yesterday and I need an urgent replacement.")

    assert result.intent == "replacement_request"
    assert result.category == "product_issue"
    assert result.urgency == "high"
    assert result.confidence >= 0.9
    assert result.suggested_reply_ar


def test_ambiguous_email_uses_low_confidence():
    result = triage_email("I need help with my order.")

    assert result.intent is None
    assert result.category is None
    assert result.confidence <= 0.4


def test_schema_rejects_missing_field():
    payload = triage_email("Where is my order? It has been delayed for 5 days.").to_dict()
    payload.pop("reasoning")

    try:
        validate_triage_result(payload)
    except ValueError as exc:
        assert "Missing required fields" in str(exc)
    else:
        raise AssertionError("Expected validation to fail")


def test_arabic_replacement():
    result = triage_email("المنتج وصل مكسور وأريد استبداله بشكل عاجل")

    assert result.intent == "replacement_request"
    assert result.urgency == "high"
