"""
Sensitive tool definitions for Human-in-the-Loop gating.

Any tool whose name appears in SENSITIVE_TOOLS will cause the agent
to pause and ask the user for voice confirmation before executing.
"""

# Tool names that require explicit human approval before execution.
SENSITIVE_TOOLS: set[str] = {
    "system_shutdown",
    "system_sleep",
    "close_all_apps",
    "empty_recycle_bin",
    "lock_pc",
    "close_current_window",
    "toggle_wifi_on",
    "toggle_wifi_off",
}
