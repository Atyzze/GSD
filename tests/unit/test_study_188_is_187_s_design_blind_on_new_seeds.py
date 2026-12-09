from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import study_design as SD
from tools import study_188_reading as R

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_188_is_187_s_design_on_four_new_search_seeds_with_no_dex_at_its_start():
    design, base = SD.design_for(ROOT, "188"), SD.design_for(ROOT, "187")
    for other in SD.designed_studies(ROOT):
        if other != "188":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    assert len(set(design["search_seeds"])) == 4 and all(0 < seed < 2 ** 63 for seed in design["search_seeds"])
    for same in ("campaigns", "engine", "starts", "groups", "law_budget", "axes", "limits", "focus_plan",
                 "terms_left_out", "ladder", "focus", "finds", "starts_reading"):
        assert design[same] == base[same], same
    assert {key: value for key, value in design["dex"].items() if key != "label"} == (
        {key: value for key, value in base["dex"].items() if key != "label"}), "the dex's campaign waits for an import"
    assert [entry["kind"] for entry in design["campaigns"]] == ["blind"] * 4


def test_study_188_s_criterion_was_committed_on_its_design_and_names_its_reader():
    criterion = json.loads((READINGS / "study_188_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_188_design.json").read_bytes()).hexdigest()
    assert tuple(criterion["predictions"]) == R.PREDICTED and "tools/study_188_reading.py" in criterion["read_on"]
    assert criterion["committed_utc"] < "2026-12-07T05:10:00Z", "before any start of 188, the sandbox's included"
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    ids = [entry["id"] for entry in studies]
    assert ids[ids.index("188"):ids.index("188") + 3] == ["188", "189", "190"] and studies[ids.index("188")]["criterion"].endswith(
        "study_188_criterion.json")
    base = json.loads((ROOT / R.BASE).read_text(encoding="utf-8"))
    assert base["study"] == "187" and base["bundle"] == "study_187_2026-12-06T21-35-43Z"


def _census(regime: str, shares: dict[int, float]) -> dict:
    return {"by_regime_and_n": [{"regime": regime, "n": n, "sizes": 100, "certified": share}
                                for n, share in shares.items()]}


def test_each_prediction_holds_fails_or_waits_on_what_the_bundle_holds():
    study = {"campaigns": [{"campaign_id": "1", "study_design": {"kind": "blind"}},
                           {"campaign_id": "5", "study_design": {"kind": "focus"}}]}
    laws = [{"campaign_id": "1", "regime": "zero_temperature"}, {"campaign_id": "1", "regime": "equilibrium"},
            {"campaign_id": "5", "regime": "zero_temperature"}]
    drawn = R.draw(laws, R.blind_campaigns(study))
    assert drawn == {"laws": 2, "by_regime": {"equilibrium": 1, "zero_temperature": 1}, "zero_temperature_share": 0.5}
    assert R.p1(drawn)["holds"] is True and R.p1(R.draw([], ["1"]))["holds"] is None
    base = _census("equilibrium", {64: 0.444, 256: 0.414, 1024: 0.439})
    up = R.certified_against(_census("equilibrium", {64: 0.50, 256: 0.47, 1024: 0.49}), base, "equilibrium",
                             R.EQUILIBRIUM_SIZES, above=R.EQUILIBRIUM_ABOVE)
    flat = R.certified_against(_census("equilibrium", {64: 0.45, 256: 0.47}), base, "equilibrium",
                               R.EQUILIBRIUM_SIZES, above=R.EQUILIBRIUM_ABOVE)
    early = R.certified_against(_census("equilibrium", {64: 0.50}), base, "equilibrium", R.EQUILIBRIUM_SIZES,
                                above=R.EQUILIBRIUM_ABOVE)
    assert (up["holds"], flat["holds"], early["holds"]) == (True, False, None)
    assert "N=1,024: not read yet (187: 43.9%)" in early["read"]
    rows = [{"job_id": "a", "n": 1024, "along": [{"sweeps": 120}], "recorded_utc": "t", "seed_ended": "completed",
             "certified": True, "certified_under": "gsd-certified-3"},
            {"job_id": "a", "n": 1024, "along": None, "recorded_utc": "t", "seed_ended": "completed",
             "certified": True, "certified_under": "gsd-certified-3"},
            {"job_id": "b", "n": 1024, "along": None, "recorded_utc": None, "seed_ended": None, "certified": None,
             "certified_under": None}]
    assert R.p4(R.records(rows))["holds"] is False and R.p4(R.records(rows[:2]))["holds"] is True
    read = R.along(rows)
    assert read == {1024: {"runs": 2, "read_along": 1}}
    assert R.p5(read)["holds"] is None, "4,096 and 16,384 are not read yet"
    assert R.p5({n: {"runs": 10, "read_along": 3} for n in R.ALONG_SIZES})["holds"] is True
    assert R.p5({n: {"runs": 10, "read_along": 2} for n in R.ALONG_SIZES})["holds"] is False
    kept = [{"laws": 60, "projection_916": {"keeps bcc": 60}, "words": ["dark", "dark"]},
            {"laws": 40, "projection_916": {"keeps square; the rest a line": 40}, "words": ["a line", "dark"]}]
    assert R.p6(R.classes(kept))["holds"] is True
    assert R.p6(R.classes(kept + [{"laws": 2, "projection_916": {"x": 2}, "words": ["another", "dark"]}]))["holds"] is False
    assert R.p6(R.classes([]))["holds"] is None
