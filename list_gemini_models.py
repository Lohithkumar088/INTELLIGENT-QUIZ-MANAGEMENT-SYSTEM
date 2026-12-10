"""List Gemini model names using an API key supplied by the environment."""

import os

import requests


def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("Set GEMINI_API_KEY before running this utility.")

    response = requests.get(
        "https://generativelanguage.googleapis.com/v1beta/models",
        params={"key": api_key},
        timeout=(3, 10),
    )
    if not response.ok:
        raise SystemExit(f"Gemini model listing failed with HTTP {response.status_code}.")

    try:
        models = response.json().get("models", [])
    except ValueError as error:
        raise SystemExit("Gemini returned invalid JSON.") from error

    for model in models:
        print(model.get("name", "unknown"))


if __name__ == "__main__":
    main()
