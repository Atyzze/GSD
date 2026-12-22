from __future__ import annotations

import bisect
import collections
import math
from datetime import datetime

FLOOR_FROM = 1024
LOST_AT_MOST, PUSH_WAIT, QUEUE_WAIT = 0.05, 600.0, 7200.0
ENDS_BY_ITS_RULE = ("budget", "frozen")


def _judge(holds, read: str) -> dict:
    return {"holds": holds, "read": read}


def _pct(share: float) -> str:
    return f"{100.0 * share:.1f}%"


SPLIT = ("never passed", "later elsewhere", "later in its campaign", "missed")
SPLIT_WORDS = {"never passed": "never passed its certificate and ended at its ceiling, where the floor is not asked",
               "later elsewhere": "passed before the longer run of the smaller size was recorded, in another campaign",
               "later in its campaign": "passed before the longer run of the smaller size was recorded, in its own "
                                        "campaign",
               "missed": "passed after the longer run of the smaller size was recorded: the floor's own miss"}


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
