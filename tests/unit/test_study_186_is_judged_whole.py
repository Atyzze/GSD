from __future__ import annotations

import gzip
import json
import types
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
A, B, C, D, E = ("a" * 64, "b" * 64, "c" * 64, "d" * 64, "e" * 64)
LAW_SPEC = {"terms": [["edge_count", None, 0.5, "one", None]], "beta": 1.0, "local_move": "toggle",
            "regime": "equilibrium", "sweeps": 30}


def _write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


def test_a_longer_chain_is_rebuilt_with_the_ceiling_and_budget_its_folder_gave_it():
    from graph_scale_dynamics.operations import zone_bench
    part = {"laws": {A: {"spec": LAW_SPEC}},
            "chains": [{"law": A, "n": 4096, "seed": 0, "chain": "empty", "study": "183", "campaign_id": "5",
                        "sweeps_multiplier": multiplier, "ran": True} for multiplier in (16, 128)]}
    found = zone_bench.rebuilt(part, ROOT)
    held = {row["sweeps_multiplier"]: found["executions"][row["run"]] for row in found["chains"]}
    assert held[16]["execution"]["one_shot"]["max_sweeps_multiplier"] == 64
    longer = held[128]["execution"]["one_shot"]
    assert longer["max_sweeps_multiplier"] == 256, "four times the design's ceiling, as the decision store sets it"
    assert longer["work_budget"] == 2 * held[16]["execution"]["one_shot"]["work_budget"], (
        "the design's longer_chain_budget_scale")
    assert held[128]["rebuilt"].endswith("a longer chain") and not held[16]["rebuilt"].endswith("a longer chain")


def _zone(centre, *, name="keeps bcc", core=("square_count",), lo=0.5, hi=0.75, label=None, terms=None) -> dict:
    zone = {"class": {"name": name}, "centre": centre, "core": list(core), "label": label,
            "edges": {"term 1 c0 +": {"param": "term 1 c0", "sign": 1, "lo": lo, "hi": hi, "held": True}}}
    if terms is not None:
        zone["terms"] = list(terms)
    return zone


def _readings(law, campaign, start, **values) -> dict:
    return {"candidate_id": law, "campaign_id": campaign, "n": 4096, "start": start, "d_s": None, "d_v": None,
            "d_b": None, "d_w": None, "mean_degree": None, "giant_fraction": None, **values}


def test_the_scouts_read_no_campaign_of_known_answers():
    from graph_scale_dynamics.operations import scouts, standing_controls
    campaigns = [{"campaign_id": "1", "spec": {"name": "study 186: laws drawn blind"}},
                 {"campaign_id": "9", "spec": {"name": standing_controls.NAME,
                                               "controls_criterion": "gsd-controls-criterion-2"}},
                 {"campaign_id": "12", "spec": {"name": "campaign-growth-controls",
                                                "controls_criterion": "gsd-controls-criterion-3"}},
                 {"campaign_id": "4", "spec": {"name": "study 186: batch 4"}, "status": "deleted"}]
    repo = types.SimpleNamespace(all_campaigns=lambda: campaigns)
    assert scouts.blind_campaigns(repo) == ["1"], (
        "a control's known answer is a check of the instrument, never a hit of the study")
    assert scouts.known_answers({"name": standing_controls.NAME}) and not scouts.known_answers(None)
