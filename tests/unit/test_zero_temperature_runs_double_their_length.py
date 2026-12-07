from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.scaleflow import equilibration as eq
from graph_scale_dynamics.scaleflow.one_shot import confirming_chunk, run_one_shot
from graph_scale_dynamics.scheduling.job_creation import one_shot_policy

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text(encoding="utf-8"))
AT_REST_FROM_TWO_PASSES = {
    "dsl_version": 1, "init": "empty",
    "dynamics": {"beta": 2.0968, "kind": "equilibrium", "locality": 0.273478, "sweeps": 30,
                 "move_mix": {"add": 0.075651, "delete": 0.075651, "swap": 0.848698}, "zero_temperature": True},
    "terms": [{"coeff": {"c0": 0.34866, "scale": "one"}, "op": "degree_anchor", "params": {"k": 3}},
              {"coeff": {"c0": 0.0264551, "scale": "one"}, "op": "degree_fourth_sum", "params": {}},
              {"coeff": {"c0": 0.363686, "scale": "one"}, "op": "degree_square_sum", "params": {}}]}
LATTICES = (("square", "periodic_square_lattice"), ("triangular", "periodic_triangular_lattice"),
            ("cubic", "periodic_cubic_quotient"), ("bcc", "periodic_body_centred_cubic_lattice"),
            ("fcc", "periodic_face_centred_cubic_lattice"), ("tesseract", "periodic_tesseract_quotient"))


def _policy(budget: int) -> dict:
    return dict(one_shot_policy(CAMPAIGN), work_budget=int(budget), max_sweeps_multiplier=64, mean_degree_cap=32.0,
                given_start={"name": "random", "family": "random_mean_degree_4.0"},
                more_given=[{"name": name, "family": family} for name, family in LATTICES])


def _path(envelope: dict) -> list[int]:
    return [int(row["multiplier"]) for row in envelope["sampling_checkpoints"]]


def test_a_chain_that_never_moves_doubles_the_length_and_jumps_nowhere():
    frozen_chain = {"effective_samples": 0.5, "split": {}}
    assert eq.next_multiplier({}, 1, frozen_chain, 64, "zero_temperature") == 2
    assert eq.next_multiplier({}, 4, frozen_chain, 64, "zero_temperature") == 8
    assert eq.next_multiplier({}, 48, frozen_chain, 64, "zero_temperature") == 64, "the cap holds"
    assert eq.next_multiplier({}, 1, frozen_chain, 64) == 21, "a finite temperature is still sized by its samples"


def test_a_zero_temperature_seed_runs_30_60_120_and_never_a_jump():
    envelope = run_one_shot(AT_REST_FROM_TWO_PASSES, 64, 3, one_shot=_policy(400_000_000_000), initial_multiplier=4,
                            record_points=240)
    path = _path(envelope)
    assert path == [4, 8], path
    assert all(later == 2 * earlier for earlier, later in zip(path, path[1:], strict=False))
    assert envelope["rung_terminal"]["reason"] == "completed"


def test_after_a_pass_the_confirming_chunk_is_sized_to_fit_the_budget():
    wide = run_one_shot(AT_REST_FROM_TWO_PASSES, 64, 3, one_shot=_policy(400_000_000_000), initial_multiplier=4,
                        record_points=240)
    first, second = (int(row["work_units"]) for row in wide["sampling_checkpoints"][:2])
    tight = first + (6 * (second - first)) // 10
    envelope = run_one_shot(AT_REST_FROM_TWO_PASSES, 64, 3, one_shot=_policy(tight), initial_multiplier=4,
                            record_points=240)
    path = _path(envelope)
    assert path[0] == 4 and 4 < path[1] < 8, path
    assert int(envelope["sampling_checkpoints"][-1]["work_units"]) <= tight
    terminal = envelope["rung_terminal"]
    assert (terminal["reason"], terminal["passes_in_a_row"]) == ("completed", 2), terminal["reason"]
    no_room = confirming_chunk(wide["sampling_checkpoints"][:1], wide, 30, 64, 4, 8, first)
    assert no_room is None, "where no chunk fits, the seed stops at its budget, unconfirmed"
