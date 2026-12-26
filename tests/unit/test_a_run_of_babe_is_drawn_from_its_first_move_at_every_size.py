from __future__ import annotations

import copy
import itertools
import math
import random
from types import SimpleNamespace

import numpy as np
import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import babe_course as C
from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import babe_moves as B
from graph_scale_dynamics.research import exact_moves
from graph_scale_dynamics.research import sheet_moves as S
from graph_scale_dynamics.services.worker import drawn_at_every_size as A
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import quiet_phase as P
from tests.unit.test_the_edges_of_a_law_are_walked_out_to_and_halved import _spec

NEEDS_IT = pytest.mark.skipif(bool(S.lacking(needs=D.NEEDS)), reason=f"this processor lacks {', '.join(S.lacking(needs=D.NEEDS))}")
ENGINE = "rust" if R.available_engines()["rust"]["available"] else R.REFERENCE


def _law(**dynamics):
    law = copy.deepcopy(_spec())
    law["dynamics"].update(dynamics)
    return law


def _run(n, seed, sweeps, checkpoint=None, law=None, only="empty", cap=32.0, **more):
    return A.over(ENGINE)(law or _law(), n, seed, target_sweeps=sweeps, resume_checkpoint=checkpoint, mean_degree_cap=cap, only=only, **more)


def _chain(envelope):
    [chain] = envelope["sampling_checkpoint"]["chains"]
    return chain


def _told(envelope):
    chain = _chain(envelope)
    last = {key: value for key, value in chain["trajectory"][-1].items() if key not in ("components", "largest_component", "triangles")}
    return {key: chain[key] for key in ("edge_list", "energy", "rng_state", "attempted", "proposed", "accepted", "peak_edge_count")} | {"now": last} | {key: chain["accounting"][key] for key in ("parts", "counts", "delta_h_log2", "last_decrease_move")}


def _grid(w, h):
    return sorted({tuple(sorted((x + w * y, (x + 1) % w + w * y))) for x in range(w) for y in range(h)} | {tuple(sorted((x + w * y, x + w * ((y + 1) % h)))) for x in range(w) for y in range(h)})


def _some(n, links, seed):
    draw = random.Random(seed)
    return sorted({tuple(sorted(draw.sample(range(n), 2))) for _ in range(links)})


@pytest.mark.parametrize("n, edges", [(40, _some(40, 90, 1)), (12, _some(12, 60, 2)), (90, _some(90, 700, 3)), (30, []), (30, [(0, 1)]), (48, _grid(6, 8)), (9, _some(9, 200, 4))])
def test_a_graph_s_squares_overlaps_and_pieces_are_those_of_the_engine_s_own_ledger(n, edges):
    terms = [{"op": op, "params": {"k": 3} if op.startswith("degree_anchor") else {}, "coeff": {"c0": 1.0 + at, "scale": "one"}} for at, op in enumerate(C.TERMS)]
    [row], [degrees] = C.told(n, edges)
    found = dict(zip(C.TOLD, row.tolist(), strict=True))
    for term, told in zip(terms, C.terms_of({"terms": terms}, n, found, degrees), strict=True):
        if n <= 48:
            assert told["observable"] == exact_moves.counted(n, edges, term["op"], int(term["params"].get("k", 0)))
    near = [set() for _ in range(n)]
    for a, b in edges:
        near[a].add(b)
        near[b].add(a)
    assert {"components": found["components"], "largest_component": found["largest_component"], "triangles": found["triangle_count"]} == E.trajectory_structure(near, n)
    assert C.exchanges_made(found, degrees) == P.made_of_swaps(n, edges) and C.most_of(degrees) == max(len(one) for one in near)


@pytest.mark.parametrize("n, dense, seed", [(40, 0.1, 1), (40, 0.45, 2), (200, 0.02, 3), (900, 0.004, 4), (16, 0.9, 5)])
def test_counting_change_by_change_gives_what_counting_afresh_gives(n, dense, seed):
    draw = random.Random(seed)
    edges = [pair for pair in itertools.combinations(range(n), 2) if draw.random() < dense]
    held, who, start = set(edges), [], list(edges)
    while len(who) < 1500:
        a, b = sorted(draw.sample(range(n), 2))
        kind = draw.choice(("added", "deleted", "swapped"))
        if kind == "added" and (a, b) not in held and len(held) < 1.3 * len(edges) + 9:
            held.add((a, b))
            who.append((0, a, b, 0, 0))
        elif kind == "deleted" and held:
            a, b = draw.choice(sorted(held)) if len(who) % 3 else next(iter(sorted(held)))
            held.remove((a, b))
            who.append((1, b, a, 0, 0))
        elif kind == "swapped" and len(held) > 1:
            (a, b), (c, d) = (draw.sample(pair, 2) for pair in draw.sample(sorted(held), 2))
            new = [tuple(sorted(pair)) for pair in ((a, c), (b, d))]
            if len({a, b, c, d}) == 4 and not held & set(new):
                held -= {tuple(sorted(pair)) for pair in ((a, b), (c, d))}
                held |= set(new)
                who.append((2, a, b, c, d))
    whens, upto = np.arange(1, 1501, dtype=float), np.unique([draw.randrange(0, 1501) for _ in range(400)] + [1500]).astype(float)
    asked = [3 if place % 20 == 0 else 1 for place in range(len(upto))]
    followed, afresh = (C.told(n, start, whens, who, upto, asked, afresh=way) for way in (False, True))
    assert np.array_equal(followed[0], afresh[0]) and np.array_equal(followed[1], afresh[1]) and len(np.unique(followed[0][:, C.TOLD.index("square_count")])) > 4
    assert np.array_equal(C.told(n, sorted(held))[0][0, 2:7], followed[0][-1, 2:7]) and followed[0][-1, 0] == len(held)


@NEEDS_IT
@pytest.mark.parametrize("n, sweeps", [(40, 3_000), (300, 700), (1100, 200)])
def test_each_point_is_the_one_that_counting_its_whole_graph_gives(monkeypatch, n, sweeps):
    calls, phases, count, stretch = [], [], C.told, A.AtEverySize._stretch

    def told(size, edges, whens=(), who=(), upto=(0.0,), asked=(3,)):
        if len(whens):
            calls.append((np.array(edges), np.array(whens), np.array(who), np.array(upto)))
        return count(size, edges, whens, who, upto, asked)

    def stretched(self, part, stands, **given):
        phases.append((given["ctx"], self.runner))
        return stretch(self, part, stands, **given)
    monkeypatch.setattr(A.C, "told", told)
    monkeypatch.setattr(A.AtEverySize, "_stretch", stretched)
    points = {point["move"]: point for point in _chain(_run(n, 5, sweeps))["trajectory"]}
    course, draw, looked = P.Course(*phases[0], [], None), random.Random(2), 0
    for edges, whens, who, upto in calls:
        for mark in draw.sample(upto.tolist(), min(3, len(upto))):
            here = {key: value for key, value in points[int(mark) - 1].items() if key != P.STANDS}
            counts = tuple({kind: here[f"{side}_{kind}"] for kind in ("add", "delete", "swap")} for side in ("attempted", "proposed", "accepted"))
            whole = course.point(int(mark) - 1, [tuple(pair) for pair in A.after(edges, who[whens <= mark]).tolist()], here["energy"], counts, None)
            shape = ("components", "largest_component", "triangles")
            assert {**here, **{key: whole[key] for key in shape}} == {**whole, P.SINCE: 0} and all(here.get(key, whole[key]) == whole[key] for key in shape)
            looked += 1
    assert looked >= 15


@NEEDS_IT
@pytest.mark.parametrize("n, sweeps, more", [(20, 60_000, {}), (64, 40_000, {}), (200, 9_000, {}), (300, 9_000, {}), (1100, 1_500, {}), (64, 5_000, {"zero_temperature": True}), (300, 3_000, {"beta": 6.0})])
def test_a_run_cut_anywhere_is_the_same_run(n, sweeps, more):
    law = _law(**more)
    whole, draw, checkpoint = _run(n, 7, sweeps, law=law), random.Random(3), None
    for cut in sorted({draw.randrange(1, sweeps) for _ in range(9)} | {1, 5, sweeps}):
        part = _run(n, 7, cut, checkpoint, law=law)
        checkpoint = part["sampling_checkpoint"]
    assert _told(part) == _told(whole) and all(point["term_energy_residual"] == 0 for point in _chain(whole)["trajectory"])


@NEEDS_IT
def test_a_run_cut_anywhere_is_the_same_run_where_it_goes_from_one_engine_to_the_other_and_back(monkeypatch):
    told = []

    def by_the_links(_spec, _n, edges, _most_links, **_more):
        told.append(A.DRAWS if len(edges) % 3 else A.LISTS)
        return told[-1]
    monkeypatch.setattr(A, "goes_on_by", by_the_links)
    monkeypatch.setattr(A, "LISTED_AGAIN", 7)
    monkeypatch.setattr(A, "DRAWN_AGAIN_A_NODE", 0)
    whole, draw, checkpoint = _run(64, 7, 4_000), random.Random(5), None
    assert sum(one != other for one, other in zip(told, told[1:], strict=False)) >= 12 and len(told) > len(A.looks(64, 0, 64 * 4_000)) + 20
    for cut in sorted({draw.randrange(1, 4_000) for _ in range(25)} | {4_000}):
        part = _run(64, 7, cut, checkpoint)
        checkpoint = part["sampling_checkpoint"]
    assert _told(part) == _told(whole)


@NEEDS_IT
def test_a_run_adds_up_and_none_of_it_is_made_by_the_study_s_engine(monkeypatch):
    monkeypatch.setattr(A.AtEverySize, "_by_the_engine", lambda *given, **more: pytest.fail("the study's engine made a stretch"))
    for n in (24, 64, 300):
        made = _chain(_run(n, 5, 3_000))
        accepted = {kind: sum(count for name, count in made["accounting"]["counts"].items() if name.startswith(kind) and name.endswith("accepted")) for kind in ("add", "delete", "swap")}
        assert made["trajectory"][-1][P.SINCE] == 0 and accepted == made["accepted"] and made["accepted"]["add"] - made["accepted"]["delete"] == len(made["edge_list"])
        assert sum(made["attempted"].values()) == n * 3_000 and sum(made["accounting"]["delta_h_log2"]["accepted"].values()) == sum(accepted.values()) and made["peak_edge_count"] >= len(made["edge_list"])
        assert [point["move"] for point in made["trajectory"]] == sorted({point["move"] for point in made["trajectory"]})


@NEEDS_IT
def test_a_run_ended_by_its_budget_of_work_or_stopped_by_its_file_goes_on_as_if_it_had_not_been(monkeypatch, tmp_path):
    weights = [241, 1889, 0, 10, 19, 39]
    for n, sweeps in ((64, 6_000), (300, 6_000)):
        whole, checkpoint, stops = _run(n, 7, sweeps), None, 0
        while True:
            made = _run(n, 7, sweeps, checkpoint, work_budget=241 * n * sweeps * (stops + 1) // 9 + 1, work_weights=weights)
            checkpoint = made["sampling_checkpoint"]
            if not made.get("stopped"):
                break
            stops += 1
            assert made["termination"]["reason"] == "work_budget"
        assert stops >= 4 and _told(made) == _told(whole)
        for left_after in (1, 3, 8, 20):
            stop, calls, plain = tmp_path / f"stop{n}-{left_after}", [], A.made_by

            def cut_short(*given, **more):
                calls.append(1)
                if len(calls) == left_after and more.get("stop_file"):
                    stop.touch()
                    return {**plain(*given, **{**more, "most": max(1, more["most"] // 7)}), "ended": "stopped"}
                return plain(*given, **more)
            monkeypatch.setattr(A, "made_by", cut_short)
            held = _run(n, 7, sweeps, stop_file=str(stop))
            monkeypatch.setattr(A, "made_by", plain)
            assert held["stopped"] and held["termination"]["reason"] == "stop_requested"
            assert _told(_run(n, 7, sweeps, held["sampling_checkpoint"])) == _told(whole)


@NEEDS_IT
@pytest.mark.parametrize("contract", [A.CONTRACT, A.SETTLED])
def test_a_run_stopped_right_after_a_look_goes_on_by_what_that_look_settled(monkeypatch, tmp_path, contract):
    n, sweeps, own, stop, settled = 64, 8_000, A.goes_on_by, tmp_path / "stop", []

    def run(checkpoint=None, **more):
        return A.over(ENGINE, contract)(_law(), n, 7, target_sweeps=sweeps, resume_checkpoint=checkpoint, mean_degree_cap=32.0, only="empty", **more)

    def noted(spec, nodes, edges, most, **seen):
        goes = own(spec, nodes, edges, most, **seen)
        if seen.get("bound") is None:
            settled.append((goes, seen.get("changes"), seen.get("moves")))
            if len(settled) == stop_at:
                stop.touch()
        return goes
    monkeypatch.setattr(A, "goes_on_by", noted)
    stop_at = 0
    whole, looks = run(), list(settled)
    assert len(looks) > 12 and any(changes for _goes, changes, _moves in looks)
    for stop_at in range(2, len(looks), 3):
        settled.clear()
        held = run(stop_file=str(stop))
        stop.unlink()
        assert held["stopped"] and len(settled) == stop_at
        assert _told(run(held["sampling_checkpoint"])) == _told(whole)
        assert settled == looks, "what was settled at the look it stopped at was settled again, by a run that knew nothing of its changes"


@NEEDS_IT
def test_a_crowded_graph_is_made_by_the_study_s_engine_until_it_is_no_longer_crowded_and_then_drawn():
    n, star = 300, [(0, other) for other in range(1, 60)]
    ctx = SimpleNamespace(n=n, candidate_spec=_law())
    assert A.goes_on_by(ctx.candidate_spec, n, np.array(star, dtype=np.int32), 59) is None
    given = {"name": "a_star", "family": "a_star", "n": n, "edges": [list(pair) for pair in star]}
    made = _chain(A.over(ENGINE)(_law(), n, 5, target_sweeps=2_000, resume_checkpoint=None, mean_degree_cap=32.0, given_start=given, only="given"))
    since = [point.get(P.SINCE) for point in made["trajectory"]]
    assert since[0] is None and since[-1] in {sweeps * n for sweeps in (*A.EARLY, P.FROM_SWEEPS)} and made["trajectory"][-1]["term_energy_residual"] == 0


@NEEDS_IT
def test_a_node_that_gets_too_many_links_on_the_way_goes_to_the_other_engines(monkeypatch):
    whole, met = D.run, []

    def crowded(spec, n, edges, key, **given):
        made = whole(spec, n, edges, key, **given)
        if given.get("log") == "arrays" and given["moves_to"] > n * 600 and made["events"] and not met:
            met.append(1)
            return dict(made, ended="room")
        return made
    monkeypatch.setattr(D, "run", crowded)
    made = _chain(_run(300, 5, 3_000))
    assert met and sum(made["attempted"].values()) == 300 * 3_000 and made["trajectory"][-1]["term_energy_residual"] == 0
    met.clear()
    monkeypatch.setattr(B, "LARGEST", 200)
    made = _chain(_run(300, 5, 3_000))
    assert met and sum(made["attempted"].values()) == 300 * 3_000 and abs(made["trajectory"][-1]["term_energy_residual"]) < 1e-9
    assert sum(count for name, count in made["accounting"]["counts"].items() if name.endswith("accepted")) == sum(made["accepted"].values()) and made["accepted"]["add"] - made["accepted"]["delete"] == len(made["edge_list"])


@NEEDS_IT
def test_which_engine_goes_on_is_told_from_the_graph_and_from_how_often_it_changed():
    sheet, busy = np.array(_grid(20, 20), dtype=np.int32), D.run(_law(), 400, [], 1, moves_to=400 * 2000.0)["edges"]
    assert A.goes_on_by(_law(), 400, busy, 8) == A.DRAWS and A.goes_on_by(_law(), 400, sheet, 4) == A.LISTS
    assert A.goes_on_by(_law(), 400, sheet, 4, bound=0.5, changes=64, moves=1000) == A.DRAWS and A.goes_on_by(_law(), 400, busy, 8, bound=0.5, changes=64, moves=10 ** 9) == A.LISTS
    large = B.LARGEST + 1
    assert A.goes_on_by(_law(), large, sheet, 4, bound=0.5, changes=64, moves=10 ** 12) == A.DRAWS and A.goes_on_by(_law(), large, sheet, 9) is None
    assert A.worth(64) < A.worth(128) < A.worth(256) < A.worth(1024) < A.worth(16384) == 4 * A.worth(1024)


def test_every_other_law_and_a_run_that_draws_its_links_nearby_are_made_as_they_were():
    ctx = SimpleNamespace(n=2_000_000, proposal_locality=0.0, candidate_spec=_law())
    assert A.reaches(ctx) == (not S.lacking(needs=D.NEEDS)) and not A.reaches(SimpleNamespace(**{**vars(ctx), "proposal_locality": 0.5})) and not A.reaches(SimpleNamespace(**{**vars(ctx), "candidate_spec": _law(beta=3.0)}))
    other = _law(beta=3.0)
    given = {"target_sweeps": 1_500, "resume_checkpoint": None, "mean_degree_cap": 32.0, "only": "empty"}
    assert _told(A.over(ENGINE)(other, 30, 3, **given)) == _told(P.over(ENGINE, P.SOONER)(other, 30, 3, **given))


@NEEDS_IT
def test_a_run_ends_at_its_cap_of_links_at_the_change_that_passes_it():
    made = _run(300, 5, 2_000, cap=3.0)
    chain = _chain(made)
    assert made["termination"]["reason"] == "mean_degree_cap" and len(chain["edge_list"]) == math.floor(3.0 * 300 / 2) + 1 == chain["trajectory"][-1]["edges"] == chain["peak_edge_count"]
    assert chain["trajectory"][-1]["term_energy_residual"] == 0


@NEEDS_IT
@pytest.mark.parametrize("largest", [B.LARGEST, 10])
def test_whether_a_graph_can_still_move_is_told_at_any_size(monkeypatch, largest):
    monkeypatch.setattr(B, "LARGEST", largest)
    cold = _law(zero_temperature=True)
    rest = _chain(_run(12, 3, 40_000, law=cold))["edge_list"]
    assert A.can_move(_law(), 12, rest) and A.can_move(cold, 12, []) and not A.can_move(_law(zero_temperature=True, move_mix={"add": 1.0, "delete": 0.0, "swap": 0.0}), 64, _grid(8, 8))


def test_a_stretch_s_changes_are_tallied_as_they_were():
    draw = np.random.default_rng(3)
    for many, least in ((1, 5), (400, -30), (50, 0), (0, 0)):
        given = draw.integers(0, len(D.KINDS), many), draw.integers(least, least + 40, many).astype(float), np.arange(3, 3 + many, dtype=float)
        was, now = A.W.Since(), A.Since()
        for one in (was, now):
            one.add(*given)
            one.add(*(part[: many // 2] for part in given))
        assert {**vars(was), "kinds": was.kinds.tolist()} == {**vars(now), "kinds": now.kinds.tolist()}


@NEEDS_IT
def test_a_study_that_asks_for_it_gets_it_and_a_run_that_stands_still_above_the_lowest_goes_on(monkeypatch):
    asked = {P.KEY: P.EVERY_SIZE}
    given = {"target_sweeps": 2_000, "resume_checkpoint": None, "mean_degree_cap": 32.0, "only": "empty"}
    assert _told(P.simulate_of(ENGINE, asked)(_law(), 64, 3, **given)) == _told(_run(64, 3, 2_000)) and isinstance(P.in_place_of(None, asked), A.AtEverySize)
    assert not P.problems(asked) and P.without_probes_none_reads({"limits": asked}, 64) == {"probe_share_along": 0.0} and P.drawn(_law(), 100_000, P.EVERY_SIZE)
    monkeypatch.setattr(B, "LARGEST", 32)
    envelope = {"sampling_checkpoint": {"chains": [{"energy": 0.0, "edge_list": _grid(8, 8)}]}, "sampling_checkpoints": [{"certificate": {"settled": {"empty": {"how": "quiet"}}}}], "n": 64, "cumulative_sweeps": 10}
    assert P.stands_still(envelope, _law(), {**asked, "only": "empty"})


def test_the_record_says_which_engine_made_which_sweeps_however_a_run_was_cut(monkeypatch, tmp_path):
    def told():
        return [(one["by"], one["from"], one["to"], one["changes"]) for one in P.SPENT.said()[P.COURSE]]
    monkeypatch.setattr(A, "goes_on_by", lambda _spec, _n, edges, _most, **_more: A.DRAWS if len(edges) % 3 else A.LISTS)
    monkeypatch.setattr(A, "LISTED_AGAIN", 7)
    monkeypatch.setattr(A, "DRAWN_AGAIN_A_NODE", 0)
    P.SPENT.begin()
    chain, whole = _chain(_run(64, 7, 4_000)), told()
    assert whole[0][1] == 0 and whole[-1][2] == 4_000 and all(one[2] == after[1] and one[0] != after[0] for one, after in zip(whole, whole[1:], strict=False))
    assert {one[0] for one in whole} == {"babe draws", "sheet"} and len(whole) > 6 and sum(one[3] for one in whole) == sum(chain["accepted"].values())
    P.SPENT.begin()
    checkpoint, draw = None, random.Random(6)
    for cut in sorted({draw.randrange(1, 4_000) for _ in range(12)} | {4_000}):
        checkpoint = _run(64, 7, cut, checkpoint)["sampling_checkpoint"]
    assert told() == whole
    stop, calls, plain = tmp_path / "stop", [], A.made_by

    def cut_short(*given, **more):
        calls.append(1)
        if len(calls) == 25 and more.get("stop_file"):
            stop.touch()
            return {**plain(*given, **{**more, "most": max(1, more["most"] // 2)}), "ended": "stopped"}
        return plain(*given, **more)
    monkeypatch.setattr(A, "made_by", cut_short)
    P.SPENT.begin()
    held = _run(64, 7, 4_000, stop_file=str(stop))
    monkeypatch.setattr(A, "made_by", plain)
    assert held["stopped"] and sum(one[3] for one in told()) == sum(_chain(held)["accepted"].values())
    _run(64, 7, 4_000, held["sampling_checkpoint"])
    assert told() == whole


@NEEDS_IT
def test_a_part_the_study_s_engine_made_has_its_name_in_the_record():
    star = [[0, other] for other in range(1, 60)]
    P.SPENT.begin()
    chain = _chain(A.over(ENGINE)(_law(), 300, 5, target_sweeps=200, resume_checkpoint=None, mean_degree_cap=32.0, given_start={"name": "a_star", "family": "a_star", "n": 300, "edges": star}, only="given"))
    course = P.SPENT.said()[P.COURSE]
    assert [one["by"] for one in course] == [ENGINE, "babe draws"] and course[0]["to"] in A.EARLY and sum(one["changes"] for one in course) == sum(chain["accepted"].values())
