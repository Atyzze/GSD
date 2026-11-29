from __future__ import annotations

import gzip
import json
from pathlib import Path

from tools import study_181_reading as R


def _bundle(root: Path, *, timed: bool, decisions: int, moved: bool, ended: bool = True) -> Path:
    (root / "tables").mkdir(parents=True)
    step = lambda put, read, verdict, light: {
        "at": 0.1, "law": "s" * 64, "verdict": verdict, "light": {"alike": light, "why": ""},
        **({"put_utc": put, "read_utc": read} if timed else {})}
    lines = {"beta +": {"steps": {"1": step("2026-11-29T00:52:00Z", "2026-11-29T00:54:00Z", "alike", True),
                                  "2": step("2026-11-29T00:54:10Z", "2026-11-29T00:55:40Z", "other", True)}},
             "beta -": {"steps": {"1": step("2026-11-29T00:52:00Z", "2026-11-29T00:53:00Z", "alike", True)}}}
    zone = {"label": "S181-C6-G1", "centre": "c" * 64, "stage": "mapped", "members": ["a" * 64],
            "edges": {"beta +": {"lo_law": "l" * 64, "hi_law": "h" * 64, "held": True}},
            **({"pace": {"steps": {"read": 3, "median_seconds": 90.0, "longest_seconds": 120.0},
                         "edges": {"read": 1, "median_seconds": 300.0, "longest_seconds": 300.0}},
                "judges": {"steps": 3, "agree": 2}} if timed else {})}
    events = [{"at": "2026-11-29T00:51:00Z", "law": "S181-C6-G1", "search": "begun", "lines": 2},
              {"at": "2026-11-29T01:09:00Z", "law": "S181-C6-G1", "search": "edges found", "edges": 1}]
    if ended:
        events.append({"at": "2026-11-29T01:15:00Z", "law": "S181-C6-G1", "zone": "mapped"})
    zones = [{"number": n + 1, "laws": [f"{n:02d}" * 32] * size, "terms": [f"t{n % 30}"], "dynamics": "zero temperature"}
             for n, size in enumerate([51, 28, 11] + [1] * 97)]
    zones[0]["laws"] = ["c" * 64, "a" * 64] + zones[0]["laws"][2:]
    focus = {"study": "181", "began_utc": "2026-11-29T00:00:00Z", "campaigns": {"N": "5", "S": "6", "E": "10"},
             "dex_check": {"counts": {"confirmed": 230, "unmatched": 1, "owed": 0},
                           "laws": {"x" * 64: {"at": "2026-11-29T00:20:00Z", "score": 38},
                                    "y" * 64: {"at": "2026-11-29T00:50:00Z", "score": 1}}},
             "dex_groups": {"at": "2026-11-29T00:50:30Z", "laws": 230, "unread": [{"law": "u"}], "zones": zones,
                            "classes": [{}] * 92},
             "events": events, "zones": [zone] if ended else [],
             "current": {} if ended else {"label": "S181-C6-G1", "search": {"lines": lines, "edges": zone["edges"]}}}
    if ended and not timed:
        focus["current"] = {"label": "S181-C6-G1", "search": {"lines": lines}}
    (root / "focus.json").write_text(json.dumps(focus))
    (root / "study.json").write_text(json.dumps({"build_number": 910, "built_utc": "2026-11-29T01:40:00Z"}))
    with gzip.open(root / "tables" / "decisions.ndjson.gz", "wt", encoding="utf-8") as handle:
        for _ in range(decisions):
            handle.write(json.dumps({"campaign_id": "10"}) + "\n")
        handle.write(json.dumps({"campaign_id": "1"}) + "\n")
    with gzip.open(root / "tables" / "chains.ndjson.gz", "wt", encoding="utf-8") as handle:
        for seed in (0, 1, 2):
            handle.write(json.dumps({"campaign_id": "10", "candidate_id": "s" * 64, "chain": "empty", "n": 4096,
                                     "seed": seed, "ran": True}) + "\n")
            handle.write(json.dumps({"campaign_id": "6", "candidate_id": "c" * 64, "chain": "empty", "n": 4096,
                                     "seed": seed, "ran": True}) + "\n")
    with gzip.open(root / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        handle.write(json.dumps({"campaign_id": "5", "candidate_id": ("h" if moved else "z") * 64}) + "\n")
    return root


def test_a_bundle_of_911_is_read_directly_and_passes_where_the_loop_does_what_910_set_out_to(tmp_path):
    found = R.read(_bundle(tmp_path / "b", timed=True, decisions=0, moved=False))
    p = found["predictions"]
    assert [p[name]["holds"] for name in ("P1", "P2", "P3", "P4", "P5")] == [True, True, True, True, True]
    assert p["P1"]["read"].startswith("the check took 50.0 minutes") and "230 laws grouped and 1 with no reading" in p["P1"]["read"]
    assert "100 candidate zones" in p["P2"]["read"] and "92 classes" in p["P2"]["read"]
    assert p["P3"]["how"] == R.DIRECT and "a median of 1.5 minutes" in p["P3"]["read"]
    assert "steps were read in 18.0 minutes" in p["P4"]["read"] and "its edges 5.0 minutes after" in p["P4"]["read"], (
        "the edges' own longest wait where the zone keeps its pace")
    assert "0 decisions, 3 chains run and 0 of them more than once; 0 of 2 laws" in p["P5"]["read"]
    assert p["P6"]["holds"] is None and "agree on 2 of 3 steps; 1 zones mapped of 1 searches" in p["P6"]["read"]
    assert p["P6"]["searches"][0]["candidate_zone"] == 1 and p["P6"]["searches"][0]["alike_to_its_centre"] == 1
    assert found["beyond"]["best_first"] == {"top_score": 38, "its_laws": 1, "their_places": [1], "of": 2,
                                             "confirmed_minutes_in": 20.0}
    assert found["beyond"]["seeds_campaign"] == {"laws": 1, "seeds": {"4096": [0, 1, 2]}}
    text = R.render(found)
    assert text.startswith("Study 181 on build 910 at 2026-11-29T01:40:00Z: by study 181's criterion it passes (5 of 5 hold")


def test_a_bundle_of_910_keeps_no_time_on_a_step_so_its_pace_is_read_by_proxy(tmp_path):
    found = R.read(_bundle(tmp_path / "b", timed=False, decisions=0, moved=False))
    p3 = found["predictions"]["P3"]
    assert p3["how"] == R.PROXY and p3["holds"] is False, "18 minutes over a longest line of 2 steps: 9 minutes a step"
    assert "its longest line 2 steps one after another: about 9.0 minutes a step" in p3["read"]
    assert found["predictions"]["P4"]["read"].endswith("and its edges 6.0 minutes after (20 predicted)"), (
        "with no pace kept, from its edges found to its zone's end")
    assert found["predictions"]["P6"]["read"].startswith("the two judges agree on 2 of 3 steps"), (
        "from each step's light beside its verdict where the zone keeps no count")
    assert "P3 fails (read by proxy)" in R.render(found)


def test_the_old_loop_is_told_by_its_decisions_and_by_edge_laws_in_the_zone_campaign(tmp_path):
    found = R.read(_bundle(tmp_path / "b", timed=False, decisions=313, moved=True, ended=False))
    p = found["predictions"]
    assert p["P5"]["holds"] is False and "313 decisions" in p["P5"]["read"] and "1 of 2 laws either side" in p["P5"]["read"]
    assert p["P4"]["holds"] is False and "not read at the bundle's time, 31.0 minutes after the last step" in p["P4"]["read"]
    assert "by study 181's criterion it fails" in R.render(found)
    waiting = dict(json.loads((tmp_path / "b" / "focus.json").read_text()), events=[], zones=[], current={})
    (tmp_path / "b" / "focus.json").write_text(json.dumps(waiting))
    assert R.read(tmp_path / "b")["predictions"]["P4"] == {"holds": None, "read": "no search has begun", "how": R.DIRECT}
