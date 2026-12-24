from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

from graph_scale_dynamics.operations import run_times

CONTRACT = "gsd-eta-1"
TIMED_FROM = 15
GROWS_FROM = 1024
GROWTH = 1.1
UTC = "%Y-%m-%dT%H:%M:%SZ"
OF_LAWS, AHEAD, FROM_SHORT, WIDEST = 1.8, 1.6, 3.0, 4.0
WORDS = ("the seeds still to run at each size, each at the mean time a seed took here, its run and its probes' reading, once {timed} have run at that size, over the "
         "workers; a seed under way counts in that mean with the time it has run so far, one past the mean is told to go on as long again as it has gone, and no size ends before its longest seed does; a size not timed here yet is taken at its record's time and what a seed took here beyond its record at the last size timed, "
         "or at that size's time grown with N where that is more and it is N=1,024 or larger")


def timed(repo, campaign: str | None) -> dict[int, tuple[float, int]]:
    from graph_scale_dynamics.scheduling import fleet_engine
    if campaign is None:
        return {}
    same, spans = fleet_engine.same_sql(repo.conn, "a.started_utc")
    going: dict[int, float] = {}
    for run in run_times.running(repo, campaign=str(campaign)):
        going[run["n"]] = going.get(run["n"], 0.0) + run["seconds"]
    probed = {int(row["n"]): float(row["each"] or 0.0) for row in repo.conn.execute(
        "SELECT n, AVG(wall_seconds) AS each FROM analysis_queue WHERE campaign_id=? AND status='done' AND wall_seconds IS NOT NULL "
        "GROUP BY n", (str(campaign),)).fetchall()}
    return {int(row["n"]): ((float(row["spent"] or 0.0) + going.get(int(row["n"]), 0.0)) / int(row["seeds"]) + probed.get(int(row["n"]), 0.0), int(row["seeds"]))
            for row in repo.conn.execute(
        "SELECT j.n AS n, SUM(a.wall_seconds) AS spent, COUNT(DISTINCT (j.candidate_id, j.seed, j.replicate, j.start)) AS seeds FROM attempts a "
        "JOIN jobs j ON j.job_id=a.job_id WHERE j.campaign_id=? AND j.kind='simulate' AND j.status='done' "
        f"AND a.wall_seconds IS NOT NULL{same} GROUP BY j.n", (str(campaign), *spans)).fetchall() if int(row["seeds"] or 0)}


def of_record(recorded: dict[str, dict[str, float]]) -> dict[int, float]:
    held: dict[int, list[float]] = {}
    for sizes in recorded.values():
        for n, seconds in sizes.items():
            if float(seconds or 0.0) > 0.0:
                held.setdefault(int(n), []).append(float(seconds))
    return {n: sum(found) / len(found) for n, found in held.items()}


def each_by_size(sizes, here: dict[int, tuple[float, int]], record: dict[int, float]) -> tuple[dict[int, float], list[int]]:
    each: dict[int, float] = {}
    guessed, last = [], None
    for n in sorted(int(size) for size in sizes):
        mean, count = here.get(n) or (0.0, 0)
        if count >= TIMED_FROM:
            each[n], last = mean, n
            continue
        guessed.append(n)
        known = float(record.get(n) or 0.0)
        beyond = max(0.0, each[last] - float(record[last])) if last is not None and record.get(last) and known else 0.0
        grown = each[last] * (n / last) ** GROWTH if last is not None and (last >= GROWS_FROM or not known) else 0.0
        each[n] = max(grown, known + beyond, mean)
        if not each[n]:
            below = max((size for size, seconds in each.items() if seconds), default=None)
            each[n] = each[below] * (n / below) ** GROWTH if below else 0.0
    return each, guessed


def spread(n: int, timed_at, through: int, laws: int) -> float:
    below = [size for size in timed_at if size < int(n)]
    if int(n) in timed_at:
        by_law, apart = 1.0 / max(1, int(through)) + 1.0 / max(1, int(laws) - int(through)), 0.0
    else:
        by_law, apart = 2.0 / max(1, int(laws)), math.log(AHEAD if below and max(below) >= GROWS_FROM else FROM_SHORT)
    return round(min(WIDEST, math.exp(math.sqrt(apart ** 2 + by_law * OF_LAWS ** 2))), 3)


def going_left(repo, campaign: str | None, each: dict[int, float]) -> dict[int, list[float]]:
    out: dict[int, list[float]] = {}
    for run in run_times.running(repo, campaign=str(campaign)) if campaign is not None else []:
        if run["n"] in each:
            out.setdefault(run["n"], []).append(float(run_times.left_of(run["seconds"], each[run["n"]])))
    return out


def share_done(whole: dict[int, int], left: dict[int, int], record: dict[int, float]) -> float:
    weight, _guessed = each_by_size(whole, {}, record)
    weight = {n: seconds or float(n) for n, seconds in weight.items()} if any(weight.values()) else {n: float(n) ** GROWTH for n in whole}
    every = sum(whole[n] * weight[n] for n in whole)
    return round(1.0 - sum(left[n] * weight[n] for n in whole) / every, 4) if every else 0.0


def seeds_left(laws, sizes, seeds: int, cells: dict, ended: set[str]) -> dict[int, int]:
    return {int(n): sum(max(0, int(seeds) - min(int(seeds), int((cells.get((str(law), int(n))) or {}).get("done", 0))))
                        for law in laws if str(law) not in ended) for n in sizes}


def through(laws, sizes, seeds: int, cells: dict, ended: set[str]) -> dict[str, int]:
    return {str(int(n)): sum(1 for law in laws if str(law) in ended
                             or int((cells.get((str(law), int(n))) or {}).get("done", 0)) >= int(seeds)) for n in sizes}


def ended_laws(repo, campaign: str | None) -> set[str]:
    from graph_scale_dynamics.domain.model import TERMINAL_CANDIDATE_STATES
    if campaign is None:
        return set()
    marks = ",".join("?" for _ in TERMINAL_CANDIDATE_STATES)
    return {str(row["candidate_id"]) for row in repo.conn.execute(
        f"SELECT candidate_id FROM campaign_candidates WHERE campaign_id=? AND state IN ({marks})",
        (str(campaign), *sorted(TERMINAL_CANDIDATE_STATES))).fetchall()}


def laws_of(repo, campaign: str) -> list[str]:
    return [str(row["candidate_id"]) for row in repo.conn.execute(
        "SELECT candidate_id FROM campaign_candidates WHERE campaign_id=?", (str(campaign),)).fetchall()]


def workers_of(repo) -> int:
    import os

    from graph_scale_dynamics.scheduling import worker_count
    most = worker_count.most_of(repo.get_flag(worker_count.MOST_FLAG, ""), os.cpu_count() or 1)
    return worker_count.wanted(repo.get_flag(worker_count.FLAG, ""), most) or most


def at(seconds: float, now: datetime) -> str:
    return (now + timedelta(seconds=max(0.0, float(seconds)))).strftime(UTC)


def read(repo, *, home: str | None, laws, sizes, seeds: int, cells: dict, recorded: dict, listed=(), larger=(),
         now: datetime | None = None) -> dict:
    from graph_scale_dynamics.operations import dex_groups
    now = now or datetime.now(timezone.utc)
    here = timed(repo, home)
    every = [int(n) for n in [*sizes, *larger]]
    each, guessed = each_by_size(every, here, of_record(recorded))
    over = ended_laws(repo, home)
    left, passed = seeds_left(laws, every, seeds, cells, over), through(laws, every, seeds, cells, over)
    timed_at = {n for n, (_mean, seen) in here.items() if seen >= TIMED_FROM}
    apart = {str(n): spread(n, timed_at, passed[str(n)], len(laws)) for n in every}
    ahead = {"each": {str(n): round(each[n], 2) for n in every}, "left": {str(n): left[n] for n in every}, "through": passed,
             "spread": apart, "workers": workers_of(repo)}
    each, ours = ({n: found[n] for n in found if n in set(map(int, sizes))} for found in (each, left))
    guessed = [n for n in guessed if n in each]
    theirs: dict[int, int] = dict.fromkeys(ours, 0)
    count = 0
    for campaign in listed:
        named = laws_of(repo, campaign)
        count += len(named)
        for n, left in seeds_left(named, sizes, seeds, dex_groups._cells(repo, campaign),
                                  ended_laws(repo, campaign)).items():
            theirs[n] = theirs.get(n, 0) + left
    workers = ahead["workers"]
    going = going_left(repo, home, each)
    dex, rest = (sum(left * each[n] for n, left in part.items()) for part in (ours, theirs))
    dex += sum(sum(left) - min(len(left), ours.get(n, 0)) * each[n] for n, left in going.items())
    longest = max((max(left) for left in going.values()), default=0.0)
    known = any(each.values())
    whole = count * seeds * sum(each.values())
    return {"contract": CONTRACT, "workers": workers, "each": {str(n): round(seconds, 2) for n, seconds in each.items()},
            "guessed": guessed, "left": {str(n): left for n, left in ours.items()},
            "through": {str(n): passed[str(n)] for n in ours}, "spread": {str(n): apart[str(n)] for n in ours}, "ahead": ahead,
            "list_share": round(1.0 - rest / whole, 4) if whole else 0.0,
            "dex_share": share_done({n: len(list(laws)) * int(seeds) for n in ours}, ours, of_record(recorded)),
            "dex_seconds": round(dex, 1), "list_seconds": round(rest, 1),
            "longest_left_seconds": round(longest, 1),
            "dex_ends_utc": at(max(dex / workers, longest), now) if known and dex else None,
            "list_ends_utc": at(max((dex + rest) / workers, longest), now) if known and rest else None,
            "words": WORDS.format(timed=TIMED_FROM)}


__all__ = ["CONTRACT", "GROWTH", "TIMED_FROM", "WORDS", "at", "each_by_size", "ended_laws", "going_left", "laws_of", "of_record", "read",
           "seeds_left", "share_done", "spread", "through", "timed", "workers_of"]
