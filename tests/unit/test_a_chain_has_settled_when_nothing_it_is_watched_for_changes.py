from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from graph_scale_dynamics.scaleflow import settled as S

N = 64
BABE = {"dsl_version": 1, "init": "empty",
        "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}},
        "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}},
                  {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                  {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}]}


def _rows(sweeps: int, *, taken, chunks: int = 10, **observed) -> list[dict]:
    noise, rows = np.random.RandomState(3), []
    edges = [int(sweeps * 2.0 ** -back) for back in range(chunks, -1, -1)]
    for low, high in zip([0, *edges], edges, strict=False):
        for at in np.linspace(low + 1, high, 240):
            made = {"energy": -240.0, "edges": 128, "degree_variance": 0.4, "isolated_fraction": 0.0, "components": 1, "largest_component": N}
            made.update({key: value(at) if callable(value) else value for key, value in observed.items()})
            rows.append({"move": int(at) * N, "proposed_add": int(at) * N, "accepted_add": int(taken(at)), **made,
                         "energy": made["energy"] + noise.normal(0, 0.5) * (made["energy"] != -256.0)})
    return rows


def _steady(at):
    return at * 3


def test_a_chain_that_only_shakes_about_one_level_has_settled():
    assert S.reading(_rows(100_000, taken=_steady), N) == {"settled": True, "how": "level"}


def test_each_thing_it_is_watched_for_holds_it_back_while_it_moves():
    drifts = {"energy": lambda at: -200.0 - 5 * math.log2(at), "edges": lambda at: 100 + 3 * math.log2(at), "degree_variance": lambda at: 2.0 - 0.1 * math.log2(at),
              "isolated_fraction": lambda at: 0.5 - 0.02 * math.log2(at), "components": lambda at: 40 - 2 * math.log2(at), "largest_component": lambda at: 20 + 2 * math.log2(at)}
    assert set(drifts) == set(S.OBSERVED)
    for key, moves in drifts.items():
        found = S.reading(_rows(100_000, taken=_steady, **{key: moves}), N)
        assert not found["settled"] and any(S.OBSERVED[key] in said for said in found["moving"]), key


def test_fewer_and_fewer_moves_taken_is_still_changing_though_everything_else_is_level():
    found = S.reading(_rows(100_000, taken=lambda at: 400 * at ** 0.5), N)
    assert not found["settled"] and found["moving"][0].startswith("the share of its moves taken")


def test_a_thousand_quiet_sweeps_are_no_end_until_they_are_half_of_the_run():
    stops = lambda at: 400 * min(at, 30_000) ** 0.5
    assert not S.reading(_rows(45_000, taken=stops), N)["settled"], "quiet for 15,000 sweeps, a third of its run"
    assert S.reading(_rows(64_000, taken=stops), N)["how"] == "quiet"
    assert not S.reading(_rows(900, taken=lambda at: 0), N)["settled"], "nothing taken, but for less than a thousand sweeps"


def test_a_chain_on_the_lowest_energy_of_its_law_has_ended_though_a_move_is_taken_now_and_then():
    reaches = lambda at: -256.0 if at > 70_000 else -240.0
    rows = _rows(100_000, taken=lambda at: 300 * at ** 0.4, energy=reaches)
    assert S.reading(rows, N, -256.0)["how"] == "lowest" and not S.reading(rows, N, None)["settled"]
    joins = _rows(100_000, taken=lambda at: 300 * at ** 0.4, energy=reaches, components=lambda at: 1 if at < 70_000 else 40 - int((at - 70_000) / 1_000))
    assert not S.reading(joins, N, -256.0)["settled"], "on ground that is level all over, its pieces still join"


def test_one_that_goes_back_and_forth_between_two_states_has_settled():
    flips = lambda at: 128 + 8 * (int(at / 40) % 2)
    assert S.reading(_rows(100_000, taken=_steady, edges=flips), N)["how"] == "level"


def test_junctions_are_counted_at_every_look_and_hold_a_chain_back_while_they_come_or_go():
    assert S.junctions([[0, 1], [0, 2], [0, 3], [3, 4]], 6) == 1 and S.junctions([], 6) == 0
    grows, shakes = [(2 ** back * 100, 10 + 4 * back) for back in range(7)], [(2 ** back * 100, 30 + (-1) ** back) for back in range(7)]
    assert S.junctions_move(grows) == "its junctions went from 14 to 34 over the last five doublings"
    assert S.junctions_move(shakes) is None and S.junctions_move(grows[:3]) is None
    assert not S.reading(_rows(100_000, taken=_steady), N, None, grows)["settled"] and S.reading(_rows(100_000, taken=_steady), N, None, shakes)["settled"]


def test_an_emptied_graph_at_a_finite_temperature_is_not_ended_before_a_thousand_quiet_sweeps():
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.scheduling.job_creation import of_one_start, one_shot_policy
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    survey = json.loads((Path(__file__).resolve().parents[2] / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
    spec, ended = dsl.normalize(dict(BABE, terms=[{"op": "degree_anchor", "params": {"k": 0}, "coeff": {"c0": 5.0, "scale": "one"}}])), {}
    for by in (None, S.CONTRACT):
        limits = {key: value for key, value in dict(survey["limits"], settles_by=by).items() if value is not None}
        asked = dict(one_shot_policy(dict(survey, limits=limits), 64, dsl.fingerprint(spec), spec), work_budget=2 ** 62, max_sweeps_multiplier=2 ** 40)
        made = run_one_shot(spec, 64, 3, one_shot=of_one_start(asked, "given"), initial_multiplier=1, simulate=simulate_of("rust"), save_every_units=None)
        ended[by] = made["rung_terminal"]["reason"], made["sampling_checkpoints"][-1]["cumulative_sweeps"]
    assert ended[None][0] == ended[S.CONTRACT][0] == "frozen" and ended[None][1] < S.QUIET_SWEEPS <= ended[S.CONTRACT][1]


def test_babe_goes_from_an_empty_graph_to_the_closed_square_lattice_and_is_not_ended_on_the_way():
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.scheduling.job_creation import of_one_start, one_shot_policy
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    survey = json.loads((Path(__file__).resolve().parents[2] / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
    spec = dsl.normalize(BABE)
    asked = dict(one_shot_policy(dict(survey, limits=dict(survey["limits"], settles_by=S.CONTRACT)), 64, dsl.fingerprint(spec), spec), work_budget=2 ** 62, max_sweeps_multiplier=2 ** 40)
    assert asked[S.KEY] == S.CONTRACT
    made = run_one_shot(spec, 25, 3, one_shot=of_one_start(asked, "empty"), simulate=simulate_of("rust"), save_every_units=None)
    looks = [row["certificate"]["settled"]["empty"] for row in made["sampling_checkpoints"]]
    assert made["chains"][0]["final"]["energy"] == -100.0 and made["rung_terminal"]["reason"] in ("frozen", "completed")
    assert looks[-1]["how"] in S.STANDS and not any(look["settled"] for look in looks[:-2])
    assert all(look["moving"] for look in looks[:-2])
