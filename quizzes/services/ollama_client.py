"""Small synchronous client for a local Ollama server."""

import requests
from django.conf import settings


def chat_completion(messages, *, output_schema=None, temperature=0.2, max_tokens=1200):
    """Send one non-streaming chat request to the configured local Ollama API."""
    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "think": False,
        "keep_alive": "5m",
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "num_ctx": 4096,
        },
    }
    if output_schema is not None:
        payload["format"] = output_schema

    response = requests.post(
        f"{settings.OLLAMA_BASE_URL}/api/chat",
        json=payload,
        timeout=settings.OLLAMA_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    result = response.json()

    content = result.get("message", {}).get("content")
    if not isinstance(content, str):
        raise ValueError("Ollama returned an invalid chat response.")
    return content
