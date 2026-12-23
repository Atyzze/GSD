from __future__ import annotations

import json
from pathlib import Path


from graph_scale_dynamics.calibration import margins as M

ROOT = Path(__file__).resolve().parents[2]


def _the_seed_s(key: str) -> dict:
    return json.loads((ROOT / "calibration" / "seed_table.json").read_text())["cells"][key]


def _task(key: str, cell: dict) -> dict:
    family, parameter, seed = key.split(":")
    d_s = cell["channels"]["d_s"]
    return {"key": key, "family": family, "parameter": int(parameter), "seed": int(seed), "n": cell["n"],
            "stored_d_s": d_s["value"] if d_s["valid"] else None}


def test_a_cell_records_both_margins_and_the_backfill_checks_the_value_it_holds():
    from tests.support.calibration_table import skip_if_recalibration_owed
    skip_if_recalibration_owed()
    from graph_scale_dynamics.calibration.cells import measure_cell

    key = "periodic_square_lattice:64:1"
    record = measure_cell("periodic_square_lattice", 64, 1, cell_fingerprint="x", science_fingerprint="y")
    found = record["d_s_margins"]
    assert found["contract"] == M.MARGINS_CONTRACT
    assert found["plateau"]["comparable"] and found["plateau"]["delta_aicc"] > 27.0, (
        "a square lattice of 4,096 nodes: a plateau, by a margin inside the band its rung's geometries hold")
    assert found["whole_range"]["delta_aicc"] > 0 and found["whole_range"]["is_power_law"] is True
    held = _the_seed_s(key)
    assert record["channels"] == held["channels"] and found == held["d_s_margins"], (
        "measured here, the cell is the one the host measured, to the last digit")
    again = M.margin_task(_task(key, held))["margins"]
    assert again["matches_the_cell"] is True, "d_s alone, rebuilt from the seed, is the value the cell holds"
    assert again["plateau"] == found["plateau"] and again["whole_range"] == found["whole_range"]
    assert M.margin_task(dict(_task(key, held), stored_d_s=1.0))["margins"]["matches_the_cell"] is False


def test_where_the_balls_are_not_a_power_d_s_is_refused_before_any_plateau_is_compared():
    from graph_scale_dynamics.calibration.cells import measure_cell

    key = "random_3_regular:4096:1"
    record = measure_cell("random_3_regular", 4096, 1, cell_fingerprint="x", science_fingerprint="y")
    found = record["d_s_margins"]
    assert record["channels"]["d_s"]["refusal"] == "EXPONENTIAL_GROWTH" and not record["channels"]["d_s"]["valid"]
    assert found["plateau"] == {"comparable": False, "delta_aicc": None, "is_power_law": None}, (
        "no plateau margin: the verdict on the balls refused the graph first")
    assert found["whole_range"]["delta_aicc"] < 0 and found["whole_range"]["is_power_law"] is False
    held = _the_seed_s(key)
    assert record["channels"] == held["channels"] and found == held["d_s_margins"]
    again = M.margin_task(_task(key, held))["margins"]
    assert again["d_s"] is None and again["matches_the_cell"] is True, "refused here as the cell holds it refused"
    assert M.margin_task(dict(_task(key, held), stored_d_s=1.0))["margins"]["matches_the_cell"] is False


def test_the_backfill_plan_is_every_ok_cell_without_margins_smallest_first():
    from graph_scale_dynamics.calibration.cells import suite_families
    document = {"cells": {
        "periodic_ring:1024:0": {"family": "periodic_ring", "parameter": 1024, "seed": 0, "n": 1024, "status": "ok",
                                 "channels": {"d_s": {"valid": True, "value": 1.0}}},
        "periodic_ring:256:0": {"family": "periodic_ring", "parameter": 256, "seed": 0, "n": 256, "status": "ok",
                                "channels": {"d_s": {"valid": False, "value": None}}},
        "periodic_ring:64:0": {"family": "periodic_ring", "parameter": 64, "seed": 0, "n": 64, "status": "ok",
                               "d_s_margins": {"plateau": {}}},
        "periodic_ring:4096:0": {"family": "periodic_ring", "parameter": 4096, "seed": 0, "n": 4096, "status": "failed"},
    }}
    todo = M.margins_plan(document, suite_families(["periodic_ring"]))
    assert [(t["n"], t["stored_d_s"]) for t in todo] == [(256, None), (1024, 1.0)]
    assert M.margins_plan(document, suite_families(["periodic_ring"]), max_n=512) == todo[:1]


def test_the_backfill_gives_old_cells_their_margins_without_touching_a_probe(tmp_path):
    from graph_scale_dynamics.calibration import table as T
    from graph_scale_dynamics.calibration.cells import cell_key, measure_cell, suite_families
    from graph_scale_dynamics.calibration.extension import add_margins

    families = suite_families(["periodic_ring"])
    document = T.new_table(families, seeds=1, max_nodes=300, authoritative=False, profile="reduced")
    for size in (64, 128, 256):
        cell = measure_cell("periodic_ring", size, 0, cell_fingerprint="x", science_fingerprint="y")
        cell.pop("d_s_margins")
        document["cells"][cell_key("periodic_ring", size, 0)] = cell
    document["cells"][cell_key("periodic_ring", 256, 0)]["channels"]["d_s"]["value"] = 9.0
    before = {k: json.dumps(v["channels"], sort_keys=True) for k, v in document["cells"].items()}
    done = add_margins(document, tmp_path / "table.json", families, gate_seeds=1, gate_max_nodes=300,
                       workers=0, log=lambda *_: None)
    assert done["added"] == 3 and done["failed"] == 0 and done["mismatched"] == [cell_key("periodic_ring", 256, 0)]
    assert {k: json.dumps(v["channels"], sort_keys=True) for k, v in document["cells"].items()} == before
    ring = document["cells"][cell_key("periodic_ring", 128, 0)]["d_s_margins"]
    assert ring["plateau"]["delta_aicc"] > 38 and ring["whole_range"]["is_power_law"] is True
    moved = document["cells"][cell_key("periodic_ring", 256, 0)]["d_s_margins"]
    assert moved["mismatch"]["cell_d_s"] == 9.0
    assert M.margins_plan(document, families) == []
