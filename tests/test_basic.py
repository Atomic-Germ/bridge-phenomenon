import asyncio
from bridge_mcp import server


def test_bridge_intro():
    res = asyncio.run(server.bridge_introduce())
    assert isinstance(res, str)
    assert "Bridge" in res


def test_bridge_cross_minimal():
    out = asyncio.run(server.bridge_cross("test intent", depth=2))
    assert out["intent"] == "test intent"
    assert len(out["steps"]) >= 1
    # ensure fields that help weaker models are present
    for s in out["steps"]:
        assert "description" in s and "action" in s and "metaphor" in s


def test_memory_save_and_recall():
    uid = "tester"
    asyncio.run(server.remember_preference(uid, "likes ritual brevity"))
    mems = asyncio.run(server.recall_preferences(uid))
    assert any("ritual brevity" in m for m in mems)


def test_mode_manager_prepare():
    payload = asyncio.run(server.mode_manager_prepare_memory("tester", "prefers concise rituals"))
    assert "payload" in payload and "note" in payload


def test_bridge_philosophize():
    out = asyncio.run(server.bridge_philosophize("Find the path.", style="mythic"))
    assert isinstance(out.get("text"), str) and len(out.get("text")) > 0


def test_bridge_manifest():
    m = asyncio.run(server.bridge_manifest("clarify a decision", depth=2))
    assert m.get("intent") == "clarify a decision"
    assert "intro" in m and "steps" in m and "motto" in m
