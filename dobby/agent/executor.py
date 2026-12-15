"""Tool execution with ordered results and isolated errors."""

from concurrent.futures import ThreadPoolExecutor, as_completed

from langchain_core.messages import ToolMessage

from dobby.agent.state import AgentState
from dobby.audio.speech import capture_tool_output
from dobby.runtime import runtime

# Only independent read operations may share a batch. Desktop focus and writes
# must remain ordered, e.g. open an app before typing or changing its window.
PARALLEL_READ_TOOLS = {
    "calculate",
    "get_battery_level",
    "get_cpu_usage",
    "get_memory_usage",
    "get_disk_usage",
    "get_network_usage",
    "tell_time",
    "tell_date",
    "recall_memory",
    "list_all_memories",
    "search_notes",
    "find_recent_notes",
    "get_notes_summary",
    "search_todos",
    "read_tasks",
    "list_workflows",
}


class ParallelToolNode:
    """Custom tool executor that runs independent tool calls concurrently.

    When the LLM returns multiple tool calls in a single response,
    this node executes them in parallel threads for faster response.
    Every requested call produces exactly one result, including cancellations.
    """

    def __init__(self, tools: list):
        self.tool_map = {t.name: t for t in tools}

    def __call__(self, state: AgentState) -> dict:
        """Execute all pending tool calls, in parallel when possible."""
        last_message = state["messages"][-1]

        if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
            return {}

        cancelled = set(state.get("cancelled_tool_ids", []))
        tool_calls = [tc for tc in last_message.tool_calls if tc["id"] not in cancelled]
        results = []

        if len(tool_calls) == 1:
            # Single tool — run directly.
            result = self._execute_single(tool_calls[0])
            results.append(result)
        elif tool_calls:
            if all(tc["name"] in PARALLEL_READ_TOOLS for tc in tool_calls):
                results = self._execute_parallel(tool_calls)
            else:
                results = [self._execute_single(tc) for tc in tool_calls]

        by_id = {result.tool_call_id: result for result in results}
        for tc in last_message.tool_calls:
            if tc["id"] in cancelled:
                by_id[tc["id"]] = ToolMessage(
                    content=f"Action '{tc['name']}' was CANCELLED by the user. Do not re-attempt.",
                    tool_call_id=tc["id"],
                )
        return {
            "messages": [by_id[tc["id"]] for tc in last_message.tool_calls],
            "cancelled_tool_ids": [],
        }

    def _execute_single(self, tool_call: dict) -> ToolMessage:
        """Execute a single tool call."""
        tool_name = tool_call["name"]
        tool_args = tool_call.get("args", {})
        tool_id = tool_call["id"]

        if runtime.cancel_event.is_set() or runtime.stop_event.is_set():
            return ToolMessage(content="CANCELLED by the user. Do not retry.", tool_call_id=tool_id)
        if runtime.ui_callback and tool_name in {"take_note", "set_reminder", "write_on_notepad"}:
            return ToolMessage(
                content="Error: This tool requires an interactive microphone session. "
                "In desktop chat, use save_note or schedule_reminder with the user's text, "
                "or provide the draft in your response.",
                tool_call_id=tool_id,
            )

        tool = self.tool_map.get(tool_name)
        if not tool:
            return ToolMessage(
                content=f"Error: Tool '{tool_name}' not found.",
                tool_call_id=tool_id,
            )

        try:
            runtime.emit("TOOL_START", tool_name.replace("_", " "))
            with capture_tool_output() as spoken:
                result = tool.invoke(tool_args)
            # Legacy adapters often return only "Reported ...". The spoken
            # result contains the facts the assistant needs to answer accurately.
            content = "\n".join(spoken) if spoken else str(result)
            runtime.emit("TOOL_DONE", tool_name.replace("_", " "))
            return ToolMessage(content=content, tool_call_id=tool_id)
        except Exception as e:
            error_msg = f"Tool '{tool_name}' failed: {str(e)}"
            print(f"[TOOL ERROR] {error_msg}")
            runtime.emit("TOOL_ERROR", error_msg)
            return ToolMessage(content=error_msg, tool_call_id=tool_id)

    def _execute_parallel(self, tool_calls: list[dict]) -> list[ToolMessage]:
        """Execute multiple tool calls in parallel threads."""
        results = [None] * len(tool_calls)

        # Do not replay the whole batch after a partial failure: completed
        # actions may have side effects that cannot safely be repeated.
        with ThreadPoolExecutor(max_workers=min(len(tool_calls), 4)) as executor:
            future_to_idx = {}
            for idx, tc in enumerate(tool_calls):
                try:
                    future_to_idx[executor.submit(self._execute_single, tc)] = idx
                except Exception as exc:
                    results[idx] = ToolMessage(content=f"Error: {exc}", tool_call_id=tc["id"])
            for future in as_completed(future_to_idx):
                idx = future_to_idx[future]
                try:
                    results[idx] = future.result()
                except Exception as exc:
                    results[idx] = ToolMessage(
                        content=f"Error: {exc}", tool_call_id=tool_calls[idx]["id"]
                    )

        return results
