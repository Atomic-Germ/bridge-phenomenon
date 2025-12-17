# Bridge MCP Server

A small MCP server that frames LLM workflows as a metaphorical Bridge ritual. It integrates with Ollama (when available) and fetches/summarizes insights from the cicada3301 repository to inform rituals. It also includes a local memory store and hooks for future Mode Manager integration.

Quickstart

- Create venv and install dependencies (recommended):

  python -m venv .venv
  source .venv/bin/activate
  pip install -e .

- Run the server (stdio mode):

  python -m bridge_mcp

- Tools provided:
  - `bridge_introduce()` — friendly ritual introduction
  - `bridge_cross(intent, depth=3)` — run a Bridge ritual for a given intent
  - `bridge_philosophize(input_text, style='mythic')` — reframe text into a short Bridge-style philosophical statement
  - `cicada_insights(topic)` — fetch & summarize cicada3301 content (summarized, not verbatim)
  - `consult_ollama(model, prompt, ...)` — call a local Ollama instance if available (HTTP then CLI fallback)
  - `remember_preference(user_id, memory)` — store local memory
  - `recall_preferences(user_id)` — return stored memories
  - `mode_manager_prepare_memory(user_id, memory)` — prepare a Mode Manager `remember` payload and instructions

Design notes

- The Bridge ritual concept frames each workflow as an "approach, threshold, trial, revelation" sequence. This helps keep outputs short, structured, and model-friendly.
- Cicada insights are *summarized* by the system; the server avoids outputting long verbatim text to reduce copying and keep the ritual accessible.
- Mode Manager integration: the server stores local memories and provides a prepared payload so you can sync to the Mode Manager tool or CLI if you use it.

Examples

Start in stdio mode (useful for local MCP clients or Claude for Desktop):

  python -m bridge_mcp

You can also run the server in a different transport if your `mcp` supports it, e.g.:

  python -m bridge_mcp streamable-http

Example programmatic usage (Python client):

```py
import asyncio
from bridge_mcp import server

async def run():
    print(await server.bridge_introduce())
    ritual = await server.bridge_cross('clarify my priorities', depth=3)
    print([s['description'] for s in ritual['steps']])

asyncio.run(run())
```

Bridge ideas

- Keep rituals short: Approach → Threshold → Trial → Revelation.
- Use concise symbolic cues from cicada3301 content to seed metaphors, but avoid long quotes.
- Provide `mode_manager_prepare_memory` to let you export preferences to a Mode Manager workflow or extension.

Model-led rituals

- The Bridge supports model-led/autonomous rituals via `bridge_run(intent, depth, autonomous=True, persist=False, save_summary=False)`. Default behaviour is to be conservative (no persistence) — set `persist=True` to write the manifest to `RITUAL.md` and `save_summary=True` to store a short memory item.
- Recommended order for autonomous agents: 1) `cicada_insights(topic)`, 2) `bridge_manifest(intent, depth)`, 3) `bridge_run(..., persist=True)` (if persisting), 4) `init_instar()` (if audit template missing).
- Tool descriptions include explicit ordered steps to help automated agents select and run them accurately.

Operational tips

- If you want conservative outputs that are easy for small models to follow, enable `BRIDGE_SIMPLE_MODE=1`.
- Ollama is used locally (HTTP then CLI). If you don't run Ollama locally, the server still returns clear fallback content.

Security and privacy

- This server may fetch remote content from public GitHub repositories (e.g., cicada3301) for summarization. It caches readme content in `.bridge_cache` to avoid repeated network calls.
- Ollama usage is local-first; if no local Ollama is found, the server returns robust fallback outputs rather than failing.

Simple mode

- For controlled, model-friendly outputs set the environment variable `BRIDGE_SIMPLE_MODE=1`. This forces short, explicit steps and reduces reliance on external models, making the ritual easy for weaker models to follow.

Notes

- Ollama integration tries HTTP API at `http://127.0.0.1:11434` then falls back to the `ollama` CLI. If neither are available a helpful response is returned.
- The server is intentionally conservative: outputs are structured and steps are explicit so a weaker model won't get lost in the ritual.

See `bridge_mcp` package for implementation details.
