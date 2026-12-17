from __future__ import annotations

import copy
import json

import pytest

from graph_scale_dynamics.operations import focus_folds as F
from graph_scale_dynamics.services.api import focus_route


def law(i: int) -> str:
    return f"{i:064x}"


def zone(number: int, laws: int) -> dict:
    members = [law(1000 * number + i) for i in range(laws)]
    return {"number": number, "status": "searched", "laws": members, "codes": {m: f"S1-C1-G{i}" for i, m in enumerate(members)},
            "class": 1, "name": "keeps bcc", "parked": None, "rank": 1, "role": "changes", "strip": [[0.1] * 12] * 8,
            "bar": [["bcc", "moved", [0, 0, 2, 2], 3.0, "3", None]] * 8, "starts": [["bcc", "kept", "nothing", "a dimension"]] * 8,
            "show": {"order": members}, "said": "a sentence the page does not draw " * 4, "words": {"bcc": "kept"} }


def payload(rows: int = 400) -> dict:
    return {"contract": "gsd-map-page-1",
            "focus": {"study": "193", "done": [{"law": law(i), "stage": "mapped", "search": {"steps": list(range(200))}}
                                               for i in range(rows)],
                      "queue": [{"law": law(i), "status": "waiting"} for i in range(rows)],
                      "regions": [{"label": f"Z{i}", "zones": [{"edges": {str(k): {"held": True} for k in range(40)}}]}
                                  for i in range(rows // 10)],
                      "seeded": [{"bundle": "dex_192", "regions": list(range(500))}],
                      "dex_check": {"counts": {"held": rows}, "zone": {"centre": law(1)},
                                    "laws": [{"law": law(i), "verdict": "confirmed"} for i in range(rows)],
                                    "zones": [{"region": f"Z{i}", "centre": law(i)} for i in range(rows // 4)]},
                      "zoning": {"done": False}},
            "groups": {"zones": [zone(n, 3) for n in range(20)] + [zone(100 + n, 1) for n in range(rows // 2)],
                       "classes": [{"number": c, "name": f"C{c}", "parked": None, "strip": [[0.2] * 12] * 8, "laws": 9}
                                   for c in range(30)],
                       "differs": [{"law": law(i), "where": [{"start": "bcc", "what": "word"}]} for i in range(30)],
                       "found": {"classes": [{"name": "K1"}], "outcomes": [{"name": f"O{i}", "readings": i} for i in range(25)]},
                       "unread": [{"law": law(i), "code": "S1-C1-G1"} for i in range(rows)],
                       "made": {law(i): 2.0 for i in range(rows)}, "unsettled": {law(i): ["bcc"] for i in range(50)},
                       "second": {"said": "kept"}},
            "push": {"pushed": [{"law": law(1)}], "now": {"law": law(1)}, "done": [{"law": law(i), "at_n": 65536} for i in range(40)]},
            "strip": {"steps": []}}


def test_every_fold_s_rows_leave_the_payload_and_its_count_stays():
    full = payload()
    kept = copy.deepcopy(full)
    slim = F.slim(full)
    assert full == kept
    assert slim["folded"] == {"done": 400, "queue": 400, "regions": 40, "seeded": 1, "dex_laws": 400, "zones_done": 100,
                              "differs": 30, "outcomes": 25, "unread": 400, "made": 400, "unsettled": 50, "classes": 30,
                              "alone": 200, "pushes_ended": 40}
    assert slim["focus"]["done"] == [] and slim["focus"]["dex_check"]["laws"] == [] and slim["push"]["done"] == []
    assert slim["groups"]["made"] == {} and slim["groups"]["unsettled"] == {}
    assert slim["focus"]["dex_check"]["zone"] == full["focus"]["dex_check"]["zone"]
    assert slim["groups"]["found"]["classes"] == full["groups"]["found"]["classes"]
    assert slim["strip"] == full["strip"] and slim["groups"]["second"] == full["groups"]["second"]


def test_a_zone_of_one_law_and_a_class_keep_what_the_page_counts_by_and_no_zone_keeps_its_undrawn_words():
    slim = F.slim(payload())
    many = [z for z in slim["groups"]["zones"] if not z.get("folded")]
    lone = [z for z in slim["groups"]["zones"] if z.get("folded")]
    assert len(many) == 20 and len(lone) == 200
    assert all(set(z) == set(F.KEPT["alone"]) | {"folded"} for z in lone)
    assert all("strip" in z and "said" not in z and "words" not in z for z in many)
    assert all(set(c) == {"number", "name", "parked", "folded"} for c in slim["groups"]["classes"])


def test_a_fold_gives_back_every_row_as_the_payload_held_it():
    full = payload()
    assert F.fold(full, "done")["rows"] == full["focus"]["done"]
    alone = F.fold(full, "alone")
    assert alone["count"] == 200 and all(len(z["laws"]) == 1 and "strip" in z and "said" in z for z in alone["rows"])
    assert F.fold(full, "unsettled")["rows"] == full["groups"]["unsettled"]
    assert F.fold({"focus": {}}, "done") == {"contract": F.CONTRACT, "name": "done", "count": 0, "rows": []}
    with pytest.raises(ValueError, match="no fold named"):
        F.fold(full, "everything")


def test_the_slim_payload_is_under_its_bound_where_the_full_one_is_ten_times_over():
    full = payload(2000)
    assert F.size_of(full) > 10 * F.BOUND
    assert F.size_of(F.slim(full)) < F.BOUND


def test_an_empty_list_is_not_folded_so_an_empty_fold_still_says_nothing():
    found = F.slim({"focus": {"done": [], "queue": [{"law": law(1)}]}, "groups": {"zones": [zone(1, 2)], "made": {}}})
    assert found["folded"] == {"queue": 1}


def test_the_route_serves_the_slim_payload_and_a_fold_by_its_name(monkeypatch):
    full = payload()
    monkeypatch.setattr(focus_route, "answer", lambda repo: copy.deepcopy(full))
    assert focus_route.slim_answer(None) == F.slim(full)
    assert focus_route.fold_of(None, {"name": ["regions"]})["rows"] == full["focus"]["regions"]
    with pytest.raises(ValueError, match="name a fold"):
        focus_route.fold_of(None, {"name": ["nothing"]})


class Handler:
    def __init__(self, path: str):
        self.path = path
        self.sent = None

    def _json(self, body, status=200):
        self.sent = (status, json.loads(json.dumps(body, default=str)))


class NoRepo:
    def __init__(self, path):
        pass

    def __enter__(self):
        return None

    def __exit__(self, *exc):
        return False


def test_get_answers_the_fold_route_and_refuses_a_fold_it_does_not_know(monkeypatch):
    full = payload()
    monkeypatch.setattr(focus_route, "answer", lambda repo: copy.deepcopy(full))
    monkeypatch.setattr(focus_route, "Repo", NoRepo)
    asked = Handler("/api/focus/fold?name=differs")
    focus_route.get(asked, "db", ["api", "focus", "fold"])
    assert asked.sent[0] == 200 and asked.sent[1]["count"] == 30 and asked.sent[1]["name"] == "differs"
    wrong = Handler("/api/focus/fold?name=nothing")
    focus_route.get(wrong, "db", ["api", "focus", "fold"])
    assert wrong.sent[0] == 400 and "name a fold" in wrong.sent[1]["error"]
    page = Handler("/api/focus")
    focus_route.get(page, "db", ["api", "focus"])
    assert page.sent[0] == 200 and page.sent[1]["folded"]["done"] == 400 and page.sent[1]["focus"]["done"] == []
