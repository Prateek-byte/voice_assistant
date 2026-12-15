# Architecture

Dobby is a Python package with two launch paths: the voice console and a CustomTkinter GUI. The root scripts are compatibility launchers. Production modules use absolute `dobby.*` imports. When executed directly by an editor, `dobby/__main__.py` and `dobby/app.py` add the project root to `sys.path` before resolving package imports. Normal imports and `python -m dobby` do not modify the search path.

## Boundaries

| Component | Responsibility | Dependencies |
| --- | --- | --- |
| `ui/` | Widgets and main-thread event rendering | `app`, `runtime`, session memory |
| `app.py` | Wake/sleep state and command processing | Audio, runtime, graph, monitoring |
| `agent/graph.py` | Graph construction and single-turn interface | Nodes, routes, executor, state |
| `agent/nodes.py` | Model decisions, approvals, error recovery | Prompts, integration factory, tool registry |
| `agent/approval.py` | Sensitive-tool policy and confirmation | Runtime channels and audio |
| `tools/` | Typed LangChain adapters | Capability functions and memory stores |
| `capabilities/` | Windows actions and information services | Audio, settings, external libraries |
| `memory/` | Session history and persistent facts/macros | Settings and JSON storage |
| `integrations/` | Select OpenAI, Gemini, or Claude and cache clients on demand | Settings, LangChain, and provider SDKs |
| `runtime.py` | Commands, stop signal, UI callback | Standard library only |

Capabilities do not import the GUI, application loop, LangChain, or graph directly. AI capabilities use provider-neutral integration helpers, which handle LangChain messages internally. Tool imports load their implementations when called. The tool registry is explicit and keeps the previous tool names, argument contracts, and order. Graph prompts are isolated from graph wiring.

## Request flow

1. The GUI queues typed commands, or the application listens for speech.
2. Wake, sleep, and explicit exit commands are handled locally.
3. The graph supervisor uses the configured provider (OpenAI `gpt-4o-mini` by default) to respond or request tools.
4. Sensitive calls pass through the approval node. Denied calls receive cancellation results.
5. The executor returns one result per original tool call. Mixed approved/denied batches retain valid call/result ordering.
6. Errors route to recovery; otherwise the supervisor consumes results and continues.
7. Speech and UI events deliver the response.

Conversation checkpoints remain in memory for the current process. Saved facts and workflow definitions persist as JSON. The summarizer reduces the context sent to the model; the checkpoint itself still retains the full history. It does not provide bounded or infinite persistent conversation storage.

## Threads and lifecycle

Tkinter widgets are updated only on the GUI thread. Worker threads put events onto `ui_queue`; the GUI drains it with `after()`. Desktop requests use `runtime.command_queue`, while approvals have a separate `approval_queue`. A queued request cannot be consumed as consent. Voice input is a separate, on-demand worker; the desktop command loop never waits for a microphone. The console retains wake-word listening.

The tool executor runs only explicitly listed independent read tools concurrently. Other batches run in order to preserve desktop focus and write dependencies. Every tool call has an ordered result, including canceled calls. Spoken output from legacy capabilities is captured and returned to the model instead of a canned acknowledgement. Speech playback is optional and serialized; microphone access is locked.

Cancellation is cooperative: pending tools stop, but an already-running API or desktop operation can finish. Model requests have an eight-round tool limit and bounded recovery. A new chat uses a fresh checkpoint thread ID. Text-ready `save_note`, `schedule_reminder`, and `complete_task` tools avoid microphone follow-ups. The original 96 tool contracts are preserved. Tasks use an in-process lock and atomic writes; this does not provide cross-process transactions. Reminder workers stop with the application and are not persisted.

## Data and configuration

`config.py` resolves paths and loads environment variables without creating clients. `integrations/llm.py` selects and caches a chat model on first use and reports a missing selected-provider key at that boundary. `AI_PROVIDER` defaults to `openai`, with `OPENAI_MODEL=gpt-4o-mini`; `gemini` and `claude` (or `anthropic`) select the other supported APIs. Agent decisions, chat, summaries, translation, and vision share that model and the `AI_MAX_TOKENS` output limit (1024 by default). Provider errors never trigger cross-provider fallback. Restart the process after changing provider settings.

The integration layer builds screenshot messages and extracts plain text from both string and block-based responses. The Gemini-specific helpers remain available in `integrations/gemini.py`, but application features enter through `integrations/llm.py`.

AI settings use explicit values from `ENV_FILE` first, then inherited process variables, then defaults. A blank key in the file remains blank instead of falling back to an unrelated inherited key. This precedence is limited to AI settings; path and other settings keep their normal environment precedence. Safe startup diagnostics identify the actual model and credential source without revealing credentials.

`storage.save_json()` writes a temporary file in the destination directory and replaces the target only after the write succeeds. It creates missing parent directories. This prevents incomplete JSON files; it does not add cross-process transactions or merge simultaneous changes.

`storage.initialize_data()` copies legacy root files only when the corresponding destination does not exist. Tests verify byte preservation, repeatability, and preservation of newer data. Runtime data is excluded from the wheel and from Git.

## Adding a capability

1. Add its ordinary Python implementation to a focused module in `capabilities/`.
2. Add a typed `@tool` adapter to the appropriate `tools/` module.
3. Import and register it in `tools/__init__.py`.
4. If it changes sensitive state, add its description to `agent/approval.py`.
5. Add a behavior test with mocked external services. Update the tool-contract fixture deliberately when the public tool interface changes.

Avoid introducing imports from capabilities into the GUI or graph internals. Use runtime events for UI communication and integration factories for provider clients.
