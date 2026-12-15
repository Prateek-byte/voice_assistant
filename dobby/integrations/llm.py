"""One lazy provider selection for agent tools, chat, summaries, and vision."""

from functools import lru_cache

from langchain_core.messages import BaseMessage, HumanMessage

from dobby import config


def _require_key(value: str, name: str) -> str:
    if not value.strip():
        raise RuntimeError(f"Set {name} in your .env file before using AI features.")
    return value.strip()


@lru_cache(maxsize=1)
def get_chat_model():
    """Create only the configured provider. Restart Dobby after changing .env.

    Never fall back to another provider: failures should not spend money on,
    or send user content to, an unselected API.
    """
    provider = config.AI_PROVIDER.strip().lower()
    if config.AI_MAX_TOKENS <= 0:
        raise ValueError("AI_MAX_TOKENS must be a positive integer.")

    if provider == "openai":
        key = _require_key(config.OPENAI_API_KEY, "OPENAI_API_KEY")
        from langchain_openai import ChatOpenAI

        options = {}
        if config.OPENAI_MODEL == "gpt-6-luna" or config.OPENAI_MODEL.startswith("gpt-6-luna-"):
            # Luna supports Chat Completions tool calls only with reasoning disabled.
            options.update(reasoning_effort="none", use_responses_api=False)

        return ChatOpenAI(
            model=config.OPENAI_MODEL,
            api_key=key,
            max_tokens=config.AI_MAX_TOKENS,
            timeout=45,
            max_retries=0,
            **options,
        )

    if provider == "gemini":
        from dobby.integrations.gemini import get_chat_model as get_gemini_model

        return get_gemini_model()

    if provider in {"claude", "anthropic"}:
        key = _require_key(config.ANTHROPIC_API_KEY, "ANTHROPIC_API_KEY (or CLAUDE_API_KEY)")
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=config.CLAUDE_MODEL,
            api_key=key,
            max_tokens=config.AI_MAX_TOKENS,
            timeout=45,
            max_retries=0,
        )

    raise ValueError("AI_PROVIDER must be openai, gemini, or claude (anthropic is also accepted).")


def response_text(response: BaseMessage) -> str:
    """Extract user-facing text from string or multimodal provider responses."""
    if isinstance(response.content, str):
        return response.content.strip()
    parts = []
    for block in response.content:
        if isinstance(block, str):
            parts.append(block)
        elif block.get("type") == "text" and isinstance(block.get("text"), str):
            parts.append(block["text"])
    return "\n".join(parts).strip()


def generate_text(prompt: str, *, image_base64: str | None = None) -> str:
    """Generate text, optionally using a PNG screenshot, with the selected API."""
    content = prompt
    if image_base64 is not None:
        content = [
            {"type": "text", "text": prompt},
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{image_base64}"},
            },
        ]
    response = get_chat_model().invoke([HumanMessage(content=content)])
    return response_text(response)
