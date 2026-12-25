from __future__ import annotations

import json

import numpy as np
import pytest

from graph_scale_dynamics.artifact_store.resume_state import save_resume_state
from graph_scale_dynamics.operations import run_window as W
from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.scaleflow import settled
from graph_scale_dynamics.services.worker import quiet_phase as P
from tests.unit.test_a_run_goes_over_to_the_quiet_engine_at_fixed_looks import SQUARES, _engine, _policy

STUDY = {"engine": "study", "name": "vector", "does": W.STUDY_S}


@pytest.fixture(scope="module")
def saves(tmp_path_factory):
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    kept, rule = [], _policy(SQUARES, 64, **{P.KEY: P.CONTRACT})
    P.SPENT.begin()
    P.to_its_end(lambda state: run_one_shot(SQUARES, 64, 3, one_shot=rule, simulate=P.over(_engine()), resume=state, on_chunk=lambda state: kept.append(json.loads(json.dumps(dict(state, effort=P.SPENT.said()))))),
                 SQUARES, one_shot=rule, resume=None)
    folder, out = tmp_path_factory.mktemp("saves"), []
    for at, state in enumerate(kept):
        save_resume_state(folder / f"{at}.json.gz", state, execution_spec_hash="h")
        out.append(W.read_state(folder / f"{at}.json.gz"))
    return rule, out


def test_every_decision_of_a_run_is_told_from_the_first_with_its_reasons_and_where_it_went_on_to(saves):
    rule, states = saves
    saved = next(state for state in reversed(states) if len(state["history"]) >= 6)
    found = W.decisions_of(saved, SQUARES, rule)
    rows, coming = found["rows"], found["next"]
    assert len(rows) == len(saved["history"]) and all(later["sweeps"] == 2 * row["sweeps"] for row, later in zip(rows, rows[1:], strict=False)), "each is at twice the sweeps of the one before"
    assert coming["sweeps"] == 2 * rows[-1]["sweeps"] and coming["then"] == 2 * coming["sweeps"] and found["needs"] == rule["required_consecutive_passes"]
    assert all(row["why"] for row in rows) and not rows[0]["settled"] and "errors" not in " ".join(row["why"] for row in rows)
    assert coming["left_seconds"] > 0 and coming["running"] == rows[-1]["running"]
    assert W.decisions_of(dict(saved, cap=saved["multiplier"]), SQUARES, rule)["next"]["then"] is None, "a run that may go no further ends there"


def test_the_time_to_the_next_decision_is_told_at_the_pace_since_the_last_one():
    history = [{"cumulative_sweeps": 1000, "passed": False, "wall_seconds_so_far": 100.0, "failures": []}, {"cumulative_sweeps": 2000, "passed": True, "wall_seconds_so_far": 110.0, "failures": []}]
    saved = {"n": 10, "history": history, "multiplier": 16, "consecutive": 1, "cap": None, "moves": 30_000, "seconds": 115.0}
    found = W.decisions_of(saved, {"dynamics": {"sweeps": 250}}, {"required_consecutive_passes": 3})
    assert {key: found["next"][key] for key in ("sweeps", "then", "running", "left_seconds", "gone_seconds", "since")} == {"sweeps": 4000, "then": 8000, "running": 1, "left_seconds": 5.0, "gone_seconds": 5.0, "since": {"sweeps": 2000, "seconds": 110.0}} and [row["running"] for row in found["rows"]] == [0, 1]
    assert W.decisions_of(dict(saved, moves=20_000, seconds=110.0), {"dynamics": {"sweeps": 250}}, {})["next"]["left_seconds"] < 20.0, "saved at a decision, by the stretches before it, whose sweeps cost less and less"


def test_the_words_a_run_leaves_of_what_still_changed_are_told_a_node_and_in_plain_words():
    def course(energy, edges):
        return [{"move": 100 * at, "energy": energy(at), "edges": edges(at), "accepted_add": at, "proposed_add": 2 * at} for at in range(1, 200)]
    falling = settled.reading(course(lambda at: -5.0 * at, lambda at: 40 + at % 2), 10)["moving"]
    [said] = W.still_moving(falling, 10)
    assert said.startswith("its energy fell by ") and said.endswith(" a node over the last doubling") and float(said.split(" by ")[1].split()[0]) == pytest.approx(49.5, rel=0.02)
    both = settled.reading(course(lambda at: 3.0 * at, lambda at: 400 - at), 10)["moving"]
    assert [words.split(" by ")[0] for words in W.still_moving(list(reversed(both)), 10)] == ["its energy rose", next(words for words in W.still_moving(both, 10) if "links" in words)] and "it lost" in " ".join(W.still_moving(both, 10))
    row = {"passed": False, "failures": [{"code": "ESS", "detail": "the chain from empty's effective samples 4.19 < 16"}, {"code": "DRIFT", "detail": "persistent late energy drift in the chain from empty: 9 of its own errors"}]}
    assert W.why_of(row, 64) == "too little to tell yet: its course counts as 4.2 independent readings, and it takes 16; its energy still drifts"
    assert W.why_of({"passed": True, "certificate": {"settled": {"empty": {"settled": True, "how": "lowest"}}}}, 64) == W.HOW["lowest"]


def test_which_engine_made_a_run_is_told_from_its_points_until_the_run_keeps_it(saves):
    _rule, states = saves
    saved = states[-1]
    found = W.worked_out(saved, STUDY)
    assert found["recorded"] is False and found["rows"][0] == dict(STUDY, why=W.BEGINS, **{"from": 0}) and len(found["rows"]) > 1
    begins = [row["from"] * 64 for row in found["rows"][1:]]
    assert set(begins) <= set(P.looks(64, 0, saved["moves"] + 1)), "an engine takes over at a look and nowhere else"
    for point in saved["trajectory"]:
        [*_, now] = [row for row in found["rows"] if row["from"] * 64 <= point["move"]]
        assert (now["engine"] == "study") == (P.SINCE not in point)
    names = {name.rsplit("-", 1)[0].split(",")[0] for name, row in saved["effort"]["quiet"].items() if row.get("changes")}
    assert {one["engine"] for one in found["made"]} <= names | set(W.ENGINES) and sum(one["changes"] for one in found["made"]) > 0
    told = W.engines_of(saved, STUDY)
    assert told["recorded"] is True and [(row["engine"], row["from"]) for row in told["rows"]] == [(row["engine"], row["from"]) for row in found["rows"]], "what the run keeps of it is what its points say"
    assert sum(one["sweeps"] for one in told["made"]) == saved["moves"] // 64 and told["rows"][0]["why"] == W.BEGINS and W.engines_of(dict(saved, effort={"quiet": saved["effort"]["quiet"]}), STUDY) == found


def test_a_run_that_two_engines_made_by_turns_says_so_and_claims_no_order():
    saved = {"n": 256, "moves": 256 * 4000, "effort": {"quiet": {"gsd-babe-draws-1, build 1153": {"changes": 5, "changing_seconds": 1.0}, "gsd-sheet-moves-1, build 1153": {"changes": 7, "changing_seconds": 2.0},
                                                                                   "gsd-quiet-phase-3, build 1153": {"looks": 9, "looking_seconds": 0.1}}},
             "trajectory": [{"move": 0}, {"move": 256 * 1500, P.SINCE: 256000}, {"move": 256 * 4000 - 1, P.SINCE: 256000, P.STANDS: {"by": "draws"}}]}
    found = W.engines_of(saved, STUDY)
    assert [(row["name"], row["from"]) for row in found["rows"]] == [("vector", 0), ("babe draws and sheet", 1000.0)] and found["rows"][1]["why"] == W.ITS_OWN and found["now"] == "babe draws"
    saved["trajectory"][-1][P.STANDS] = {"by": "lists"}
    assert W.engines_of(saved, STUDY)["now"] == "sheet"
    course = [{"by": "babe draws", "from": 2000.0, "to": 2500.0, "changes": 5, "seconds": 1.0}, {"by": "babe", "from": 2500.0, "to": 3000.0, "changes": 1, "seconds": 2.0}, {"by": "babe draws", "from": 3000.0, "to": 4000.0, "changes": 4, "seconds": 0.5}]
    later = W.engines_of(dict(saved, effort=dict(saved["effort"], course=course)), STUDY)
    assert later["recorded"] is False and later["told_from"] == 2000.0 and [(row["name"], row["from"]) for row in later["rows"]] == [("vector", 0), ("babe draws and sheet", 1000.0), ("babe draws", 2000.0), ("babe", 2500.0), ("babe draws", 3000.0)]
    assert [row["why"] for row in later["rows"][-2:]] == [W.FEW, W.MANY] and later["now"] == "babe draws" and [(one["name"], one["sweeps"], one["changes"], one["seconds"], one["times"]) for one in later["made"]] == [("babe draws", 1500, 9, 1.5, 2), ("babe", 500, 1, 2.0, 1)]


def _torus(side):
    at = lambda x, y: (x % side) * side + y % side  # noqa: E731
    return np.array(sorted({tuple(sorted((at(x, y), at(x + dx, y + dy)))) for x in range(side) for y in range(side) for dx, dy in ((0, 1), (1, 0))}), dtype=np.int64)


def test_a_picture_goes_on_from_the_one_before_while_half_its_links_are_there_and_is_another_one_otherwise():
    edges, n = _torus(8), 64
    first = W.laid_after(edges, 0.0, n, None)
    before = {"edges": edges, "place": first["place"], "turn": first["turn"]}
    near = np.array(sorted([*map(tuple, edges[:-2]), (0, 27), (5, 44)]), dtype=np.int64)
    then = W.laid_after(near, 0.0, n, before)
    assert first["kept"] is None and then["kept"] == pytest.approx(126 / 128) and then["turn"] == 1
    moved = np.linalg.norm(then["place"] - first["place"], axis=1).mean()
    assert moved < 0.5 * np.linalg.norm(then["place"] - F.layouts([{"edges": near, "energy": 0.0, "sweeps": 1, "proposed": 1, "accepted": 0}], n)[0]["place"][::-1], axis=1).mean() and moved < 0.25
    other = np.array(sorted({tuple(sorted(pair)) for pair in np.random.RandomState(1).randint(0, n, (160, 2)).tolist() if pair[0] != pair[1]}), dtype=np.int64)
    another = W.laid_after(other, 0.0, n, {"edges": near, "place": then["place"], "turn": 4})
    assert another["kept"] < F.MORPH_KEPT and another["turn"] == 0


def test_a_picture_stuck_in_a_worse_place_is_laid_out_anew_now_and_then(monkeypatch):
    edges, n = _torus(8), 64
    crumpled = {"edges": edges, "place": np.random.RandomState(3).uniform(-1, 1, (n, 2)), "turn": W.RELAID_EVERY - 1}
    monkeypatch.setattr(F, "FOLLOW", 1)
    follows, relaid = W.laid_after(edges, 0.0, n, dict(crumpled, turn=0)), W.laid_after(edges, 0.0, n, crumpled)
    assert W.pulled(edges, relaid["place"]) < W.BETTER_BY * W.pulled(edges, follows["place"]) and relaid["kept"] == 1.0
