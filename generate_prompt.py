import argparse
import json
import logging
import sys
from pathlib import Path

import requests

# Configure logger
logger = logging.getLogger("ollama_script")
logger.setLevel(logging.ERROR)
log_handler = logging.FileHandler("error.log")
log_handler.setLevel(logging.ERROR)
logger.addHandler(log_handler)

API_URL = "http://localhost:11434/api/generate"


def send_prompt(prompt: str) -> str:
    payload = {
        "model": "gemma3:27b",
        "prompt": prompt,
        "stream": False,
    }
    try:
        response = requests.post(API_URL, json=payload, timeout=60)
        response.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"Request failed: {e}")
        sys.exit(1)
    try:
        data = response.json()
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON response: {e}")
        sys.exit(1)
    if "response" not in data:
        logger.error("Response JSON missing 'response' field")
        sys.exit(1)
    return data["response"]



def main():
    parser = argparse.ArgumentParser(description="Invoke local Ollama model gemma3:27b")
    parser.add_argument("input_file", default="input/prompt.md", help="Path to file containing the prompt (default: input/prompt.md)")
    parser.add_argument("-o", "--output_file", default="output.txt", help="Path to write the model response (default: output.txt)")
    args = parser.parse_args()

    try:
        prompt = Path(args.input_file).read_text(encoding="utf-8")
    except Exception as e:
        logger.error(f"Failed to read input file: {e}")
        sys.exit(1)

    response_text = send_prompt(prompt)

    try:
        Path(args.output_file).write_text(response_text, encoding="utf-8")
    except Exception as e:
        logger.error(f"Failed to write output file: {e}")
        sys.exit(1)

    print(f"Response written to {args.output_file}")


if __name__ == "__main__":
    main()
