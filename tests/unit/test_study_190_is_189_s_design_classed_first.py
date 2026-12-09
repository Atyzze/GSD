from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_190_is_189_s_design_on_new_seeds_with_its_budgets_and_no_law_of_known_answer_leading():
    from graph_scale_dynamics.operations import study_design as SD
    design, before = SD.design_for(ROOT, "190"), SD.design_for(ROOT, "189")
    assert design["campaigns"] == before["campaigns"] and design["starts"] == before["starts"]
    assert design["law_budget"] == before["law_budget"] and design["terms_left_out"] == before["terms_left_out"]
    used = {seed for study in SD.designed_studies(ROOT) if study != "190"
            for seed in SD.design_for(ROOT, study).get("search_seeds") or []}
    assert len(set(design["search_seeds"])) == 4 and not set(design["search_seeds"]) & used, "new laws"
    assert design["ladder"]["first_seed"] == 6, "no chain on a seed 188 or 189 read (3 to 5)"
    assert dict(map(tuple, design["ladder"]["budgets"])) == {64: 100 * 10 ** 9, 256: 180 * 10 ** 9,
                                                             1024: 900 * 10 ** 9, 4096: 1800 * 10 ** 9,
                                                             16384: 13 * 10 ** 12, 65536: 24 * 10 ** 12}
    assert design["focus_plan"]["search"]["known_first"] == [], "P1 leads no zone of 190"


def test_190_s_criterion_was_committed_on_its_design_and_its_reader_reads_every_prediction():
    from tools import study_190_reading as R
    criterion = json.loads((READINGS / "study_190_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_190_design.json").read_bytes()).hexdigest()
    assert tuple(criterion["predictions"]) == R.PREDICTED and "tools/study_190_reading.py" in criterion["read_on"]
    kept = json.loads((READINGS / "study_189_criterion.json").read_text(encoding="utf-8"))["predictions"]
    assert all(criterion["predictions"][name] == kept[name] for name in ("P1", "P2", "P3", "P4"))
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    ids = [entry["id"] for entry in studies]
    assert ids[ids.index("189") + 1] == "190" and studies[ids.index("190")]["criterion"].endswith(
        "study_190_criterion.json")


def test_the_reader_judges_a_frozen_law_mapped_a_law_mapped_before_its_knockouts_and_the_idle_hour():
    from tools import study_190_reading as R
    focus = {"done": [{"label": "Z1", "stage": "mapped", "kind": "frozen"},
                      {"label": "Z3", "stage": "mapped", "kind": "made", "knockouts": {"null": ["a"]}},
                      {"label": "Z4", "stage": "parked", "kind": "frozen", "knockouts": {"null": []}}]}
    assert R.p8(focus)["holds"] is False and "Z1" in R.p8(focus)["read"]
    assert R.p9(focus)["holds"] is False and R.p9(focus)["read"].startswith("1 of 2")
    assert R.p8({"done": focus["done"][1:]})["holds"] is True and R.p9({"done": focus["done"][1:]})["holds"] is True
    assert R.p7(None, {})["holds"] is None and R.p10(None)["holds"] is None, "a bundle before 1005 holds no runs"
    runs = [{"job_id": "j", "campaign_id": "1", "status": "done", "created_utc": "2026-12-08T10:00:00Z", "number": 1,
             "started_utc": "2026-12-08T10:00:00Z", "finished_utc": "2026-12-08T10:30:00Z", "wall_seconds": 1800.0,
             "error_class": None, "requested_by": None}]
    study = {"campaigns": [{"campaign_id": "1", "status": "active", "study_design": {"kind": "blind"}}],
             "built_utc": "2026-12-08T10:30:00Z"}
    assert R.p7(runs, study)["holds"] is True and R.p10(runs)["holds"] is True
