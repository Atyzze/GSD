from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _design() -> dict:
    return json.loads((READINGS / "study_191_design.json").read_text(encoding="utf-8"))


def test_191_is_190_s_blind_draw_on_new_laws_with_its_dexes_read_again_to_both_class_sizes():
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import study_design as SD
    design, before = _design(), json.loads((READINGS / "study_190_design.json").read_text(encoding="utf-8"))
    assert [c["kind"] for c in design["campaigns"]] == ["blind"] * 4 and design["law_budget"] == 2500
    assert not focus.draws_none(ROOT, "191"), "the merge study draws blind and builds its own dex"
    for same in ("axes", "starts", "engine", "limits", "starts_reading", "terms_left_out", "groups", "focus_plan",
                 "campaigns"):
        assert design[same] == before[same], same
    assert design["ladder"]["budgets"] == before["ladder"]["budgets"] and design["ladder"]["first_seed"] == 9
    earlier = {seed for path in READINGS.glob("study_*_design.json") if path.name != "study_191_design.json"
               for seed in json.loads(path.read_text(encoding="utf-8")).get("search_seeds") or []}
    assert len(set(design["search_seeds"])) == 4 and not set(design["search_seeds"]) & earlier, "new laws, drawn"
    entry = SD.dex_entry(design)
    assert entry["verified_first"] and entry["kind"] == "seed"
    assert SD.verify_level(design) == 16384, "a dex is read again to both sizes a class is read at"


def test_its_criterion_was_committed_on_its_design_and_keeps_the_heal_s_predictions():
    from graph_scale_dynamics.operations import heal
    criterion = json.loads((READINGS / "study_191_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_191_design.json").read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == {"M1", "M2", "M3", "M4", "M5", "M6"}
    assert "differs is 0" in criterion["predictions"]["M3"] and "zero-temperature" in criterion["predictions"]["M4"]
    assert "tools/study_191_reading.py" in criterion["read_on"]
    assert heal.VERDICTS == ("verified", "healed", "differs", "refused", "unread")


def test_the_reader_reads_a_bundle_of_another_study_without_judging_it(tmp_path):
    import gzip

    from tools import study_191_reading as R
    bundle = tmp_path / "study_190_2026-12-09T07-21-32Z"
    (bundle / "tables").mkdir(parents=True)
    (bundle / "study.json").write_text(json.dumps({"study_id": "190", "build_number": 1006,
                                                    "built_utc": "2026-12-09T07:21:32Z", "campaigns": []}))
    (bundle / "focus.json").write_text(json.dumps({"events": [{"at": "2026-12-09T07:00:00Z",
                                                               "uploaded": "dex_190_x.tar.zst"}],
                                                   "seeded": [{"bundle": "dex_190_x", "at": "2026-12-09T07:01:10Z",
                                                               "selected": True, "laws": {}}]}))
    with gzip.open(bundle / "tables" / "runs.ndjson.gz", "wt", encoding="utf-8") as handle:
        handle.write("")
    found = R.read(bundle)
    assert found["judged"] is False and found["said"].startswith("this bundle is study 190's")
    assert found["predictions"]["M1"]["holds"] is True and "70 s after its upload" in found["predictions"]["M1"]["read"]
    assert found["predictions"]["M2"]["holds"] is None and found["predictions"]["M5"]["holds"] is None


def test_an_upload_is_read_where_the_focus_keeps_it_after_its_last_200_events_have_moved_on():
    from tools import study_191_reading as R
    kept = {"uploads": [{"at": "2026-12-09T12:14:03Z", "uploaded": "dex_190_x.tar.zst"}],
            "events": [{"at": "2026-12-09T18:49:57Z", "law": "S191-C8-G2887"}] * 200,
            "seeded": [{"bundle": "dex_190_x", "at": "2026-12-09T12:14:04Z", "selected": True, "laws": {}}]}
    assert R.uploads_of(kept) == [{"name": "dex_190_x", "at": "2026-12-09T12:14:03Z"}]
    found = R.m1(kept)
    assert found["holds"] is True and "1 s after its upload" in found["read"]
    both = dict(kept, events=[{"at": "2026-12-09T12:14:03Z", "uploaded": "dex_190_x.tar.zst"}])
    assert len(R.uploads_of(both)) == 1, "an upload kept in both places is one upload"
