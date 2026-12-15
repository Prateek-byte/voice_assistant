> Historical design notes from before the package reorganization. Some claims describe intended behavior; paths and examples are obsolete. See ../architecture.md for the current design.

# Project Dobby: Next-Generation Agentic AI Desktop Voice Assistant

## 1. Introduction: The Paradigm Shift

### 1.1 What Was Dobby Before?
Historically, Project Dobby operated as a **deterministic, rule-based voice assistant**. It relied on static `if-else` branching (e.g., `elif "search for" in command:`) within a massive control loop inside a single `dobby.py` file. While functional, this approach had critical limitations:

- **Rigid Intent Matching**: The user had to say the *exact* trigger phrase. "Open Chrome" worked, but "Can you pull up Chrome?" or "Launch my browser" would fail silently.
- **No Multi-Step Commands**: A request like "Take a screenshot and tell me the time" required the user to issue two separate commands. The system could not compose actions.
- **No Error Recovery**: If a file path was wrong or a network request failed, the assistant would crash or print a raw stack trace with no fallback strategy.
- **No Memory**: Every session was stateless. Dobby forgot everything the moment the program restarted.
- **No Conversational Ability**: Dobby could only execute commands. It could not hold a conversation, answer general knowledge questions, or respond to small talk.

### 1.2 What Is Dobby Now?
In this major upgrade, Dobby has been fundamentally transformed into an **Agentic AI System** using **LangChain** and **LangGraph**. The core insight is simple but powerful:

> Instead of the developer writing rules for every command, we hand the user's raw voice text to a Large Language Model (Gemini) and let it decide which Python functions (Tools) to call.

Dobby no longer looks for hardcoded trigger words. Instead, it relies on an LLM — acting as its "Brain" — to comprehend the user's intent autonomously, reason about the steps required, and dynamically invoke modular Python functions to achieve the desired outcome. Furthermore, the system has transitioned from a blocking terminal script into a responsive, multi-threaded Desktop GUI.

---

## 2. Core Technologies Used

Understanding the technology stack is crucial for grasping how the agent operates autonomously.

| Technology | Purpose | Why This Choice? |
|---|---|---|
| **LangGraph** | Builds the stateful, multi-node agent graph (state machine) | Allows explicit control flow with cycles, conditional edges, and human-in-the-loop gates — unlike simple LangChain chains which are linear. |
| **LangChain** | Provides `@tool` decorators, message types (`HumanMessage`, `AIMessage`, `ToolMessage`), and the `ChatGoogleGenerativeAI` wrapper | Industry-standard abstraction layer for LLM tool-calling. |
| **Google Gemini (3.6 Flash)** | The core reasoning/LLM engine | Chosen for blazing fast inference speed, massive context window, native function-calling support, and multimodal vision capabilities (image understanding). |
| **CustomTkinter** | Modern, dark-mode-native GUI library | Built on top of Tkinter but provides a sleek, modern look without requiring web technologies (Electron, React). |
| **Python `threading` + `queue.Queue`** | Decouples GUI main loop from blocking voice I/O | Essential because Tkinter's `mainloop()` blocks the thread. Without threading, the GUI would freeze during microphone listening or LLM network calls. |
| **SpeechRecognition** | Captures microphone audio and converts it to text via Google's Speech-to-Text API | Widely supported, easy to configure. Uses `sr.Recognizer` with `recognize_google()`. |
| **pyttsx3** | Offline Text-to-Speech (TTS) engine | Runs entirely locally — no internet needed for speaking. Uses Windows SAPI5 voices. |
| **PyAutoGUI** | Desktop automation (mouse/keyboard simulation) | Used for volume/brightness keys, window management (Alt+Tab, Win+Left), and drawing in MS Paint. |
| **psutil** | System resource monitoring | Provides battery level, CPU usage, RAM usage, disk usage, and network I/O counters. |
| **pycaw** | Windows audio API access | Fine-grained volume control — set volume to an exact percentage (unlike PyAutoGUI's step-based volume keys). |
| **feedparser** | RSS feed parsing | Used to fetch top news headlines from Google News RSS for the daily briefing. |
| **requests** | HTTP client | Used for weather (wttr.in), dictionary API, random facts API, and World Time API. |

---

## 3. Project File Structure

Understanding how files are organized is essential for navigating the codebase during an interview.

```
voice_assistant/
├── .env                      # API keys (never committed to Git)
├── .gitignore                # Excludes .env, __pycache__, build artifacts
├── config.py                 # Centralized configuration (paths, keys, constants)
├── common.py                 # Shared utilities: speak(), listen_command(), UI callbacks
├── memory.py                 # Short-term session memory (singleton DobbyMemory)
├── dobby.py                  # Main loop: wake word → command processing → agent routing
├── gui.py                    # CustomTkinter GUI (chat window, sidebar, input box)
│
├── agents/                   # The agentic AI layer
│   ├── __init__.py
│   ├── state.py              # AgentState TypedDict definition
│   ├── graph.py              # LangGraph graph builder (nodes, edges, routing)
│   ├── tools.py              # 90+ @tool wrappers for LangChain
│   ├── sensitive.py          # Set of tool names requiring human approval
│   ├── long_term_memory.py   # Persistent user memory (JSON file)
│   ├── summarizer.py         # Context summarization for long conversations
│   ├── vision.py             # Screen capture + Gemini multimodal analysis
│   ├── workflows.py          # User-defined workflow macros (CRUD on JSON)
│   └── notes_rag.py          # RAG search over user's saved notes and to-do items
│
├── briefing.py               # Daily briefing (weather, news, tasks, time)
├── chatting.py               # Conversational chat mode with Gemini
├── run_system.py             # App launchers, camera, power management, media controls
├── system_core.py            # Screenshots, system info, notes, reminders, volume
├── creation.py               # Dictionary, translation, math, file search, notepad dictation
├── fun.py                    # VS Code automation, split-screen setup, window management
├── faltu.py                  # Wi-Fi toggle, wallpaper, PDF reader, Wikipedia
├── searching.py              # Google, YouTube, Chrome-based web searches
├── output.py                 # Brightness control, time/date, jokes/facts, system monitoring
├── todo.py                   # To-do list CRUD (JSON-backed)
│
├── todo.json                 # Persistent to-do list data
├── user_memory.json          # Persistent user preferences/facts
├── workflows.json            # Saved workflow macros (created at runtime)
└── requirements.txt          # pip dependencies
```

---

## 4. System Architecture: The LangGraph Engine

LangGraph allows us to define Dobby's execution flow as a highly controllable, stateful graph. Unlike a simple "prompt → response" chain, the graph supports **cycles** (the supervisor can call tools, check results, and decide to call more tools) and **conditional routing** (e.g., if a sensitive tool is detected, route to the human approval gate).

### 4.1 The Agent State (`agents/state.py`)

The state is a Python `TypedDict` that flows through every node and maintains the full context of the current interaction. Each field serves a specific purpose:

```python
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]  # Full conversation history
    user_input: str           # The raw transcribed voice command
    response: str             # The final text that should be spoken back
    needs_confirmation: bool  # Flag for sensitive tool interception
    pending_tool_call: dict | None  # Serialized tool-call dict awaiting approval
    error_count: int          # Consecutive tool errors (for retry logic, max 2)
    plan: str                 # Multi-step plan text for complex tasks
```

**Key Design Decision — `add_messages` Reducer**: The `messages` field uses LangGraph's `add_messages` annotation. This is a **reducer function** — when a node returns `{"messages": [new_msg]}`, the framework *appends* the new message to the existing list rather than replacing it. This is how conversation history accumulates automatically.

### 4.2 The Node Workflow

The graph consists of four specialized nodes, each handling a distinct part of the cognitive process:

```
┌─────────────────────────────────────────────────────────────────┐
│                        ENTRY POINT                             │
│                    User says something                         │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
               ┌───────────────────────┐
               │   SUPERVISOR NODE     │  ← LLM (Gemini) decides what to do
               │   (The Brain)         │
               └───────┬───────────────┘
                       │
          ┌────────────┼────────────────┐
          │            │                │
    No tools      Normal tools    Sensitive tools
    (chat only)        │                │
          │            │                ▼
          ▼            │    ┌───────────────────────┐
         END           │    │  HUMAN APPROVAL NODE  │  ← Voice confirmation
                       │    │  (The Gatekeeper)     │
                       │    └───────┬───────────────┘
                       │            │
                       │     Yes / No
                       │            │
                       ▼            ▼
               ┌───────────────────────┐
               │   TOOL EXECUTOR NODE  │  ← Runs Python functions (parallel)
               │   (The Hands)         │
               └───────┬───────────────┘
                       │
                 Error? │ No Error?
                       │
          ┌────────────┼────────────────┐
          │                             │
          ▼                             │
┌───────────────────────┐               │
│  ERROR HANDLER NODE   │               │
│  (The Immune System)  │               │
└───────┬───────────────┘               │
        │                               │
  Retry ≤ 2?                            │
        │                               │
        ▼                               ▼
   SUPERVISOR ◄─────────────────────────┘
   (loop back)
```

#### Node 1: Supervisor Node — `supervisor_node()` in `graph.py`

This is the brain. It:
1. Retrieves the current `AgentState` (which includes the full conversation history).
2. Calls `_build_system_prompt()` to construct a dynamic system prompt that includes:
   - The base identity and behavior instructions (95 lines of detailed prompt engineering).
   - The user's long-term memory facts (e.g., "User's favorite browser is Brave") — dynamically injected from `user_memory.json`.
3. Calls `summarize_messages()` to compress old conversation history if it exceeds 20 messages.
4. Invokes the Gemini LLM via `ChatGoogleGenerativeAI` with all tools bound (`llm.bind_tools(ALL_TOOLS)`).
5. The LLM returns either:
   - A plain text response (for conversational queries), or
   - A list of `tool_calls` — structured JSON specifying which tools to call and with what arguments.
6. **Rate Limit Retry**: If the Gemini API returns a `429 RESOURCE_EXHAUSTED` error, the node retries up to 3 times with exponential backoff (5s → 10s → 15s) before propagating the error.

#### Node 2: Human Approval Node — `human_approval_node()` in `graph.py`

When the supervisor wants to execute a tool from the `SENSITIVE_TOOLS` set (defined in `agents/sensitive.py`), routing bypasses the executor and comes here first. The sensitive tools encompass all destructive, irreversible, or high-impact decisions:

```python
SENSITIVE_TOOLS = {
    # System Power & Session Management
    "system_shutdown", "system_sleep", "lock_pc",
    # Window & Process Termination
    "close_all_apps", "close_current_window",
    # Irreversible Data Deletion & Permanent Loss
    "empty_recycle_bin", "clear_tasks", "delete_workflow", "forget_memory", "remove_task",
    # Network Disruption & System Settings
    "toggle_wifi_off", "toggle_wifi_on", "change_wallpaper",
}
```

The multi-modal approval flow (`request_human_permission`):
1. Formats a clear, human-readable action description with argument context (e.g., *"delete the workflow macro 'morning routine'"*, *"shut down your computer"*, or *"permanently empty the Windows Recycle Bin"*).
2. Dobby speaks: *"Permission required. I am about to {action}. Do you want me to proceed? Say or type yes or no."*
3. Emits `APPROVAL_REQUEST` event to the GUI, which immediately surfaces an amber banner with **[✓ Approve]** and **[✗ Deny]** buttons, while tagging the prompt in chat.
4. Listens simultaneously across **three channels**:
   - **Voice**: Microphone audio via `listen_command()`.
   - **GUI Interaction**: Clicking Approve/Deny buttons or typing "yes"/"no" in the GUI entry box.
   - **Terminal Console**: Terminal input if running in standalone CLI mode.
5. If confirmed ("yes", "confirm", "proceed", "approve") → speaks *"Permission granted. Proceeding with execution."* and passes control to the Tool Executor.
6. If denied ("no", "cancel", "deny") or timed out (12s) → speaks *"Action cancelled. Permission was not granted."* and generates **cancellation `ToolMessage`s** explaining that user permission was denied. If mixed with safe tools, the safe tools still execute; if all tools were cancelled, returns an AI cancellation message to prevent destructive execution.

#### Node 3: Parallel Tool Executor — `ParallelToolNode` class in `graph.py`

This is a custom implementation (not the built-in `ToolNode` from LangGraph) that adds **parallel execution**.

- **Single tool call**: Runs directly in the current thread.
- **Multiple tool calls**: Uses `concurrent.futures.ThreadPoolExecutor` (max 4 workers) to run all tools simultaneously in separate threads.
  - Example: If the user says *"Tell me the time and check my battery"*, the LLM emits two `tool_calls`: `tell_time` and `get_battery_level`. Instead of running them sequentially (2 + 2 = 4 seconds), they run in parallel (max 2 seconds).
- **Error Isolation**: If one thread fails, its individual `ToolMessage` captures the error while other threads complete normally.
- **Fallback**: If threading itself fails (e.g., `ThreadPoolExecutor` error), falls back to sequential execution.

**How tools are resolved**: The constructor builds a `tool_map = {t.name: t for t in tools}` dictionary. When the LLM returns `tool_calls`, each call's `name` field is looked up in this map to find the corresponding Python function.

#### Node 4: Error Handler Node — `error_handler_node()` in `graph.py`

After the Tool Executor runs, the graph checks if any `ToolMessage` content contains the strings `"failed:"` or `"Error:"`. If errors are found:

1. Increments `error_count` in the state.
2. If `error_count < MAX_ERROR_RETRIES` (which is 2), injects a hint `AIMessage`: *"A tool failed: [error details]. Let me try an alternative approach. (Retry 1/2)"*.
3. Routes back to the Supervisor, which reads the error hint and autonomously tries a different strategy.
   - Example: If `open_chrome()` fails because Chrome isn't installed, the Supervisor might try `smart_launch_app("Chrome")` instead.
4. If `error_count >= MAX_ERROR_RETRIES`, resets the counter and routes to `END`, where Dobby apologizes gracefully.

### 4.3 Routing Logic (Conditional Edges)

LangGraph uses **conditional edges** — Python functions that inspect the current state and return a string key indicating the next node.

| Source Node | Routing Function | Conditions → Destination |
|---|---|---|
| `supervisor` | `_has_tool_calls()` | Has tool calls + sensitive → `human_approval`; Has tool calls (safe) → `tool_executor`; No tool calls → `END` |
| `human_approval` | `_after_approval()` | Still has tool calls → `tool_executor`; No calls (cancelled) → `END` |
| `tool_executor` | `_after_tools()` | Error in ToolMessages → `error_handler`; No errors → `supervisor` (loop back for next action) |
| `error_handler` | `_after_error()` | `error_count` ≤ 2 → `supervisor` (retry); Otherwise → `END` |

**Why does `tool_executor` loop back to `supervisor`?** Because the LLM often needs to see the tool results before generating its final spoken response. For example, after `get_battery_level()` returns `"Your battery is at 73%"`, the Supervisor combines this with the conversation context to produce a natural reply.

### 4.4 Memory & Conversation Persistence

The graph is compiled with LangGraph's `MemorySaver` checkpointer:

```python
memory = MemorySaver()
compiled = graph.compile(checkpointer=memory)
```

Every call to `run_agent_turn()` passes `config={"configurable": {"thread_id": "dobby-main"}}`. This means:
- All messages from the conversation are stored in-memory under the thread ID.
- Subsequent commands from the same session automatically include the full conversation history.
- The LLM can reference earlier commands: *"Open the same folder as before"* works because it can see the prior `open_folder` call in history.

---

## 5. The 8 Advanced Agentic Capabilities (Detailed)

### Feature 1: Long-Term Persistent Memory (`agents/long_term_memory.py`)

**Problem**: Most LLMs forget everything once the context window is cleared or the app restarts. Even the `MemorySaver` checkpointer only persists within a single process — restarting the app wipes it.

**Solution**: A custom `UserMemoryStore` class backed by `user_memory.json` on disk.

**How It Works Step-by-Step**:
1. The LLM is provided with `save_memory` and `recall_memory` tools.
2. When the user says *"Remember that my favorite browser is Brave"*, the LLM calls `save_memory(fact="User's favorite browser is Brave", category="preference")`.
3. The `UserMemoryStore.add()` method stores the fact as a JSON entry with a timestamp: `{"fact": "...", "category": "preference", "timestamp": "2026-09-17T23:50:40"}`.
4. **Deduplication**: Before adding, it checks if any existing memory has the same text (case-insensitive). If so, it updates the timestamp instead of creating a duplicate.
5. **Injection into System Prompt**: Every time the Supervisor node runs, `_build_system_prompt()` calls `user_memory.get_context_string()`. This formats all memories into a string like:
   ```
   USER MEMORIES (things you know about this user):
     - [preference] User's favorite browser is Brave
   ```
   This string is appended to the system prompt, so the LLM *always* has this background knowledge — even on a fresh startup.
6. **Persistence**: The JSON file is read on startup (`_load()`) and written on every change (`_save()`). It survives app restarts and system reboots.

**Data Structure** (`user_memory.json`):
```json
[
  {
    "fact": "User's favorite browser is Brave",
    "category": "preference",
    "timestamp": "2026-09-17T23:50:40.690615"
  }
]
```

### Feature 2: Autonomous Task Planner

**Problem**: For complex requests (e.g., *"Set up my coding environment"*), the user is left in the dark while the LLM thinks and executes multiple tools silently.

**Solution**: Prompt engineering in `BASE_SYSTEM_PROMPT` dictates:
```
AUTONOMOUS TASK PLANNING:
- For complex multi-step requests, first THINK about what steps are needed.
- Announce your plan briefly before executing.
- Then execute each step by calling the appropriate tools.
```

**Effect**: The LLM generates an intermediate `AIMessage` with content like *"I'll open Chrome, then launch VS Code, then split the screen."* before emitting the `tool_calls`. Because the Supervisor routes back to itself after each tool execution, it can chain multiple tools across multiple graph cycles.

### Feature 3: Error Recovery & Self-Healing (`error_handler_node`)

**Problem**: If a tool fails, standard agents return a raw stack trace or fail silently.

**Solution**: The error handler in the graph creates a retry loop.

**Detailed Example**:
1. **User**: *"Open my project folder."*
2. **Supervisor**: Calls `open_folder(folder_name="projects")`.
3. **Executor**: `os.startfile()` throws `FileNotFoundError`. Returns `ToolMessage("Tool 'open_folder' failed: FileNotFoundError")`.
4. **Routing**: `_after_tools()` detects `"failed:"` in the ToolMessage. Routes to `error_handler`.
5. **Error Handler**: `error_count` is 0 < 2. Increments to 1. Injects hint: *"A tool failed: FileNotFoundError. Let me try an alternative approach. (Retry 1/2)"*. Routes back to Supervisor.
6. **Supervisor**: Reads the hint in the message history. Decides to call `search_file(filename="projects")` instead.
7. **Executor**: Finds the folder at `D:\projects`. Opens it successfully.
8. **Supervisor**: Sees the success. Speaks: *"I couldn't find it on C drive, but I found it in D drive and opened it for you."*

### Feature 4: Parallel Tool Execution (`ParallelToolNode`)

**Problem**: Sequential tool execution is slow. If fetching weather takes 2 seconds and fetching news takes 2 seconds, the user waits 4 seconds.

**Solution**: The custom `ParallelToolNode` class.

**Implementation Details**:
```python
class ParallelToolNode:
    def __init__(self, tools: list):
        self.tool_map = {t.name: t for t in tools}

    def __call__(self, state: AgentState) -> dict:
        tool_calls = state["messages"][-1].tool_calls
        if len(tool_calls) == 1:
            results = [self._execute_single(tool_calls[0])]
        else:
            results = self._execute_parallel(tool_calls)
        return {"messages": results}

    def _execute_parallel(self, tool_calls):
        results = [None] * len(tool_calls)
        with ThreadPoolExecutor(max_workers=min(len(tool_calls), 4)) as executor:
            future_to_idx = {
                executor.submit(self._execute_single, tc): i
                for i, tc in enumerate(tool_calls)
            }
            for future in as_completed(future_to_idx):
                idx = future_to_idx[future]
                results[idx] = future.result()
        return results
```

**Why `min(len(tool_calls), 4)` workers?** To prevent resource exhaustion. Most commands have 1-3 tool calls. Capping at 4 threads avoids overwhelming the system.

### Feature 5: Smart Context Summarizer (`agents/summarizer.py`)

**Problem**: As a conversation grows (20+ messages), passing the entire history to the LLM consumes massive tokens and slows down response times.

**Solution**: Automatic conversation compression.

**How It Works**:
1. Before every Supervisor invocation, `summarize_messages()` checks if the message count exceeds `MAX_MESSAGES_BEFORE_SUMMARY = 20`.
2. If yes, it separates the messages into three groups:
   - **System messages** (system prompts)
   - **Old messages** (everything except the last 6)
   - **Recent messages** (the last `KEEP_RECENT_COUNT = 6` messages)
3. The old messages are formatted into a text transcript and sent to a background Gemini call with the prompt: *"Summarize the following conversation. Keep important facts, user preferences, and actions taken. Be concise (max 5 sentences)."*
4. The LLM returns a dense summary. The history is rewritten as: `[System Prompt, Summary Message, Last 6 Messages]`.
5. **Fallback**: If the LLM summary call fails (e.g., rate limit), a simple text fallback is used: `"Earlier in the conversation: User said: '...'; User said: '...'"`.

**Result**: Infinite conversation duration with a fixed token footprint (~6 recent messages + summary).

### Feature 6: Screen & Image Understanding (`agents/vision.py`)

**Problem**: Desktop assistants are traditionally blind — they can't see what the user is looking at.

**Solution**: Gemini's native multimodal capabilities combined with PyAutoGUI for screen capture.

**How It Works**:
1. `capture_screen_base64()` uses `pyautogui.screenshot()` to take a full-screen capture.
2. The screenshot is converted to PNG format in a `BytesIO` buffer and Base64-encoded.
3. The Base64 string is sent to the Gemini API as `inline_data` with `mime_type: "image/png"`, alongside a text prompt:
   ```
   "You are Dobby, a desktop voice assistant. The user asked: '[question]'.
   Analyze this screenshot of their screen and answer their question.
   Be concise and conversational — your response will be read aloud."
   ```
4. Gemini processes both the image and text simultaneously (multimodal) and returns a description.

**Two tools exposed**:
- `analyze_screen(question)`: General-purpose visual Q&A about the screen.
- `read_screen_text()`: Specifically extracts all readable text from the screen.

### Feature 7: Workflow Macros (`agents/workflows.py`)

**Problem**: Users frequently perform the same sequences of actions.

**Solution**: A full CRUD system for named workflow macros, stored in `workflows.json`.

**Usage**:
1. **Create**: *"Create a workflow called 'morning routine' with steps: open Chrome, daily briefing, read tasks"* → LLM calls `create_workflow(name="morning routine", steps=["open Chrome", "daily briefing", "read tasks"])`.
2. **Run**: *"Run morning routine"* → LLM calls `run_workflow(name="morning routine")`. This returns a formatted step list back to the Supervisor, which then executes each step sequentially by calling the appropriate tools.
3. **List**: *"What workflows do I have?"* → `list_workflows()`.
4. **Delete**: *"Delete the morning routine workflow"* → `delete_workflow(name="morning routine")`.

**Storage Format** (`workflows.json`):
```json
{
  "morning routine": {
    "name": "morning routine",
    "steps": ["open Chrome", "daily briefing", "read tasks"],
    "created_at": "2026-09-18T09:00:00.000000"
  }
}
```

### Feature 8: RAG over User's Notes (`agents/notes_rag.py`)

**Problem**: Users take notes via voice (`take_note` tool), but finding them later is difficult.

**Solution**: A local Retrieval-Augmented Generation (RAG) system that indexes the user's `Notes/` folder and `todo.json`.

**How It Works**:
1. `_load_all_notes()` scans the `Desktop/Notes/` directory for `.txt` files.
2. For each file, it extracts:
   - The content (file text)
   - The creation timestamp (parsed from filename `note_YYYYMMDD_HHMMSS.txt`, or from OS file metadata as fallback)
3. Notes are sorted by date (newest first).

**Search Capabilities**:
- `search_notes_by_keyword(query)`: Case-insensitive keyword search through note content. Returns up to 5 matching notes with 200-character previews and dates.
- `search_notes_by_date(days_back)`: Finds notes created within `N` days. Default is 7 (last week).
- `get_all_notes_summary()`: Returns total count, oldest date, and newest date.
- `search_todos_by_keyword(query)`: Searches through `todo.json` tasks.

**RAG in context**: The "Retrieval" part is the keyword/date search. The "Augmented Generation" part is that the raw note text is returned to the Supervisor LLM, which then synthesizes a conversational summary to speak to the user, rather than just reading the raw text verbatim.

---

## 6. Human-in-the-Loop: Safety & Security Architecture

Allowing an AI to execute arbitrary actions on a local machine is inherently dangerous. Dobby implements an enterprise-grade, multi-modal Human-in-the-Loop (HITL) pattern to ensure no critical decision executes without explicit user consent.

### 6.1 The Three Layers of Safety

1. **The Registry** (`agents/sensitive.py`): A comprehensive registry of tools representing critical decisions (system shutdown/sleep, window termination, permanent data deletion like clearing tasks or emptying recycle bin, network disruption, and wallpaper changes) paired with parameter-aware description formatters.
2. **The Interception** (`_has_tool_calls` routing function): After the Supervisor emits `tool_calls`, this function checks whether any tool name belongs to the sensitive set. If any match, routing unconditionally redirects to `human_approval_node` instead of `tool_executor`.
3. **The Multi-Modal Gate** (`human_approval_node` + `request_human_permission`): Pauses graph execution, speaks a clear warning, and awaits confirmation across **Voice**, **GUI buttons ([✓ Approve] / [✗ Deny])**, **GUI chat entry**, or **CLI console input**.

### 6.2 Mixed Safe/Sensitive Calls

What if the LLM calls both a safe tool and a sensitive tool in the same turn? For example: *"Close all apps and tell me a joke"*.

The approval node handles this gracefully:
- If the user says **no** (or clicks Deny): It generates cancellation `ToolMessage`s only for the sensitive calls (`close_all_apps`), then re-issues an `AIMessage` with only the safe calls (`tell_joke`). The safe tools still execute seamlessly.
- If the user says **yes** (or clicks Approve): The state passes through to `tool_executor` — all tools execute.
- If no response is received before timeout (12s): Defaults to safe rejection (deny) to protect system integrity.

---

## 7. GUI and Threading Architecture (`gui.py`)

### 7.1 The Challenge of GUI + Voice

If you run a GUI `mainloop()` on the same thread as a blocking microphone listener (`r.listen()`), the entire window freezes, becomes unresponsive to clicks, and the OS flags it as "Not Responding."

### 7.2 The Solution: Multi-threading & Producer-Consumer Queues

```
┌─────────────────────────────────┐    ┌───────────────────────────────┐
│       MAIN THREAD               │    │      DAEMON THREAD            │
│  (GUI / CustomTkinter)          │    │  (dobby.main() loop)          │
│                                 │    │                               │
│  • Renders the UI               │    │  • Listens to microphone      │
│  • Handles button clicks        │    │  • Calls LLM (Gemini)         │
│  • Polls ui_queue every 100ms   │    │  • Executes tools             │
│  • Updates labels and chat log  │    │  • Pushes events to ui_queue  │
│                                 │    │  • Reads from gui_command_queue│
│         ◄──── ui_queue ─────────┤    │                               │
│         ──── gui_command_queue ──►   │                               │
└─────────────────────────────────┘    └───────────────────────────────┘
```

**Two queues flow in opposite directions**:

1. **`ui_queue`** (Background → GUI): When Dobby speaks, listens, or errors out, `common.py`'s `_emit_ui()` pushes a tuple like `("STATE", "Listening... (timeout: 5s)")` or `("DOBBY", "Opening Chrome.")` to this thread-safe queue. The GUI's `process_ui_queue()` runs every 100ms via Tkinter's `.after()` scheduler, pulling messages and updating the chat log with color-coded tags.

2. **`gui_command_queue`** (GUI → Background): When the user types a command in the text box and clicks "Send" (or presses Enter), the GUI pushes the text string to this queue. Dobby's main loop picks it up on the next iteration via `gui_command_queue.get_nowait()`.

### 7.3 Thread Safety

- **Tkinter is NOT thread-safe**. You cannot call `label.configure(text=...)` from a background thread. The `ui_queue` pattern ensures all widget updates happen on the main thread.
- The daemon thread flag (`daemon=True`) ensures the background thread is automatically killed when the main window closes, preventing zombie processes.

### 7.4 The `common.py` UI Callback Pattern

```python
# In common.py — the bridge between backend and frontend
ui_callback = None  # Set by gui.py on startup

def _emit_ui(event_type: str, message: str):
    if ui_callback:
        ui_callback(event_type, message)  # GUI mode
    else:
        print(f"[{event_type}] {message}")  # Terminal mode
```

This allows Dobby to work in **both** terminal mode (`python dobby.py`) and GUI mode (`python gui.py`) without any code changes.

---

## 8. The Voice I/O Pipeline (`common.py`)

### 8.1 Speech Recognition — `listen_command()`

This function handles microphone input with several carefully tuned parameters:

```python
_recognizer = None  # Singleton
_calibrated = False

def listen_command(timeout=5, phrase_time_limit=5):
    r = _get_recognizer()  # Reuse singleton
    with sr.Microphone() as source:
        if not _calibrated:
            r.adjust_for_ambient_noise(source, duration=1.0)  # One-time calibration
            if r.energy_threshold > 4000:
                r.energy_threshold = 4000  # Cap to prevent deafness
            _calibrated = True
        audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        command = r.recognize_google(audio).lower()
        # Apply custom word corrections
        for wrong, correct in CUSTOM_WORDS.items():
            command = command.replace(wrong, correct)
        return command
```

**Key Design Decisions**:
- **Singleton Recognizer**: The `Recognizer` object and its energy threshold are created once and reused. Previously, a new recognizer was created on every call, and `adjust_for_ambient_noise()` ran every time, often resetting the threshold to an incorrect value — causing the mic to "go deaf."
- **One-Time Calibration**: `adjust_for_ambient_noise(duration=1.0)` runs only once, at the first listen call. The longer 1-second duration (vs. the original 0.5s) gives a more accurate baseline.
- **Energy Threshold Cap**: Even after calibration, the threshold is capped at 4000 to prevent a noisy room from making the recognizer unable to detect speech.
- **`dynamic_energy_threshold = True`**: Allows the threshold to self-adjust over time as ambient noise changes.
- **Custom Word Corrections**: Google's speech-to-text often misrecognizes technical terms. A dictionary maps common mistakes: `"chat g p t"` → `"chatgpt"`, `"v s code"` → `"vscode"`, etc.
- **`last_listen_was_unknown` Flag**: When Google hears audio but can't understand it (`UnknownValueError`), this flag is set. The main loop checks this flag to prompt the user to type their command instead of silently going back to sleep.

### 8.2 Text-to-Speech — `speak()`

```python
_engine = None  # Singleton

def speak(text):
    _emit_ui("DOBBY", text)  # Update GUI
    engine = _get_engine()   # Reuse pyttsx3 singleton
    engine.say(text)
    engine.runAndWait()      # Blocking call — waits until speech finishes
```

The TTS engine is a singleton because `pyttsx3.init()` is expensive (initializes COM objects on Windows). Creating it once and reusing it avoids memory leaks and COM threading issues.

---

## 9. The Main Loop: `dobby.py`

The main loop is a `while not stop_event.is_set():` loop that runs on the background thread and implements a **wake word state machine**.

### 9.1 Two Modes

```
┌────────────────────────┐         Say "Hey Dobby"         ┌────────────────────────┐
│    MODE: ASLEEP         │ ──────────────────────────────►│    MODE: AWAKE          │
│                         │                                 │                         │
│  • Listens for wake word│                                 │  • Listens for commands │
│  • Ignores all else     │         Say "Go to sleep"       │  • Processes via agent  │
│  • Low power            │ ◄──────────────────────────────│  • Auto-sleeps after 1hr│
└────────────────────────┘                                  └────────────────────────┘
```

### 9.2 Wake Word Detection

Dobby accepts multiple phonetic variations of "Dobby" because Google's speech-to-text often misrecognizes it:

```python
wake_words = ["hey dobby", "dobby", "toby", "dauby", "gabi",
              "darby", "doggy", "dubby", "dummy", "tommy"]
```

If the user says the wake word followed by a command in one breath (e.g., *"Hey Dobby, open Chrome"*), the wake word is stripped and the rest is processed as a command — avoiding the need for two separate utterances.

### 9.3 Direct Command Handling (Bypassing the LLM)

Certain commands are handled directly without invoking the LLM at all, for reliability and speed:

```python
_WAKE_PHRASES = ["wake up", "good morning", "daily briefing", "briefing"]

if _is_wake_command(command_lower):
    import briefing
    briefing.daily_briefing()  # Direct Python call, no LLM
    return
```

This ensures that the daily briefing works even when the Gemini API is rate-limited or offline.

### 9.4 Auto-Sleep Logic

Dobby tracks the timestamp of the last user interaction. If no command (voice or text) is received for `AUTO_SLEEP_SECONDS = 3600` (1 hour), Dobby automatically goes to sleep to save resources.

### 9.5 Text Command Fallback

The GUI text box feeds commands through `gui_command_queue`. On every loop iteration, Dobby checks this queue *before* listening to the microphone:

```python
try:
    text_cmd = gui_command_queue.get_nowait()
    memory.awake = True
    process_command(text_cmd, agent_graph)
    continue
except queue.Empty:
    pass
```

This also provides a fallback when the voice recognition fails — the `last_listen_was_unknown` flag triggers Dobby to say *"I didn't catch that. Please type your command."*, prompting the user to use the text box.

---

## 10. The Daily Briefing System (`briefing.py`)

The daily briefing aggregates four data sources into a single spoken report:

1. **Time & Date**: `datetime.datetime.now()` formatted as *"10:37 PM on Tuesday, September 22."*
2. **Weather**: Fetches from `wttr.in` API using the configured city (default: Lucknow). The URL format `?format=%C,+%t` returns a concise string like `"Patchy rain nearby, +29°C"`.
3. **Tasks**: Calls `todo.get_task_summary()` which reads `todo.json` and returns *"You have 3 pending tasks. They include: buy earphones, finish report, call dentist."*
4. **News**: Parses Google News RSS feed (`feedparser.parse()`) for the configured country (India). Extracts the top 3 headlines, cleaning the source suffix (e.g., `"Trump urges… - CNN"` → `"Trump urges…"`).

The briefing is only delivered once per session (tracked by `_briefing_given` flag). Subsequent wake-ups respond with *"I'm already awake!"*.

---

## 11. The Tool Ecosystem (`agents/tools.py`)

All 90+ tools are defined in a single file using LangChain's `@tool` decorator. Each tool is a thin wrapper around existing module functions — **no logic is duplicated**. The original modules are imported and called directly.

### 11.1 Tool Categories

| Category | Count | Examples | Underlying Module |
|---|---|---|---|
| **App Launchers** | 18 | `open_chrome`, `open_brave`, `smart_launch_app` | `run_system.py` |
| **Folder/File** | 3 | `create_folder`, `search_file` | `run_system.py`, `creation.py` |
| **Media Controls** | 4 | `play_pause_media`, `sing_a_song` | `run_system.py` |
| **Volume** | 6 | `volume_up`, `mute_volume`, `volume_full` | `system_core.py`, `creation.py` |
| **Brightness** | 4 | `increase_brightness`, `set_brightness_level` | `output.py` |
| **Web Search** | 4 | `google_search`, `search_youtube` | `searching.py` |
| **System Info** | 5 | `get_battery_level`, `get_cpu_usage` | `system_core.py` |
| **Time & Date** | 3 | `tell_time`, `time_in_city` | `output.py`, `creation.py` |
| **Fun** | 4 | `tell_joke`, `tell_random_fact` | `output.py` |
| **Productivity** | 8 | `take_note`, `add_task`, `daily_briefing` | `system_core.py`, `todo.py`, `briefing.py` |
| **Screenshots** | 2 | `take_screenshot`, `open_camera` | `system_core.py`, `run_system.py` |
| **Window Mgmt** | 5 | `switch_tab`, `start_coding` | `fun.py`, `run_system.py` |
| **Translation** | 3 | `translate_text`, `define_word`, `calculate` | `creation.py` |
| **Misc** | 5 | `change_wallpaper`, `read_pdf`, `who_are_you` | `faltu.py`, `creation.py` |
| **Sensitive** | 8 | `system_shutdown`, `lock_pc`, `toggle_wifi_off` | `run_system.py`, `faltu.py` |
| **Long-Term Memory** | 4 | `save_memory`, `recall_memory` | `agents/long_term_memory.py` |
| **Screen Vision** | 2 | `analyze_screen`, `read_screen_text` | `agents/vision.py` |
| **Workflow Macros** | 4 | `create_workflow`, `run_workflow` | `agents/workflows.py` |
| **Notes RAG** | 4 | `search_notes`, `find_recent_notes` | `agents/notes_rag.py` |

### 11.2 How LangChain Turns Functions Into Tool Schemas

Each `@tool` decorated function's docstring and type hints are automatically parsed by LangChain into a JSON schema. This schema is sent to the Gemini API as part of the tool declaration, telling the LLM:
- The tool's name and purpose (from the docstring)
- What arguments it accepts (from type hints like `str`, `int`, `list[str]`)
- Which arguments are required vs. optional

Example:
```python
@tool
def translate_text(text: str, target_language: str) -> str:
    """Translate text to a target language using AI.
    Args:
        text: The text to translate.
        target_language: The language to translate into.
    """
```

Becomes a JSON schema that Gemini uses to generate structured `tool_calls`:
```json
{"name": "translate_text", "args": {"text": "hello", "target_language": "Hindi"}}
```

---

## 12. System Monitoring (`output.py`)

Dobby runs a background monitoring daemon thread that checks system health every 60 seconds:

- **Low Battery Warning**: If battery drops below 20%, speaks a warning (once per session).
- **Max Brightness Warning**: If brightness hits 100%, suggests lowering it (once per session).

The monitoring starts automatically at Dobby's boot: `output.start_monitoring()` spawns the daemon thread.

---

## 13. Detailed Execution Traces

### Trace 1: Simple Voice Command → Single Tool

**User**: *"Hey Dobby, what time is it?"*

1. Wake word `"dobby"` detected. `memory.awake = True`. Remaining command: `"what time is it"`.
2. `process_command("what time is it", agent_graph)` called.
3. **Supervisor Node**: LLM receives the message. Sees `tell_time` tool is available. Emits `tool_calls: [{"name": "tell_time", "args": {}, "id": "call_123"}]`.
4. **Routing**: `_has_tool_calls()` → `"call_tools"` (not sensitive).
5. **Tool Executor**: Calls `tell_time()` which runs `datetime.now().strftime("%I:%M %p")` → speaks *"The time is 12:03 AM"*. Returns `ToolMessage(content="Told the current time.", tool_call_id="call_123")`.
6. **Routing**: `_after_tools()` → no errors → `"supervisor"` (loop back).
7. **Supervisor Node**: Sees the tool result. Generates final `AIMessage(content="")` — empty because the tool already spoke.
8. **Routing**: `_has_tool_calls()` → `"done"` (no more tool calls).
9. `run_agent_turn()` returns empty string. Main loop continues listening.

### Trace 2: Multi-Intent Command with Parallel Execution

**User**: *"Tell me the time and check my battery level."*

1. **Supervisor**: Emits two `tool_calls`: `tell_time` and `get_battery_level`.
2. **ParallelToolNode**: Two tools → spawns `ThreadPoolExecutor(max_workers=2)`.
   - Thread 1: `tell_time()` → speaks time → returns `ToolMessage("Told the current time.")`.
   - Thread 2: `get_battery_level()` → speaks battery → returns `ToolMessage("Reported battery level.")`.
   - Both run simultaneously. Total time ≈ max(Thread 1, Thread 2) instead of sum.
3. Both `ToolMessage`s are returned to the Supervisor.
4. **Supervisor**: Sees both results. May synthesize: *"Done! I've told you the time and your battery level."*

### Trace 3: Sensitive Action with Human Approval

**User**: *"Shut down the computer."*

1. **Supervisor**: Calls `system_shutdown`.
2. **Routing**: `_has_tool_calls()` checks → `"system_shutdown" in SENSITIVE_TOOLS` → returns `"needs_approval"`.
3. **Human Approval Node**: Speaks *"I'm about to perform a sensitive action: system shutdown. Do you want me to proceed?"*
4. Opens microphone for 8 seconds.
5. **User says "no"**: Node generates `ToolMessage("Action 'system_shutdown' was cancelled by the user.")` and `AIMessage("Understood, I've cancelled that action.")`.
6. **Routing**: `_after_approval()` → no tool calls left → `"done"`.
7. Dobby speaks: *"Understood, I've cancelled that action."*

### Trace 4: Self-Healing Error Recovery

**User**: *"Open my project folder."*

1. **Supervisor**: Calls `open_folder(folder_name="project")`.
2. **Executor**: Folder not found on Desktop → returns `ToolMessage("Tool 'open_folder' failed: Folder project not found on your desktop.")`.
3. **Routing**: Error detected → `"handle_error"`.
4. **Error Handler**: `error_count` 0 → 1. Hint: *"A tool failed. Let me try an alternative."*
5. **Supervisor** (retry): Reads hint. Calls `search_file(filename="project")` to search the whole system.
6. **Executor**: Finds `D:\projects`. Returns success.
7. **Supervisor**: *"I found your project folder at D:\projects and opened it."*

---

## 14. Configuration System (`config.py`)

All configuration is centralized in a single file for easy management:

```python
# API Keys (loaded from .env via python-dotenv)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Paths (Windows-specific)
CHROME_PATH = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
VS_CODE_PATH = Path(r"C:\Users\prate\Desktop\VS Code\Code.exe")

# Constants
LISTEN_TIMEOUT = 5          # Seconds to wait for speech
PHRASE_TIME_LIMIT = 5       # Max phrase duration
WINDOW_MENU_DELAY = 0.2     # Pause between keystrokes for window management
APPLICATION_LAUNCH_DELAY = 3 # Wait for app to fully open before next action

# Briefing
DEFAULT_CITY = "Lucknow"    # For weather API
NEWS_RSS_URL = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"  # India news
```

The `.env` file is loaded at module import time via `load_dotenv()`. This separation ensures API keys are never committed to Git (`.env` is in `.gitignore`).

---

## 15. Key Design Patterns Used

| Pattern | Where Used | Why |
|---|---|---|
| **Singleton** | `common.py` (TTS engine, Recognizer), `memory.py` (DobbyMemory), `long_term_memory.py` (UserMemoryStore), `workflows.py` (WorkflowStore) | Expensive resources (COM objects, file I/O, audio devices) should be initialized once and reused. |
| **Producer-Consumer Queue** | `gui.py` ↔ `dobby.py` (two `queue.Queue` instances) | Thread-safe communication between GUI thread and background thread. |
| **Observer/Callback** | `common.py` (`ui_callback`) | Decouples the backend from the frontend. Backend emits events; frontend (if present) handles rendering. |
| **State Machine** | `dobby.py` (Asleep/Awake modes), `graph.py` (LangGraph nodes) | Models complex control flow with explicit states and transitions. |
| **Strategy Pattern** | `ParallelToolNode` (single vs. parallel execution) | Chooses execution strategy based on the number of tool calls at runtime. |
| **Retry with Backoff** | `supervisor_node()` in `graph.py` | Handles transient API failures (rate limits) without crashing. |
| **Thin Wrapper / Adapter** | `agents/tools.py` (all `@tool` functions) | Each tool wraps an existing module function — no logic duplication. Adapts the original functions to LangChain's tool interface. |

---

## 16. Conclusion & Impact

By migrating from a deterministic `if-else` script to a LangGraph-powered Agentic AI, Dobby has achieved:

1. **Infinite Scalability**: Adding a new feature doesn't require modifying the core loop. Developers simply write a new Python function, decorate it with `@tool`, add it to `ALL_TOOLS` list, and the LLM automatically discovers and uses it.
2. **Natural Language Understanding**: The user can phrase commands in any way. "Open Chrome", "Launch my browser", "Can you pull up Chrome?", "Start Chrome" — all work identically because the LLM understands intent, not keywords.
3. **Resilience & Fault Tolerance**: The error handler + retry logic + human approval gate ensure the system recovers from failures gracefully and never performs destructive actions without consent.
4. **Conversational Ability**: With persistent memory and contextual summarization, Dobby feels like a genuine, thinking companion that can hold a conversation, remember the past, and execute complex workflows autonomously.
5. **Multimodal Intelligence**: Dobby can now *see* the user's screen, answer questions about visual content, and read error messages — capabilities that were impossible in the original rule-based system.
