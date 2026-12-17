from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "graph_scale_dynamics" / "resources" / "ui"
SHELL = (UI / "index.html").read_text(encoding="utf-8")
SCRIPT = (UI / "map.js").read_text(encoding="utf-8")
STYLE = (UI / "system.css").read_text(encoding="utf-8")


def _page(name: str) -> str:
    return SHELL.split(f'<main id="{name}"', 1)[1].split("</main>", 1)[0]


def _boxes(page: str) -> list[str]:
    return re.findall(r'<section class="panel[^"]*">\s*(?:<div[^>]*>\s*)*(?:<details[^>]*><summary[^>]*>)?<h2[^>]*>([^<]+)', page)


def test_the_dex_page_is_twice_home_s_boxes_and_no_more():
    home, dex = _page("gsdHome"), _page("gsdMap")
    assert home.count('<section class="panel') == 5, "Home is five boxes: the landscape, the Top 100, the ladder, the gates, now researching"
    assert dex.count('<section class="panel') == 2 * home.count('<section class="panel'), (
        "the Dex page is twice Home's boxes: a thing added to the page goes into the box it belongs to")
    assert [name.strip() for name in _boxes(dex)] == [
        "The dex", "In: the import folder", "Syncing to the dex", "Working now", "In focus", "The push", "Classes",
        "Class ranges", "The record read again", "What the classes tell"]


def test_every_place_the_page_writes_into_is_in_its_shell_once():
    written = set(re.findall(r"put\('(map[A-Za-z]+)'", SCRIPT)) | set(re.findall(r"count\('(map[A-Za-z]+)'", SCRIPT))
    dex = _page("gsdMap")
    assert len(written) >= 24, sorted(written)
    for name in sorted(written):
        assert dex.count(f'id="{name}"') == 1, f"{name} is written by the page and stands {dex.count(f'id={chr(34)}{name}{chr(34)}')} times in its shell"


def test_a_list_that_grows_with_the_study_scrolls_inside_its_box_or_waits_behind_a_fold():
    dex = _page("gsdMap")
    bounded = set(re.findall(r'id="(map[A-Za-z]+)" class="dex-scroll"', dex))
    assert {"mapWorking", "mapCurrent", "mapFocusList", "mapQueue", "mapDone", "mapPush", "mapPushEnded", "mapRegister",
            "mapGroups", "mapZonesDone", "mapRegions", "mapVerify", "mapDexLaws"} <= bounded, sorted(bounded)
    folded = set(re.findall(r'<details class="dex-fold" id="[A-Za-z]+"><summary[^>]*>.*?</summary><div id="(map[A-Za-z]+)"', dex))
    assert {"mapFocusList", "mapQueue", "mapDone", "mapPushEnded", "mapZonesDone", "mapRegions", "mapLegend",
            "mapDexLaws"} <= folded, sorted(folded)
    assert " open" not in "".join(re.findall(r"<details[^>]*>", dex)), "the page opens with every fold closed"
    rule = re.search(r"\.dex-scroll\{([^}]*)\}", STYLE)
    assert rule and "max-height" in rule.group(1) and "overflow-y:auto" in rule.group(1), "a box's list is held to a height"


def test_what_a_heading_explains_is_on_its_line_not_under_it():
    dex = _page("gsdMap")
    assert '<div class="muted">' not in dex, "no paragraph of how-to stands under a heading of the Dex page"
    assert dex.count("<h2 title=") == 10, "every box says what it is on its heading's own line"
