from __future__ import annotations

from graph_scale_dynamics.operations import dex_groups, zoning

CHECKED = "2026-12-11T10:01:00Z"


def _zone(number, laws, parked=None):
    return {"number": number, "class": number, "name": f"class {number}", "laws": laws, "codes": {}, "parked": parked}


def _state(*, second=None, seeded=None, unplaced=("x",)):
    zones = [_zone(1, ["a", "b"]), _zone(2, ["k"], parked="a lattice kept")]
    laws = {law: {"verdict": "confirmed"} for law in ["a", "b", "k", *unplaced]}
    laws["no"] = {"verdict": "denied"}
    return {"study": "193", "dex_first": True, "events": [],
            "seeded": seeded or [{"bundle": "dex_192", "selected": True}],
            "dex_check": {"laws": laws, "done_utc": CHECKED},
            "dex_groups": {"zones": zones, "classes": [],
                           "second": second if second is not None else {"n": 16384, "seeds": 3, "wanted": 3, "read": 3,
                                                                        "waiting": 0, "done_utc": CHECKED}},
            "zones": [{"centre": "a", "stage": "mapped", "members": ["b"]}], "current": None, "aside": []}


def test_a_law_in_no_zone_is_named_once_the_classing_has_nothing_left_and_holds_nothing_open():
    found = zoning.reading(_state())
    assert found["zones"]["left"] == 0 and found["by"]["not read"] == 2
    assert found["done"] is True
    assert found["in_no_zone"]["laws"] == 1 and found["in_no_zone"]["listed"] == ["x"]
    assert found["said"].endswith("; 1 in no zone"), "the denied law is no law in no zone"
    waiting = zoning.reading(_state(second={"n": 16384, "seeds": 3, "wanted": 3, "read": 1, "waiting": 2,
                                            "since_utc": CHECKED}))
    assert waiting["done"] is False and waiting["in_no_zone"] is None, "a law still being classed is waited for"


def test_a_law_let_go_is_no_law_of_the_zoning():
    let_go = [{"bundle": "dex_192", "selected": True},
              {"bundle": "dex_190", "selected": False, "laws_let_go": ["x"]}]
    state = _state(seeded=let_go, second={"n": 16384, "seeds": 3, "wanted": 3, "read": 1, "waiting": 2,
                                          "since_utc": CHECKED})
    assert "x" not in zoning.of_laws(state)
    assert zoning.reading(state)["done"] is True, "only the denied law is unplaced, as before"
    assert zoning.reading(_state(unplaced=()))["in_no_zone"] is None


def test_the_zone_row_ends_and_names_them_and_the_push_row_has_a_pace():
    state = _state()
    zoning.keep(state)
    state["pushed"] = [{"law": f"p{i}", "by": "zone S193-C8-1", "since": "2026-12-11T10:00:00Z", "until": 65536}
                       for i in range(3)]
    state["pushed_done"] = [{"law": "q", "by": "zone S193-C8-2", "since": "2026-12-11T10:00:00Z",
                             "ended_utc": "2026-12-11T12:00:00Z", "until": 65536}]
    check = {"done": 5, "of": 5, "run_here": 1, "run_here_laws": ["a"], "carried": 4, "cannot": 0, "classed": 4,
             "to_class": 4, "by_n": [{"n": 4096, "running": 0, "left_seconds": 0.0, "rough": False, "by_record": 0}]}
    state["dex_check"]["laws"]["a"]["at"] = "2026-12-11T10:00:30Z"
    found = dex_groups.timeline(state, check, now="2026-12-11T14:00:00Z")
    zone, push = found[3], found[4]
    assert zone["state"] == "done" and zone["share"] == 1.0
    assert zone["in_no_zone"]["listed"] == ["x"]
    assert push["state"] == "under way" and (push["done"], push["of"]) == (1, 4)
    assert push["left_seconds"] == 3 * 4 * 3600.0, "one push ended in the four hours since the first began: three more"
    assert dex_groups.push_left(0, 3, 3600.0) is None and dex_groups.push_left(2, 0, 3600.0) is None
