# Package reorganization

The public startup commands remain `python gui.py` and `python dobby.py`. Source-level imports have moved: external scripts that imported the old loose modules must use the corresponding `dobby.*` modules.

| Previous location | Current location |
| --- | --- |
| `gui.py` implementation | `dobby/ui/gui.py` |
| `dobby.py` implementation | `dobby/app.py` |
| `common.py` | `dobby/audio/speech.py`; shared channels in `dobby/runtime.py` |
| `config.py` | `dobby/config.py`; provider selection in `dobby/integrations/llm.py` |
| `memory.py` | `dobby/memory/session.py` |
| `agents/graph.py` | `dobby/agent/{graph,nodes,routing,executor,prompts}.py` |
| `agents/state.py`, `sensitive.py`, `summarizer.py` | `dobby/agent/{state,approval,summarizer}.py` |
| `agents/tools.py` | `dobby/tools/`, grouped into 13 modules |
| `agents/long_term_memory.py`, `workflows.py` | `dobby/memory/{user,workflows}.py` |
| `agents/notes_rag.py`, `vision.py` | `dobby/capabilities/{notes_search,vision}.py` |
| `run_system.py` | `capabilities/{applications,windows,system,media,files,capture}.py` |
| `system_core.py` | `capabilities/{applications,windows,system,media,files,capture,productivity}.py` |
| `creation.py` | `capabilities/{media,language,clock,calculator,files,entertainment,productivity}.py` |
| `fun.py` | `capabilities/{applications,windows}.py` |
| `faltu.py` | `capabilities/{system,display,documents}.py` |
| `output.py` | `capabilities/{display,monitoring,clock,entertainment}.py` |
| `briefing.py`, `todo.py`, `searching.py`, `chatting.py` | `dobby/capabilities/{briefing,todos,web,chat}.py` |
| Root task/memory/workflow JSON | `data/`, or `DOBBY_DATA_DIR` |
| `summary.md` | `docs/history/agentic-design.md` (historical) |
| `new_exp.py`, `new_exp2.py`, `sample_testing.py`, `image_change.py` | `experiments/` with descriptive filenames |
| Orphaned `package-lock.json`, `camera.spec` | `archive/` |

Paths beginning with `capabilities/` in this table are under `dobby/`.

The refactor retains all 96 tool names and signatures. It also fixes command substring exits, denial/affirmative substring confusion, invalid mixed-approval message sequences, a GUI update from its worker thread, and whole-batch tool replay after partial executor failure. JSON saves now create parent folders and use atomic replacement. Model and executable paths can be overridden without editing code.

The existing `.env`, Desktop notes/screenshots, and chat profile are preserved. Old standalone prototypes are retained but excluded from the package, tests, and runtime dependencies. Their legacy SDKs and local paths have not been modernized.
