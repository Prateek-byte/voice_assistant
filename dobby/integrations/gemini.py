"""Lazy Gemini clients. Application features select a provider through llm.py."""

from functools import lru_cache

from dobby import config


def _api_key() -> str:
    if not config.GEMINI_API_KEY.strip():
        raise RuntimeError("Set GEMINI_API_KEY in your .env file before using AI features.")
    return config.GEMINI_API_KEY.strip()


@lru_cache(maxsize=1)
def get_gemini_client():
    key = _api_key()
    from google import genai

    return genai.Client(api_key=key)


@lru_cache(maxsize=1)
def get_chat_model():
    key = _api_key()
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        model=config.GEMINI_MODEL,
        google_api_key=key,
        max_output_tokens=config.AI_MAX_TOKENS,
    )
