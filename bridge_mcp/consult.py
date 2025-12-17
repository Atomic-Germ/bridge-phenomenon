"""Ollama consult utilities.

Provides `consult_ollama` which tries an HTTP API then falls back to the `ollama` CLI.
Returns dictionaries with at least an `ok` boolean and `text` when available.
"""

import os
import asyncio
from typing import Optional, Dict, Any
try:
    import httpx
except Exception:
    httpx = None

OLLAMA_HTTP_ENV = os.getenv("OLLAMA_HTTP", "http://127.0.0.1:11434")


async def _ollama_http_generate(model: str, prompt: str, temperature: float, max_tokens: int, timeout: float = 30.0) -> Dict[str, Any]:
    if httpx is None:
        raise RuntimeError("httpx is not installed; HTTP Ollama integration unavailable")
    url = f"{OLLAMA_HTTP_ENV}/api/generate"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    async with httpx.AsyncClient(timeout=timeout) as client:
        r = await client.post(url, json=payload)
        r.raise_for_status()
        return r.json()


async def _ollama_cli_generate(model: str, prompt: str, timeout: float = 30.0) -> Dict[str, Any]:
    # Fallback to `ollama` CLI if available. Try generate or run commands.
    proc = await asyncio.create_subprocess_exec(
        "ollama",
        "generate",
        model,
        "--prompt",
        prompt,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        raise
    if proc.returncode != 0:
        raise RuntimeError(f"ollama CLI error: {err.decode().strip()}")
    return {"text": out.decode().strip()}


async def consult_ollama(model: str, prompt: str, temperature: float = 0.7, max_tokens: int = 512) -> Dict[str, Any]:
    """Try Ollama HTTP API, then CLI fallback. Returns a dict with keys 'ok', 'text' and 'raw'."""
    # 1) Try HTTP API
    try:
        raw = await _ollama_http_generate(model, prompt, temperature, max_tokens)
        # Try to extract text
        text = None
        if isinstance(raw, dict):
            if "text" in raw:
                text = raw["text"]
            elif "results" in raw and isinstance(raw["results"], list):
                parts = []
                for r in raw["results"]:
                    if isinstance(r, dict):
                        parts.append(r.get("text") or r.get("content") or "")
                text = "".join(parts)
            elif "choices" in raw and isinstance(raw["choices"], list):
                ch0 = raw["choices"][0]
                if isinstance(ch0, dict):
                    text = ch0.get("message", {}).get("content") or ch0.get("text")
        if text is None:
            text = str(raw)
        return {"ok": True, "text": text, "raw": raw}
    except Exception as e_http:
        # 2) Try CLI
        try:
            raw = await _ollama_cli_generate(model, prompt)
            text = raw.get("text")
            return {"ok": True, "text": text, "raw": raw}
        except Exception as e_cli:
            return {"ok": False, "error": "no_ollama", "details": {"http_error": str(e_http), "cli_error": str(e_cli)}}
