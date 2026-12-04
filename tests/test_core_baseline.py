"""Guard the documented dcc-mcp-core baseline across repo metadata.

The organization baseline is >=0.22.2. Core keeps Python 3.7 compatibility
through 2026-12-31, so every public declaration must name that baseline and
must not drop the Python 3.7 note.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
MIN_CORE = (0, 22, 2)


def _version(text: str) -> tuple:
    return tuple(int(part) for part in re.findall(r"\d+", text)[:3])


def _read(path: str) -> str:
    return (REPO_ROOT / path).read_text(encoding="utf-8")


def test_readme_declares_current_core_baseline() -> None:
    match = re.search(r"dcc-mcp-core\s*>=\s*([\d.]+)", _read("README.md"))
    assert match, "README.md does not declare a dcc-mcp-core minimum version"
    assert _version(match.group(1)) >= MIN_CORE, (
        "README.md dcc-mcp-core floor is below {}".format(".".join(map(str, MIN_CORE)))
    )


def test_readme_keeps_python37_compatibility_note() -> None:
    readme = _read("README.md")
    assert re.search(r"Python\s+3\.7", readme), (
        "README.md must keep the Python 3.7 compatibility note"
    )


def test_skill_compatibility_declares_current_core_baseline() -> None:
    for skill in ("maya-mgear", "mgear-import-to-scene"):
        path = REPO_ROOT / "skill" / skill / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        frontmatter = yaml.safe_load(text.split("---", 2)[1])
        compatibility = frontmatter.get("compatibility", "")
        match = re.search(r"dcc-mcp-core\s+([\d.]+)\+?", compatibility)
        assert match, "{}: no dcc-mcp-core version in compatibility".format(skill)
        assert _version(match.group(1)) >= MIN_CORE, (
            "{}: compatibility floor below baseline".format(skill)
        )


def test_marketplace_declares_current_core_baseline() -> None:
    data = json.loads(_read("marketplace.json"))
    for entry in data["entries"]:
        minimum = entry.get("min_core_version")
        assert minimum, "marketplace entry {} lacks min_core_version".format(
            entry["name"]
        )
        assert _version(minimum) >= MIN_CORE, (
            "marketplace min_core_version below baseline"
        )
