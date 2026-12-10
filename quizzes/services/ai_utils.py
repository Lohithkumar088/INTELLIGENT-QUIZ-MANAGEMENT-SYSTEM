"""External AI helpers with safe, predictable fallbacks."""

import logging

from django.conf import settings
from openai import OpenAI

from quizzes.services.ollama_client import chat_completion as ollama_chat_completion

logger = logging.getLogger(__name__)


def call_ai_explanation_api(question_text, correct_answer, user_answer):
    """Generate a short explanation, falling back to the correct answer on failure."""
    fallback = f"The correct answer is: {correct_answer}"
    provider = getattr(settings, "AI_PROVIDER", "openai").strip().lower()
    api_key = getattr(settings, "OPENAI_API_KEY", "")
    prompt = f"""
Question: {question_text}
User's Answer: {user_answer}
Correct Answer: {correct_answer}

Explain in 3–4 simple sentences why the correct answer is right and what was
wrong with the user's answer.
"""

    if provider == "ollama":
        try:
            explanation = ollama_chat_completion(
                [
                    {"role": "system", "content": "You are a helpful quiz assistant."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=350,
            )
            if explanation.strip():
                return explanation.strip()
        except Exception as error:
            logger.warning("Ollama explanation generation failed (%s).", type(error).__name__)
        return fallback

    if provider != "openai" or not api_key:
        return fallback

    try:
        client = OpenAI(api_key=api_key, timeout=20.0, max_retries=0)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful quiz assistant."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.6,
            max_tokens=350,
        )
        if response.choices and response.choices[0].message.content:
            return response.choices[0].message.content.strip()
    except Exception as error:
        logger.warning("AI explanation generation failed (%s).", type(error).__name__)

    return fallback
