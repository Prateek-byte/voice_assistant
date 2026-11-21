"""
LangGraph Agent Graph for Dobby Voice Assistant.

Builds a stateful graph with advanced agentic capabilities:
  1. SUPERVISOR node — LLM (Gemini) with tool-calling for intent understanding
  2. TOOL EXECUTOR node — Runs tools (with parallel execution support)
  3. HUMAN APPROVAL node — Intercepts sensitive actions for voice confirmation
  4. ERROR HANDLER node — Catches tool failures, retries with alternatives
  5. CONTEXT SUMMARIZER — Auto-compresses long conversations
  6. LONG-TERM MEMORY — User preferences injected into system prompt
  7. AUTONOMOUS PLANNER — Announces multi-step plans before executing
  8. Conversation memory via LangGraph's MemorySaver checkpointer
"""

from __future__ import annotations

import sys
import os
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

# Ensure project root is on the path for module imports.
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from config import GEMINI_API_KEY
from agents.state import AgentState
from agents.tools import ALL_TOOLS
from agents.sensitive import SENSITIVE_TOOLS

# Maximum consecutive tool errors before giving up.
MAX_ERROR_RETRIES = 2


# =====================================================================
#  SYSTEM PROMPT (Enhanced with planner + memory instructions)
# =====================================================================

BASE_SYSTEM_PROMPT = """You are Dobby, a friendly and capable desktop voice assistant created by Prateek Mishra. You are a Python-based assistant that helps automate PC tasks.

CORE BEHAVIOR:
- You receive voice commands from the user and execute them using your tools.
- You can call multiple tools in sequence to fulfill complex requests.
- Always be helpful, concise, and conversational in your responses.
- If the user asks something conversational (e.g., "how are you?", "tell me about quantum physics"), respond directly without using tools.
- If the user greets you (e.g., "good morning"), use the daily_briefing tool.

AUTONOMOUS TASK PLANNING:
- For complex multi-step requests, first THINK about what steps are needed.
- Announce your plan briefly (e.g., "I'll open Chrome, then set up VS Code, then split the screen.") before executing.
- Then execute each step by calling the appropriate tools.
- If a step fails, try an alternative approach before giving up.

TOOL USAGE:
- You have access to many tools that control the user's Windows PC.
- Choose the right tool(s) based on the user's INTENT, not exact keywords.
- For example: "Can you pull up Chrome?" → use open_chrome tool.
- For multi-step requests like "Take a screenshot and tell me the time", call both tools.
- If no tool matches the request, respond conversationally using your knowledge.

MEMORY:
- You have tools to REMEMBER things about the user (save_memory) and RECALL them (recall_memory).
- When the user says "remember that...", "my favorite X is Y", or similar, use save_memory.
- When you need user preferences, use recall_memory.
- When the user asks "do you remember...", use recall_memory.

VISION:
- You can see the user's screen using analyze_screen and read_screen_text tools.
- Use these when asked "what's on my screen?", "read the error", "what app is open?".

WORKFLOWS:
- Users can create reusable workflow macros with create_workflow.
- When they say "run [workflow name]", use run_workflow, then execute each returned step.

NOTES:
- You can search through saved notes with search_notes and find_recent_notes.
- Use these when asked "what did I note about...", "find my notes from last week".

ERROR HANDLING:
- If a tool fails, try an alternative approach.
- For example, if open_chrome fails, try smart_launch_app with "Chrome".
- If you've tried multiple approaches and still failed, apologize gracefully.

CRITICAL DECISIONS & HUMAN CONFIRMATION (HITL):
- Critical, destructive, or system-altering actions (e.g., shutting down or sleeping the PC, locking the workstation, closing windows or apps, emptying the recycle bin, wiping to-do tasks, deleting workflows, forgetting memories, turning off Wi-Fi, or changing wallpaper) are protected by a Human-in-the-Loop approval gate.
- When the user asks for any of these actions, call the corresponding tool directly — the system will automatically pause and ask the user for permission before executing it.
- If the user denies permission, the action is safely cancelled. Acknowledge the cancellation respectfully and never try to force or bypass the cancelled action.

IDENTITY:
- Your name is Dobby.
- You were created by Prateek Mishra, a Computer Science Engineer and AI/ML enthusiast.
- You are a Python-based desktop assistant.
"""


def _build_system_prompt() -> str:
    """Build the complete system prompt with user memory context injected."""
    prompt = BASE_SYSTEM_PROMPT

    # Inject long-term memory context.
    try:
        from agents.long_term_memory import user_memory
        memory_context = user_memory.get_context_string()
        if memory_context:
            prompt += f"\n\n{memory_context}\n"
    except Exception:
        pass  # Memory not available, no problem.

    return prompt


# =====================================================================
#  LLM SETUP
# =====================================================================

def _create_llm() -> ChatGoogleGenerativeAI:
    """Create the Gemini LLM instance with tool-calling enabled."""
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.6-flash",
        google_api_key=GEMINI_API_KEY,
        convert_system_message_to_human=True,
    )
    return llm.bind_tools(ALL_TOOLS)


# =====================================================================
#  PARALLEL TOOL EXECUTOR
# =====================================================================

class ParallelToolNode:
    """Custom tool executor that runs independent tool calls concurrently.

    When the LLM returns multiple tool calls in a single response,
    this node executes them in parallel threads for faster response.
    Falls back to sequential execution if threading fails.
    """

    def __init__(self, tools: list):
        self.tool_map = {t.name: t for t in tools}

    def __call__(self, state: AgentState) -> dict:
        """Execute all pending tool calls, in parallel when possible."""
        last_message = state["messages"][-1]

        if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
            return {}

        tool_calls = last_message.tool_calls
        results = []

        if len(tool_calls) == 1:
            # Single tool — run directly.
            result = self._execute_single(tool_calls[0])
            results.append(result)
        else:
            # Multiple tools — run in parallel.
            results = self._execute_parallel(tool_calls)

        return {"messages": results}

    def _execute_single(self, tool_call: dict) -> ToolMessage:
        """Execute a single tool call."""
        tool_name = tool_call["name"]
        tool_args = tool_call.get("args", {})
        tool_id = tool_call["id"]

        tool = self.tool_map.get(tool_name)
        if not tool:
            return ToolMessage(
                content=f"Error: Tool '{tool_name}' not found.",
                tool_call_id=tool_id,
            )

        try:
            result = tool.invoke(tool_args)
            return ToolMessage(content=str(result), tool_call_id=tool_id)
        except Exception as e:
            error_msg = f"Tool '{tool_name}' failed: {str(e)}"
            print(f"[TOOL ERROR] {error_msg}")
            return ToolMessage(content=error_msg, tool_call_id=tool_id)

    def _execute_parallel(self, tool_calls: list[dict]) -> list[ToolMessage]:
        """Execute multiple tool calls in parallel threads."""
        results = [None] * len(tool_calls)

        try:
            with ThreadPoolExecutor(max_workers=min(len(tool_calls), 4)) as executor:
                future_to_idx = {
                    executor.submit(self._execute_single, tc): i
                    for i, tc in enumerate(tool_calls)
                }
                for future in as_completed(future_to_idx):
                    idx = future_to_idx[future]
                    try:
                        results[idx] = future.result()
                    except Exception as e:
                        results[idx] = ToolMessage(
                            content=f"Parallel execution error: {e}",
                            tool_call_id=tool_calls[idx]["id"],
                        )
        except Exception:
            # Fallback to sequential.
            results = [self._execute_single(tc) for tc in tool_calls]

        return results


# =====================================================================
#  GRAPH NODES
# =====================================================================

def supervisor_node(state: AgentState) -> dict:
    """The brain of the agent — uses the LLM to decide what to do.

    Enhanced with:
      - Long-term memory injection into system prompt
      - Context summarization for long conversations
      - Error-aware re-planning (knows about previous failures)
    """
    llm = _create_llm()

    messages = list(state["messages"])

    # Summarize if conversation is getting too long.
    try:
        from agents.summarizer import summarize_messages
        messages = summarize_messages(messages)
    except Exception:
        pass  # Summarizer failed, use full history.

    # Build dynamic system prompt with user memory.
    system_prompt = _build_system_prompt()

    # Inject/update system prompt.
    if messages and isinstance(messages[0], SystemMessage):
        messages[0] = SystemMessage(content=system_prompt)
    else:
        messages.insert(0, SystemMessage(content=system_prompt))

    # Retry with exponential backoff on rate-limit errors.
    import time as _time
    for _attempt in range(3):
        try:
            response = llm.invoke(messages)
            return {"messages": [response]}
        except Exception as _exc:
            if "429" in str(_exc) or "RESOURCE_EXHAUSTED" in str(_exc):
                wait = 5 * (_attempt + 1)
                print(f"[DOBBY] Rate limited — retrying in {wait}s (attempt {_attempt + 1}/3)…")
                _time.sleep(wait)
            else:
                raise
    # Final attempt — let any error propagate.
    response = llm.invoke(messages)
    return {"messages": [response]}


def error_handler_node(state: AgentState) -> dict:
    """Handles tool execution errors by feeding them back to the supervisor.

    Checks the last tool messages for errors. If found, increments the
    error counter and lets the supervisor know so it can try an alternative.
    """
    messages = state["messages"]
    error_count = state.get("error_count", 0)

    # Check recent ToolMessages for errors.
    errors_found = []
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage):
            if "failed:" in msg.content or "Error:" in msg.content:
                errors_found.append(msg.content)
        elif isinstance(msg, AIMessage):
            break  # Stop at the last AI message.

    if errors_found and error_count < MAX_ERROR_RETRIES:
        # Add a hint message for the supervisor.
        error_summary = "; ".join(errors_found[:2])
        hint = AIMessage(
            content=f"A tool failed: {error_summary}. "
                    f"Let me try an alternative approach. (Retry {error_count + 1}/{MAX_ERROR_RETRIES})"
        )
        return {
            "messages": [hint],
            "error_count": error_count + 1,
        }

    # No errors or max retries exceeded — reset counter.
    return {"error_count": 0}


def human_approval_node(state: AgentState) -> dict:
    """Intercepts critical/sensitive tool calls and asks the user for confirmation.

    Supports Voice, GUI buttons, GUI text entry, and Terminal confirmation.
    If confirmed, the tool call proceeds to tool_executor.
    If denied or timed out, the sensitive action is cancelled.
    """
    from agents.sensitive import SENSITIVE_TOOLS, format_critical_decision, request_human_permission
    from common import speak

    last_message = state["messages"][-1]
    if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
        return {"needs_confirmation": False, "pending_tool_call": None}

    # Find the sensitive tool call(s).
    sensitive_calls = [
        tc for tc in last_message.tool_calls
        if tc["name"] in SENSITIVE_TOOLS
    ]
    safe_calls = [
        tc for tc in last_message.tool_calls
        if tc["name"] not in SENSITIVE_TOOLS
    ]

    if not sensitive_calls:
        return {"needs_confirmation": False, "pending_tool_call": None}

    # Format human-readable descriptions of all pending critical decisions
    descriptions = [
        format_critical_decision(tc["name"], tc.get("args"))
        for tc in sensitive_calls
    ]
    action_text = ", and ".join(descriptions)

    # Ask the user for permission across Voice, GUI, and Console
    is_approved = request_human_permission(action_text)

    if is_approved:
        speak("Permission granted. Proceeding with execution.")
        return {
            "needs_confirmation": False,
            "pending_tool_call": None,
        }
    else:
        speak("Action cancelled. Permission was not granted.")

        # Remove the sensitive tool calls by creating cancellation ToolMessages.
        cancel_messages = []
        for tc in sensitive_calls:
            desc = format_critical_decision(tc["name"], tc.get("args"))
            cancel_messages.append(
                ToolMessage(
                    content=f"Action '{tc['name']}' ({desc}) was CANCELLED by the user. Do not re-attempt.",
                    tool_call_id=tc["id"],
                )
            )

        if safe_calls:
            # Reissue an AIMessage with only the non-sensitive calls
            new_ai_msg = AIMessage(
                content=last_message.content,
                tool_calls=safe_calls,
            )
            return {
                "messages": cancel_messages + [new_ai_msg],
                "needs_confirmation": False,
                "pending_tool_call": None,
            }
        else:
            cancel_summary = f"Action cancelled: permission was not granted to {action_text}."
            cancel_messages.append(
                AIMessage(content=cancel_summary)
            )
            return {
                "messages": cancel_messages,
                "needs_confirmation": False,
                "pending_tool_call": None,
                "response": cancel_summary,
            }


# =====================================================================
#  ROUTING LOGIC
# =====================================================================

def _has_tool_calls(state: AgentState) -> str:
    """Route after the supervisor: does the LLM want to call tools?"""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        # Check if any are sensitive.
        tool_names = {tc["name"] for tc in last_message.tool_calls}
        if tool_names & SENSITIVE_TOOLS:
            return "needs_approval"
        return "call_tools"
    return "done"


def _after_approval(state: AgentState) -> str:
    """Route after human approval: should we still call tools?"""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "call_tools"
    return "done"


def _after_tools(state: AgentState) -> str:
    """After tool execution, check for errors then route to supervisor."""
    messages = state["messages"]

    # Check if any tool messages indicate errors.
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage):
            if "failed:" in msg.content or "Error:" in msg.content:
                return "handle_error"
        elif isinstance(msg, AIMessage):
            break

    return "supervisor"


def _after_error(state: AgentState) -> str:
    """After error handling, route back to supervisor for retry or end."""
    error_count = state.get("error_count", 0)
    if error_count > 0 and error_count <= MAX_ERROR_RETRIES:
        return "supervisor"  # Try again.
    return "done"  # Max retries exceeded.


# =====================================================================
#  BUILD THE GRAPH
# =====================================================================

def build_graph() -> StateGraph:
    """Construct and compile the enhanced Dobby agent graph.

    Graph structure:
        supervisor ──→ (sensitive tools) ──→ human_approval ──→ tool_executor ──→ error_check
        supervisor ──→ (normal tools)   ──→ tool_executor ──→ error_check
        supervisor ──→ (no tools)       ──→ END
        error_check ──→ (error found)   ──→ error_handler ──→ supervisor (retry)
        error_check ──→ (no error)      ──→ supervisor (continue)
        error_handler ──→ (max retries) ──→ END
    """
    # Create the parallel tool executor.
    tool_node = ParallelToolNode(ALL_TOOLS)

    # Build the state graph.
    graph = StateGraph(AgentState)

    # Add nodes.
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("human_approval", human_approval_node)
    graph.add_node("tool_executor", tool_node)
    graph.add_node("error_handler", error_handler_node)

    # Set the entry point.
    graph.set_entry_point("supervisor")

    # Conditional edges from supervisor.
    graph.add_conditional_edges(
        "supervisor",
        _has_tool_calls,
        {
            "call_tools": "tool_executor",
            "needs_approval": "human_approval",
            "done": END,
        },
    )

    # After human approval, route to tools or end.
    graph.add_conditional_edges(
        "human_approval",
        _after_approval,
        {
            "call_tools": "tool_executor",
            "done": END,
        },
    )

    # After tool execution, check for errors.
    graph.add_conditional_edges(
        "tool_executor",
        _after_tools,
        {
            "handle_error": "error_handler",
            "supervisor": "supervisor",
        },
    )

    # After error handling, retry or end.
    graph.add_conditional_edges(
        "error_handler",
        _after_error,
        {
            "supervisor": "supervisor",
            "done": END,
        },
    )

    # Compile with memory checkpointer for conversation persistence.
    memory = MemorySaver()
    compiled = graph.compile(checkpointer=memory)

    return compiled


# =====================================================================
#  CONVENIENCE — Run a single turn
# =====================================================================

def run_agent_turn(graph, user_input: str, thread_id: str = "dobby-main") -> str:
    """Execute a single conversational turn through the agent graph.

    Args:
        graph: The compiled LangGraph agent.
        user_input: The user's voice command text.
        thread_id: Conversation thread ID for memory persistence.

    Returns:
        The agent's text response to speak back.
    """
    config = {"configurable": {"thread_id": thread_id}}

    input_state = {
        "messages": [HumanMessage(content=user_input)],
        "user_input": user_input,
        "response": "",
        "needs_confirmation": False,
        "pending_tool_call": None,
        "error_count": 0,
        "plan": "",
    }

    # Stream through the graph, collecting all state updates.
    final_state = None
    for state_update in graph.stream(input_state, config=config):
        final_state = state_update

    # Extract the final response from the last AI message.
    if final_state:
        # Get the current full state from the checkpoint.
        full_state = graph.get_state(config)
        messages = full_state.values.get("messages", [])
        if messages:
            last_msg = messages[-1]
            if isinstance(last_msg, AIMessage) and last_msg.content:
                return last_msg.content

    return ""
