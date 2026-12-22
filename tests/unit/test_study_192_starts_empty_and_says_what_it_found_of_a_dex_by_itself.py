from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _design(study: str = "192") -> dict:
    return json.loads((READINGS / f"study_{study}_design.json").read_text(encoding="utf-8"))


def test_192_is_190_s_blind_draw_from_an_empty_register_on_new_laws_with_a_dex_read_again_to_both_class_sizes():
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import study_design as SD
    design, before = _design(), _design("191")
    assert [c["kind"] for c in design["campaigns"]] == ["blind"] * 4 and design["law_budget"] == 2500
    assert not focus.draws_none(ROOT, "192"), "the default explore draws blind and builds its own dex"
    for same in ("axes", "starts", "engine", "limits", "starts_reading", "terms_left_out", "groups", "focus_plan",
                 "campaigns"):
        assert design[same] == before[same], same
    assert design["ladder"]["budgets"] == before["ladder"]["budgets"] and design["ladder"]["first_seed"] == 12
    earlier = {seed for path in READINGS.glob("study_*_design.json") if path.name != "study_192_design.json"
               for seed in json.loads(path.read_text(encoding="utf-8")).get("search_seeds") or []}
    assert len(set(design["search_seeds"])) == 4 and not set(design["search_seeds"]) & earlier, "new laws, drawn"
    entry = SD.dex_entry(design)
    assert entry["verified_first"] and entry["kind"] == "seed"
    assert SD.verify_level(design) == 16384
    assert "dex_191v4_2026-12-09T18-49-34Z" in design["decided"]["dex"]
    assert "measured only" in design["decided"]["early_gate"]


def test_its_criterion_was_committed_on_its_design_and_names_how_each_prediction_is_read():
    criterion = json.loads((READINGS / "study_192_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_192_design.json").read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == {"E1", "E2", "E3", "E4", "E5", "E6", "E7"}
    assert "tools/study_192_reading.py" in criterion["read_on"]
    assert "more than half" in criterion["predictions"]["E4"] and "fewer than half" in criterion["predictions"]["E4"]
    studies = {entry["id"]: entry for entry in json.loads((READINGS / "studies.json").read_text())["studies"]}
    assert studies["192"]["design"].endswith("study_192_design.json")


def _bundle(tmp_path: Path, *, uploads: list[dict], seeded: list[dict], seed_campaign_at: str | None) -> Path:
    bundle = tmp_path / "study_192_2026-12-10T09-00-00Z"
    (bundle / "tables").mkdir(parents=True)
    campaigns = [{"campaign_id": str(i), "created_utc": "2026-12-09T22:00:00Z",
                  "study_design": {"kind": "blind", "group": "A"}} for i in range(1, 5)]
    if seed_campaign_at:
        campaigns.append({"campaign_id": "5", "created_utc": seed_campaign_at,
                          "study_design": {"kind": "seed", "group": "N"}})
    (bundle / "study.json").write_text(json.dumps({"study_id": "192", "build_number": 1034,
                                                    "built_utc": "2026-12-10T09:00:00Z", "campaigns": campaigns}))
    (bundle / "focus.json").write_text(json.dumps({"uploads": uploads, "events": [], "seeded": seeded}))
    with gzip.open(bundle / "tables" / "runs.ndjson.gz", "wt", encoding="utf-8") as handle:
        handle.write("")
    return bundle
