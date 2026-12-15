import pytest

from dobby import config
from dobby.integrations import gemini


def _configuration_in_fresh_process(tmp_path, content, inherited, expected_key, *, bom=False):
    import json
    import os
    import subprocess
    import sys

    env_file = tmp_path / "selected.env"
    if content is not None:
        env_file.write_text(content, encoding="utf-8-sig" if bom else "utf-8")
    env = dict(os.environ)
    for name in config._AI_SETTINGS:
        env.pop(name, None)
    env.update(inherited)
    env["DOBBY_ENV_FILE"] = str(env_file)
    env["DOBBY_EXPECTED_TEST_KEY"] = expected_key
    script = """
import json
import os
from dobby import config
summary = config.ai_configuration_summary()
expected = os.environ['DOBBY_EXPECTED_TEST_KEY']
print(json.dumps({
    'provider': config.AI_PROVIDER,
    'model': config.OPENAI_MODEL,
    'key_matches_expected': config.OPENAI_API_KEY == expected,
    'sdk_environment_matches': os.getenv('OPENAI_API_KEY', '') == expected,
    'source': config.ai_setting_source('OPENAI_API_KEY'),
    'ignored': config.IGNORED_AI_ENV_OVERRIDES,
    'city': config.DEFAULT_CITY,
    'summary_contains_credential': bool(expected) and expected in summary,
}))
"""
    result = subprocess.run(
        [sys.executable, "-c", script], env=env, capture_output=True, text=True, timeout=15
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_project_ai_settings_override_stale_editor_environment(tmp_path):
    result = _configuration_in_fresh_process(
        tmp_path,
        "AI_PROVIDER=openai\nOPENAI_API_KEY=local-test-credential\nOPENAI_MODEL=gpt-4o-mini\n",
        {
            "AI_PROVIDER": "gemini",
            "OPENAI_API_KEY": "old-test-credential",
            "OPENAI_MODEL": "gpt-6-luna",
        },
        "local-test-credential",
    )
    assert result["provider"] == "openai"
    assert result["model"] == "gpt-4o-mini"
    assert result["key_matches_expected"] and result["sdk_environment_matches"]
    assert result["source"] == "env file"
    assert set(result["ignored"]) == {"AI_PROVIDER", "OPENAI_API_KEY", "OPENAI_MODEL"}
    assert not result["summary_contains_credential"]


def test_environment_is_used_when_file_omits_ai_settings(tmp_path):
    result = _configuration_in_fresh_process(
        tmp_path,
        "DOBBY_CITY=Lucknow\n",
        {"OPENAI_API_KEY": "inherited-test-credential", "OPENAI_MODEL": "custom-model"},
        "inherited-test-credential",
    )
    assert result["key_matches_expected"]
    assert result["model"] == "custom-model"
    assert result["source"] == "process environment"
    assert result["ignored"] == []


def test_empty_project_key_never_uses_unrelated_inherited_key(tmp_path):
    result = _configuration_in_fresh_process(
        tmp_path, "OPENAI_API_KEY=\n", {"OPENAI_API_KEY": "unrelated-test-credential"}, ""
    )
    assert result["key_matches_expected"] and result["sdk_environment_matches"]
    assert result["source"] == "env file"


def test_utf8_bom_env_file_is_read_correctly(tmp_path):
    result = _configuration_in_fresh_process(
        tmp_path, "OPENAI_API_KEY=bom-test-credential\n", {}, "bom-test-credential", bom=True
    )
    assert result["key_matches_expected"]
    assert result["source"] == "env file"


def test_non_ai_settings_keep_environment_precedence(tmp_path):
    result = _configuration_in_fresh_process(
        tmp_path, "DOBBY_CITY=Lucknow\n", {"DOBBY_CITY": "Delhi"}, ""
    )
    assert result["city"] == "Delhi"


def test_absent_env_file_retains_environment_only_configuration(tmp_path):
    result = _configuration_in_fresh_process(
        tmp_path,
        None,
        {"OPENAI_API_KEY": "deployment-test-credential"},
        "deployment-test-credential",
    )
    assert result["key_matches_expected"]
    assert result["source"] == "process environment"


def test_paths_are_independent_of_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DOBBY_TEST_PATH", "relative/notes")
    assert config._path("DOBBY_TEST_PATH", "ignored") == config.BASE_DIR / "relative/notes"


@pytest.mark.parametrize("factory", [gemini.get_gemini_client, gemini.get_chat_model])
def test_missing_api_key_fails_only_at_client_boundary(factory, monkeypatch):
    monkeypatch.setattr(config, "GEMINI_API_KEY", "")
    factory.cache_clear()
    with pytest.raises(RuntimeError, match="Set GEMINI_API_KEY"):
        factory()


def test_chat_client_is_cached_and_uses_central_settings(monkeypatch):
    from unittest.mock import Mock

    import langchain_google_genai

    constructor = Mock()
    monkeypatch.setattr(config, "GEMINI_API_KEY", "test-placeholder")
    monkeypatch.setattr(config, "GEMINI_MODEL", "test-model")
    monkeypatch.setattr(langchain_google_genai, "ChatGoogleGenerativeAI", constructor)
    gemini.get_chat_model.cache_clear()
    try:
        assert gemini.get_chat_model() is gemini.get_chat_model()
        constructor.assert_called_once_with(
            model="test-model",
            google_api_key="test-placeholder",
            max_output_tokens=config.AI_MAX_TOKENS,
        )
    finally:
        gemini.get_chat_model.cache_clear()
