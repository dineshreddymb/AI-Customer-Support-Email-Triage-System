# Mumzworld AI Email Triage Prototype

Interview-ready prototype for classifying customer support emails into structured JSON and generating English + Arabic reply drafts.

## Features

- Raw email input from CLI, stdin, or file
- Strict schema validation
- Intent, category, urgency, confidence, and reasoning
- Suggested replies in English and natural Arabic
- Ambiguous input handling with low confidence and `null` intent
- Offline deterministic classifier for demos without an API key
- Optional Groq or Hugging Face LLM providers
- Evaluation script with 15 synthetic test cases

## Project Structure

```text
.
|-- data/eval_cases.json
|-- prompts/triage_prompt.md
|-- src/mumzworld_triage/
|   |-- cli.py
|   |-- engine.py
|   |-- eval.py
|   |-- llm_client.py
|   `-- schema.py
|-- tests/test_triage.py
|-- .env.example
|-- PROBLEM_STATEMENT.md
|-- README.md
`-- requirements.txt
```

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH="src"
```

For offline mode, no API key is needed.

For Groq mode:

```powershell
$env:GROQ_API_KEY="your_groq_key_here"
$env:GROQ_MODEL="meta-llama/llama-4-scout-17b-16e-instruct"
```

For Hugging Face mode:

```powershell
$env:HF_TOKEN="your_huggingface_token_here"
$env:HF_PROVIDER="auto"
$env:HF_MODEL="Qwen/Qwen3-32B"
```

Default provider models:

- Groq: `meta-llama/llama-4-scout-17b-16e-instruct`
- Hugging Face: `Qwen/Qwen3-32B`

## Run

Offline deterministic mode:

```powershell
python -m mumzworld_triage.cli "I received a damaged stroller yesterday and I need an urgent replacement."
```

Groq mode:

```powershell
python -m mumzworld_triage.cli --provider groq "I want to return the product and get a refund."
```

Hugging Face mode:

```powershell
python -m mumzworld_triage.cli --provider huggingface "Where is my order? It has been delayed for 5 days."
```

From a file:

```powershell
python -m mumzworld_triage.cli --file sample_email.txt
```

From stdin:

```powershell
"Where is my order? It has been delayed for 5 days." | python -m mumzworld_triage.cli
```

## Evaluate

```powershell
python -m mumzworld_triage.eval
```

Groq evaluation:

```powershell
python -m mumzworld_triage.eval --provider groq
```

Hugging Face evaluation:

```powershell
python -m mumzworld_triage.eval --provider huggingface
```

## Test

```powershell
pytest
```

## Output Schema

Fields:

- `intent`: one of known intents or `null`
- `category`: one of known categories or `null`
- `urgency`: `low`, `medium`, `high`, or `null`
- `confidence`: number between `0` and `1`
- `reasoning`: short transparent explanation
- `suggested_reply_en`: English reply draft
- `suggested_reply_ar`: Arabic reply draft

The system intentionally returns low confidence and avoids inventing details when the customer message is too vague.
