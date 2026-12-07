from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.observability.two_chains import chunk_checks
from graph_scale_dynamics.scaleflow import certified
from graph_scale_dynamics.scaleflow.equilibration import REST_LATE_DESCENT_SHARE
from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
from graph_scale_dynamics.scheduling.job_creation import one_shot_policy

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text(encoding="utf-8"))
LAW = {
    "dsl_version": 1, "init": "empty",
    "dynamics": {"beta": 2.0968, "kind": "equilibrium", "locality": 0.273478, "sweeps": 30,
                 "move_mix": {"add": 0.075651, "delete": 0.075651, "swap": 0.848698}, "zero_temperature": True},
    "terms": [{"coeff": {"c0": 0.34866, "scale": "one"}, "op": "degree_anchor", "params": {"k": 3}},
              {"coeff": {"c0": 0.0264551, "scale": "one"}, "op": "degree_fourth_sum", "params": {}},
              {"coeff": {"c0": 0.363686, "scale": "one"}, "op": "degree_square_sum", "params": {}}]}
LATTICES = (("square", "periodic_square_lattice"), ("cubic", "periodic_cubic_quotient"),
            ("bcc", "periodic_body_centred_cubic_lattice"))
RUNS = ((64, 1), (64, 2), (256, 1))


def _policy() -> dict:
    return dict(one_shot_policy(CAMPAIGN), work_budget=400_000_000_000, max_sweeps_multiplier=64,
                mean_degree_cap=32.0, given_start={"name": "random", "family": "random_mean_degree_4.0"},
                more_given=[{"name": name, "family": family} for name, family in LATTICES])


def _metrics(envelope: dict) -> dict:
    return {"health": {"sampling_checkpoints": envelope["sampling_checkpoints"],
                       "rung_terminal": envelope["rung_terminal"], "termination": envelope.get("termination")}}


def test_every_chain_a_size_reads_at_zero_temperature_ends_below_the_rest_line_the_page_draws():
    read = 0
    for n, seed in RUNS:
        metrics = _metrics(run_one_shot(LAW, n, seed, one_shot=_policy(), initial_multiplier=4, record_points=240))
        rows = metrics["health"]["sampling_checkpoints"]
        last = (rows[-1].get("certificate") or {}).get("at_rest") or {}
        limit = float(last["limit_late_descent_share"])
        assert limit == REST_LATE_DESCENT_SHARE, "the line the page draws is the limit the run was judged by"
        check = chunk_checks(metrics)[-1]
        shown = {**(check.get("rest") or {}), **(check.get("more_rest") or {})}
        for name, own in (last.get("chains") or {}).items():
            if not certified.chain(metrics, name):
                continue
            read += 1
            share = (own or {}).get("late_descent_share")
            assert share is None or float(share) <= limit, (n, seed, name, share, limit)
            assert shown.get(name) is None or float(shown[name]) <= limit, (
                "the value drawn on the checks' plot is the one judged", n, seed, name, shown.get(name))
    assert read >= 10, "the sizes are read, so the invariant is tested on chains that were drawn"
