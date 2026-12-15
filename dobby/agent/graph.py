"""Graph assembly and the public single-turn interface."""

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from langgraph.graph.state import CompiledStateGraph

from dobby.agent.executor import ParallelToolNode
from dobby.agent.nodes import error_handler_node, human_approval_node, supervisor_node
from dobby.agent.routing import _after_approval, _after_error, _after_tools, _has_tool_calls
from dobby.agent.state import AgentState
from dobby.integrations.llm import response_text
from dobby.tools import ALL_TOOLS


def build_graph() -> CompiledStateGraph:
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


def run_agent_turn(graph, user_input: str, thread_id: str = "dobby-main") -> str:
    """Execute a single conversational turn through the agent graph.

    Args:
        graph: The compiled LangGraph agent.
        user_input: The user's voice command text.
        thread_id: Conversation thread ID for memory persistence.

    Returns:
        The agent's text response to speak back.
    """
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 64}

    input_state = {
        "messages": [HumanMessage(content=user_input)],
        "user_input": user_input,
        "response": "",
        "needs_confirmation": False,
        "pending_tool_call": None,
        "cancelled_tool_ids": [],
        "error_count": 0,
        "plan": "",
        "tool_rounds": 0,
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
                return response_text(last_msg)

    return ""
