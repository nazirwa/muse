# Product Requirements Document

## Overview
The goal is to build a simple Python application that can query the local Ollama model **gemma3:27b** and return text completions. The application will:
1. Load the Ollama model from the local runtime.
2. Accept a text prompt via CLI or a simple REST endpoint.
3. Forward the prompt to the model and stream or return the result.
4. Handle errors gracefully and log usage.

## Technical Stack
- **Python 3.10+**
- **Ollama Python SDK** (official `ollama` package) – *requires explicit approval before adding*
- Optional: **FastAPI** for a lightweight API endpoint – *requires explicit approval*
- Optional: **uvicorn** for running the API – *requires explicit approval*

## Architecture
```
┌──────────────────────┐
│  User Interface (CLI / API)   │
└─────────────┬──────────┘
              │
       ┌──────┴───────┐
       │  Request Handler │
       └──────┬───────┘
              │
      ┌───────┴───────┐
      │  Ollama Client  │
      └───────────────┘
```

## Feature Breakdown
1. **Prompt ingestion** – command line argument or HTTP POST payload.
2. **Model invocation** – call `ollama.run` or streaming API.
3. **Result presentation** – print to console or return JSON.
4. **Error handling** – timeouts, model not found, network issues.
5. **Logging** – simple file or console logs.

## Acceptance Criteria
- The script must start without external services.
- No API keys or secrets are stored in the repository.
- The model name must match the local installation (`gemma3:27b`).
- Output must be human‑readable and optionally streamed.
- The app should be runnable from the command line with `python run.py "Your prompt"`.

---

## Next Steps
- Confirm the availability of the Ollama SDK in the environment.
- Decide on CLI vs API interface.
- Decide if streaming output is required.
- Identify any additional configuration or environment variables.

---

*This is a draft; please review and confirm the plan before implementation.*
