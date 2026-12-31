"""Calls the language model. The only file that knows the provider."""
import os
import time

import requests
from dotenv import load_dotenv

from filingproof.config import LLM_KEY_NAME, LLM_MODEL, LLM_URL


def ask_llm(messages, attempts=4):
    load_dotenv()
    key = os.getenv(LLM_KEY_NAME)
    if not key:
        raise SystemExit(f"{LLM_KEY_NAME} is missing from your .env file")

    for attempt in range(attempts):
        response = requests.post(
            LLM_URL,
            headers={"Authorization": f"Bearer {key}"},
            json={"model": LLM_MODEL, "messages": messages, "temperature": 0, "max_tokens": 500},
            timeout=60,
        )
        busy = response.status_code == 429 or response.status_code >= 500
        if not busy or attempt == attempts - 1:
            break
        time.sleep(2 ** (attempt + 1))  # free plans are limited: wait 2, 4, then 8 seconds

    if not response.ok:
        raise SystemExit(f"The model returned error {response.status_code}: {response.text[:300]}")
    return response.json()["choices"][0]["message"]["content"]