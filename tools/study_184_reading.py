#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import conditions_reading as R  # noqa: E402
from tools import study_183_reading as B  # noqa: E402
from tools.study_181_reading import minutes  # noqa: E402

CONTRACT = "gsd-study-184-reading-1"
CRITERION = "graph_scale_dynamics/resources/readings/study_184_criterion.json"
CONFIRMED_SHARE = 0.90
READ_SHARE = B.READ_SHARE
OFFERED_FROM, OFFERED_TO = 24, 40
HELD_SHARE, EDGES_AT_LEAST = 0.50, 10
ZONING_HOURS, GAVE_UP_AT_MOST = 14.0, 2
BUSY_SHARE = 0.85
INTERRUPTED_SHARE = 0.05
SIDE_BY_SIDE = B.SIDE_BY_SIDE
PREDICTED = ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9")
SYSTEM = ("evidence", "system.json")


def _judge(holds, read: str) -> dict:
    return {"holds": holds, "read": read}


def cannot_of(focus: dict) -> dict:
    return dict(((focus.get("cannot_run") or {}).get("laws")) or {})


def p1(focus: dict) -> dict:
    check = focus.get("dex_check") or {}
    counts = check.get("counts") or {}
    if not check.get("done_utc"):
        return _judge(None, "the check is not done")
    laws, cannot = int(counts.get("laws") or len(check.get("laws") or {})), len(cannot_of(focus))
    confirmed, denied = int(counts.get("confirmed") or 0), int(counts.get("denied") or 0)
    unmatched = int(counts.get("unmatched") or 0)
    runnable = max(1, laws - cannot)
    holds = denied == 0 and confirmed / runnable >= CONFIRMED_SHARE
    return _judge(holds, f"{confirmed} of {laws - cannot} laws this folder can run confirmed chain by chain against the "
                         f"record ({confirmed / runnable:.0%}; {CONFIRMED_SHARE:.0%} predicted), {denied} denied (none "
                         f"predicted), {unmatched} with no chain to compare, {cannot} it cannot run")


def p2(focus: dict) -> dict:
    return B.p1(focus)


def p3(focus: dict) -> dict:
    groups = focus.get("dex_groups") or {}
    if not B.second_of(focus).get("done_utc"):
        return _judge(None, "the second size is not read yet")
    offered = int(groups.get("offered") or 0)
    return _judge(OFFERED_FROM <= offered <= OFFERED_TO,
                  f"{offered} zones offered once the second size is read ({OFFERED_FROM} to {OFFERED_TO} predicted); "
                  f"{(groups.get('parked') or {}).get('laws')} laws parked")


def p4(focus: dict) -> dict:
    edges = [edge for edge in B.edges_of(focus) if edge.get("held") is not None]
    read = [edge for edge in edges if not edge.get("unread")]
    if len(read) < EDGES_AT_LEAST:
        return _judge(None, f"{len(read)} edges read at 16,384 so far; judged from {EDGES_AT_LEAST}")
    held = sum(1 for edge in read if edge["held"])
    placed = [edge for edge in edges if not edge["held"] and (edge.get("at_confirm") or edge.get("unread"))]
    unplaced = sum(1 for edge in edges if not edge["held"]) - len(placed)
    return _judge(held / len(read) >= HELD_SHARE and unplaced == 0,
                  f"{held} of {len(read)} edges read at 16,384 hold where they were found, {held / len(read):.0%} "
                  f"({HELD_SHARE:.0%} predicted); of those that do not, {len(placed)} say where they are or that their "
                  f"reading was given up, {unplaced} say nothing")


def failed_out(focus: dict) -> int:
    return sum(1 for zone in focus.get("zones") or [] if str(zone.get("why") or "").startswith("its search failed "))


def p5(focus: dict, now) -> dict:
    began = B.second_of(focus).get("since_utc") or (focus.get("dex_check") or {}).get("done_utc")
    zoning = focus.get("zoning") or {}
    if not began:
        return _judge(None, "the check is not done")
    given, lost = B.gave_up(focus), failed_out(focus)
    left = int((zoning.get("zones") or {}).get("left") or 0)
    if zoning.get("done"):
        took = minutes(began, zoning.get("done_utc"))
        hours = None if took is None else round(took / 60.0, 1)
        holds = hours is not None and hours <= ZONING_HOURS and given <= GAVE_UP_AT_MOST and lost == 0
        return _judge(holds, f"the zoning says it is done {hours} hours after the second size's start ({ZONING_HOURS:g} "
                             f"predicted): {zoning.get('said')}; {given} searches gave a wait up ({GAVE_UP_AT_MOST} at "
                             f"most predicted), {lost} were given up for failing (none predicted)")
    waited = minutes(began, now)
    hours = None if waited is None else round(waited / 60.0, 1)
    late = hours is not None and hours > ZONING_HOURS
    return _judge(False if late else None, f"the zoning is not done {hours} hours after the second size's start "
                                           f"({ZONING_HOURS:g} predicted), {left} zones left: {zoning.get('said')}; "
                                           f"{given} waits given up, {lost} searches given up for failing")


def p6(focus: dict) -> dict:
    if "failing" not in focus:
        return _judge(None, "this bundle does not say whether the focus's step failed: it was written before 927")
    whole, before = focus.get("failing") or {}, focus.get("failed_before") or {}
    parts, ever = focus.get("parts_failing") or {}, focus.get("parts_failed") or {}
    times = int(whole.get("times") or 0) + int(before.get("times") or 0)
    now = [f"the whole step, {whole.get('error')} at {whole.get('where')}"] if whole else []
    now += [f"{part}, {entry.get('error')} at {entry.get('where')}" for part, entry in sorted(parts.items())]
    holds = not times and not int(ever.get("times") or 0)
    return _judge(holds, f"the focus's step failed {times} times as a whole and its parts {int(ever.get('times') or 0)} "
                         f"times (neither predicted)" + (f"; failing when the bundle was made: {'; '.join(now)}" if now
                                                         else "; nothing was failing when the bundle was made")
                         + (f"; the last part to fail: {ever.get('error')} at {ever.get('where')}"
                            if ever.get("error") and not now else ""))


def fleet_time(root: Path, study: dict) -> dict | None:
    campaigns = [c for c in study.get("campaigns") or [] if c.get("created_utc")]
    began = min((c["created_utc"] for c in campaigns), default=None)
    took = minutes(began, study.get("built_utc"))
    core = cut = 0.0
    slots, read = None, 0
    for campaign in campaigns:
        path = Path(root).joinpath(str(campaign.get("bundle") or ""), *SYSTEM)
        if not campaign.get("bundle") or not path.is_file():
            continue
        system = json.loads(path.read_text(encoding="utf-8"))
        compute = ((system.get("runtime_counts") or {}).get("compute")) or {}
        core += float(compute.get("core_seconds") or 0.0)
        cut += float(compute.get("unsuccessful_core_seconds") or 0.0)
        slots = slots or ((system.get("operational_bottleneck") or {}).get("evidence") or {}).get("total_slots")
        read += 1
    if not took or not slots or not read:
        return None
    hours = took / 60.0
    return {"hours": round(hours, 2), "slots": int(slots), "campaigns": read, "core_hours": round(core / 3600.0, 1),
            "interrupted_core_hours": round(cut / 3600.0, 1), "busy": core / 3600.0 / (hours * int(slots)),
            "interrupted": cut / core if core else 0.0}


def p7(focus: dict, time: dict | None) -> dict:
    if time is None:
        return _judge(None, "the bundle holds no campaign's compute to read the fleet's time from")
    said = (f"the fleet computed {time['core_hours']} core-hours in {time['hours']} hours on {time['slots']} workers, "
            f"{time['busy']:.0%} of their time ({BUSY_SHARE:.0%} or more predicted)")
    if not (focus.get("zoning") or {}).get("done"):
        return _judge(None, said + "; judged once the zoning is done")
    return _judge(time["busy"] >= BUSY_SHARE, said)


def p8(focus: dict, time: dict | None) -> dict:
    if time is None:
        return _judge(None, "the bundle holds no campaign's compute to read")
    said = (f"{time['interrupted_core_hours']} of {time['core_hours']} core-hours went to attempts that were "
            f"interrupted, {time['interrupted']:.1%} ({INTERRUPTED_SHARE:.0%} or less predicted)")
    if time["interrupted"] > INTERRUPTED_SHARE:
        return _judge(False, said)
    return _judge(True if (focus.get("zoning") or {}).get("done") else None, said)


def p9(focus: dict, study: dict) -> dict:
    return B.p6(focus, study)


def central_words(focus: dict) -> str:
    found = focus.get("universality") or {}
    classes = found.get("classes") or []
    shared = sum(1 for entry in classes if len(entry.get("term_sets") or []) > 1)
    return (f"{int(found.get('laws') or 0)} central laws in {len(classes)} universality classes, {shared} shared by "
            f"more than one term set")


def hits_words(focus: dict) -> str:
    hits = focus.get("hits") or []
    return f"{len(hits)} lucky hits listed, {sum(1 for hit in hits if hit.get('pushed_to'))} pushed one size deeper"


def read(root: Path) -> dict:
    root = Path(root)
    focus = R.focus_of(root)
    study = json.loads((root / "study.json").read_text(encoding="utf-8")) if (root / "study.json").is_file() else {}
    now = study.get("built_utc") or ((focus.get("zone_now") or {}).get("at"))
    time = fleet_time(root, study)
    return {"contract": CONTRACT, "study": str(focus.get("study")), "build": study.get("build_number"), "read_utc": now,
            "criterion": CRITERION, "fleet_time": time,
            "not_predicted": {"universality": central_words(focus), "lucky_hits": hits_words(focus),
                              "cannot_run": cannot_of(focus)},
            "predictions": {"P1": p1(focus), "P2": p2(focus), "P3": p3(focus), "P4": p4(focus), "P5": p5(focus, now),
                            "P6": p6(focus), "P7": p7(focus, time), "P8": p8(focus, time), "P9": p9(focus, study)}}


def verdict(found: dict) -> str:
    judged = [found["predictions"][name]["holds"] for name in PREDICTED]
    return "fails" if False in judged else "passes" if all(h is True for h in judged) else "is not judged yet"


def render(found: dict) -> str:
    said = {True: "holds", False: "fails", None: "not yet"}
    judged = [found["predictions"][name]["holds"] for name in PREDICTED]
    lines = [f"Study {found['study']} on build {found['build']} at {found['read_utc']}: by study 184's criterion it "
             f"{verdict(found)} ({sum(1 for h in judged if h is True)} of {len(PREDICTED)} hold, "
             f"{sum(1 for h in judged if h is False)} fail, {sum(1 for h in judged if h is None)} not yet)", ""]
    lines += [f"{name} {said[found['predictions'][name]['holds']]}: {found['predictions'][name]['read']}"
              for name in PREDICTED]
    beside = found.get("not_predicted") or {}
    lines += ["", "Not predicted, read beside them:", f"  the central laws: {beside.get('universality')}",
              f"  the lucky hits: {beside.get('lucky_hits')}"]
    lines += [f"  cannot run here: {law[:12]}, {why}" for law, why in sorted((beside.get("cannot_run") or {}).items())]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_184_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a bundle of study 184, unpacked or its .tar.zst")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    from tools.replay_bundle import study_root
    root = args.bundle if args.bundle.is_dir() else study_root(args.bundle)
    found = read(root)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(render(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
