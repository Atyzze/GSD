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
from tools.study_181_reading import minutes  # noqa: E402
from tools.study_182_reading import blind_runs  # noqa: E402

CONTRACT = "gsd-study-183-reading-1"
CRITERION = "graph_scale_dynamics/resources/readings/study_183_criterion.json"
READ_SHARE = 0.90
OFFERED_FROM, OFFERED_TO = 12, 35
UNSETTLED_FROM, UNSETTLED_TO = 0.08, 0.35
HELD_SHARE, EDGES_AT_LEAST = 0.40, 10
ZONING_HOURS, GAVE_UP_AT_MOST = 14.0, 2
SIDE_BY_SIDE = 2
CENTRALS_AT_LEAST = 5
PREDICTED = ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8")


def _judge(holds, read: str) -> dict:
    return {"holds": holds, "read": read}


def second_of(focus: dict) -> dict:
    return (focus.get("dex_groups") or {}).get("second") or {}


def p1(focus: dict) -> dict:
    second = second_of(focus)
    if not second.get("wanted"):
        return _judge(None, "no law has been bought at the second size yet")
    wanted, read, waiting = int(second["wanted"]), int(second.get("read") or 0), int(second.get("waiting") or 0)
    said = (f"{read} of {wanted} laws not parked at 4,096 read at N={int(second.get('n') or 0):,} ({read / wanted:.0%}; "
            f"{READ_SHARE:.0%} predicted), {waiting} still waited for, {len(second.get('gave_up') or {})} given up")
    if waiting:
        return _judge(None, said)
    return _judge(read / wanted >= READ_SHARE, said)


def p2(focus: dict) -> dict:
    groups = focus.get("dex_groups") or {}
    second = second_of(focus)
    if not second.get("done_utc"):
        return _judge(None, "the second size is not read yet")
    offered, first = int(groups.get("offered") or 0), groups.get("offered_first")
    holds = OFFERED_FROM <= offered <= OFFERED_TO and (first is None or offered < int(first))
    return _judge(holds, f"{offered} zones offered once the second size is read ({OFFERED_FROM} to {OFFERED_TO} "
                         f"predicted), {first} by the words of 4,096 alone; "
                         f"{(groups.get('parked') or {}).get('laws')} laws parked")


def p3(focus: dict) -> dict:
    second = second_of(focus)
    read, moved = int(second.get("starts_read") or 0), int(second.get("starts_unsettled") or 0)
    if not second.get("done_utc") or not read:
        return _judge(None, "the second size is not read yet")
    share = moved / read
    return _judge(UNSETTLED_FROM <= share <= UNSETTLED_TO,
                  f"{moved} of {read} starts read at both sizes change their word, {share:.0%} "
                  f"({UNSETTLED_FROM:.0%} to {UNSETTLED_TO:.0%} predicted)")


def edges_of(focus: dict) -> list[dict]:
    return [edge for zone in focus.get("zones") or [] for edge in (zone.get("edges") or {}).values()]


def p4(focus: dict) -> dict:
    edges = [edge for edge in edges_of(focus) if edge.get("held") is not None]
    read = [edge for edge in edges if not edge.get("unread")]
    if len(read) < EDGES_AT_LEAST:
        return _judge(None, f"{len(read)} edges read at 16,384 so far; judged from {EDGES_AT_LEAST}")
    held = sum(1 for edge in read if edge["held"])
    placed = [edge for edge in edges if not edge["held"] and (edge.get("at_confirm") or edge.get("unread"))]
    unplaced = sum(1 for edge in edges if not edge["held"]) - len(placed)
    holds = held / len(read) >= HELD_SHARE and unplaced == 0
    return _judge(holds, f"{held} of {len(read)} edges read at 16,384 hold where they were found, {held / len(read):.0%} "
                         f"({HELD_SHARE:.0%} predicted); of those that do not, {len(placed)} say where they are or that "
                         f"their reading was given up, {unplaced} say nothing")


def gave_up(focus: dict) -> int:
    searches = [(entry or {}).get("search") for entry in [focus.get("current")] + list(focus.get("aside") or [])
                + list(focus.get("done") or [])]
    return sum(1 for search in searches if (search or {}).get("gave_up"))


def p5(focus: dict, now) -> dict:
    began = second_of(focus).get("since_utc") or (focus.get("dex_check") or {}).get("done_utc")
    zoning = focus.get("zoning") or {}
    if not began:
        return _judge(None, "the check is not done")
    given = gave_up(focus)
    if zoning.get("done"):
        took = minutes(began, zoning.get("done_utc"))
        hours = None if took is None else round(took / 60.0, 1)
        holds = hours is not None and hours <= ZONING_HOURS and given <= GAVE_UP_AT_MOST
        return _judge(holds, f"the zoning says it is done {hours} hours after the second size's start ({ZONING_HOURS:g} "
                             f"predicted): {zoning.get('said')}; {given} searches gave a wait up ({GAVE_UP_AT_MOST} at "
                             f"most predicted)")
    waited = minutes(began, now)
    hours = None if waited is None else round(waited / 60.0, 1)
    late = hours is not None and hours > ZONING_HOURS
    return _judge(False if late else None, f"the zoning is not done {hours} hours after the second size's start "
                                           f"({ZONING_HOURS:g} predicted): {zoning.get('said')}; {given} waits given up")


def p6(focus: dict, study: dict) -> dict:
    if not (focus.get("zoning") or {}).get("done"):
        return _judge(None, "the zoning is not done")
    blind = blind_runs(study)
    looked = int((focus.get("scouts") or {}).get("looked") or 0)
    most = int(focus.get("push_most") or 0)
    holds = bool(blind) and looked > 0 and most >= SIDE_BY_SIDE
    return _judge(holds, f"after the zones the blind draw has run {blind} graphs (more than none predicted), the scouts "
                         f"have looked at {looked} blind laws (more than none), and at most {most} laws were pushed at "
                         f"once ({SIDE_BY_SIDE} or more predicted)")


def p7(focus: dict) -> dict:
    found = focus.get("universality") or {}
    laws, classes = int(found.get("laws") or 0), found.get("classes") or []
    if laws < CENTRALS_AT_LEAST:
        return _judge(None, f"{laws} central laws read so far; judged from {CENTRALS_AT_LEAST}")
    shared = sum(1 for entry in classes if len(entry.get("term_sets") or []) > 1)
    return _judge(len(classes) < laws and shared >= 1,
                  f"{laws} central laws fall into {len(classes)} universality classes (fewer than the laws predicted), "
                  f"{shared} of them shared by more than one term set (one or more predicted)")


def p8(focus: dict) -> dict:
    hits = focus.get("hits") or []
    pushed = [hit for hit in hits if hit.get("pushed_to")]
    if not hits:
        done = (focus.get("zoning") or {}).get("done")
        return _judge(False if done else None, "no law whose empty or random start reads above a line is listed"
                                               + (", and the zoning is done" if done else " yet"))
    first = max(hits, key=lambda hit: int(hit.get("n") or 0))
    return _judge(bool(pushed), f"{len(hits)} lucky hits listed, {len(pushed)} pushed one size deeper; the deepest read: "
                                f"{first.get('label')} at N={int(first.get('n') or 0):,} ({first.get('by')})")


def read(root: Path) -> dict:
    root = Path(root)
    focus = R.focus_of(root)
    study = json.loads((root / "study.json").read_text(encoding="utf-8")) if (root / "study.json").is_file() else {}
    now = study.get("built_utc") or ((focus.get("zone_now") or {}).get("at"))
    return {"contract": CONTRACT, "study": str(focus.get("study")), "build": study.get("build_number"), "read_utc": now,
            "criterion": CRITERION,
            "predictions": {"P1": p1(focus), "P2": p2(focus), "P3": p3(focus), "P4": p4(focus), "P5": p5(focus, now),
                            "P6": p6(focus, study), "P7": p7(focus), "P8": p8(focus)}}


def verdict(found: dict) -> str:
    judged = [found["predictions"][name]["holds"] for name in PREDICTED]
    return "fails" if False in judged else "passes" if all(h is True for h in judged) else "is not judged yet"


def render(found: dict) -> str:
    said = {True: "holds", False: "fails", None: "not yet"}
    judged = [found["predictions"][name]["holds"] for name in PREDICTED]
    lines = [f"Study {found['study']} on build {found['build']} at {found['read_utc']}: by study 183's criterion it "
             f"{verdict(found)} ({sum(1 for h in judged if h is True)} of {len(PREDICTED)} hold, "
             f"{sum(1 for h in judged if h is False)} fail, {sum(1 for h in judged if h is None)} not yet)", ""]
    lines += [f"{name} {said[found['predictions'][name]['holds']]}: {found['predictions'][name]['read']}"
              for name in PREDICTED]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_183_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a bundle of study 183, unpacked or its .tar.zst")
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
