"""Mumzworld customer support email triage prototype."""

from .engine import triage_email
from .schema import TriageResult, validate_triage_result

__all__ = ["TriageResult", "triage_email", "validate_triage_result"]
