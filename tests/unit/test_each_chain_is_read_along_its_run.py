from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.observability import along as AL
from graph_scale_dynamics.research import damaged_torus as DT
from graph_scale_dynamics.scaleflow import one_shot as OS
from graph_scale_dynamics.scheduling.job_creation import one_shot_policy


SHARE = 2.0
ROOT = Path(__file__).resolve().parents[2]


def _torus(side: int) -> list[tuple[int, int]]:
    return sorted({(min(a, b), max(a, b)) for i in range(side) for j in range(side)
                   for a, b in ((i * side + j, i * side + (j + 1) % side), (i * side + j, ((i + 1) % side) * side + j))})


def test_a_lattice_the_law_keeps_reads_as_that_lattice_from_its_first_check_and_holds():
    campaign = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text(encoding="utf-8"))
    policy = dict(one_shot_policy(campaign), work_budget=400_000_000_000, max_sweeps_multiplier=64, mean_degree_cap=32.0,
                  given_start={"name": "random", "family": "random_mean_degree_4.0"},
                  more_given=[{"name": "square", "family": "periodic_square_lattice"}], probe_share_along=50.0)
    envelope = OS.run_one_shot(DT.law(None, 30), 256, 1, one_shot=policy, initial_multiplier=4, record_points=240)
    read = AL.points_of(envelope["sampling_checkpoints"])["square"]
    torus = OS.chain_probes(256, _torus(16), seed=1, name="square")
    assert read[0]["d_s"] == [torus["d_s"]["value"], torus["d_s"]["se"], True], (
        "P1 keeps the square torus at zero temperature: its first check reads the torus itself, to the digit")
    assert read[0]["d_V"][2] and abs(read[0]["d_V"][0] - 2.0) < 0.05
    final = OS.chain_probes(256, CL.block(envelope, "square").get("edge_list") or [], seed=1, name="square")
    metrics = {"health": {"sampling_checkpoints": envelope["sampling_checkpoints"]}, "chain_probes": {"square": final}}
    held = AL.along_of(metrics)["chains"]["square"]["plateaus"]
    assert held and held[0]["from_sweeps"] == read[0]["sweeps"] and held[0]["checks"] == len(read) + 1, (
        "the lattice holds from its first check to its end", held)
