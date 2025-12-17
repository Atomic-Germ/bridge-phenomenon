"""Utilities to fetch and summarize content from the cicada3301 repository.

The functions intentionally summarize instead of quoting large sections verbatim so the ritual outputs stay compact.
"""

from typing import Dict, Any, Optional
import os
try:
    import httpx
except Exception:
    httpx = None
import json
import time
from .consult import consult_ollama

CACHE_DIR = ".bridge_cache"
os.makedirs(CACHE_DIR, exist_ok=True)
CACHE_PATH = os.path.join(CACHE_DIR, "cicada_readme.md")
CACHE_TTL = 60 * 60 * 24  # 1 day

RAW_README_URLS = [
    "https://raw.githubusercontent.com/nexon33/cicada3301/main/README.md",
    "https://raw.githubusercontent.com/nexon33/cicada3301/master/README.md",
]


async def _fetch_raw_readme() -> Optional[str]:
    # Try local cache first
    try:
        if os.path.exists(CACHE_PATH):
            mtime = os.path.getmtime(CACHE_PATH)
            if time.time() - mtime < CACHE_TTL:
                with open(CACHE_PATH, "r", encoding="utf-8") as f:
                    return f.read()
    except Exception:
        pass

    # Try to fetch from upstream
    if httpx is None:
        return None
    async with httpx.AsyncClient(timeout=20) as client:
        for url in RAW_README_URLS:
            try:
                r = await client.get(url)
                if r.status_code == 200 and r.text.strip():
                    content = r.text
                    try:
                        with open(CACHE_PATH, "w", encoding="utf-8") as f:
                            f.write(content)
                    except Exception:
                        pass
                    return content
            except Exception:
                continue
    return None


async def fetch_cicada_insights(topic: str = "") -> Dict[str, Any]:
    """Fetch README and ask the model for a concise set of insights relevant to `topic`."""
    raw = await _fetch_raw_readme()
    if not raw:
        return {"ok": False, "error": "fetch_failed", "summary": "Could not fetch cicada3301 content."}

    prompt = (
        "You are an assistant specialized in extracting short, usable insights for metaphors and rituals. "
        "Summarize the following content into up to 6 concise insights that could be used as symbolic cues for a Bridge ritual. "
        "If a `topic` is provided, highlight any lines relevant to that topic. Do not output long verbatim quotes—provide summaries with short (<= 120 char) quoted excerpts when necessary.\n\n"
    )
    if topic:
        prompt += f"Topic: {topic}\n\n"
    text_snippet = raw[:8000]
    prompt += "Content:\n---\n" + text_snippet + "\n---\nProvide JSON with keys: summary (short paragraph), insights (list of short strings, max 6), highlights (list of {excerpt, line_hint})."

    # Ask Ollama (if available) to generate structured output
    consult = await consult_ollama(model="mistral", prompt=prompt, temperature=0.2, max_tokens=512)
    if not consult.get("ok"):
        # Fallback lightweight extraction
        lines = [l.strip() for l in raw.splitlines() if l.strip()][:40]
        insights = lines[:6]
        return {"ok": True, "summary": "(fallback) Short excerpts from cicada readme.", "insights": insights}

    text = consult.get("text", "")
    # Try to extract a JSON blob from LLM output
    import re
    m = re.search(r"\{[\s\S]*\}", text)
    if m:
        try:
            obj = json.loads(m.group(0))
            obj["raw"] = text
            obj["ok"] = True
            return obj
        except Exception:
            pass
    # Otherwise return text in summary
    return {"ok": True, "summary": text[:1000], "insights": text.splitlines()[:6], "raw": text}
