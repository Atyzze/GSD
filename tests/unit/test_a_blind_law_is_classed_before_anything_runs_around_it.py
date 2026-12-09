from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.operations import focus

ROOT = Path(__file__).resolve().parents[2]
SPEC = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 0.238896, "kind": "equilibrium", "locality": 0.41517, "zero_temperature": True,
                     "move_mix": {"add": 0.402702, "delete": 0.402702, "swap": 0.194596}, "sweeps": 30},
        "terms": [{"coeff": {"c0": 0.00561501, "scale": "one"}, "op": "degree_square_sum", "params": {}},
                  {"coeff": {"c0": 7.54546, "scale": "one"}, "op": "induced_square_count", "params": {}}]}


def _conditions(**states) -> dict:
    from graph_scale_dynamics.observability import conditions as C
    cell = lambda state: {"state": state, "did": "thinned", "reads": "nothing", "flags": [], "d": None,
                          "degree": 7.0, "moved": 0.1, "giant": 1.0}
    return {"contract": "gsd-conditions-1", "n": 4096,
            "starts": {name: cell(states.get(name, "dark")) for name in C.ORDER}}


class _Repo:
    conn = object()


def _state():
    return {"contract": focus.CONTRACT, "study": "189", "plan": focus.plan(ROOT), "contenders": {},
            "campaigns": {focus.NEIGHBOURS: "12", focus.SEEDS: "13", focus.DEPTH: "14"}, "complexity_budget": 7,
            "whitelist": None, "done": [], "events": [], "seeds": 3, "current": None}


def _world(monkeypatch, conditions):
    from graph_scale_dynamics.operations import dex_groups
    made = []
    monkeypatch.setattr(dex_groups, "conditions_of", lambda repo, campaign, law, n: conditions)
    monkeypatch.setattr(focus, "_spec_of", lambda repo, campaign, law: SPEC)
    monkeypatch.setattr(focus, "_insert", lambda repo, campaign, spec: made.append(spec) or f"law{len(made):03d}")
    monkeypatch.setattr(focus, "kind_here", lambda repo, state, current, n: ("frozen", "its own campaign"))
    monkeypatch.setattr(focus, "label", lambda repo, campaign, law: "S189-C3-G118")
    monkeypatch.setattr(focus, "type_of", lambda repo, state, campaign, law: None)
    monkeypatch.setattr(focus, "contenders", lambda repo, state, ranked=None: {})
    monkeypatch.setattr(focus, "_lean", lambda repo, state, lean: None)
    return made


def test_a_blind_keeper_is_parked_by_its_class_before_any_law_around_it_is_run(monkeypatch):
    made = _world(monkeypatch, _conditions(empty="empty", given="empty", triangular="kept"))
    state = _state()
    chosen = {"candidate_id": "z1", "campaign": "3", "score": 1, "chosen_by": focus.BY_SCORE}
    current = focus.start_next(_Repo(), state, chosen=chosen, ranked=[])
    assert current["stage"] == focus.PARKED and current["class"]["role"] == "keeps", (
        "189's Z1 and Z2 were keepers, mapped ring by ring for 22.4 core-hours; read in from a dex they were parked")
    assert "before any law around it was run" in current["why"] and current["points"] == {}
    assert made == [SPEC], "only the law itself put into the focus's seeds, nothing around it"


def test_the_operator_s_choice_is_searched_all_the_same_its_terms_switched_off_before_its_rings(monkeypatch):
    _world(monkeypatch, _conditions(empty="empty", given="empty", triangular="kept"))
    state = _state()
    chosen = {"candidate_id": "z1", "campaign": "3", "score": 1, "chosen_by": focus.BY_OPERATOR}
    current = focus.start_next(_Repo(), state, chosen=chosen, ranked=[])
    assert current["stage"] == focus.NEIGHBOURHOOD and current.get("rings_owed"), "the operator's word is above all"
    assert sorted(point["how"] for point in current["points"].values()) == [focus.KNOCKOUT] * 2, (
        "its two terms switched off; no ring yet")


def test_its_rings_come_after_its_knockouts_and_a_frozen_law_is_parked_there(monkeypatch):
    _world(monkeypatch, _conditions(empty="another", given="another"))
    state = _state()
    chosen = {"candidate_id": "z1", "campaign": "3", "score": 1, "chosen_by": focus.BY_SCORE}
    current = focus.start_next(_Repo(), state, chosen=chosen, ranked=[])
    assert current["stage"] == focus.NEIGHBOURHOOD and current["rings_owed"], "a law that grows is not parked"
    current["kind"] = "made"
    current["terms"] = {"degree_square_sum": {"load_bearing": True}, "induced_square_count": {"load_bearing": False}}
    added = focus.rings_after_knockouts(_Repo(), state, current)
    rings = [point for point in current["points"].values() if point["how"] == "neighbour"]
    assert added == len(rings) > 0 and "rings_owed" not in current
    assert current["knockouts"]["load_bearing"] == ["degree_square_sum"]
    assert current["knockouts"]["null"] == ["induced_square_count"]
    frozen = focus.start_next(_Repo(), _state(), chosen=chosen, ranked=[])
    frozen["kind"] = "frozen"
    frozen["terms"] = {"degree_square_sum": {"load_bearing": True}, "induced_square_count": {"load_bearing": True}}
    assert focus.rings_after_knockouts(_Repo(), _state(), frozen) == 0
    assert frozen["stage"] == focus.PARKED and frozen["why"].startswith("frozen at N=16,384: nothing moves")
    alike = focus.start_next(_Repo(), _state(), chosen=chosen, ranked=[])
    alike["kind"] = "made"
    alike["terms"] = {"degree_square_sum": {"load_bearing": False}, "induced_square_count": {"load_bearing": False}}
    alike["terms_kept"] = []
    focus.rings_after_knockouts(_Repo(), _state(), alike)
    assert alike["stage"] == focus.PARKED and "does not rest on its terms" in alike["why"]
