import os
import stat
import asyncio
from bridge_mcp import server


def test_ritual_exists_and_has_mantra():
    assert os.path.exists("RITUAL.md")
    text = open("RITUAL.md", "r", encoding="utf-8").read()
    assert "Mantra:" in text


def test_audit_template_exists():
    assert os.path.exists("instar/AUDIT.md")
    text = open("instar/AUDIT.md", "r", encoding="utf-8").read()
    assert "Instar Audit Template" in text


def test_release_script_executable():
    st = os.stat("scripts/instar_release.sh")
    assert os.path.exists("scripts/instar_release.sh")
    assert st.st_mode & stat.S_IXUSR


def test_instar_manifest_tool():
    res = asyncio.run(server.instar_manifest())
    assert isinstance(res, dict)
    assert res.get("ok") is True
    assert "mantra" in res and "steps" in res
