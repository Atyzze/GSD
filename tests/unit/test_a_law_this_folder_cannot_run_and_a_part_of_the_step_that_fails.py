from __future__ import annotations

import pytest

from graph_scale_dynamics.db.connection import DatabaseOperationalError
from graph_scale_dynamics.operations import dex_check, focus, lifecycle_recovery, step_parts, zoning

WHITELIST = ["edge_count", "degree_anchor", "triangle_count", "square_count"]
CURVED = {"dsl_version": 1, "init": "empty",
          "dynamics": {"beta": 4.0, "kind": "equilibrium", "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15},
                       "sweeps": 250},
          "terms": [{"coeff": {"c0": 1.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 6}},
                    {"coeff": {"c0": -0.0208333333333, "scale": "one"}, "op": "ollivier_curvature", "params": {}},
                    {"coeff": {"c0": 1.0, "scale": "one"}, "op": "triangle_count", "params": {}}]}
PLAIN = dict(CURVED, terms=[CURVED["terms"][0], CURVED["terms"][2]])


class _Rows:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class _Decided:
    def __init__(self, row):
        self.row = row

    def execute(self, sql, args=()):
        assert "engine_decisions_latest" in sql
        return _Rows(self.row)


class _Repo:
    def __init__(self, row=None, specs=None):
        self.conn, self.specs = _Decided(row), specs or {}

    def measurements(self, law, version, campaign):
        return []

    def campaign(self, campaign_id):
        return {"spec": {"complexity_budget": 7, "operator_whitelist": WHITELIST}}

    def candidate(self, law, campaign=None):
        return None if law not in self.specs else {"spec": self.specs[law]}


def _zone(number, laws, parked=None, **more):
    return dict({"number": number, "class": number, "name": f"class {number}", "laws": laws, "codes": {},
                 "parked": parked}, **more)


def _state(zones, done=(), extra=()):
    laws = {law: {"verdict": "confirmed", "sizes": [4096]} for zone in zones for law in zone["laws"]}
    laws.update({law: {"verdict": "unmatched", "sizes": []} for law in extra})
    return {"study": "184", "dex_first": True, "events": [],
            "seeded": [{"bundle": "dex_183", "selected": True, "campaign": "8", "laws": {law: {} for law in laws}}],
            "dex_check": {"laws": laws, "done_utc": "2026-12-02T12:00:00Z"},
            "dex_groups": {"zones": zones, "classes": []}, "zones": list(done), "current": None, "aside": []}


def test_a_law_the_engine_stopped_with_no_size_is_read_as_stopped_and_raises_nothing():
    stopped = _Repo({"action": "stop", "rule": "invalid_spec", "at_n": None})
    assert focus.verdict(stopped, "8", "c9b022c38d40", 16384) == "stopped: invalid_spec", (
        "study 183's bundle of 2026-12-02 04:05Z: the one free law after its last zone, S176-C15-G7, stopped as "
        "invalid with no size; this line raised a TypeError on every step from 00:02")
    assert focus.verdict(_Repo({"action": "stop", "rule": "too_dense", "at_n": 1024}), "8", "a", 16384) == (
        "stopped: too_dense at 1,024")
    assert focus.stopped_words({"rule": None, "at_n": None}) == "stopped" == focus.stopped_words(None)


def test_what_this_folder_cannot_run_is_what_its_engine_would_refuse():
    spec = {"complexity_budget": 7, "operator_whitelist": WHITELIST}
    assert dex_check.problems_here(spec, PLAIN) == []
    found = dex_check.problems_here(spec, CURVED)
    assert found == ["operator 'ollivier_curvature' is not whitelisted for this campaign"], found
    assert dex_check.problems_here(spec, None) == [] and dex_check.problems_here(spec, {}) == []
    state = _state([_zone(1, ["a"])], extra=["curved"])
    said = dex_check.cannot_run(_Repo(specs={"a": PLAIN, "curved": CURVED}), state)
    assert said == {"curved": found[0]} == dex_check.cannot(state)
    assert [e["cannot_run"] for e in state["events"]] == ["curved"], "said once"
    assert dex_check.cannot_run(_Repo(specs={}), state) == said and len(state["events"]) == 1, (
        "read once for the laws the check holds, not on every step")


def test_a_law_that_cannot_run_here_is_placed_and_does_not_hold_the_zoning_open():
    zones = [_zone(1, ["a"]), _zone(2, ["k"], parked="a lattice kept")]
    mapped = [{"centre": "a", "stage": "mapped", "members": []}]
    state = _state(zones, done=mapped, extra=["curved"])
    before = zoning.reading(state)
    assert before["by"]["not read"] == 1 and before["done"] and before["in_no_zone"]["listed"] == ["curved"], (
        "as study 183 stood, one law the check could not read held its zoning open for good; since 1072 a judged "
        "law in no zone is named once the classing has nothing left to read, and holds nothing open")
    assert "cannot run here" not in before["by"], "a study with no such law reads as it did"
    state[dex_check.CANNOT] = {"of": 3, "campaign": "8", "laws": {"curved": "operator 'ollivier_curvature' is not whitelisted"}}
    assert zoning.of_laws(state) == {"a": "mapped", "k": "parked", "curved": "cannot run here"}
    after = zoning.keep(state)
    assert after["by"]["cannot run here"] == 1 and after["by"]["not read"] == 0
    assert after["done"] and after["done_utc"] and after["in_no_zone"] is None, after["said"]
    assert after["said"] == "the zoning is done: every law is 1 parked, 1 mapped, 1 cannot run here"
    assert zoning.WORDS[zoning.CANNOT].startswith("this folder's design leaves out")
    alone = _state([_zone(1, ["a"]), _zone(3, ["curved"])], done=mapped)
    alone[dex_check.CANNOT] = {"of": 2, "campaign": "8", "laws": {"curved": "not whitelisted"}}
    found = zoning.reading(alone)
    assert found["zones"]["left"] == 0 and found["zones"]["passed_over"] == 1 and found["done"], (
        "a candidate zone that holds nothing but such a law is passed over, not left to search")


def test_a_study_that_zones_takes_nothing_after_its_last_zone_unless_its_design_asks_for_the_score():
    state = _state([_zone(1, ["a"])])
    assert dex_check.zones_only(state)
    assert focus.free_laws(None, state, [{"candidate_id": "x", "campaign": "5", "score": 9}]) == []
    assert focus._chosen(None, dict(state, zone_chosen={"chosen": None}), None, [
        {"candidate_id": "x", "campaign": "5", "score": 9}]) is None, "no zone taken, none aside: nothing is chosen"
    asked = dict(state, plan={"search": {"after_zones": "score"}})
    assert not dex_check.zones_only(asked), "a design may still ask for the best scoring law after its zones"
    assert not dex_check.zones_only({"study": "177", "dex_first": True}), "a folder with no dex read in takes laws by score"
    assert not dex_check.zones_only({"study": "176"})


def _raises(kind):
    def call():
        raise kind("its reading is not there")
    return call


def test_a_part_that_fails_is_put_back_noted_with_its_place_and_cleared_when_it_passes():
    state = {"zones": [1], "events": []}

    def half_done():
        state["zones"].append(2)
        state["current"] = {"law": "x"}
        raise KeyError("central")

    assert step_parts.guarded(None, state, "the search of S183-C8-G1006", half_done, default=0) == 0
    assert state["zones"] == [1] and "current" not in state, "what the part had changed is put back"
    held = step_parts.failing(state)["the search of S183-C8-G1006"]
    assert held["times"] == 1 and held["error"] == "KeyError: 'central'" and held["since"] == held["last"]
    assert held["where"] is None, "no line of this tree is on the way of a failure made in a test"
    step_parts.guarded(None, state, "the search of S183-C8-G1006", half_done, default=0)
    again = step_parts.failing(state)["the search of S183-C8-G1006"]
    assert again["times"] == 2 and again["since"] == held["since"]
    assert step_parts.words(state).startswith("the search of S183-C8-G1006 has failed 2 times since ")
    assert step_parts.guarded(None, state, "the search of S183-C8-G1006", lambda: 7, default=0) == 7
    assert step_parts.failing(state) == {} and step_parts.KEY not in state and step_parts.words(state) is None
    kept = {"lists": {}}
    step_parts.guarded(None, kept, step_parts.SHOWN, lambda: kept.update(lists=None) or _raises(ValueError)(), undo=False)
    assert kept["lists"] is None and step_parts.SHOWN in step_parts.failing(kept), "a part read by pages only is not undone"


def test_the_place_of_a_failure_is_the_last_line_of_this_tree_it_went_through():
    try:
        focus.verdict(_Repo({"action": "stop", "rule": "invalid_spec", "at_n": "not a size"}), "8", "a", 16384)
    except ValueError as exc:
        where = step_parts.place_of(exc)
    assert where.startswith("operations/focus.py, stopped_words, line "), where
    assert step_parts.error_of(KeyError("central")) == "KeyError: 'central'"
    assert "at operations/focus.py, verdict, line 269" in step_parts.said(
        {"times": 1, "since": "2026-12-02T00:02:17Z", "error": "TypeError: int()", "where": "operations/focus.py, verdict, line 269"})


def test_the_database_being_away_is_not_a_part_s_failure():
    state = {"events": []}
    with pytest.raises(DatabaseOperationalError):
        step_parts.guarded(None, state, step_parts.NEXT, _raises(DatabaseOperationalError))
    assert step_parts.failing(state) == {}, "the controller waits for the database as it always did"


def test_a_failing_step_is_an_alert_and_a_campaign_no_engine_decides_raises_none_of_its_own():
    assert lifecycle_recovery.focus_failing_alerts(None, {}) == []
    whole = {"times": 2931, "since": "2026-12-02T00:02:17Z", "error": "TypeError: int() argument must be a string",
             "where": "operations/focus.py, verdict, line 269"}
    alert = lifecycle_recovery.focus_failing_alerts(whole, {})[0]
    assert alert["code"] == "FOCUS_STEP_FAILING" and alert["severity"] == "error"
    assert alert["headline"].startswith("the focus's step has failed 2,931 times since 2026-12-02T00:02:17Z")
    assert "at operations/focus.py, verdict, line 269" in alert["headline"]
    part = lifecycle_recovery.focus_failing_alerts(None, {step_parts.NEXT: dict(whole, times=3)})[0]
    assert part["headline"].startswith("choosing the next law has failed 3 times since ")
    assert lifecycle_recovery.decided_by_no_engine({"study_design": {"focus": {"part": "E"}}}), (
        "the zone search's own steps: 853 of them were said to await a decision for 848 minutes on study 183")
    assert lifecycle_recovery.decided_by_no_engine({"study_design": {"focus": {"part": "P"}}}), "nor a pushed law"
    assert not lifecycle_recovery.decided_by_no_engine({"study_design": {"focus": {"part": "N"}}})
    assert not lifecycle_recovery.decided_by_no_engine(None)
    assert not lifecycle_recovery.decided_by_no_engine({"engine": {"policy": {}}, "ladder": [64]})


def test_a_line_of_this_tree_is_one_inside_its_package_folder_not_one_in_a_folder_that_shares_its_name():
    assert step_parts.ours("/home/claude/build/graph_scale_dynamics_build_938/graph_scale_dynamics/operations/zone_search.py")
    assert not step_parts.ours("/home/claude/build/graph_scale_dynamics_build_938/tests/unit/test_a_part.py")
    assert not step_parts.ours("/home/claude/build/GSD/graph_scale_dynamics/operations/step_parts.py")
