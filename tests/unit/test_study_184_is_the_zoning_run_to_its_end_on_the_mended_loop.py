from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import dex_check, focus
from graph_scale_dynamics.operations import study_design as SD
from tools import study_184_reading as R

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_184_is_183_s_design_on_new_seeds_and_takes_zones_only():
    design, before = SD.design_for(ROOT, "184"), SD.design_for(ROOT, "183")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other != "184":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    for same in ("ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits", "focus_plan",
                 "terms_left_out", "question"):
        assert design[same] == before[same], same
    assert "the zoning to its end by itself" in design["name"] and "cannot run" in design["name"]
    assert "every law is run again here" in design["decided"]["dex"], "what the older dex does not allow is said"
    assert "it takes nothing" in design["decided"]["focus"]
    plan = focus.plan_for(ROOT, "184")
    assert plan["search"] == focus.plan_for(ROOT, "183")["search"] and "after_zones" not in plan["search"]
    reading_in = {"study": "184", "dex_first": True, "plan": plan,
                  "seeded": [{"bundle": "dex_183", "selected": True, "laws": {"a": {}}}]}
    assert dex_check.zones_only(reading_in), "with its dex read in, this study's focus takes zones and nothing else"
    criterion = json.loads((READINGS / "study_184_criterion.json").read_text(encoding="utf-8"))
    raw = (READINGS / "study_184_design.json").read_bytes()
    assert criterion["design_sha256"] == hashlib.sha256(raw).hexdigest()
    assert tuple(criterion["predictions"]) == R.PREDICTED
    assert "a bundle's own files only" in criterion["read_on"] and "tools/study_184_reading.py" in criterion["read_on"]
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    listed = next(entry for entry in studies if entry["id"] == "184")
    assert listed["criterion"].endswith("study_184_criterion.json") and "on build 927" in listed["notes"]


def test_the_reader_s_bands_are_the_criterion_s():
    said = json.loads((READINGS / "study_184_criterion.json").read_text(encoding="utf-8"))["predictions"]
    assert "no law is denied" in said["P1"] and f"at least {R.CONFIRMED_SHARE:.0%} of the laws" in said["P1"]
    assert f"at least {R.READ_SHARE:.0%} are read at N=16,384" in said["P2"]
    assert said["P3"].startswith(f"{R.OFFERED_FROM} to {R.OFFERED_TO} zones are offered")
    assert f"at least {R.HELD_SHARE:.0%} of the edges" in said["P4"] and "judged from ten edges" in said["P4"]
    assert R.EDGES_AT_LEAST == 10 and f"within {R.ZONING_HOURS:g} hours" in said["P5"]
    assert f"at most {R.GAVE_UP_AT_MOST} searches gave a wait up" in said["P5"] and "given up for failing" in said["P5"]
    assert "never failed as a whole and no part of it failed" in said["P6"]
    assert f"at least {R.BUSY_SHARE:.0%} of its workers' time" in said["P7"]
    assert f"at most {R.INTERRUPTED_SHARE:.0%} of the study's core-hours" in said["P8"]
    assert f"at least {R.SIDE_BY_SIDE} laws were pushed side by side" in said["P9"]


def _focus_184():
    edge = {"held": True}
    moved = {"held": False, "at_confirm": {"n": 16384, "lo": 0.3, "hi": 0.4, "why": "it moved outward"}}
    return {"study": "184",
            "dex_check": {"done_utc": "2026-12-03T10:00:00Z", "laws": {str(k): {} for k in range(311)},
                          "counts": {"laws": 311, "confirmed": 310, "denied": 0, "unmatched": 1}},
            "cannot_run": {"of": 311, "laws": {"c9b022c38d40": "operator 'ollivier_curvature' is not whitelisted"}},
            "dex_groups": {"offered": 31, "parked": {"laws": 230},
                           "second": {"n": 16384, "wanted": 140, "read": 139, "waiting": 0, "gave_up": {"x": "why"},
                                      "since_utc": "2026-12-03T10:00:00Z", "done_utc": "2026-12-03T10:40:00Z",
                                      "starts_read": 900, "starts_unsettled": 80}},
            "zones": [{"edges": {str(k): dict(edge) for k in range(7)}}, {"edges": {str(k): dict(moved) for k in range(5)}}],
            "done": [{"search": {"gave_up": {"why": "not read"}}}, {"search": {}}],
            "zoning": {"done": True, "done_utc": "2026-12-03T19:30:00Z", "said": "the zoning is done",
                       "zones": {"left": 0}},
            "failing": None, "failed_before": None,
            "scouts": {"looked": 40}, "push_most": 2,
            "universality": {"laws": 24, "classes": [{"term_sets": ["a", "b"]}, {"term_sets": ["c"]}]},
            "hits": [{"label": "S184-Z3-G7", "n": 16384, "pushed_to": 65536}]}


def _bundle(tmp_path, core, cut, hours=10.0, slots=16):
    study = {"study_id": "184", "build_number": 927, "built_utc": "2026-12-03T22:00:00Z",
             "campaigns": [{"campaign_id": "1", "created_utc": "2026-12-03T12:00:00Z", "bundle": "campaign_1_reports",
                            "study_design": {"kind": "blind"}, "graphs": 480},
                           {"campaign_id": "11", "created_utc": "2026-12-03T12:00:05Z", "bundle": "campaign_11_reports"}]}
    for name, share in (("campaign_1_reports", 0.25), ("campaign_11_reports", 0.75)):
        folder = tmp_path / name / "evidence"
        folder.mkdir(parents=True)
        (folder / "system.json").write_text(json.dumps({
            "runtime_counts": {"compute": {"core_seconds": core * share * 3600.0,
                                           "unsuccessful_core_seconds": cut * share * 3600.0}},
            "operational_bottleneck": {"evidence": {"total_slots": slots}}}))
    return study


def test_the_reader_judges_each_prediction_from_the_bundle_s_own_files(tmp_path):
    found = _focus_184()
    study = _bundle(tmp_path, core=150.0, cut=3.0)
    time = R.fleet_time(tmp_path, study)
    assert time["hours"] == 10.0 and time["slots"] == 16 and time["core_hours"] == 150.0 and time["campaigns"] == 2
    assert round(time["busy"], 4) == 0.9375 and round(time["interrupted"], 3) == 0.02
    judged = {"P1": R.p1(found), "P2": R.p2(found), "P3": R.p3(found), "P4": R.p4(found),
              "P5": R.p5(found, "2026-12-03T22:00:00Z"), "P6": R.p6(found), "P7": R.p7(found, time),
              "P8": R.p8(found, time), "P9": R.p9(found, study)}
    assert all(entry["holds"] is True for entry in judged.values()), {k: v["read"] for k, v in judged.items() if not v["holds"]}
    assert "310 of 310 laws this folder can run confirmed" in judged["P1"]["read"] and "1 it cannot run" in judged["P1"]["read"]
    assert "7 of 12 edges" in judged["P4"]["read"] and "9.5 hours" in judged["P5"]["read"]
    assert "94% of their time" in judged["P7"]["read"] and "2.0%" in judged["P8"]["read"]
    denied = dict(found, dex_check=dict(found["dex_check"], counts={"laws": 311, "confirmed": 309, "denied": 1, "unmatched": 1}))
    assert R.p1(denied)["holds"] is False, "one chain that is not the chain 916 recorded: a build changed a reading"
    assert R.p1(dict(found, dex_check={"laws": {}}))["holds"] is None
    assert R.p3(dict(found, dex_groups=dict(found["dex_groups"], offered=52)))["holds"] is False
    silent = dict(found, zones=[{"edges": {str(k): {"held": False} for k in range(12)}}])
    assert R.p4(silent)["holds"] is False and "12 say nothing" in R.p4(silent)["read"]
    late = dict(found, zoning={"done": False, "said": "3 zones left", "zones": {"left": 3}})
    assert R.p5(late, "2026-12-04T02:00:00Z")["holds"] is False and "3 zones left" in R.p5(late, "2026-12-04T02:00:00Z")["read"]
    assert R.p5(late, "2026-12-03T12:00:00Z")["holds"] is None
    lost = dict(found, zones=found["zones"] + [{"why": "its search failed 1,440 times since 10:00: KeyError", "edges": {}}])
    assert R.p5(lost, "2026-12-03T22:00:00Z")["holds"] is False and "1 were given up for failing" in R.p5(lost, "x")["read"]
    assert R.p7(late, time)["holds"] is None and R.p9(late, study)["holds"] is None
    idle = R.fleet_time(tmp_path / "idle", _bundle(tmp_path / "idle", core=120.0, cut=1.0))
    assert R.p7(found, idle)["holds"] is False and "75% of their time" in R.p7(found, idle)["read"]
    cut = R.fleet_time(tmp_path / "cut", _bundle(tmp_path / "cut", core=200.1, cut=33.3, hours=15.34))
    assert R.p8(late, cut)["holds"] is False and "16.6%" in R.p8(late, cut)["read"], "as study 183 read: failing at once"
    assert R.p8(late, time)["holds"] is None and R.p7(found, None)["holds"] is None and R.p8(found, None)["holds"] is None
    assert R.fleet_time(tmp_path / "none", {"campaigns": []}) is None


def test_a_step_that_failed_and_passed_again_still_fails_the_prediction_and_an_older_bundle_cannot_say():
    found = _focus_184()
    assert R.p6(found)["holds"] is True and "nothing was failing" in R.p6(found)["read"]
    older = {k: v for k, v in found.items() if k not in ("failing", "failed_before")}
    assert R.p6(older)["holds"] is None and "written before 927" in R.p6(older)["read"]
    whole = {"times": 2931, "error": "TypeError: int()", "where": "operations/focus.py, verdict, line 269"}
    now = R.p6(dict(found, failing=whole))
    assert now["holds"] is False and "the whole step, TypeError: int() at operations/focus.py, verdict, line 269" in now["read"]
    assert R.p6(dict(found, failed_before=dict(whole, passed_utc="2026-12-03T13:00:00Z")))["holds"] is False
    part = {"times": 2, "error": "KeyError: 'central'", "where": "operations/zone_search.py, _central, line 810"}
    failing = R.p6(dict(found, parts_failing={"the search of S184-C8-G12": part}, parts_failed={"times": 2}))
    assert failing["holds"] is False and "the search of S184-C8-G12, KeyError: 'central' at operations/zone_search.py" in failing["read"]
    gone = R.p6(dict(found, parts_failed=dict(part, times=2)))
    assert gone["holds"] is False and "the last part to fail: KeyError: 'central' at operations/zone_search.py" in gone["read"]


def test_the_reading_is_said_in_one_line_and_what_is_not_predicted_beside_it(tmp_path):
    (tmp_path / "focus.json").write_text(json.dumps(_focus_184()))
    (tmp_path / "study.json").write_text(json.dumps(_bundle(tmp_path, core=150.0, cut=3.0)))
    found = R.read(tmp_path)
    assert R.verdict(found) == "passes" and found["fleet_time"]["slots"] == 16
    said = R.render(found)
    assert said.startswith("Study 184 on build 927 at 2026-12-03T22:00:00Z: by study 184's criterion it passes (9 of 9 hold")
    assert "the central laws: 24 central laws in 2 universality classes, 1 shared by more than one term set" in said
    assert "the lucky hits: 1 lucky hits listed, 1 pushed one size deeper" in said
    assert "cannot run here: c9b022c38d40, operator 'ollivier_curvature' is not whitelisted" in said
