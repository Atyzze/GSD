from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import focus
from graph_scale_dynamics.operations import study_design as SD
from tools import study_185_reading as R

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_185_is_184_s_design_on_new_seeds_with_its_dex_verified_first():
    design, before = SD.design_for(ROOT, "185"), SD.design_for(ROOT, "184")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other not in ("185", "186"):
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    assert SD.design_for(ROOT, "186")["search_seeds"] == design["search_seeds"], "186, the proof run, draws 185's laws again"
    for same in ("ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits", "focus_plan",
                 "terms_left_out", "question"):
        assert design[same] == before[same], same
    assert "verified before it begins" in design["name"] and "one reading a zone" in design["name"]
    assert "taken as recorded" in design["decided"]["dex"] and "never an error" in design["decided"]["dex"]
    assert focus.plan_for(ROOT, "185")["search"] == focus.plan_for(ROOT, "184")["search"]
    criterion = json.loads((READINGS / "study_185_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_185_design.json").read_bytes()).hexdigest()
    assert tuple(criterion["predictions"]) == R.PREDICTED and "tools/study_185_reading.py" in criterion["read_on"]
    said = criterion["predictions"]
    assert "every zone of the dex this folder can run" in said["P1"] and f"at least {R.TO_THE_BIT_SHARE:.0%}" in said["P1"]
    assert said["P3"].startswith(f"{R.OFFERED_FROM} to {R.OFFERED_TO} zones are offered") and "23 in study 184" in said["P3"]
    kept = json.loads((READINGS / "study_184_criterion.json").read_text(encoding="utf-8"))["predictions"]
    assert all(said[name] == kept[name] for name in ("P2", "P4", "P5", "P6", "P7", "P8", "P9"))
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    entry = next(study for study in studies if study["id"] == "185")
    assert entry["criterion"].endswith("study_185_criterion.json") and "on build 931" in entry["notes"]


def _focus(**verified):
    zones = [{"number": n, "laws": [f"law{n}a", f"law{n}b"]} for n in range(1, 21)] + [{"number": 21, "laws": ["cant"]}]
    noted = {f"law{n}a": {"how": "to the bit", "at": "2026-12-03T10:30:00Z", "here": True} for n in range(1, 21)}
    noted.update(verified)
    return {"study": "185", "dex_check": {"done_utc": "2026-12-03T11:00:00Z", "laws": {}},
            "cannot_run": {"laws": {"cant": "operator 'ollivier_curvature' is not whitelisted"}},
            "register": {"mode": "as recorded", "verified": noted},
            "dex_groups": {"zones": zones, "offered": 23, "parked": {"laws": 200},
                           "second": {"done_utc": "2026-12-03T12:00:00Z", "since_utc": "2026-12-03T11:00:00Z"}}}


def test_p1_holds_only_when_every_zone_was_read_here_before_the_zoning_and_none_otherwise():
    held = R.p1(_focus())
    assert held["holds"] is True and "20 of 20 zones this folder can run" in held["read"] and "1 zones it cannot run" in held["read"]
    other = R.p1(_focus(law7a={"how": "otherwise", "at": "2026-12-03T10:40:00Z", "where": [{"start": "bcc", "what": "d_s"}]}))
    assert other["holds"] is False and "1 read otherwise" in other["read"] and "zone 7 (law7a)" in other["read"], (
        "a zone read otherwise fails the prediction and is named")
    missing = _focus()
    del missing["register"]["verified"]["law3a"]
    assert R.p1(missing)["holds"] is False and "19 of 20 zones" in R.p1(missing)["read"]
    late = R.p1(_focus(law5a={"how": "to the bit", "at": "2026-12-03T11:30:00Z"}))
    assert late["holds"] is False and "19 before the first zone was chosen" in late["read"]
    loose = _focus(**{f"law{n}a": {"how": "within the probes' tolerances", "at": "2026-12-03T10:30:00Z"} for n in (1, 2)})
    assert R.p1(loose)["holds"] is False and "18 to the bit (90%" in R.p1(loose)["read"]
    confirmed = _focus()
    del confirmed["register"]["verified"]["law4a"]
    confirmed["dex_check"]["laws"]["law4b"] = {"verdict": "confirmed", "at": "2026-12-03T10:10:00Z"}
    assert R.p1(confirmed)["holds"] is True, "a law of the zone confirmed by the check counts as its reading"
    assert R.p1(dict(_focus(), dex_check={"laws": {}}))["holds"] is None


def test_p3_is_read_against_184_s_23():
    assert R.p3(_focus())["holds"] is True and "23 in study 184" in R.p3(_focus())["read"]
    many = _focus()
    many["dex_groups"]["offered"] = 31
    assert R.p3(many)["holds"] is False
    early = _focus()
    early["dex_groups"]["second"] = {}
    assert R.p3(early)["holds"] is None


def test_the_reading_is_said_by_185_s_criterion_with_the_ticks_beside_it(tmp_path):
    found = dict(_focus(), ticks={"ever": {"times": 3, "tick": "the scouts", "error": "KeyError: 'x'", "where": "operations/scouts.py, tick, line 9"}})
    (tmp_path / "focus.json").write_text(json.dumps(found))
    (tmp_path / "study.json").write_text(json.dumps({"study_id": "185", "build_number": 931, "built_utc": "2026-12-03T22:00:00Z",
                                                     "campaigns": []}))
    read = R.read(tmp_path)
    assert read["contract"] == R.CONTRACT and read["predictions"]["P1"]["holds"] is True
    said = R.render(read)
    assert said.startswith("Study 185 on build 931 at 2026-12-03T22:00:00Z: by study 185's criterion")
    assert "the controller's other ticks failed 3 times, the last the scouts: KeyError: 'x' at operations/scouts.py" in said
