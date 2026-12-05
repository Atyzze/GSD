from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.operations import law_place, push
from graph_scale_dynamics.services.api import focus_route

ROOT = Path(__file__).resolve().parents[2]
STATE = {"campaigns": {"P": "10"},
         "pushed": [{"law": "a" * 64, "of": "5", "label": "S186-Z10-G0", "by": "the operator", "to": 4194304,
                     "since": "2026-12-04T21:06:25Z"},
                    {"law": "b" * 64, "of": "5", "label": "S186-Z4-G0", "by": "class K1: its central law, to the N limit",
                     "since": "2026-12-04T18:44:30Z"}],
         "depth_now": {"law": "a" * 64, "campaign": "10", "since": "2026-12-04T21:06:28Z"},
         "pushed_done": [{"law": f"{i:064x}", "of": "8", "label": f"S186-C8-G{i}", "at_n": 65536, "rule": "ceiling"}
                         for i in range(25)]}


def test_the_list_says_what_the_push_holds_runs_and_ended():
    found = push.listing(STATE)
    assert found["contract"] == push.LIST_CONTRACT
    assert [e["label"] for e in found["pushed"]] == ["S186-Z10-G0", "S186-Z4-G0"], "in the order the push takes them"
    assert found["pushed"][0]["ceiling"] == 4194304 and found["pushed"][1]["ceiling"] == push.CEILING
    assert found["now"]["law"] == "a" * 64 and found["now"]["campaign"] == "5" and found["now"]["pushed_in"] == "10", (
        "the law pushed now, named where it was found and where it is pushed")
    assert len(found["done"]) == push.ENDED_SHOWN and found["done"][-1]["label"] == "S186-C8-G24"
    assert push.listing(None) == {"contract": push.LIST_CONTRACT, "pushed": [], "now": None, "done": []}


def test_the_dex_page_and_the_law_page_read_that_list():
    assert focus_route.push_of(STATE) == push.listing(STATE)
    assert law_place.pushed_of(STATE, "b" * 64)["listed"] and law_place.pushed_of(STATE, "b" * 64)["to"] == push.CEILING
    assert law_place.pushed_of(STATE, f"{3:064x}") == {"listed": False, "ended_at": 65536, "rule": "ceiling",
                                                        "ended_utc": None}
    page = (ROOT / "graph_scale_dynamics" / "resources" / "ui" / "index.html").read_text(encoding="utf-8")
    script = (ROOT / "graph_scale_dynamics" / "resources" / "ui" / "map.js").read_text(encoding="utf-8")
    assert 'id="mapPush"' in page and 'id="mapPushEnded"' in page and "mapDepth" not in page + script, (
        "the depth worker's two panels, whose worker takes no law, are the push list and the pushes ended")
    assert "depth worker takes one law" not in script
