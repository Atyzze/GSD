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


def test_the_reader_says_192_blind_until_its_upload_and_the_upload_read_in_at_once(tmp_path):
    from tools import study_192_reading as R
    bundle = _bundle(tmp_path, uploads=[{"at": "2026-12-10T10:00:00Z", "uploaded": "dex_191v4_x.tar.zst"}],
                     seeded=[{"bundle": "dex_191v4_x", "at": "2026-12-10T10:00:40Z", "selected": True, "laws": {}}],
                     seed_campaign_at="2026-12-10T10:00:40Z")
    found = R.read(bundle, whole=False)
    assert found["judged"] is True
    assert found["predictions"]["E1"]["holds"] is True, found["predictions"]["E1"]
    assert found["predictions"]["E2"]["holds"] is True and "40 s after its upload" in found["predictions"]["E2"]["read"]
    assert found["predictions"]["E4"]["holds"] is None and found["predictions"]["E7"]["holds"] is None


def test_a_dex_read_in_before_any_upload_fails_the_blind_start(tmp_path):
    from tools import study_192_reading as R
    bundle = _bundle(tmp_path, uploads=[], seeded=[{"bundle": "dex_191v4_x", "at": "2026-12-09T22:00:05Z",
                                                    "selected": True, "laws": {}}],
                     seed_campaign_at="2026-12-09T22:00:05Z")
    found = R.read(bundle, whole=False)
    assert found["predictions"]["E1"]["holds"] is False
    assert "1 of them never uploaded" in found["predictions"]["E1"]["read"]


def test_what_the_folder_found_by_itself_is_matched_to_the_dex_s_classes_by_their_eight_words(tmp_path, monkeypatch):
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.research import class_prediction as P
    from tools import study_192_reading as R
    dark = {name: "dark" for name in C.ORDER}
    kept = dict(dark, triangular="kept")
    classes = [{"name": "C4", "words": kept, "laws": 64}, {"name": "C9", "words": dict(dark, fcc="kept"), "laws": 26},
               {"name": "C1", "words": dict(dark, empty="a line"), "laws": 1}]
    bundle = _bundle(tmp_path, uploads=[{"at": "2026-12-10T12:00:00Z", "uploaded": "dex_191v4_x.tar.zst"}],
                     seeded=[], seed_campaign_at="2026-12-10T12:00:30Z")
    runs = [{"campaign_id": "1", "candidate_id": "a", "n": 4096, "finished_utc": "2026-12-10T01:00:00Z"},
            {"campaign_id": "2", "candidate_id": "b", "n": 4096, "finished_utc": "2026-12-10T13:00:00Z"},
            {"campaign_id": "5", "candidate_id": "c", "n": 4096, "finished_utc": "2026-12-10T02:00:00Z"}]
    with gzip.open(bundle / "tables" / "runs.ndjson.gz", "wt", encoding="utf-8") as handle:
        handle.write("".join(json.dumps(run) + "\n" for run in runs))
    monkeypatch.setattr(P, "words_of_bundle", lambda root, at_n=4096: ({("1", "a"): kept,
                                                                        ("2", "b"): dict(dark, fcc="kept"),
                                                                        ("5", "c"): dict(dark, empty="a line")}, {}))
    study = json.loads((bundle / "study.json").read_text())
    found = R.found_by_itself(bundle, study, classes, "2026-12-10T12:00:00Z")
    assert (found["found"], found["laws_found"], found["laws"], found["classes"]) == (1, 64, 91, 3), (
        "C9's law reached 4,096 after the upload, C1's in the dex's own campaign: neither found by itself")
    assert found["by_class"] == [{"class": "C4", "laws": 64, "since": "2026-12-10T01:00:00Z"}]
    assert round(found["hours"], 1) == 14.0
