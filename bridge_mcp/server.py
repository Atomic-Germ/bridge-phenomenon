from typing import Any, Dict, List
import os
import asyncio
from ._compat import FastMCP
from .consult import consult_ollama
from .cicada import fetch_cicada_insights
from .memory import save_memory, recall_memories
from .schemas import BridgeStep, BridgeCrossResult

SIMPLE_MODE = os.getenv("BRIDGE_SIMPLE_MODE", "").lower() in ("1", "true", "yes")

try:
    mcp = FastMCP("bridge-ritual", json_response=True, description="Bridge ritual MCP server — metaphors, rituals, and guided workflows.")
except TypeError:
    # Some FastMCP versions don't accept `description` kwarg; be tolerant.
    mcp = FastMCP("bridge-ritual", json_response=True)


@mcp.tool(description="Provide a concise ritual introduction to set the tone. Order: 1) accept an optional style, 2) return one short paragraph that invites the model (or human) to state an intention. Output: one short paragraph (1-3 sentences).")
async def bridge_introduce(style: str = "gentle") -> str:
    if style == "gentle":
        return (
            "You stand at the edge of a Bridge: a border between what you are and what you might become. "
            "Speak your intention, and the ritual will weave a safe path across."
        )
    else:
        return (
            "The Bridge awaits: state your purpose and choose your pace."
        )


@mcp.tool(description="Return concise tool usage guidance and a recommended order of actions. Order: 1) fetch symbolic cues via `cicada_insights`, 2) generate ritual stages with `bridge_cross` or a full manifest with `bridge_manifest`, 3) optionally persist or initialize workspace artifacts with `init_instar` or `bridge_run`. Output: short plain text list.")
async def bridge_help() -> str:
    return (
        "Tools: bridge_cross(intent, depth=3), bridge_manifest(intent, depth=3), bridge_run(intent, depth=3, persist=False), cicada_insights(topic), consult_ollama(model,prompt), "
        "remember_preference(user_id, memory), recall_preferences(user_id), instar_manifest(), init_instar()"
    )


@mcp.tool(description="Fetch cicada3301 content and return concise symbolic cues. Order: 1) fetch README (cached), 2) summarize into up to 6 short insights relevant to `topic`, 3) return JSON {ok, summary, insights}. Use for seeding ritual prompts.")
async def cicada_insights(topic: str = "") -> Dict[str, Any]:
    return await fetch_cicada_insights(topic)


@mcp.tool(description="Call local Ollama (HTTP then CLI fallback) to get creative completions. Order: 1) send the prompt to Ollama, 2) return a dict with {ok, text, raw}. Use for generating metaphoric or ritual text; prefer explicit, structured prompts asking for JSON when precise output is needed.")
async def consult_ollama_tool(model: str, prompt: str, temperature: float = 0.7, max_tokens: int = 512) -> Dict[str, Any]:
    return await consult_ollama(model=model, prompt=prompt, temperature=temperature, max_tokens=max_tokens)


@mcp.tool(description="Save a short preference/memory for a user. Order: 1) store the memory under user_id in a local JSON store, 2) return a confirmation string. Use `mode_manager_prepare_memory` to prepare an export payload for Mode Manager.")
async def remember_preference(user_id: str, memory: str) -> str:
    save_memory(user_id, memory)
    # Also suggest how Mode Manager could be used here
    return "Saved locally; you may also sync to Mode Manager in future integrations."


@mcp.tool(description="Recall stored memories for a user. Order: 1) read the local memory store for user_id, 2) return a list of memory strings.")
async def recall_preferences(user_id: str) -> List[str]:
    return recall_memories(user_id)


@mcp.tool(description="Prepare a Mode Manager `remember` payload and short instructions. Order: 1) generate a payload containing memory_item and scope, 2) return payload and a human-friendly note explaining how to call Mode Manager. Useful for exporting preferences to external memory stores.")
async def mode_manager_prepare_memory(user_id: str, memory: str) -> Dict[str, str]:
    """Prepare a Mode Manager `remember` call payload or a copy-paste instruction.

    This does not require Mode Manager to be installed locally; it returns a suggested payload and
    short instructions for use with the Mode Manager tool in VS Code's Mode Manager extension or
    the `mcp-mode-manager` CLI if available.
    """
    payload = {
        "memory_item": f"user:{user_id} {memory}",
        "scope": "user",
    }
    note = (
        "If you are using the Mode Manager tool, call the `remember` function with the above payload. "
        "Example: remember(\"I prefer concise, ritual-style guidance for Bridge workflows\")"
    )
    return {"payload": str(payload), "note": note}


@mcp.tool(description="Generate a short, actionable ritual to cross the Bridge. Order: 1) fetch cicada insights via `cicada_insights`, 2) build a focused prompt, 3) call `consult_ollama` for poetic stages, 4) parse model output into structured stages (name, description, action, metaphor), 5) return a JSON BridgeCrossResult with consult metadata. Output format: {intent, steps[], insights, consult_output}.")
async def bridge_cross(intent: str, depth: int = 3, model: str = "mistral") -> Dict[str, Any]:
    """Create a small ritual workflow to cross the Bridge.

    Process:
      - fetch cicada insights (summary)
      - consult Ollama for metaphoric ritual steps
      - return structured steps and sources
    """
    # 1) Gather context
    cic = await fetch_cicada_insights(intent)

    # 2) Prepare a prompt for the model to generate a ritual
    short_insights = (cic.get("insights") or [])
    snippet = ("\n".join(short_insights))[:800]
    prompt = (
        f"You are a poetic ritual-master. Create {depth} clear ritual stages (Approach, Threshold, Trial, Revelation...) "
        f"for this intent: '{intent}'. Use the following symbolic cues from cicada3301 content: {snippet}. "
        "Keep each stage short and actionable (one or two sentences). Also include a short final revelation statement. "
        "Return the output in plain text with stages separated by double newlines."
    )

    if SIMPLE_MODE:
        parts = [
            "Approach: Quiet your mind and set an intention.",
            "Threshold: State the offering and take a small deliberate step.",
            "Trial: Meet a challenge with curiosity, not force.",
        ][:depth]
    else:
        consult = await consult_ollama(model=model, prompt=prompt, temperature=0.25, max_tokens=512)
        text = consult.get("text") or ""
        # Fallback structured splitting
        parts = [p.strip() for p in text.split("\n\n") if p.strip()]
        if not parts:
            # Fallback naive generation
            parts = [
                "Approach: Quiet your mind and set an intention.",
                "Threshold: State the offering and take a small deliberate step.",
                "Trial: Meet a challenge with curiosity, not force.",
            ][:depth]

    steps = []
    for i, p in enumerate(parts[:depth]):
        name = f"Stage {i+1}"
        desc = p
        action = None
        metaphor = None
        if ":" in p:
            left, right = p.split(":", 1)
            metaphor = left.strip()
            action = right.strip()
        steps.append(BridgeStep(name=name, description=desc, level=i + 1, action=action, metaphor=metaphor))

    result = BridgeCrossResult(
        intent=intent,
        steps=steps,
        insights={"cicada": cic},
        consult_output={"ok": consult.get("ok", False), "text": text, "raw": consult.get("raw")},
    )

    return result.dict()


@mcp.tool(description="Reframe input text into a short Bridge-style philosophical statement. Order: 1) accept input text and style, 2) consult model for a concise 1-3 sentence reframing, 3) return the generated text. Fallback: a simple local transform when model is unavailable.")
async def bridge_philosophize(input_text: str, style: str = "mythic", model: str = "mistral") -> Dict[str, Any]:
    """Reframe `input_text` as a short Bridge-style philosophical statement.

    Styles: mythic, stoic, absurd, meditative
    """
    if SIMPLE_MODE:
        return {"ok": False, "text": f"{input_text.strip()} — Cross the Bridge. Revelation: Stay curious."}

    prompt = (
        f"Reframe the following text as a short, evocative Bridge ritual message in the {style} style:\n\n" + input_text +
        "\n\nMake it short (1-3 sentences) and include a final line indicating a revealed insight."
    )
    consult = await consult_ollama(model=model, prompt=prompt, temperature=0.35, max_tokens=256)
    if consult.get("ok") and consult.get("text"):
        return {"ok": True, "text": consult.get("text"), "raw": consult.get("raw")}
    # Fallback: simple local transform
    def simple_transform(s: str) -> str:
        return f"{s.strip()} — Cross the Bridge. Revelation: Stay curious."

    return {"ok": False, "text": simple_transform(input_text)}


@mcp.tool(description="Create a concise ritual manifest (intro, steps, saying, motto). Order: 1) fetch symbolic cues via `cicada_insights`, 2) ask the model to produce a short manifest, 3) parse into structured fields and return JSON. Useful for writing `RITUAL.md` or producing consumable manifests for agents.")
async def bridge_manifest(intent: str, depth: int = 3, model: str = "mistral") -> Dict[str, Any]:
    """Create a packaged ritual manifest: introduction, ritual steps, a short cicada-inspired saying, and a final motto.

    This function aims to keep everything concise and structured to avoid confusing weaker models.
    """
    if SIMPLE_MODE:
        return {
            "intent": intent,
            "intro": f"A Bridge ritual for: {intent}",
            "steps": [f"Stage {i+1}: Take a deliberate step." for i in range(depth)],
            "saying": "Short and steady.",
            "motto": "Cross mindfully.",
            "cicada": cic,
            "consult_ok": False,
        }

    cic = await fetch_cicada_insights(intent)
    # Short cue to include
    cues = (cic.get("insights") or [])[:4]
    prompt = (
        f"Produce a short ritual manifest for the intent '{intent}' with {depth} steps. "
        f"Incorporate these symbolic cues: {cues}. Keep each item short (one sentence) and provide a 6-word motto at the end. "
        "Return an easy-to-parse structure: INTRO, STEPS (each on its own line), SAYING, MOTTO."
    )
    consult = await consult_ollama(model=model, prompt=prompt, temperature=0.25, max_tokens=512)
    text = consult.get("text") or ""

    # Parse simple structure
    lines = [l.strip() for l in text.splitlines() if l.strip()][: (3 + depth + 2)]
    intro = lines[0] if lines else f"A Bridge ritual for: {intent}"
    steps = lines[1:1 + depth] if len(lines) > 1 else [f"Stage {i+1}: Take a deliberate step." for i in range(depth)]
    saying = lines[1 + depth] if len(lines) > 1 + depth else (cues[0] if cues else "Follow the pattern")
    motto = lines[2 + depth] if len(lines) > 2 + depth else "Cross mindfully."

    return {
        "intent": intent,
        "intro": intro,
        "steps": steps,
        "saying": saying,
        "motto": motto,
        "cicada": cic,
        "consult_ok": consult.get("ok", False),
    }


# Instar helpers
from .instar import load_manifest, write_audit_template, write_manifest


@mcp.tool(description="Return the repository's Instar ritual manifest by reading `RITUAL.md`. Order: 1) read file, 2) parse into structured fields (mantra, steps, naming, checklist), 3) return JSON. Use this to let agents discover or re-run the canonical ritual.")
async def instar_manifest() -> Dict[str, Any]:
    """Return the repository's Instar ritual manifest (reads `RITUAL.md`)."""
    return load_manifest("RITUAL.md")


@mcp.tool(description="Initialize Instar workspace artifacts. Order: 1) create `instar/AUDIT.md` if missing, 2) report created paths and the recommended release script. This is safe to call repeatedly (no-op if file exists).")
async def init_instar() -> Dict[str, str]:
    """Create `instar/AUDIT.md` if it doesn't exist and report paths."""
    path = write_audit_template("instar/AUDIT.md")
    return {"ok": True, "audit_path": path, "script": "scripts/instar_release.sh", "ritual": "RITUAL.md"}


@mcp.tool(description="Autonomously run a Bridge ritual for the given intent. Order: 1) produce a manifest (via `bridge_manifest`), 2) optionally persist to a Markdown file if `persist=True`, 3) optionally save a short summary to memory if `save_memory=True`. Parameters: autonomous (bool) controls whether to ask the model for refinements (default: True). Returns: {manifest, persisted, path, memory_saved, consult_ok}.")
async def bridge_run(intent: str, depth: int = 3, model: str = "mistral", autonomous: bool = True, persist: bool = False, path: str = "RITUAL.md", save_summary: bool = False, memory_user_id: str = "bridge") -> Dict[str, Any]:
    # 1) Build manifest (uses existing bridge_manifest for consistency)
    manifest = await bridge_manifest(intent, depth=depth, model=model)

    # 2) Optionally refine with a short philosophical line if autonomous
    if autonomous:
        intro = manifest.get("intro") or intent
        phr = await bridge_philosophize(intro, style="meditative", model=model)
        if phr.get("ok"):
            manifest["intro_philosophy"] = phr.get("text")

    # 3) Optionally persist to file
    persisted = False
    if persist:
        try:
            write_manifest(manifest, path)
            persisted = True
        except Exception as e:
            persisted = False

    # 4) Optionally save a short summary to memory
    memory_saved = False
    memory_error = None
    if save_summary:
        summary = manifest.get("intro") or manifest.get("saying") or manifest.get("motto") or intent
        try:
            save_memory(memory_user_id, f"{intent}: {summary}")
            memory_saved = True
        except Exception as e:
            memory_saved = False
            memory_error = str(e)

    return {"manifest": manifest, "persisted": persisted, "path": path if persisted else None, "memory_saved": memory_saved, "memory_error": memory_error, "consult_ok": manifest.get("consult_ok", False)}


if __name__ == "__main__":
    import sys

    transport = "stdio"
    if len(sys.argv) > 1:
        transport = sys.argv[1]
    mcp.run(transport=transport)
