from __future__ import annotations

import json
from datetime import datetime, timezone

from graph_scale_dynamics.operations import eta

CONTRACT = "gsd-bottom-up-1"
FLAG = "dex_bottom_up"
IDLE_SECONDS = 120.0
COMPARE_SECONDS = 600.0
LATE, LATE_SECONDS = 1.5, 60.0
QUIET, QUIET_SECONDS = 3.0, 60.0
ADMIT_AT_ONCE = 200
RUNS, COMPARING, BETWEEN = "its runs", "its comparison with the dex", "its next size"
SAID = ("every law of the dex runs a size and is compared with its record before any of them starts the next; a worker "
        "with none of those runs to take runs the listed laws, then the dex's smallest size above the open one, and the "
        "blind draw only where the dex has nothing to give: one long run at the open size holds nothing else back")


def _clock(text: str | None) -> datetime | None:
    try:
        return datetime.strptime(str(text), eta.UTC).replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def since(text: str | None, now: datetime) -> float:
    at = _clock(text)
    return 0.0 if at is None else max(0.0, (now - at).total_seconds())


def held_at(n: int, laws, *, reached: dict[str, int], compared: dict[str, int], live: dict[str, int]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {RUNS: [], COMPARING: [], BETWEEN: []}
    for law in laws:
        if live.get(law, n + 1) <= n:
            out[RUNS].append(law)
        elif min(reached.get(law, 0), n) > compared.get(law, 0):
            out[COMPARING].append(law)
        elif reached.get(law, 0) < n and law not in live:
            out[BETWEEN].append(law)
    return out


def turn(before: dict | None, sizes, laws, *, reached: dict[str, int], compared: dict[str, int], live: dict[str, int],
         now: datetime) -> dict:
    before = before or {}
    said = now.strftime(eta.UTC)
    for n in sorted(int(size) for size in sizes):
        held = held_at(n, laws, reached=reached, compared=compared, live=live)
        if held[RUNS]:
            return {"n": n, "held": len(held[RUNS]), "by": RUNS, "waits_utc": None}
        waits = (before.get("waits_utc") if int(before.get("n") or 0) == n else None) or said
        for why, most in ((COMPARING, COMPARE_SECONDS), (BETWEEN, IDLE_SECONDS)):
            if held[why] and since(waits, now) < most:
                return {"n": n, "held": len(held[why]), "by": why, "waits_utc": waits}
    return {"n": max((int(size) for size in sizes), default=0), "held": 0, "by": None, "waits_utc": None}


def live_of(repo, campaign: str) -> dict[str, int]:
    from graph_scale_dynamics.domain.model import TERMINAL_CANDIDATE_STATES, CandidateState
    ended = sorted(TERMINAL_CANDIDATE_STATES)
    marks = ",".join("?" for _ in ended)
    out: dict[str, int] = {}
    for row in repo.conn.execute(
            "SELECT w.candidate_id, MIN(w.n) AS n FROM ("
            "SELECT candidate_id, n FROM jobs WHERE campaign_id=? AND kind='simulate' AND status IN ('queued','leased') "
            "UNION ALL SELECT candidate_id, n FROM analysis_queue WHERE campaign_id=? AND status IN ('queued','leased')) w "
            "JOIN campaign_candidates c ON c.campaign_id=? AND c.candidate_id=w.candidate_id "
            f"WHERE c.state NOT IN ({marks}) GROUP BY w.candidate_id",
            (str(campaign), str(campaign), str(campaign), *ended)).fetchall():
        out[str(row["candidate_id"])] = int(row["n"])
    for row in repo.conn.execute("SELECT candidate_id FROM campaign_candidates WHERE campaign_id=? AND state IN (?,?)",
                                 (str(campaign), CandidateState.PROPOSED.value, CandidateState.VALIDATING.value)).fetchall():
        out[str(row["candidate_id"])] = 0
    return out


def kept(repo) -> dict:
    getter = getattr(repo, "get_flag", None)
    try:
        found = json.loads((getter(FLAG, "") if callable(getter) else "") or "{}")
    except (TypeError, ValueError):
        return {}
    return found if isinstance(found, dict) and found.get("contract") == CONTRACT else {}


def admits(repo, campaign_id: str, most: int, active: int) -> int:
    found = kept(repo)
    return int(active) + ADMIT_AT_ONCE if found.get("n") and str(found.get("campaign")) == str(campaign_id) else int(most)


def expected(n: int, left: dict[int, int], each: dict[int, float], laws, recorded: dict, workers: int) -> float:
    slowest = max((float((recorded.get(law) or {}).get(str(n)) or 0.0) for law in laws), default=0.0)
    return round(max(left.get(n, 0) * each.get(n, 0.0) / max(1, workers), slowest), 1)


def _let_go(repo) -> None:
    from graph_scale_dynamics.scheduling import work_groups
    if repo.get_flag(FLAG, ""):
        repo.set_flag(FLAG, "")
        repo.set_flag(work_groups.VERIFYING_FLAG, "")


def keep(repo, *, now: datetime | None = None) -> dict | None:
    from graph_scale_dynamics.operations import by_hand, dex_check, dex_groups, dex_level, focus, study_seed
    from graph_scale_dynamics.scheduling import work_groups
    state = focus.load(repo)
    if not by_hand.kept(state) or not dex_check.records(state) or (state or {}).get(dex_check.ZONE):
        _let_go(repo)
        return None
    campaign = study_seed.campaign_of(state)
    laws = dex_check.to_judge(repo, state)
    sizes, _level, seeds = dex_check.counted_of(dex_level.spec_of(repo, campaign)) if campaign else ([], 0, 3)
    if not laws or not sizes:
        _let_go(repo)
        return None
    now = now or datetime.now(timezone.utc)
    before = kept(repo)
    before = before if str(before.get("campaign")) == str(campaign) else {}
    over = eta.ended_laws(repo, campaign)
    going = [law for law in laws if law not in over]
    so_far = ((state.get(dex_check.STATE) or {}).get(dex_check.SO_FAR)) or {}
    found = turn(before, sizes, going, reached=dex_check.reached_of(repo, campaign),
                 compared={law: int(entry.get("n") or 0) for law, entry in so_far.items()}, live=live_of(repo, str(campaign)), now=now)
    n, said = int(found["n"]), now.strftime(eta.UTC)
    held = {str(size): dict(entry) for size, entry in (before.get("sizes") or {}).items()}
    for size, entry in held.items():
        if int(size) < n and entry.get("began") and not entry.get("ended"):
            entry["ended"] = said
    if str(n) not in held:
        recorded = dex_check.seconds_recorded(repo)
        here = eta.timed(repo, campaign)
        each, guessed = eta.each_by_size(sizes, here, eta.of_record(recorded))
        known = n not in guessed or any(size >= eta.GROWS_FROM and count >= eta.TIMED_FROM for size, (_mean, count) in here.items())
        left = eta.seeds_left(going, sizes, seeds, dex_groups._cells(repo, campaign), over)
        held[str(n)] = {"began": said, "seeds": left.get(n, 0), "guessed": n in guessed,
                        "expected_seconds": expected(n, left, each, going, recorded, eta.workers_of(repo)) if known else None}
    held[str(n)].pop("ended", None)
    out = dict(found, contract=CONTRACT, campaign=str(campaign), sizes=held)
    if out != before:
        repo.set_flag(FLAG, json.dumps(out, sort_keys=True, separators=(",", ":")))
    if repo.get_flag(work_groups.VERIFYING_FLAG, "") != str(n):
        repo.set_flag(work_groups.VERIFYING_FLAG, str(n))
    return dict(out, opened=n if int(before.get("n") or 0) != n else None)


def late(began: str | None, expects: float, left: float, now: datetime) -> dict | None:
    takes = since(began, now) + float(left)
    if not began or not expects or takes <= LATE * float(expects) or takes - float(expects) < LATE_SECONDS:
        return None
    return {"takes_seconds": round(takes, 1), "expected_seconds": float(expects), "times": round(takes / float(expects), 1)}


def quiet(repo, each: dict[int, float], now: datetime) -> dict | None:
    leased = {int(row["n"]): int(row["c"]) for row in repo.conn.execute(
        "SELECT n, COUNT(*) AS c FROM jobs WHERE kind='simulate' AND status='leased' GROUP BY n").fetchall()}
    row = repo.conn.execute("SELECT MAX(updated_utc) AS at FROM jobs WHERE kind='simulate' AND status='done'").fetchone()
    last = None if row is None else row["at"]
    if last is None or repo.get_flag("paused", "0") == "1":
        return None
    usual = max((each.get(n, 0.0) for n in leased), default=0.0)
    waited = since(str(last)[:19] + "Z", now)
    if waited <= QUIET * usual + QUIET_SECONDS:
        return None
    return {"seconds": round(waited, 1), "usual_seconds": round(usual, 1), "running": sum(leased.values())}


def shown(repo, ends: dict | None, laws: int, *, now: datetime | None = None) -> dict | None:
    found = kept(repo)
    if not found.get("n") or not ends:
        return None
    now = now or datetime.now(timezone.utc)
    each = {int(n): float(seconds) for n, seconds in ends["each"].items()}
    workers, rows, whole = max(1, int(ends["workers"])), [], 0.0
    apart = ends.get("spread") or {}
    for n in sorted(each):
        entry = (found.get("sizes") or {}).get(str(n)) or {}
        left = int(ends["left"].get(str(n)) or 0) * each[n] / workers
        whole += left
        state = "done" if n < int(found["n"]) else "now" if n == int(found["n"]) else "ahead"
        rows.append({"n": n, "state": state, "laws": int((ends.get("through") or {}).get(str(n)) or 0), "of": int(laws),
                     "seeds_left": int(ends["left"].get(str(n)) or 0), "guessed": n in (ends.get("guessed") or []),
                     "took_seconds": round(since(entry["began"], _clock(entry["ended"]) or now), 1)
                     if state == "done" and entry.get("began") and entry.get("ended") else None,
                     "left_seconds": None if state == "done" else round(left, 1),
                     "between_seconds": None if state == "done" or str(n) not in apart
                     else [round(left / apart[str(n)], 1), round(left * apart[str(n)], 1)],
                     "ends_utc": None if state == "done" else eta.at(whole, now),
                     "expected_seconds": entry.get("expected_seconds"), "began": entry.get("began"),
                     "late": late(entry.get("began"), float(entry.get("expected_seconds") or 0.0), left, now) if state == "now" else None})
    return {"contract": CONTRACT, "n": int(found["n"]), "held": found.get("held"), "by": found.get("by"), "sizes": rows,
            "quiet": quiet(repo, each, now), "words": SAID}


__all__ = ["ADMIT_AT_ONCE", "BETWEEN", "COMPARING", "COMPARE_SECONDS", "CONTRACT", "FLAG", "IDLE_SECONDS", "LATE", "QUIET", "RUNS", "SAID",
           "admits", "expected", "held_at", "keep", "kept", "late", "live_of", "quiet", "shown", "since", "turn"]
