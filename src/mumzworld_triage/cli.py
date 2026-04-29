from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import triage_email
from .llm_client import triage_email_llm


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Mumzworld customer support email triage")
    parser.add_argument("email", nargs="?", help="Raw customer email text")
    parser.add_argument("--file", type=Path, help="Path to a text file containing the email")
    parser.add_argument("--provider", choices=["offline", "groq", "huggingface"], default="offline")
    parser.add_argument("--model", help="Model override for the selected provider")
    args = parser.parse_args()

    email_text = _read_email(args.email, args.file)
    if not email_text.strip():
        parser.error("Provide an email as an argument, through --file, or through stdin.")

    result = triage_email(email_text) if args.provider == "offline" else triage_email_llm(args.provider, email_text, args.model)
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    return 0


def _read_email(email_arg: str | None, file_path: Path | None) -> str:
    if file_path:
        return file_path.read_text(encoding="utf-8")
    if email_arg:
        return email_arg
    if not sys.stdin.isatty():
        return sys.stdin.read()
    return ""


if __name__ == "__main__":
    raise SystemExit(main())
