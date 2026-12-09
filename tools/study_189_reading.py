#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.domain.model import RUNNING_CANDIDATE_STATES  # noqa: E402
from tools import study_188_reading as R  # noqa: E402

CONTRACT = "gsd-study-189-reading-1"
STUDY = "189"
CRITERION = "graph_scale_dynamics/resources/readings/study_189_criterion.json"
BASE = R.BASE
PREDICTED = ("P1", "P2", "P3", "P4", "P5", "P6", "P7")
FROM_188 = ("P1", "P2", "P3", "P4", "P6")
LEFT_AFTER_SECONDS = 600
RUNS = "tables/runs.ndjson.gz"
FLEET = "25-fleet-and-host.json"


def _before(utc: str, seconds: int) -> str:
    at = datetime.fromisoformat(str(utc).replace("Z", "+00:00"))
    return (at - timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")


def left_live(laws_rows, decision_rows, built_utc: str) -> list[dict]:
    live = {(str(row["campaign_id"]), str(row["candidate_id"])) for row in laws_rows
            if row.get("state") in RUNNING_CANDIDATE_STATES}
    latest: dict[tuple, dict] = {}
    for row in decision_rows:
        key = (str(row["campaign_id"]), str(row["candidate_id"]))
        if key in live and (key not in latest or str(row["decision_id"]) > str(latest[key]["decision_id"])):
            latest[key] = row
    before = _before(built_utc, LEFT_AFTER_SECONDS)
    return [{"campaign_id": key[0], "law": key[1][:12], "rule": row.get("rule"), "at_n": row.get("at_n"),
             "next_n": row.get("next_n"), "since": row.get("created_utc")} for key, row in sorted(latest.items())
            if row.get("action") == "run_next" and not int(row.get("jobs_created") or 0)
            and str(row.get("created_utc")) <= before]


def p5(left: list[dict]) -> dict:
    named = ", ".join(f"{e['law']} (campaign {e['campaign_id']}, {e['rule']} {e['at_n']} to {e['next_n']}, since "
                      f"{e['since']})" for e in left[:6])
    return R._judge(not left, f"{len(left):,} laws live whose last buy made no work {LEFT_AFTER_SECONDS // 60} minutes "
                    f"or more before the bundle" + (f": {named}" if left else ""))


def fleet_member(study: dict) -> str | None:
    folder = next((str(c["bundle"]) for c in study.get("campaigns") or [] if c.get("bundle")), None)
    return f"{folder}/{FLEET}" if folder else None


def fleet_now(report: dict | None, study: dict) -> dict | None:
    if report is None:
        return None
    rows = (report.get("body") or {}).get("live_compute_by_campaign") or []
    campaigns = study.get("campaigns") or []
    return {"queued": sum(int(row.get("queued") or 0) for row in rows),
            "leased": sum(int(row.get("leased") or 0) for row in rows),
            "paused": bool(campaigns) and not any(str(c.get("status") or "active") == "active" for c in campaigns),
            "at": report.get("generated_utc")}


def p7(found: dict | None) -> dict:
    if found is None:
        return R._judge(None, "no report of the fleet in this bundle")
    if found["paused"]:
        return R._judge(None, "every campaign is paused")
    if not found["queued"]:
        return R._judge(True, f"no run queued, {found['leased']:,} running at {found['at']}")
    return R._judge(found["leased"] > 0, f"{found['queued']:,} runs queued and {found['leased']:,} running at "
                                         f"{found['at']}")


def read(path: Path, base: dict) -> dict:
    found = R.fetch(path)
    study = json.loads(found["study.json"])
    member = fleet_member(study)
    from graph_scale_dynamics.operations import dex as D
    if member:
        found.update(D.files(Path(path), (member,)))
    first = R.read(path, base, found)
    left = left_live(R._rows(found["tables/laws.ndjson.gz"]), R._rows(found["tables/decisions.ndjson.gz"]),
                     str(study.get("built_utc")))
    fleet = fleet_now(json.loads(found[member]) if member and member in found else None, study)
    judged = {name: first["predictions"][name] for name in FROM_188} | {"P5": p5(left), "P7": p7(fleet)}
    runs = D.files(Path(path), (RUNS,)).get(RUNS)
    hour = None
    if runs:
        from graph_scale_dynamics.observability import fleet_order as F
        hour = F.reading(list(R._rows(runs)), F.parts_of(study.get("campaigns") or []),
                         until=str(study.get("built_utc")), hours=1.0)
    quiet = None
    if "tables/chains.ndjson.gz" in found:
        from graph_scale_dynamics.observability import fleet_order as F
        ends = {row.get("job_id"): row.get("recorded_utc") for row in R._rows(found["tables/chains.ndjson.gz"])
                if row.get("job_id")}
        quiet = F.quiet_stretches(ends.values())
    ours = str(study.get("study_id")) == STUDY
    return {"contract": CONTRACT, "bundle": Path(path).name, "study": str(study.get("study_id")),
            "build_number": study.get("build_number"), "built_utc": study.get("built_utc"), "judged": ours,
            "said": None if ours else f"this bundle is study {study.get('study_id')}'s, not 189's: its numbers are "
                                      "read beside 187's and nothing is judged",
            "predictions": {name: judged[name] for name in PREDICTED},
            "reported": dict(first["reported"], left_live=left, fleet=fleet, fleet_last_hour=hour, seeds_ending=quiet)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_189_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle, its .tar.zst or its folder")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    base = json.loads((ROOT / BASE).read_text(encoding="utf-8"))
    found = read(Path(args.bundle), base)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(f"{found['bundle']}: study {found['study']}, build {found['build_number']}, built {found['built_utc']}")
    if found["said"]:
        print(found["said"])
    for name in PREDICTED:
        verdict = found["predictions"][name]
        word = {True: "holds", False: "fails", None: "not yet"}[verdict["holds"]] if found["judged"] else "read"
        print(f"{name} {word}: {verdict['read']}")
    reported = found["reported"]
    print(f"reported: {reported['zones']} zones, {reported['classes']['classes']} classes of "
          f"{reported['classes']['laws']} laws; read along by size {reported['read_along']}")
    quiet = reported.get("seeds_ending")
    if quiet and quiet.get("longest"):
        print(f"seeds ending: {quiet['ends']:,} from {quiet['first']} to {quiet['last']}; the longest stretch with none "
              f"{quiet['longest']['minutes']} min ({quiet['longest']['from']} to {quiet['longest']['to']}), "
              f"{quiet['stretches']} of {quiet['minutes']:g} min or more (the chains' end times, read where a bundle "
              "has no runs table: P7 is read at the bundle's own instant, the fleet paused for its reports)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
