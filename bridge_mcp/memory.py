import json
import os
from typing import List

MEMORY_PATH = ".bridge_memories.json"


def _load_store() -> dict:
    if os.path.exists(MEMORY_PATH):
        try:
            with open(MEMORY_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def _save_store(d: dict) -> None:
    with open(MEMORY_PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)


def save_memory(user_id: str, memory: str) -> None:
    d = _load_store()
    d.setdefault(user_id, []).append({"memory": memory})
    _save_store(d)


def recall_memories(user_id: str) -> List[str]:
    d = _load_store()
    return [m.get("memory") for m in d.get(user_id, [])]
