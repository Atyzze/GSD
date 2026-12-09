#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import study_188_reading as R  # noqa: E402
from tools import study_189_reading as R189  # noqa: E402

CONTRACT = "gsd-study-190-reading-1"
STUDY = "190"
CRITERION = "graph_scale_dynamics/resources/readings/study_190_criterion.json"
BASE = R.BASE
PREDICTED = ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10")
FROM_188 = ("P1", "P2", "P3", "P4", "P6")
RUNS = "tables/runs.ndjson.gz"
LOST_AT_MOST = 0.05
IDLE_HOURS = 1.0


def done_of(focus: dict | None) -> list[dict]:
    return [entry for entry in (focus or {}).get("done") or [] if isinstance(entry, dict)]


def knockouts_of(entry: dict) -> dict | None:
    return entry.get("knockouts") or (entry.get("search") or {}).get("knockouts")


def p7(runs: list[dict] | None, study: dict) -> dict:
    from graph_scale_dynamics.observability import fleet_order as F
    if runs is None:
        return R._judge(None, "no runs table: a bundle made before 1005")
    campaigns = study.get("campaigns") or []
    if campaigns and not any(str(c.get("status") or "active") == "active" for c in campaigns):
        return R._judge(None, "every campaign is paused")
    found = F.reading(runs, F.parts_of(campaigns), until=str(study.get("built_utc")), hours=IDLE_HOURS)
    idle = found.get("idle_minutes") or []
    return R._judge(not idle, f"{len(idle)} whole minute{'' if len(idle) == 1 else 's'} of the hour before the bundle "
                              f"({found.get('from')} to {found.get('to')}) with a run queued and none running"
                    + (f", the first at {idle[0]}" if idle else "")
                    + (f"; {found['idle_seconds']:.0f} s in all, each gap between two runs counted"
                       if found.get("idle_seconds") is not None else ""))


def p8(focus: dict | None) -> dict:
    mapped = [entry for entry in done_of(focus) if entry.get("stage") == "mapped" and entry.get("kind") == "frozen"]
    if focus is None:
        return R._judge(None, "no focus in this bundle")
    named = ", ".join(str(entry.get("label")) for entry in mapped[:6])
    return R._judge(not mapped, f"{len(mapped)} frozen law{'' if len(mapped) == 1 else 's'} mapped ring by ring of "
                                f"{len(done_of(focus))} the focus has ended" + (f": {named}" if mapped else ""))


def p9(focus: dict | None) -> dict:
    if focus is None:
        return R._judge(None, "no focus in this bundle")
    mapped = [entry for entry in done_of(focus) if entry.get("stage") == "mapped"]
    first = [entry for entry in mapped if knockouts_of(entry)]
    if not mapped:
        return R._judge(None, "no law mapped yet")
    return R._judge(len(first) == len(mapped), f"{len(first)} of {len(mapped)} laws mapped had every term switched "
                                               "off before their rings")


def p10(runs: list[dict] | None) -> dict:
    from graph_scale_dynamics.observability import fleet_order as F
    if runs is None:
        return R._judge(None, "no runs table: a bundle made before 1005")
    total = sum(float(row.get("wall_seconds") or 0.0) for row in runs)
    lost = sum(float(row.get("wall_seconds") or 0.0) for row in runs if str(row.get("error_class") or "") in F.GAVE)
    if not total:
        return R._judge(None, "no run has ended yet")
    return R._judge(lost / total <= LOST_AT_MOST,
                    f"{lost / 3600:,.2f} of {total / 3600:,.1f} core-hours in runs that gave their slot up "
                    f"({R._pct(lost / total)}, the bar {R._pct(LOST_AT_MOST)}), the most their preemption lost")


def read(path: Path, base: dict) -> dict:
    from graph_scale_dynamics.observability import fleet_order as F
    from graph_scale_dynamics.operations import dex as D
    found = R.fetch(path, more=(RUNS, "focus.json"))
    study = json.loads(found["study.json"])
    member = R189.fleet_member(study)
    if member:
        found.update(D.files(Path(path), (member,)))
    first = R.read(path, base, found)
    left = R189.left_live(R._rows(found["tables/laws.ndjson.gz"]), R._rows(found["tables/decisions.ndjson.gz"]),
                          str(study.get("built_utc")))
    runs = list(R._rows(found[RUNS])) if RUNS in found else None
    focus = json.loads(found["focus.json"]) if "focus.json" in found else None
    judged = {name: first["predictions"][name] for name in FROM_188} | {
        "P5": R189.p5(left), "P7": p7(runs, study), "P8": p8(focus), "P9": p9(focus), "P10": p10(runs)}
    ours = str(study.get("study_id")) == STUDY
    parts = F.parts_of(study.get("campaigns") or [])
    return {"contract": CONTRACT, "bundle": Path(path).name, "study": str(study.get("study_id")),
            "build_number": study.get("build_number"), "built_utc": study.get("built_utc"), "judged": ours,
            "said": None if ours else f"this bundle is study {study.get('study_id')}'s, not 190's: its numbers are "
                                      "read beside 187's and 189's and nothing is judged",
            "predictions": {name: judged[name] for name in PREDICTED},
            "reported": dict(first["reported"], left_live=left,
                             fleet=None if runs is None else F.reading(runs, parts, until=str(study.get("built_utc")),
                                                                       hours=IDLE_HOURS),
                             fleet_by_hour=None if runs is None else F.by_hour(runs, parts))}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_190_reading.py: see docs/TOOLS.md")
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
    fleet = found["reported"]["fleet"]
    if fleet:
        print(f"the fleet's last hour: {fleet['core_seconds']}; lost at most {fleet['lost_at_most_seconds']:,} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
