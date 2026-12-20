from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TREE = ROOT / "docs" / "roadmap"


def test_every_file_of_the_tree_says_at_its_top_whether_it_is_built():
    files = sorted(TREE.rglob("*.md"))
    assert len(files) >= 10
    for path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        assert lines and lines[0].startswith("# "), f"{path.relative_to(ROOT)} has no title"
        assert any(line.startswith("Status: ") for line in lines[:5]), f"{path.relative_to(ROOT)} has no Status line"
        assert len("\n".join(lines)) > 200, f"{path.relative_to(ROOT)} is empty"
        assert re.fullmatch(r"[a-z0-9_]+\.md", path.name) or path.name == "README.md", path.name


def test_every_area_is_listed_in_the_tree_s_own_page():
    index = (TREE / "README.md").read_text(encoding="utf-8")
    areas = sorted(p.name for p in TREE.iterdir() if p.is_dir())
    assert areas == sorted(["cleaning", "dashboard", "far", "fleet", "instrument", "measurements", "pictures", "science"])
    for area in areas:
        assert f"`{area}/`" in index, area


def test_the_shared_page_keeps_what_a_release_owns_and_points_at_the_tree():
    roadmap = (ROOT / "docs" / "ROADMAP.md").read_text(encoding="utf-8")
    for kept in ("## The thread", "## Questions for the operator", "## Planned builds, in order",
                 "## The tree of ideas", "## Standing constraints", "## Build cadence"):
        assert kept in roadmap, kept
    for moved in ("## Unscheduled", "## The far road", "## Open questions, gated on data", "## The cleaning road"):
        assert moved not in roadmap, f"{moved} lives in docs/roadmap/ since 1050"
    assert (TREE / "measurements" / "measurement_register.md").is_file(), "the operator's file is the tree's first"
