from __future__ import annotations

import random

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import quiet_phase as P

SQUARES = dsl.normalize({"dsl_version": 1, "init": "empty",
                         "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}}, {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                                   {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
                         "dynamics": {"kind": "equilibrium", "beta": 4.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "sweeps": 250}})
NEARBY = dsl.normalize(dict(SQUARES, terms=[{"op": "degree_anchor", "params": {"k": 3}, "coeff": {"c0": 1.5, "scale": "one"}}, {"op": "triangle_count", "params": {}, "coeff": {"c0": -0.5, "scale": "one"}}],
                            dynamics=dict(SQUARES["dynamics"], locality=0.4)))
SOONER = [(SQUARES, 32, 40_000), (NEARBY, 24, 20_000)]


def _engine() -> str:
    return "rust" if R.available_engines()["rust"]["available"] else R.REFERENCE


@pytest.fixture
def soon(monkeypatch):
    monkeypatch.setattr(P, "FROM_SWEEPS", 50)
    monkeypatch.setattr(P, "tries_a_change", lambda spec, n, edges: 2.0 * n)


def _run(spec, n, seed, sweeps, checkpoint=None, engine=None, **more):
    return P.over(engine or _engine())(spec, n, seed, target_sweeps=sweeps, resume_checkpoint=checkpoint, mean_degree_cap=32.0, only="empty", **more)


def _end(envelope):
    [chain] = envelope["sampling_checkpoint"]["chains"]
    return {key: chain[key] for key in ("edge_list", "energy", "rng_state", "attempted", "proposed", "accepted", "peak_edge_count")}


def _quiet_points(envelope):
    return [point for point in envelope["sampling_checkpoint"]["chains"][0]["trajectory"] if P.SINCE in point]


def test_the_looks_stand_at_sweeps_fixed_beforehand():
    assert P.looks(10, 0, 10 * P.FROM_SWEEPS) == []
    found = P.looks(64, 0, 64 * 8 * P.FROM_SWEEPS)
    assert found[0] == 64 * P.FROM_SWEEPS and len(found) == 24 and found == sorted(set(found)) and found[8] == 2 * found[0]
    assert P.looks(64, found[5], found[20]) == found[5:20]


def test_until_it_is_quiet_a_run_is_the_engine_s_own(monkeypatch):
    monkeypatch.setattr(P, "FROM_SWEEPS", 50)
    monkeypatch.setattr(P, "tries_a_change", lambda spec, n, edges: 1e12)
    monkeypatch.setattr(P, "WEIGHED_IN", 0)
    made = _run(SQUARES, 32, 3, 1000)
    plain = R.simulate_of(_engine())(SQUARES, 32, 3, target_sweeps=1000, mean_degree_cap=32.0, only="empty")
    assert _end(made) == _end(plain) and not _quiet_points(made)
    ours, theirs = (one["sampling_checkpoint"]["chains"][0]["accounting"] for one in (made, plain))
    assert ours == theirs, "its counts too, those of its last quarter among them"
    assert P.over(_engine())(SQUARES, 2048, 1, target_sweeps=1, only="empty")["chains"][0]["final"] == R.simulate_of(_engine())(SQUARES, 2048, 1, target_sweeps=1, only="empty")["chains"][0]["final"]


@pytest.mark.parametrize("spec, n, sweeps", SOONER)
def test_a_run_cut_anywhere_is_the_same_run(soon, spec, n, sweeps):
    whole = _run(spec, n, 5, sweeps)
    assert _quiet_points(whole), "it went quiet"
    draw, checkpoint = random.Random(2), None
    cuts = sorted({draw.randrange(1, sweeps) for _ in range(25)} | {sweeps})
    for cut in cuts:
        made = _run(spec, n, 5, cut, checkpoint)
        checkpoint = made["sampling_checkpoint"]
    assert _end(made) == _end(whole)
    mine, theirs = (one["sampling_checkpoint"]["chains"][0]["accounting"] for one in (made, whole))
    assert {key: mine[key] for key in ("parts", "counts", "delta_h_log2", "last_decrease_move")} == {key: theirs[key] for key in ("parts", "counts", "delta_h_log2", "last_decrease_move")}


@pytest.mark.parametrize("spec, n, sweeps", SOONER)
def test_a_run_stopped_and_taken_up_leaves_the_same_record(soon, spec, n, sweeps):
    weights = [1, 0, 0, 0, 0, 0]
    whole, checkpoint, stops = _run(spec, n, 7, sweeps), None, 0
    while True:
        made = _run(spec, n, 7, sweeps, checkpoint, work_budget=n * sweeps * (stops + 1) // 9 + 1, work_weights=weights)
        checkpoint = made["sampling_checkpoint"]
        if not made.get("stopped"):
            break
        stops += 1
        assert made["termination"]["reason"] == "work_budget"
    assert stops >= 5 and made["sampling_checkpoint"] == whole["sampling_checkpoint"], "to the last word: its course, its counts and its last graph"


def test_a_stop_that_is_asked_for_is_heard_while_it_is_quiet(soon, tmp_path):
    stop = tmp_path / "stop"
    begun = _run(SQUARES, 32, 5, 20_000)
    assert P.STANDS in begun["sampling_checkpoint"]["chains"][0]["trajectory"][-1]
    stop.touch()
    made = _run(SQUARES, 32, 5, 10 ** 12, begun["sampling_checkpoint"], stop_file=str(stop))
    assert made["stopped"] and made["termination"]["reason"] == "stop_requested" and made["sampling_checkpoint"]["in_segment"]["next_move"] >= 32 * 20_000


def test_a_stop_is_heard_while_a_graph_is_weighed_and_the_run_goes_on_from_that_look(soon, monkeypatch):
    engine, asked = P.quiet_engines.of(SQUARES, 32), []
    whole, weigh = _run(SQUARES, 32, 5, 4_000), engine.chance

    def stopped_at_the_fifth(*given, **more):
        asked.append(1)
        return None if len(asked) == 5 else weigh(*given, **more)
    monkeypatch.setattr(engine, "chance", stopped_at_the_fifth)
    made = _run(SQUARES, 32, 5, 4_000)
    assert made["stopped"] and made["termination"]["reason"] == "stop_requested" and len(asked) == 5
    assert made["sampling_checkpoint"]["in_segment"]["next_move"] == P.looks(32, 0, 32 * 4_000)[4]
    assert _end(_run(SQUARES, 32, 5, 4_000, made["sampling_checkpoint"])) == _end(whole)


def test_a_change_is_worth_more_where_the_graph_is_dense_and_the_law_counts_squares():
    assert P.tries_a_change(SQUARES, 64, 128) == 64 * 8 * 16 and P.tries_a_change(SQUARES, 64, 32) == 64 * P.FEWEST_TRIES
    assert P.tries_a_change(NEARBY, 64, 128) == 64 * P.FEWEST_TRIES and P.tries_a_change(NEARBY, 64, 640) == 64 * 400
    assert [P.stretch_from(64, 64 * sweeps) for sweeps in (1000, 1875, 2000, 64_000)] == [64 * 125, 64 * 125, 64 * 250, 64 * 8000]
    looks = P.looks(64, 0, 64 * 8 * P.FROM_SWEEPS)
    assert all(later - at == P.stretch_from(64, at) for at, later in zip(looks, looks[1:], strict=False))


def test_the_second_contract_takes_a_change_to_be_worth_less_and_the_first_stands():
    for n, links in ((32, 64), (64, 128), (256, 512), (1024, 2048), (64, 640)):
        for law in (SQUARES, NEARBY):
            assert P.worth_a_change(law, n, links) == P.worth_a_change(law, n, links, P.CONTRACT) == P.tries_a_change(law, n, links)
    sooner = {n: P.worth_a_change(SQUARES, n, 2 * n, P.SOONER) / n for n in (32, 64, 256, 1024)}
    assert sooner[32] == sooner[64] == P.SOON_TRIES < sooner[256] < sooner[1024] < P.tries_a_change(SQUARES, 1024, 2048) / 1024
    assert P.worth_a_change(SQUARES, 64, 200, P.SOONER) == P.tries_a_change(SQUARES, 64, 200), "a dense graph that the sheet engine hands back waits as before"
    assert P.worth_a_change(NEARBY, 64, 200, P.SOONER) == 64 * P.SOON_TRIES


def test_what_a_design_may_ask_for():
    for contract in P.CONTRACTS:
        assert P.asked({P.KEY: contract}) and P.problems({P.KEY: contract}) == [] and P.of_limits({"limits": {P.KEY: contract}}) == {P.KEY: contract}
    assert not P.asked({}) and P.problems({P.KEY: "gsd-quiet-phase-9"})
    with pytest.raises(ValueError):
        P.asked({P.KEY: "gsd-quiet-phase-9"})


def test_the_first_contract_s_policy_is_unchanged_and_the_second_reads_no_probe_that_refuses():
    first, second, third, _fourth = ({"limits": {P.KEY: contract}} for contract in P.CONTRACTS)
    assert all(P.without_probes_none_reads(spec, n) == {} for spec, n in ((first, 64), (first, 1024), (second, 256), (second, 1024), ({}, 64), (None, 64)))
    assert P.without_probes_none_reads(second, 64) == P.without_probes_none_reads(third, 64) == {"probe_share_along": 0.0}


def test_a_run_of_the_second_contract_goes_over_at_its_first_look_and_can_be_cut_anywhere():
    simulate = P.simulate_of(_engine(), {P.KEY: P.SOONER})
    later = P.simulate_of(_engine(), {P.KEY: P.CONTRACT})

    def made(run, sweeps, checkpoint=None):
        return run(SQUARES, 64, 9001, target_sweeps=sweeps, resume_checkpoint=checkpoint, mean_degree_cap=32.0, only="empty")
    whole = made(simulate, 9_000)
    assert _quiet_points(whole)[0][P.SINCE] == 64 * P.FROM_SWEEPS
    checkpoint = None
    for cut in (700, 1_000, 1_001, 2_345, 6_100, 9_000):
        part = made(simulate, cut, checkpoint)
        checkpoint = part["sampling_checkpoint"]
    assert _end(part) == _end(whole)
    assert not _quiet_points(made(later, 1_500))


def test_every_engine_makes_the_same_run(soon):
    ends = {name: _end(_run(SQUARES, 24, 9, 4_000, engine=name)) for name, held in R.available_engines().items() if held["available"]}
    assert len(ends) > 1 and all(end == ends[R.REFERENCE] for end in ends.values())


@pytest.mark.parametrize("spec, n, sweeps", SOONER)
def test_its_course_and_its_counts_are_those_an_engine_would_leave(soon, spec, n, sweeps):
    made = _run(spec, n, 11, sweeps)
    [chain] = made["sampling_checkpoint"]["chains"]
    last, counts = chain["trajectory"][-1], chain["accounting"]["counts"]
    alone = E.run_simulation(spec, n, 11, target_sweeps=1, only="given", given_start={"name": "given", "family": "x", "edges": chain["edge_list"]}, mean_degree_cap=32.0)["sampling_checkpoint"]["chains"][0]["trajectory"][0]
    assert set(alone) - set(last) <= {"components", "largest_component", "triangles"} and set(last) - set(alone) <= {P.SINCE, P.STANDS, "components", "largest_component", "triangles"}
    assert last["edges"] == len(chain["edge_list"]) and last["energy"] == pytest.approx(E.configuration_energy(spec, n, chain["edge_list"])) and abs(last["term_energy_residual"]) < 1e-9
    assert sum(chain["attempted"].values()) == n * sweeps == chain["accounting"]["parts"]["moves"] == last["move"] + 1
    for kind in ("add", "delete", "swap"):
        assert sum(value for key, value in counts.items() if key.startswith(kind) and key.endswith(".accepted")) == chain["accepted"][kind] == last[f"accepted_{kind}"]
        assert sum(value for key, value in counts.items() if key.startswith(kind)) == chain["proposed"][kind] <= chain["attempted"][kind]
    plain = R.simulate_of(_engine())(spec, n, 11, target_sweeps=sweeps, mean_degree_cap=32.0, only="empty")["sampling_checkpoint"]["chains"][0]
    for side in ("attempted", "proposed"):
        for kind in ("add", "delete", "swap"):
            assert chain[side][kind] == pytest.approx(plain[side][kind], rel=0.03), (side, kind)


def test_the_share_of_swaps_that_can_be_made_is_counted_whole():
    from types import SimpleNamespace
    draw = random.Random(1)
    for _ in range(6):
        n = 12
        pairs = [(u, v) for u in range(n) for v in range(u + 1, n) if draw.random() < 0.3]
        on, made = set(pairs), 0
        for one in pairs:
            for other in pairs:
                if len({*one, *other}) == 4:
                    (a, b), (c, d) = one, other
                    made += sum(1 for new in (((a, c), (b, d)), ((a, d), (b, c))) if not any(tuple(sorted(pair)) in on for pair in new)) / 2
        ctx = SimpleNamespace(n=n, locality=0.0, p_add=0.3, p_del=0.3, p_swap=0.4)
        assert P.shares_of(ctx, P.Edges(n, pairs))["made"] == pytest.approx(0.4 * made / (len(pairs) * (len(pairs) - 1)))


def _policy(spec, n, **more):
    from graph_scale_dynamics.operations import campaign_control as control, study_design as SD
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from pathlib import Path
    now = SD.design_for(Path(__file__).resolve().parents[2], "200")
    campaign = SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, 0), 0)
    return dict(one_shot_policy(campaign, n, dsl.fingerprint(spec), spec), only="empty", **more)


def test_a_run_that_only_stands_still_goes_on_until_its_graph_is_done():
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    n, seed = 64, 47
    rule = _policy(SQUARES, n, **{P.KEY: P.CONTRACT})
    saved = []

    def run(state):
        return run_one_shot(SQUARES, n, seed, one_shot=rule, initial_multiplier=8, simulate=P.over(_engine()), resume=state)
    early = run(None)
    assert early["rung_terminal"]["reason"] == "frozen" and early["sampling_checkpoint"]["chains"][0]["energy"] > -4 * n and P.stands_still(early, SQUARES, rule), "the rule of 199 and 200 ends it above its lowest energy"
    made = P.to_its_end(run, SQUARES, one_shot=rule, resume=None, on_chunk=saved.append)
    assert made["sampling_checkpoint"]["chains"][0]["energy"] == pytest.approx(-4 * n) and not P.stands_still(made, SQUARES, rule)
    assert made["cumulative_sweeps"] > early["cumulative_sweeps"] and "resumed" not in made["rung_terminal"] and len(saved) >= 1 and saved[0]["multiplier"] == 2 * early["rung_terminal"]["final_multiplier"]
    again = P.to_its_end(run, SQUARES, one_shot=rule, resume=saved[0])
    assert again["sampling_checkpoint"] == made["sampling_checkpoint"], "taken up from what was saved on the way, it is the same run"
    assert P.to_its_end(run, SQUARES, one_shot={key: value for key, value in rule.items() if key != P.KEY}, resume=None)["cumulative_sweeps"] == early["cumulative_sweeps"], "a study that does not ask for it ends as before"


def test_a_graph_no_move_can_leave_ends_where_it_stands():
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    cold = dsl.normalize(dict(SQUARES, terms=[{"op": "degree_anchor", "params": {"k": 2}, "coeff": {"c0": 1.0, "scale": "one"}}, {"op": "triangle_count", "params": {}, "coeff": {"c0": 3.0, "scale": "one"}}],
                              dynamics={"kind": "equilibrium", "beta": 2.0, "zero_temperature": True, "locality": 0.3, "move_mix": {"add": 0.5, "delete": 0.5, "swap": 0.0}, "sweeps": 250}))
    rule = _policy(cold, 64, **{P.KEY: P.CONTRACT})
    made = P.to_its_end(lambda state: run_one_shot(cold, 64, 1, one_shot=rule, initial_multiplier=8, simulate=P.over(_engine()), resume=state), cold, one_shot=rule, resume=None)
    assert made["rung_terminal"]["reason"] in ("frozen", "completed") and made["cumulative_sweeps"] < 10 ** 7


def test_the_study_asks_for_it_by_its_limits():
    from graph_scale_dynamics.scheduling.limits import validate_limits
    assert P.of_limits({"limits": {P.KEY: P.CONTRACT}}) == {P.KEY: P.CONTRACT} and P.of_limits({"limits": {}}) == {}
    assert P.problems({P.KEY: P.CONTRACT}) == P.problems({}) == [] and P.problems({P.KEY: True})
    assert P.KEY not in _policy(SQUARES, 64) and any("quiet_phase" in one for one in validate_limits({"limits": {"mean_degree_window": {"min": 0, "max": 32}, "connectivity_floor": 0.5, P.KEY: 3}}))
    with pytest.raises(ValueError):
        P.asked({P.KEY: "another"})
