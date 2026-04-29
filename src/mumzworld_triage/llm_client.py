from __future__ import annotations

import json
import os
from pathlib import Path

from .schema import TRIAGE_JSON_SCHEMA, TriageResult, validate_triage_result

DEFAULT_GROQ_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
DEFAULT_HUGGINGFACE_MODEL = "Qwen/Qwen3-32B"
DEFAULT_HUGGINGFACE_PROVIDER = "auto"


def triage_email_llm(provider: str, email_text: str, model: str | None = None) -> TriageResult:
    if provider == "groq":
        return triage_email_groq(email_text, model)
    if provider == "huggingface":
        return triage_email_huggingface(email_text, model)
    raise ValueError(f"Unsupported LLM provider: {provider}")


def triage_email_groq(email_text: str, model: str | None = None) -> TriageResult:
    try:
        from groq import Groq
    except ImportError as exc:
        raise RuntimeError("Groq SDK is not installed. Run: pip install -r requirements.txt") from exc

    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    response = client.chat.completions.create(
        model=model or os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL),
        messages=_messages(email_text),
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "mumzworld_email_triage",
                "strict": False,
                "schema": TRIAGE_JSON_SCHEMA,
            },
        },
    )
    return validate_triage_result(json.loads(response.choices[0].message.content))


def triage_email_huggingface(email_text: str, model: str | None = None) -> TriageResult:
    try:
        from huggingface_hub import InferenceClient
    except ImportError as exc:
        raise RuntimeError("Hugging Face Hub SDK is not installed. Run: pip install -r requirements.txt") from exc

    client = InferenceClient(
        provider=os.getenv("HF_PROVIDER", DEFAULT_HUGGINGFACE_PROVIDER),
        api_key=os.getenv("HF_TOKEN"),
    )
    response = client.chat_completion(
        messages=_messages(email_text),
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "mumzworld_email_triage",
                "strict": True,
                "schema": TRIAGE_JSON_SCHEMA,
            },
        },
        model=model or os.getenv("HF_MODEL", DEFAULT_HUGGINGFACE_MODEL),
    )
    return validate_triage_result(json.loads(response.choices[0].message.content))


def _messages(email_text: str) -> list[dict[str, str]]:
    prompt_path = Path(__file__).resolve().parents[2] / "prompts" / "triage_prompt.md"
    system_prompt = prompt_path.read_text(encoding="utf-8")
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Customer email:\n{email_text}"},
    ]
