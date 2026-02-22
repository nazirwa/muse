# Implementation Plan

## Overview
This plan outlines the steps to build a simple Python command‑line script that invokes the local Ollama model **gemma3:27b**. The script reads a prompt from a file, sends it to the Ollama HTTP endpoint, and writes the response to an output file.

## Prerequisites
1. **Python 3.8+** installed.
2. **Ollama** running locally (default URL `http://localhost:11434`).
3. **Requests** library (will be installed automatically if missing).

## Step‑by‑Step Plan
1. **Argument Parsing**
   * Accept two mandatory arguments: `--prompt-file` and `--output-file`.
   * Provide a helpful `--help` description.

2. **Validate Files**
   * Ensure the prompt file exists and is readable.
   * Create the output directory if it does not exist.

3. **Read Prompt**
   * Load the entire contents of the prompt file into a string.

4. **Setup HTTP Client**
   * Use `requests` to POST to `http://localhost:11434/api/generate`.
   * Payload structure:
     ```json
     {
       "model": "gemma3:27b",
       "prompt": "<prompt>",
       "stream": false
     }
     ```

5. **Send Request & Receive Response**
   * Handle network errors, timeouts, and non‑200 status codes.
   * Extract the `response` field from the JSON payload.

6. **Write Output**
   * Write the response text to the specified output file.

7. **Error Logging**
   * Log errors to a separate `error.log` in the same directory as the output file.
   * Ensure the script exits with a non‑zero status on failure.

8. **Testing**
   * Verify the script works with a sample prompt.
   * Confirm output file is correctly written.

## Deployment & Usage
```
# Install dependencies (if not already present)
pip install requests

# Run the script
python run_ollama.py --prompt-file prompts.txt --output-file result.txt
```

## Deliverables
* `run_ollama.py` – The main script.
* `requirements.txt` – (optional) Lists `requests`.
* `README.md` – Usage instructions.

---

*Author: Claude Code*