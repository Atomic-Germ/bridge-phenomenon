import os
import re
from typing import Dict, Any, List


def load_manifest(path: str = "RITUAL.md") -> Dict[str, Any]:
    if not os.path.exists(path):
        return {"ok": False, "error": "missing_file", "path": path}

    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    def find_heading(h: str) -> int:
        m = re.search(rf"^##\s*{re.escape(h)}", text, flags=re.MULTILINE | re.IGNORECASE)
        return m.start() if m else -1

    # Extract mantra
    mantra = None
    m = re.search(r"\*\*Mantra:\*\*\s*(.+)", text)
    if m:
        mantra = m.group(1).strip()

    # Extract steps under 'Ritual' heading
    steps: List[str] = []
    m_steps = re.search(r"##\s*Ritual[\s\S]*?##", text + "\n## END", flags=re.IGNORECASE)
    if m_steps:
        block = m_steps.group(0)
        for li in re.findall(r"^\s*\d+\.\s*(.+)$", block, flags=re.MULTILINE):
            steps.append(li.strip())

    # Extract naming conventions block
    naming = {}
    m_naming = re.search(r"##\s*Naming & Tagging Conventions[\s\S]*?##", text + "\n## END", flags=re.IGNORECASE)
    if m_naming:
        block = m_naming.group(0)
        # find lines like 'Branches: `instar/v{N}`'
        for k, val in re.findall(r"^\s*-\s*(.+?):\s*`([^`]+)`", block, flags=re.MULTILINE):
            naming[k.strip().lower()] = val.strip()

    # Checklist
    checklist = re.findall(r"^- \[ \] (.+)$", text, flags=re.MULTILINE)

    # Release snippet (code block)
    snippet = None
    m_snip = re.search(r"##\s*Release snippet[\s\S]*?\n```sh\n([\s\S]+?)\n```", text, flags=re.IGNORECASE)
    if m_snip:
        snippet = m_snip.group(1).strip()

    return {
        "ok": True,
        "mantra": mantra,
        "steps": steps,
        "naming": naming,
        "checklist": checklist,
        "release_snippet": snippet,
        "raw": text,
    }


def write_audit_template(path: str = "instar/AUDIT.md") -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        return path
    content = "# Instar Audit Template\n\nSummary: (1-2 sentences describing the audit focus)\n\nCandidates:\n- (file/path) — reason\n\nRationale:\n- Why these candidates? What patterns, smells, or metrics point here?\n\nRisk Assessment:\n- Potential regressions and how to mitigate them\n\nAcceptance Criteria:\n- Tests or checks that must pass for the change to be considered successful\n\nProposed Steps:\n1. Create `instar/v{N}/{topic}` branch\n2. Implement small, test-backed change\n3. Open PR with description and checklist\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path
