#!/usr/bin/env python3
from __future__ import annotations

import argparse
import bisect
import collections
import gzip
import json
import math
import statistics
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CONTRACT = "gsd-study-193-reading-4"
STUDY = "193"
CRITERION = "graph_scale_dynamics/resources/readings/study_193_criterion.json"
DENSITY = "graph_scale_dynamics/resources/readings/study_192_density_criterion.json"
PREDICTED = ("R1", "R2", "R3", "R4", "R5", "R6", "R7")
FLOOR_FROM = 1024
RINGS, RINGS_N, RINGS_BUDGET, RINGS_SIZE, RINGS_DEGREE = "23b6e2e4", 65536, 15.0, 40.0, 2.0003
LEAD, LEAD_START, LEAD_N, SETTLING, NOT_SETTLING = "2d87fd91", "triangular", 1048576, 0.06, 0.12
FROZEN_WITHIN, FROZEN_AT_LEAST, SAME_WAY_AT_LEAST, LONGER = 2.0, 0.95, 0.60, 2.0
STEP_FROM, PAST, PROBES = 4096, 3.0, ("d_b", "d_s", "d_v", "d_w")
LOST_AT_MOST, PUSH_WAIT, QUEUE_WAIT = 0.05, 600.0, 7200.0
ENDS_BY_ITS_RULE = ("budget", "frozen")


def _judge(holds, read: str) -> dict:
    return {"holds": holds, "read": read}


def _pct(share: float) -> str:
    return f"{100.0 * share:.1f}%"


CHAIN_KEPT = ("candidate_id", "n", "chain", "seed", "moves", "ran", "ended_at_cap", "seed_ended", "final_edges",
              "final_mean_degree", "certified", "held_back", "campaign_id", "recorded_utc", "floor", "under_its_floor")
SPLIT = ("never passed", "later elsewhere", "later in its campaign", "missed")
SPLIT_WORDS = {"never passed": "never passed its certificate and ended at its ceiling, where the floor is not asked",
               "later elsewhere": "passed before the longer run of the smaller size was recorded, in another campaign",
               "later in its campaign": "passed before the longer run of the smaller size was recorded, in its own "
                                        "campaign",
               "missed": "passed after the longer run of the smaller size was recorded: the floor's own miss"}


def rows(root: Path, name: str, keep: tuple[str, ...] | None = None):
    path = Path(root) / "tables" / name
    if not path.is_file():
        return
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                row = json.loads(line)
                yield row if keep is None else {key: row.get(key) for key in keep}


def a_node(row: dict) -> float | None:
    return float(row["moves"]) / int(row["n"]) if row.get("ran") and row.get("moves") and row.get("n") else None


def r1(chains: list[dict]) -> dict:
    most: dict[tuple, dict[int, float]] = collections.defaultdict(dict)
    longest: dict[tuple, dict[int, dict]] = collections.defaultdict(dict)
    least: dict[tuple, dict[int, float]] = collections.defaultdict(dict)
    by_rule = 0
    for row in chains:
        moves, n = a_node(row), int(row.get("n") or 0)
        if moves is None or n < FLOOR_FROM or row.get("ended_at_cap"):
            continue
        key = (str(row["candidate_id"]), str(row["chain"]))
        if moves > most[key].get(n, 0.0):
            most[key][n], longest[key][n] = moves, row
        if str(row.get("seed_ended")) in ENDS_BY_ITS_RULE:
            by_rule += 1
            continue
        least[key][n] = min(moves, least[key].get(n, math.inf))
    under, steps = [], 0
    for key, sizes in least.items():
        for n, low in sizes.items():
            smaller = [value for size, value in most[key].items() if size < n]
            if not smaller:
                continue
            steps += 1
            if low < max(smaller):
                under.append({"law": key[0][:12], "start": key[1], "n": n, "moves_a_node": low, "floor": max(smaller)})
    if not steps:
        return _judge(None, "no law ran two sizes from 1,024 yet")
    said = (f"{len(under):,} of {steps:,} sizes of a law and start from 1,024 ran a chain fewer moves a node than a "
            f"smaller size of it ({by_rule:,} chains ended by their budget or frozen, as the floor allows, left out)")
    split = split_under(chains, most, longest)
    return dict(_judge(not under, said), under=sorted(under, key=lambda u: u["floor"] - u["moves_a_node"])[-10:],
                split=split, split_said=split_words(split))


def why_under(row: dict, floor_row: dict) -> str:
    if not row.get("certified"):
        return SPLIT[0]
    if str(floor_row.get("recorded_utc") or "") > str(row.get("recorded_utc") or ""):
        return SPLIT[2] if str(floor_row.get("campaign_id")) == str(row.get("campaign_id")) else SPLIT[1]
    return SPLIT[3]


def split_under(chains: list[dict], most: dict, longest: dict) -> dict:
    found = {why: 0 for why in SPLIT}
    for row in chains:
        moves, n = a_node(row), int(row.get("n") or 0)
        if moves is None or n < FLOOR_FROM or row.get("ended_at_cap") or str(row.get("seed_ended")) in ENDS_BY_ITS_RULE:
            continue
        key = (str(row["candidate_id"]), str(row["chain"]))
        smaller = {size: value for size, value in most.get(key, {}).items() if size < n}
        if not smaller or moves >= max(smaller.values()):
            continue
        floor_row = longest[key][max(smaller, key=smaller.get)]
        found[why_under(row, floor_row)] += 1
    return found


def split_words(split: dict) -> str:
    total = sum(split.values())
    if not total:
        return "no chain under its floor"
    return f"of the {total:,} chains under the floor: " + "; ".join(
        f"{count:,} {SPLIT_WORDS[why]}" for why, count in split.items() if count)


def r2(chains: list[dict]) -> dict:
    found = [row for row in chains if str(row.get("candidate_id", "")).startswith(RINGS) and int(row["n"]) == RINGS_N
             and row.get("ran") and row.get("final_edges") is not None]
    if not found:
        return _judge(None, f"law {RINGS} not run at N={RINGS_N:,} yet")
    extra = statistics.fmean(int(row["final_edges"]) - RINGS_N for row in found)
    degree = statistics.fmean(float(row["final_mean_degree"]) for row in found)
    moves = statistics.median(a_node(row) or 0.0 for row in found)
    said = (f"law {RINGS} at N={RINGS_N:,}, {len(found)} chains at {moves:,.0f} moves a node: {extra:.1f} extra edges a "
            f"chain, mean degree {degree:.4f}")
    if extra <= RINGS_BUDGET and degree <= RINGS_DEGREE:
        return _judge(True, said + ": the large-N reading was the budget")
    if extra >= RINGS_SIZE:
        return _judge(False, said + ": it is the size")
    return _judge(None, said + ": between the two bars, not judged")


def r3(chains: list[dict], before: dict | None) -> dict:
    if before is None:
        return _judge(None, "dex 192 is needed (--before)")
    from graph_scale_dynamics.observability import doubling as DB
    course, _along = DB.cells_of(before.get("chains") or [])
    now: dict[tuple, list[dict]] = collections.defaultdict(list)
    for row in chains:
        if DB.counted(row) and a_node(row) is not None:
            now[(str(row["candidate_id"]), int(row["n"]), str(row["chain"]))].append(row)
    frozen, same_way = [0, 0], [0, 0]
    for key, seeds in course.items():
        cell = DB.cell_reading(seeds)
        if cell is None or not (cell["count_unchanged"] or cell["same_way"]):
            continue
        longer = [row for row in now.get(key, []) if a_node(row) >= LONGER * cell["moves_a_node"]]
        if len(longer) < DB.SEEDS_LEAST:
            continue
        end = statistics.fmean(float(row["final_mean_degree"]) for row in longer)
        if cell["count_unchanged"]:
            frozen[1] += 1
            frozen[0] += int(abs(end - cell["end"]) <= FROZEN_WITHIN * cell["seeds_error"] + 1e-9)
        else:
            same_way[1] += 1
            same_way[0] += int((end - cell["end"]) * cell["moved"] > 0)
    if not frozen[1] and not same_way[1]:
        return _judge(None, "no cell of dex 192 run again here at twice its moves a node or more yet")
    a = frozen[0] / frozen[1] if frozen[1] else None
    b = same_way[0] / same_way[1] if same_way[1] else None
    said = (f"of dex 192's frozen cells run again at twice their moves or more, {frozen[0]:,} of {frozen[1]:,} end "
            f"within two of their seeds' errors (the bar {_pct(FROZEN_AT_LEAST)}); of those whose every seed moved the "
            f"same way, {same_way[0]:,} of {same_way[1]:,} end further that way (the bar {_pct(SAME_WAY_AT_LEAST)})")
    if a is None or b is None:
        return _judge(None, said + ": one part has no cell yet")
    return _judge(a >= FROZEN_AT_LEAST and b >= SAME_WAY_AT_LEAST, said)


def steps_of(chains: list[dict], readings: list[dict]) -> dict[tuple, dict]:
    moves: dict[tuple, list[float]] = collections.defaultdict(list)
    cap = set()
    for row in chains:
        if a_node(row) is None:
            continue
        key = (str(row["candidate_id"]), int(row["n"]), str(row["chain"]))
        if row.get("ended_at_cap"):
            cap.add(key)
        else:
            moves[key].append(a_node(row))
    read: dict[tuple, dict[int, tuple]] = collections.defaultdict(dict)
    for row in sorted(readings, key=lambda r: (int(r.get("campaign_id") or 0), str(r.get("candidate_id")))):
        for probe in PROBES:
            if row.get(probe) is not None and row.get(probe + "_se") is not None:
                read[(str(row["candidate_id"]), str(row["start"]), probe)].setdefault(
                    int(row["n"]), (float(row[probe]), float(row[probe + "_se"])))
    out = {}
    for (law, start, probe), by_n in read.items():
        sizes = sorted(by_n)
        for a, b in zip(sizes, sizes[1:], strict=False):
            if b < STEP_FROM or (law, a, start) in cap or (law, b, start) in cap:
                continue
            ma, mb = moves.get((law, a, start)), moves.get((law, b, start))
            if not ma or not mb:
                continue
            (va, sa), (vb, sb) = by_n[a], by_n[b]
            out[(law, start, probe, a, b)] = {"past": abs(vb - va) > PAST * math.hypot(sa, sb),
                                             "drop": statistics.median(mb) < statistics.median(ma)}
    return out


def r4(steps: dict, before_steps: dict | None) -> dict:
    if before_steps is None:
        return _judge(None, "192's bundle is needed (--before-bundle)")
    dropped = {key for key, step in before_steps.items() if step["drop"] and key[2] == "d_b"}
    matched = [step for key, step in before_steps.items() if not step["drop"] and key[2] == "d_b"]
    share_192 = sum(before_steps[key]["past"] for key in dropped) / len(dropped) if dropped else None
    share_matched = sum(step["past"] for step in matched) / len(matched) if matched else None
    again = [steps[key] for key in dropped if key in steps]
    if not again or share_192 is None or share_matched is None:
        return _judge(None, f"none of the {len(dropped):,} d_B steps 192 read across a budget drop read here yet")
    share = sum(step["past"] for step in again) / len(again)
    bar = min(share_192 / 2.0, 2.0 * share_matched)
    others = {probe: sum(s["past"] for k, s in steps.items() if k[2] == probe) for probe in PROBES[1:]}
    said = (f"of the d_B steps 192 read across a budget drop ({_pct(share_192)} of {len(dropped):,} past three errors; "
            f"its matched steps {_pct(share_matched)}), {len(again):,} read here: {_pct(share)} past three errors, "
            f"the bar {_pct(bar)}; steps past three errors here by probe: "
            + ", ".join(f"{probe} {count:,}" for probe, count in others.items()))
    return _judge(share <= bar, said)


def r5(readings: list[dict]) -> dict:
    found = {int(row["n"]): row for row in readings if str(row.get("candidate_id", "")).startswith(LEAD)
             and row.get("start") == LEAD_START and row.get("d_b") is not None}
    if LEAD_N not in found:
        return _judge(None, f"law {LEAD} not read at N={LEAD_N:,} on its {LEAD_START} start: judged only if pressed")
    below = max(n for n in found if n < LEAD_N)
    step = float(found[LEAD_N]["d_b"]) - float(found[below]["d_b"])
    said = f"law {LEAD}'s d_B from N={below:,} to {LEAD_N:,}: {step:+.3f}"
    if step < SETTLING:
        return _judge(True, said + ": settling")
    return _judge(False if step >= NOT_SETTLING else None, said + (": not settling" if step >= NOT_SETTLING
                                                                   else ": between the bars, not judged"))


def _t(value) -> float | None:
    try:
        return datetime.strptime(str(value)[:19], "%Y-%m-%dT%H:%M:%S").timestamp()
    except ValueError:
        return None


def tier_of(campaign: dict) -> int:
    design = campaign.get("study_design") or {}
    kind, group = design.get("kind"), str(design.get("group") or "")
    if kind == "seed":
        return 2
    if kind == "focus":
        return 1 if group in ("D", "P") else 0
    return 3


def r6(runs: list[dict] | None, study: dict) -> dict:
    from graph_scale_dynamics.observability import fleet_order as F
    if not runs:
        return _judge(None, "no runs table, or no run yet")
    total = sum(float(row.get("wall_seconds") or 0.0) for row in runs)
    lost = sum(float(row.get("wall_seconds") or 0.0) for row in runs if str(row.get("error_class") or "") in F.GAVE)
    tiers = {str(c["campaign_id"]): tier_of(c) for c in study.get("campaigns") or []}
    first: dict[str, dict] = {}
    queued: dict[str, dict] = {}
    until = None
    for row in runs:
        for key in ("created_utc", "started_utc", "finished_utc"):
            seen = _t(row.get(key))
            if seen is not None and (until is None or seen > until):
                until = seen
        began = _t(row.get("started_utc"))
        if began is not None and (row["job_id"] not in first or began < first[row["job_id"]]["began"]):
            first[row["job_id"]] = {"began": began, "made": _t(row.get("created_utc")),
                                    "tier": tiers.get(str(row.get("campaign_id")), 3)}
        elif began is None and str(row.get("status") or "") == "queued":
            queued[row["job_id"]] = {"made": _t(row.get("created_utc")), "tier": tiers.get(str(row.get("campaign_id")), 3)}
    by_tier: dict[int, list[float]] = collections.defaultdict(list)
    for job in first.values():
        by_tier[job["tier"]].append(job["began"])
    for times in by_tier.values():
        times.sort()
    never = [dict(job, began=until, never=True) for job_id, job in queued.items() if job_id not in first
             and until is not None and job["made"] is not None]

    def began_between(tier: int, since: float, until: float) -> bool:
        return any(bisect.bisect_right(times, since) < bisect.bisect_left(times, until)
                   for other, times in by_tier.items() if other > tier)
    push_waits, queue_waits = [], []
    for job in list(first.values()) + never:
        if job["made"] is None:
            continue
        later = began_between(job["tier"], job["made"], job["began"])
        waited = job["began"] - job["made"]
        if later and job["tier"] == 1 and waited > PUSH_WAIT:
            push_waits.append(job)
        if later and waited > QUEUE_WAIT:
            queue_waits.append(job)
    share = lost / total if total else 0.0

    def still(found: list[dict]) -> str:
        left = sum(1 for job in found if job.get("never"))
        return f" ({left:,} of them not begun at the bundle's last run)" if left else ""
    said = (f"{lost / 3600:,.2f} of {total / 3600:,.1f} core-hours in runs that gave their slot up ({_pct(share)}, the "
            f"bar {_pct(LOST_AT_MOST)}); {len(push_waits):,} pushed runs waited over ten minutes while a later tier "
            f"began{still(push_waits)}; {len(queue_waits):,} runs waited over two hours while a later tier began"
            f"{still(queue_waits)}")
    return _judge(share <= LOST_AT_MOST and not push_waits and not queue_waits, said)


def r7(root: Path, study: dict) -> dict:
    from tools import density_reading as DR
    from tools import study_192_reading as R192
    criterion = json.loads((ROOT / DENSITY).read_text(encoding="utf-8"))
    verdicts = DR.verdicts(DR.counted(DR.laws_of(root)), criterion)
    seventh, _gate = R192.e7(root, study)
    word = {"holds": True, "fails": False}
    held = [word.get(verdicts[name]["verdict"]) for name in ("D1", "D2")]
    said = "; ".join([f"{name} {verdicts[name]['verdict']}: {verdicts[name]['said']}" for name in ("D1", "D2")]
                     + [f"E7, scored and not judged ({'holds' if seventh['holds'] else 'misses' if seventh['holds'] is False else 'not read'}): {seventh['read']}"])
    return _judge(None if None in held else all(held), said)


def read(path: Path, *, before: Path | None = None, before_bundle: Path | None = None) -> dict:
    from graph_scale_dynamics.operations import dex as D
    from tools import study_192_reading as R192
    root = R192.bundle_folder(Path(path))
    study = json.loads((root / "study.json").read_text(encoding="utf-8"))
    chains, readings = list(rows(root, "chains.ndjson.gz", CHAIN_KEPT)), list(rows(root, "rung_readings.ndjson.gz"))
    runs = list(rows(root, "runs.ndjson.gz"))
    earlier = None
    if before_bundle is not None:
        other = R192.bundle_folder(Path(before_bundle))
        earlier = steps_of(list(rows(other, "chains.ndjson.gz", CHAIN_KEPT)), list(rows(other, "rung_readings.ndjson.gz")))
    judged = {"R1": r1(chains), "R2": r2(chains), "R3": r3(chains, D.read_in(before) if before else None),
              "R4": r4(steps_of(chains, readings), earlier), "R5": r5(readings), "R6": r6(runs, study),
              "R7": r7(root, study)}
    ours = str(study.get("study_id")) == STUDY
    return {"contract": CONTRACT, "bundle": Path(path).name, "study": str(study.get("study_id")),
            "build_number": study.get("build_number"), "built_utc": study.get("built_utc"), "judged": ours,
            "said": None if ours else f"this bundle is study {study.get('study_id')}'s, not 193's: read, not judged",
            "predictions": {name: judged[name] for name in PREDICTED}}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_193_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle, its .tar.zst or its folder")
    parser.add_argument("--before", help="dex 192 as read in (dex_192_2026-12-11T23-53-06Z), for R3")
    parser.add_argument("--before-bundle", help="192's bundle of 2026-12-11T23:40:06Z, for R4")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = read(Path(args.bundle), before=Path(args.before) if args.before else None,
                 before_bundle=Path(args.before_bundle) if args.before_bundle else None)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(f"{found['bundle']}: study {found['study']}, build {found['build_number']}, built {found['built_utc']}")
    if found["said"]:
        print(found["said"])
    for name in PREDICTED:
        verdict = found["predictions"][name]
        word = {True: "holds", False: "fails", None: "not yet"}[verdict["holds"]] if found["judged"] else "read"
        print(f"{name} {word}: {verdict['read']}")
        if verdict.get("split_said"):
            print(f"   {verdict['split_said']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
