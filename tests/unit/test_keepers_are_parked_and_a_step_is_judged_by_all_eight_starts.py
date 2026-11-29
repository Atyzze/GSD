from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.operations import dex_groups, focus, zone_search

ROOT = Path(__file__).resolve().parents[2]
SHAPED_TERMS = [("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0)]
OTHER_TERMS = [("degree_anchor", {"k": 6}, 5.0), ("triangle_count", {}, -6.0)]


def _law(terms, scale: float = 1.0, zero: bool = True) -> dict:
    from graph_scale_dynamics.dsl import dsl
    return dsl.normalize({"dsl_version": 1, "init": "empty",
                          "dynamics": {"beta": 0.5, "kind": "equilibrium", "sweeps": 30, "zero_temperature": zero,
                                       "locality": 0.4, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}},
                          "terms": [{"coeff": {"c0": c * scale, "scale": "one"}, "op": op, "params": params}
                                    for op, params, c in terms]})


def cell(state: str) -> dict:
    return {"state": state, "did": "thinned", "reads": "nothing", "flags": [], "d": None, "degree": 7.0, "moved": 0.1,
            "giant": 1.0}


def conditions(n: int = 4096, **starts) -> dict:
    return {"contract": C.CONTRACT, "n": n, "starts": {name: cell(state) for name, state in starts.items()}}


def curve(value: float) -> dict:
    return {"form": "constant", "a": value, "b": 0.0, "to_n": 4096, "from_n": 256, "points": 3, "locked": True,
            "values": {256: value, 1024: value, 4096: value}}


def test_the_plan_judges_by_the_conditions_and_steps_no_line_on_how_the_chain_moves():
    plan = focus.plan(ROOT)
    assert plan["search"]["judge"] == "conditions" and plan["search"]["kinetic_lines"] is False
    assert zone_search.kinetic_lines({"plan": plan}) is False and zone_search.kinetic_lines({"plan": {}}) is True, (
        "a state made before the switch keeps its lines")
    at_rest, cold = _law(SHAPED_TERMS, zero=False), _law(SHAPED_TERMS)
    assert sorted(zone_search.lines_for(at_rest, kinetic=False)) == ["term 1 c0 +", "term 1 c0 -", "term 2 c0 +", "term 2 c0 -"]
    assert sorted(zone_search.lines_for(cold, kinetic=False)) == ["term 1 c0 +", "term 1 c0 -", "term 2 c0 +", "term 2 c0 -"]
    every = zone_search.lines_for(at_rest)
    assert {"beta +", "beta -", "locality +", "swap -"} <= set(every) and every["swap -"]["kinetic"], (
        "the path is kept: the plan's switch turns it on again")
    assert zone_search.KINETIC_PARAMETERS == ("beta", "locality", "swap")


def test_a_step_is_judged_by_the_condition_of_every_start_and_the_curves_verdict_is_kept_beside_it():
    centre = {"kind": "still", "curves": {"mean_degree": curve(7.0)},
              "conditions": conditions(empty="empty", given="dark", bcc="kept", tesseract="another")}
    same = {"kind": "moved", "curves": {"mean_degree": curve(9.0)},
            "conditions": conditions(empty="empty", given="dark", bcc="kept", tesseract="another")}
    lost = {"kind": "still", "curves": {"mean_degree": curve(7.0)},
            "conditions": conditions(empty="empty", given="dark", bcc="kept", tesseract="dark")}
    assert zone_search.judged(centre, same) == ("alike", "every one of its 4 starts in the same condition at N=4,096"), (
        "another kind and another curve, and no start changed its condition: alike")
    assert zone_search.judged(centre, lost) == ("other", "the tesseract start is another on one and dark on the other"), (
        "the curves of the chain from empty are the same; the tesseract start is not: an edge")
    assert zone_search.by_curves(centre, lost)[0] == "alike" and zone_search.by_curves(centre, same)[0] == "other"
    assert zone_search.beside(centre, lost) == {"alike": True, "why": zone_search.by_curves(centre, lost)[1],
                                                "judged_by": "conditions", "scheme": "913"}
    bare = {"kind": "still", "curves": {"mean_degree": curve(7.0)}}
    assert zone_search.judged(centre, bare) == zone_search.by_curves(centre, bare), "no condition read: the curves judge"
    assert zone_search.beside(centre, bare)["judged_by"] == "curves"
    assert zone_search.judged(centre, None)[0] is None, "not read yet: not judged"
    assert zone_search.by_conditions(centre, dict(same, conditions=conditions(16384, empty="empty"))) is None, (
        "read to another size: not compared")


def test_a_centre_that_keeps_a_lattice_is_parked_and_one_that_changes_it_is_searched():
    keeper = {"kind": "still", "curves": {}, "conditions": conditions(empty="empty", given="dark", square="kept", bcc="dark")}
    found = zone_search.class_of_centre(keeper)
    assert (found["name"], found["role"], found["parked"]) == ("keeps square", C.KEEPS, C.PARKED_WHOLE[C.KEEPS])
    changer = {"kind": "moved", "curves": {}, "conditions": conditions(empty="empty", square="kept", bcc="another")}
    found = zone_search.class_of_centre(changer)
    assert (found["name"], found["parked"]) == ("changes bcc, keeps square", None)
    assert zone_search.class_of_centre({"kind": "still", "curves": {}}) is None
    assert focus.PARKED in focus.ENDED and focus.PARKED == dex_groups.PARKED == "parked"
    zones = [{"centre": "k" * 64, "stage": "parked", "label": "P1", "near": ["n" * 64]},
             {"centre": "u" * 64, "stage": "unconfirmed", "label": "G2", "near": ["m" * 64]}]
    passed = zone_search.passed_over(zones, {})
    assert set(passed) == {"k" * 64, "u" * 64, "m" * 64}, "a parked centre passes no neighbour over"


def test_a_search_counts_how_often_its_two_judges_agree_and_its_summary_keeps_each_step_s_law():
    def step(at, verdict, curves, by="conditions"):
        return {"at": at, "law": f"{int(at * 100):064d}", "verdict": verdict, "why": "w", "put_utc": "2026-11-29T10:00:00Z",
                "read_utc": "2026-11-29T10:03:00Z", "curves": {"alike": curves, "why": "c", "judged_by": by}}
    search = {"contract": zone_search.CONTRACT, "stage": zone_search.STEPPING, "judge_n": 4096, "confirm_n": 16384,
              "radius": 0.1, "members": {}, "off": {}, "edges": {}, "class": {"name": "changes bcc", "role": C.CHANGES},
              "lines": {"term 1 c0 +": {"param": "term 1 c0", "sign": 1, "lo": 0.2, "hi": 0.4, "done": False,
                                        "steps": {"0.1": step(0.1, "alike", True), "0.2": step(0.2, "alike", False),
                                                  "0.4": step(0.4, "other", True), "0.8": step(0.8, "other", False),
                                                  "0.3": step(0.3, "other", False, "curves"),
                                                  "0.35": {"at": 0.35, "law": "z" * 64, "verdict": None, "ahead": True}}}}}
    assert zone_search.judges(search) == {"steps": 5, "both": 4, "agree": 2, "curves_alike_conditions_other": 1,
                                          "curves_other_conditions_alike": 1}
    kept = zone_search.summary({"search": search})
    line = kept["lines"]["term 1 c0 +"]
    assert line["steps"]["0.4"]["law"] == f"{40:064d}" and line["steps"]["0.4"]["curves"]["alike"] is True
    assert kept["class"] == {"name": "changes bcc", "role": C.CHANGES} and "curves" not in line["steps"]["0.35"]


def test_the_zone_choice_takes_the_dex_s_classes_in_their_order_before_the_paper_s_rank():
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import zone_choice as Z
    rows = [("A1", _law(SHAPED_TERMS), 27), ("A2", _law(SHAPED_TERMS, 1.01), 27), ("B1", _law(OTHER_TERMS), 1)]
    laws = {dsl.fingerprint(spec): {"spec": spec, "verdict": Z.CONFIRMED, "code": code, "score": score, "control": False}
            for code, spec, score in rows}
    a1, a2, b1 = list(laws)
    zone_of = {a1: 2, a2: 2, b1: 1}
    found = Z.first(laws, radius=0.1, zone_of=zone_of, order={b1: 1, a1: 2, a2: 2})
    assert found["chosen"]["code"] == "B1" and found["chosen"]["candidate"] == 1, (
        "the class the dex puts first, before the larger zone")
    assert "the first zone of the dex's classes not yet searched" in found["why"]
    assert Z.first(laws, radius=0.1, zone_of=zone_of)["chosen"]["laws"] == 2, "with no class order, the largest as before"
    state = {"dex_groups": {"zones": [{"number": 1, "laws": [b1], "parked": None},
                                      {"number": 2, "laws": [a1, a2], "parked": C.PARKED_WHOLE[C.KEEPS]}]}}
    assert dex_groups.parked(state) == {a1: C.PARKED_WHOLE[C.KEEPS], a2: C.PARKED_WHOLE[C.KEEPS]}
    assert dex_groups.order_of(state) == {b1: 1} and dex_groups.zone_of(state) == {a1: 2, a2: 2, b1: 1}
    assert dex_groups.class_of(state, "x" * 64) is None
