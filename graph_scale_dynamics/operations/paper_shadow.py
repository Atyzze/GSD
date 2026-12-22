from __future__ import annotations

import json
import time
from datetime import datetime, timedelta, timezone

CONTRACT = "gsd-paper-shadow-2"
FLAG = "proofs_beside_the_runs"
EVERY_SECONDS = 30.0
SETTLED_SECONDS = 120
AT_ONCE = 4000
LISTED = 20
UNLIKELY = -6.0
UTC = "%Y-%m-%dT%H:%M:%SZ"
_LAST: dict[int, float] = {}
ERRORS = (ArithmeticError, IndexError, KeyError, TypeError, ValueError)
SAID = ("each run of one start is set beside what the paper says of that start before it runs: a start the paper says cannot move "
        "must have accepted no move. Where the paper cannot say it, the reason is counted. At a finite temperature nothing is certain: "
        "the bound on the odds that any move is taken over the run's own moves is read, and runs under one in a million are counted")


def fresh() -> dict:
    from graph_scale_dynamics.research import frozen_paper
    return {"contract": CONTRACT, "paper": frozen_paper.CONTRACT, "to": "", "by_reason": {}, "wrong": [], "wrongs": 0,
            "unlikely": {"runs": 0, "moved": 0, "seconds": 0.0}}


def kept(repo) -> dict:
    getter = getattr(repo, "get_flag", None)
    try:
        found = json.loads(getter(FLAG, "") or "{}") if callable(getter) else {}
    except (TypeError, ValueError):
        found = {}
    now = fresh()
    return found if isinstance(found, dict) and all(found.get(key) == now[key] for key in ("contract", "paper")) else now


def counted(held: dict, moved: bool, seconds: float) -> None:
    held["runs"] = held.get("runs", 0) + 1
    held["moved"] = held.get("moved", 0) + int(moved)
    held["seconds"] = round(held.get("seconds", 0.0) + seconds, 3)


def compared(rows, spec_of, found: dict | None = None) -> dict:
    from graph_scale_dynamics.research import frozen_paper as FP
    found = fresh() if found is None else found
    readings: dict[tuple, dict] = {}
    for row in rows:
        law, start, n, moves = str(row["candidate_id"]), str(row["start"]), int(row["n"]), int(row.get("moves") or 0)
        spec = spec_of(law) if moves else None
        if spec is None:
            continue
        said = readings.get((law, start, n)) or readings.setdefault((law, start, n), FP.reading(spec, start, n))
        moved, seconds = int(row.get("accepted_moves") or 0) > 0, float(row.get("seconds") or 0.0)
        counted(found["by_reason"].setdefault(said["reason"], {}), moved, seconds)
        bound = FP.odds(spec, start, n, moves) if said["reason"] == FP.HEAT else None
        if bound is not None and bound <= UNLIKELY:
            counted(found["unlikely"], moved, seconds)
        if moved and (said["reason"] == FP.CANNOT or bound is not None and bound <= UNLIKELY):
            found["wrongs"] += 1
            found["wrong"] = (found["wrong"] + [{"law": law, "start": start, "n": n, "seed": row.get("seed"), "accepted": int(row["accepted_moves"]),
                                                 "least": said["least"], "odds": bound}])[-LISTED:]
    return dict(found, said=said_of(found))


def said_of(found: dict) -> str:
    from graph_scale_dynamics.research import frozen_paper as FP
    runs, seconds = (sum(held[key] for held in found["by_reason"].values()) for key in ("runs", "seconds"))
    if not runs:
        return "no run set beside the paper yet"
    proved = found["by_reason"].get(FP.CANNOT) or {"runs": 0, "moved": 0, "seconds": 0.0}
    rest = ", ".join(f"{held['runs']:,} {reason}" for reason, held in sorted(found["by_reason"].items(), key=lambda kv: -kv[1]["runs"]) if reason != FP.CANNOT)
    return (f"of {runs:,} runs the paper says {proved['runs']:,} cannot move, and {proved['moved'] or 'none'} of them did; "
            f"they took {proved['seconds'] / 3600:.1f} of {seconds / 3600:.1f} core hours; the rest: {rest or 'none'}")


def rows_of(repo, since: str, to: str) -> tuple[list[dict], str]:
    last = repo.conn.execute("SELECT created_utc AS at FROM seed_chains WHERE created_utc>? AND created_utc<=? ORDER BY created_utc OFFSET ? LIMIT 1",
                             (since, to, AT_ONCE - 1)).fetchone()
    to = str(last["at"]) if last else to
    out = []
    for row in repo.conn.execute("SELECT candidate_id,n,seed,start,chains_json FROM seed_chains WHERE created_utc>? AND created_utc<=? "
                                 "ORDER BY created_utc,job_id", (since, to)).fetchall():
        chain = next((each for each in json.loads(row["chains_json"]) if str(each.get("start")) == str(row["start"])), None)
        if chain is not None:
            out.append({"candidate_id": row["candidate_id"], "n": row["n"], "seed": row["seed"], "start": row["start"], "seconds": chain.get("seconds"),
                        "moves": (chain.get("parts") or {}).get("moves"), "accepted_moves": chain.get("accepted_moves")})
    return out, to


def specs_of(repo, laws: set[str]) -> dict[str, dict]:
    rows = repo.conn.execute(f"SELECT candidate_id,spec_json FROM candidate_specs WHERE candidate_id IN ({','.join('?' for _ in laws)})",
                             tuple(sorted(laws))).fetchall() if laws else []
    return {str(row["candidate_id"]): json.loads(row["spec_json"]) for row in rows}


def tick(repo, *, now: datetime | None = None, force: bool = False) -> dict | None:
    clock = time.monotonic()
    if getattr(repo, "conn", None) is None or not force and clock - _LAST.get(id(repo), -1e18) < EVERY_SECONDS:
        return None
    _LAST[id(repo)] = clock
    found = kept(repo)
    until = (now or datetime.now(timezone.utc)) - timedelta(seconds=SETTLED_SECONDS)
    rows, to = rows_of(repo, found["to"], until.strftime(UTC))
    if not rows:
        return None
    found = dict(compared(rows, specs_of(repo, {str(row["candidate_id"]) for row in rows}).get, found), to=to)
    repo.set_flag(FLAG, json.dumps(found, sort_keys=True, separators=(",", ":")))
    return found


def of_law(spec: dict | None, n: int | None = None) -> dict[str, dict]:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.research import frozen_paper as FP
    if not spec:
        return {}
    return {name: {key: found[key] for key in ("reason", "why", "untouched")} for name in C.ORDER
            for found in [FP.reading(spec, name, int(n or FP.DEFAULT_N))]}


__all__ = ["CONTRACT", "ERRORS", "EVERY_SECONDS", "FLAG", "SAID", "UNLIKELY", "compared", "fresh", "kept", "of_law", "rows_of", "said_of", "specs_of", "tick"]
