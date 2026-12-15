"""Environment-backed settings. Importing settings never creates API clients."""

import os
import sys
from pathlib import Path

from dotenv import dotenv_values, load_dotenv

BASE_DIR = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parents[1]
)
ENV_FILE = Path(os.getenv("DOBBY_ENV_FILE") or str(BASE_DIR / ".env")).expanduser().resolve()
_env_file_values = dotenv_values(ENV_FILE, encoding="utf-8-sig")
_AI_SETTINGS = (
    "AI_PROVIDER",
    "OPENAI_API_KEY",
    "OPENAI_MODEL",
    "GEMINI_API_KEY",
    "GEMINI_MODEL",
    "ANTHROPIC_API_KEY",
    "CLAUDE_API_KEY",
    "CLAUDE_MODEL",
    "AI_MAX_TOKENS",
)
# An editor/terminal may inherit credentials from an unrelated project. Keep
# this project's explicit AI settings authoritative, including empty keys.
# Store only conflicting variable names for diagnostics, never secret values.
IGNORED_AI_ENV_OVERRIDES = tuple(
    name
    for name in _AI_SETTINGS
    if name in os.environ
    and _env_file_values.get(name) is not None
    and os.environ[name] != _env_file_values[name]
)
load_dotenv(ENV_FILE, encoding="utf-8-sig")
for _name in _AI_SETTINGS:
    if _env_file_values.get(_name) is not None:
        os.environ[_name] = _env_file_values[_name]


def _ai_setting(name: str, default: str = "") -> str:
    value = _env_file_values.get(name)
    return value if value is not None else os.getenv(name, default)


def ai_setting_source(name: str) -> str:
    """Describe a setting's origin without exposing its value."""
    if _env_file_values.get(name) is not None:
        return "env file"
    return "process environment" if name in os.environ else "default"


def _path(name: str, default: Path | str) -> Path:
    value = Path(os.path.expandvars(os.getenv(name, str(default)))).expanduser()
    return value if value.is_absolute() else BASE_DIR / value


AI_PROVIDER = (_ai_setting("AI_PROVIDER") or "openai").strip().lower()
OPENAI_API_KEY = _ai_setting("OPENAI_API_KEY")
OPENAI_MODEL = _ai_setting("OPENAI_MODEL") or "gpt-4o-mini"
GEMINI_API_KEY = _ai_setting("GEMINI_API_KEY")
# Preserve the existing model selection; deployments can override it in .env.
GEMINI_MODEL = _ai_setting("GEMINI_MODEL") or "gemini-3.6-flash"
ANTHROPIC_API_KEY = _ai_setting("ANTHROPIC_API_KEY") or _ai_setting("CLAUDE_API_KEY")
CLAUDE_MODEL = _ai_setting("CLAUDE_MODEL") or "claude-haiku-4-5-20251001"
# Bound each model response during testing; increase for longer answers if needed.
AI_MAX_TOKENS = int(_ai_setting("AI_MAX_TOKENS") or "1024")


def ai_configuration_summary() -> str:
    """Safe startup diagnostics for the actual model and credential source."""
    selected = {
        "openai": (OPENAI_MODEL, "OPENAI_API_KEY"),
        "gemini": (GEMINI_MODEL, "GEMINI_API_KEY"),
        "claude": (CLAUDE_MODEL, "ANTHROPIC_API_KEY"),
        "anthropic": (CLAUDE_MODEL, "ANTHROPIC_API_KEY"),
    }.get(AI_PROVIDER)
    if not selected:
        return "Invalid AI_PROVIDER. Choose openai, gemini, or claude."
    model, key_name = selected
    if key_name == "ANTHROPIC_API_KEY" and not _ai_setting(key_name):
        key_name = "CLAUDE_API_KEY"
    summary = (
        f"Provider: {AI_PROVIDER} | Model: {model} | Key source: {ai_setting_source(key_name)}"
    )
    summary += f"\n[DOBBY CONFIG] Env file: {ENV_FILE}"
    if IGNORED_AI_ENV_OVERRIDES:
        summary += "\n[DOBBY CONFIG] Ignoring inherited overrides: " + ", ".join(
            IGNORED_AI_ENV_OVERRIDES
        )
    return summary


_default_data = (
    BASE_DIR / "data"
    if (BASE_DIR / "pyproject.toml").exists()
    else Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "Dobby"
)
DATA_DIR = _path("DOBBY_DATA_DIR", _default_data)
TODO_FILE = DATA_DIR / "todo.json"
MEMORY_FILE = DATA_DIR / "user_memory.json"
WORKFLOWS_FILE = DATA_DIR / "workflows.json"

DESKTOP_PATH = _path("DOBBY_DESKTOP_PATH", Path.home() / "Desktop")
CHROME_PATH = _path("CHROME_PATH", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
BRAVE_PATH = _path(
    "BRAVE_PATH", r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
)
_local_code = (
    Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "Programs/Microsoft VS Code/Code.exe"
)
_legacy_code = DESKTOP_PATH / "VS Code/Code.exe"
VS_CODE_PATH = _path("VS_CODE_PATH", _legacy_code if _legacy_code.exists() else _local_code)
TESSERACT_PATH = str(_path("TESSERACT_PATH", r"C:\Program Files\Tesseract-OCR\tesseract.exe"))
SCREENSHOTS_FOLDER = _path("DOBBY_SCREENSHOTS_DIR", DESKTOP_PATH / "Screenshots")
NOTES_FOLDER = _path("DOBBY_NOTES_DIR", DESKTOP_PATH / "Notes")
PERSONAL_INFO_FILE = DESKTOP_PATH / "personal_info.json"

LISTEN_TIMEOUT = 5
PHRASE_TIME_LIMIT = 5
WINDOW_MENU_DELAY = 0.2
APPLICATION_LAUNCH_DELAY = 3
AUTO_SLEEP_SECONDS = 60 * 60
DEFAULT_CITY = os.getenv("DOBBY_CITY", "Lucknow")
NEWS_RSS_URL = os.getenv(
    "DOBBY_NEWS_RSS_URL", "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
)
CUSTOM_WORDS = {
    "chat g p t": "chatgpt",
    "chat gpt": "chatgpt",
    "open a i": "openai",
    "vs code": "vscode",
    "v s code": "vscode",
    "code forces": "codeforces",
    "code force": "codeforces",
}
