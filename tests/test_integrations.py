"""Provider routing and OpenAI request contracts, without live API calls."""

import importlib
import json
from unittest.mock import Mock

import httpx
import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

from dobby import config
from dobby.agent import graph, nodes, summarizer
from dobby.integrations import gemini, llm


@pytest.fixture(autouse=True)
def reset_model_caches():
    factories = (llm.get_chat_model, gemini.get_chat_model, nodes._create_llm)
    for factory in factories:
        factory.cache_clear()
    yield
    for factory in factories:
        factory.cache_clear()


@pytest.mark.parametrize(
    ("provider", "key_setting"),
    [
        ("openai", "OPENAI_API_KEY"),
        ("gemini", "GEMINI_API_KEY"),
        ("claude", "ANTHROPIC_API_KEY"),
        ("anthropic", "ANTHROPIC_API_KEY"),
    ],
)
def test_only_selected_provider_requires_a_key(monkeypatch, provider, key_setting):
    monkeypatch.setattr(config, "AI_PROVIDER", provider)
    # Keys for other providers must not trigger a fallback.
    for setting in ("OPENAI_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY"):
        monkeypatch.setattr(config, setting, "" if setting == key_setting else "test-placeholder")
    with pytest.raises(RuntimeError, match=key_setting):
        llm.get_chat_model()


@pytest.mark.parametrize(
    ("provider", "module", "constructor_name", "model_setting", "key_arg", "limit_arg"),
    [
        ("openai", "langchain_openai", "ChatOpenAI", "OPENAI_MODEL", "api_key", "max_tokens"),
        (
            "gemini",
            "langchain_google_genai",
            "ChatGoogleGenerativeAI",
            "GEMINI_MODEL",
            "google_api_key",
            "max_output_tokens",
        ),
        (
            "claude",
            "langchain_anthropic",
            "ChatAnthropic",
            "CLAUDE_MODEL",
            "api_key",
            "max_tokens",
        ),
        (
            "anthropic",
            "langchain_anthropic",
            "ChatAnthropic",
            "CLAUDE_MODEL",
            "api_key",
            "max_tokens",
        ),
    ],
)
def test_selected_model_is_cached_and_receives_its_settings(
    monkeypatch, provider, module, constructor_name, model_setting, key_arg, limit_arg
):
    monkeypatch.setattr(config, "AI_PROVIDER", provider)
    for setting in ("OPENAI_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY"):
        monkeypatch.setattr(config, setting, "test-placeholder")
    monkeypatch.setattr(config, model_setting, "configured-model")
    monkeypatch.setattr(config, "AI_MAX_TOKENS", 512)
    constructor = Mock()
    monkeypatch.setattr(importlib.import_module(module), constructor_name, constructor)
    assert llm.get_chat_model() is llm.get_chat_model()
    options = {} if provider == "gemini" else {"timeout": 45, "max_retries": 0}
    constructor.assert_called_once_with(
        model="configured-model", **{key_arg: "test-placeholder", limit_arg: 512}, **options
    )


def test_unknown_provider_is_rejected(monkeypatch):
    monkeypatch.setattr(config, "AI_PROVIDER", "typo")
    with pytest.raises(ValueError, match="AI_PROVIDER"):
        llm.get_chat_model()


@pytest.mark.parametrize("limit", [0, -1])
def test_nonpositive_token_budget_is_rejected(monkeypatch, limit):
    monkeypatch.setattr(config, "AI_MAX_TOKENS", limit)
    with pytest.raises(ValueError, match="AI_MAX_TOKENS"):
        llm.get_chat_model()


def test_block_responses_extract_only_visible_text():
    response = AIMessage(
        content=[
            {"type": "thinking", "thinking": "internal reasoning"},
            {"type": "text", "text": "First paragraph."},
            {"type": "tool_use", "id": "a", "name": "test", "input": {}},
            {"type": "text", "text": "Second paragraph."},
        ]
    )
    assert llm.response_text(response) == "First paragraph.\nSecond paragraph."
    assert llm.response_text(AIMessage(content="  Plain text  ")) == "Plain text"


@pytest.mark.parametrize("model_name", ["gpt-4o-mini", "gpt-6-luna", "gpt-6-luna-2026-09-01"])
def test_openai_requests_use_selected_model_for_text_images_and_tools(monkeypatch, model_name):
    import langchain_openai

    from dobby.tools import ALL_TOOLS

    requests = []

    def respond(request):
        assert request.url.path == "/v1/chat/completions"
        requests.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "id": "chatcmpl-test",
                "object": "chat.completion",
                "created": 0,
                "model": model_name,
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": "Test answer"},
                        "finish_reason": "stop",
                    }
                ],
            },
        )

    constructor = langchain_openai.ChatOpenAI
    monkeypatch.setattr(config, "OPENAI_API_KEY", "test-placeholder")
    monkeypatch.setattr(config, "OPENAI_MODEL", model_name)
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        monkeypatch.setattr(
            langchain_openai,
            "ChatOpenAI",
            lambda **kwargs: constructor(
                **kwargs, http_client=client, base_url="https://api.openai.com/v1"
            ),
        )
        assert llm.generate_text("Hello") == "Test answer"
        assert llm.generate_text("Read this screen", image_base64="cG5n") == "Test answer"
        assert graph.run_agent_turn(graph.build_graph(), "hello") == "Test answer"

    assert len(requests) == 3
    for request in requests:
        assert request["model"] == model_name
        assert request.get("max_completion_tokens", request.get("max_tokens")) == 1024
        if model_name.startswith("gpt-6-luna"):
            assert request["reasoning_effort"] == "none"
        else:
            assert "reasoning_effort" not in request
    assert requests[0]["messages"] == [{"role": "user", "content": "Hello"}]
    assert requests[1]["messages"][0]["content"][1] == {
        "type": "image_url",
        "image_url": {"url": "data:image/png;base64,cG5n"},
    }
    assert {tool["function"]["name"] for tool in requests[2]["tools"]} == {
        tool.name for tool in ALL_TOOLS
    }


def test_provider_error_does_not_fall_back(monkeypatch):
    import langchain_openai

    monkeypatch.setattr(config, "OPENAI_API_KEY", "test-placeholder")
    failed_model = Mock()
    failed_model.invoke.side_effect = RuntimeError("provider unavailable")
    monkeypatch.setattr(langchain_openai, "ChatOpenAI", Mock(return_value=failed_model))
    fallback = Mock(side_effect=AssertionError("Gemini must not be used"))
    monkeypatch.setattr(gemini, "get_chat_model", fallback)
    with pytest.raises(RuntimeError, match="provider unavailable"):
        llm.generate_text("Hello")
    fallback.assert_not_called()


def test_chat_translation_and_vision_share_selected_provider(monkeypatch):
    from dobby.capabilities import chat, language, vision

    model = Mock()
    model.invoke.return_value = AIMessage(content="  Test reply  ")
    monkeypatch.setattr(llm, "get_chat_model", lambda: model)
    monkeypatch.setattr(vision, "capture_screen_base64", lambda: "cG5n")
    monkeypatch.setattr(chat, "ensure_personal_info", lambda: {"name": "Tester"})
    answers = iter(["hello", "exit chat"])
    monkeypatch.setattr(chat, "listen_command", lambda **_: next(answers))
    chat_speak, translate_speak = Mock(), Mock()
    monkeypatch.setattr(chat, "speak", chat_speak)
    monkeypatch.setattr(language, "speak", translate_speak)

    chat.talk_with_me()
    language.translate_text("hello", "Hindi")
    assert vision.analyze_screen("What is visible?") == "Test reply"

    assert model.invoke.call_count == 3
    chat_speak.assert_any_call("Test reply")
    translate_speak.assert_called_once_with("Test reply")
    calls = model.invoke.call_args_list
    assert "hello" in calls[0].args[0][0].content
    assert "Hindi" in calls[1].args[0][0].content
    assert "What is visible?" in calls[2].args[0][0].content[0]["text"]


def test_graph_returns_text_from_block_response(monkeypatch):
    model = Mock()
    model.invoke.return_value = AIMessage(content=[{"type": "text", "text": "Finished"}])
    monkeypatch.setattr(nodes, "get_chat_model", lambda: model)
    model.bind_tools.return_value = model
    assert graph.run_agent_turn(graph.build_graph(), "hello") == "Finished"


def test_summary_retains_tool_call_with_all_results(monkeypatch):
    history = [SystemMessage(content="System")]
    for index in range(8):
        history.extend([HumanMessage(content=f"Request {index}"), AIMessage(content="Reply")])
    call = AIMessage(
        content="",
        tool_calls=[
            {"name": "test", "args": {}, "id": "a"},
            {"name": "test", "args": {}, "id": "b"},
        ],
    )
    history.extend(
        [
            call,
            ToolMessage(content="A", tool_call_id="a"),
            ToolMessage(content="B", tool_call_id="b"),
            AIMessage(content="Done"),
            HumanMessage(content="More"),
            AIMessage(content="More reply"),
            HumanMessage(content="Continue"),
        ]
    )
    model = Mock()
    model.invoke.return_value = AIMessage(content=[{"type": "text", "text": "Earlier summary"}])
    monkeypatch.setattr(summarizer, "get_chat_model", lambda: model)
    result = summarizer.summarize_messages(history)
    assert result[1].content.endswith("Earlier summary")
    assert result[2] is call
    assert [message.tool_call_id for message in result if isinstance(message, ToolMessage)] == [
        "a",
        "b",
    ]
