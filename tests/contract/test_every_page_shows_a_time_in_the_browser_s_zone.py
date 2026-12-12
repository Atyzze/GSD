from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "graph_scale_dynamics" / "resources" / "ui"
CUT_AS_TEXT = re.compile(r"""replace\(\s*(['"])T\1\s*,\s*(['"]) \2\s*\)|replace\(\s*(['"])Z\3\s*,\s*(['"])\4\s*\)""")


def _cut(text: str) -> list[int]:
    return [text.count("\n", 0, found.start()) + 1 for found in CUT_AS_TEXT.finditer(text)]


def test_no_page_prints_a_record_s_utc_stamp_as_text():
    found = {}
    for file in sorted(UI.iterdir()):
        if file.suffix in (".js", ".html") and file.is_file():
            lines = _cut(file.read_text(encoding="utf-8"))
            if lines:
                found[file.name] = lines
    assert found == {}, (
        "a record's time is shown through the one helper the header clock uses (clockLocal, in the browser's own "
        f"zone); these lines cut a UTC stamp as text: {found}")


def test_the_check_finds_each_way_a_stamp_was_cut_before():
    assert _cut("a\nString(e.since||'').replace('T',' ').replace('Z','')") == [2, 2]
    assert _cut('x.replace("T", " ")') == [1]
    assert _cut("String(id).slice(0,16)") == [], "a law's id cut short is no time"
