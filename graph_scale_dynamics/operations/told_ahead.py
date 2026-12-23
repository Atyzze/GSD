from __future__ import annotations

import json
import math
import time
from datetime import datetime, timedelta, timezone

from graph_scale_dynamics.scheduling import fleet_engine

CONTRACT = "gsd-told-ahead-2"
FLAG = "told_ahead"
EVERY_SECONDS = 30.0
SETTLED_SECONDS = 120
AT_ONCE = 1000
LISTED = 20
UNLIKELY = -6.0
UTC = "%Y-%m-%dT%H:%M:%SZ"
_LAST: dict[int, float] = {}
ERRORS = (ArithmeticError, IndexError, KeyError, TypeError, ValueError)
OFF_BIN = 0.05
TRUSTED_AFTER, TRUSTED_AT_A_SIZE = 1000, 100
SAID = ("each run of one start is set beside what was told of it before it ran. The paper: a start it says cannot move must have accepted no move, and where "
        "it cannot say so the reason is counted; at a finite temperature the bound on the odds of any move over the run's own moves is read, and runs under "
        "one in a million are counted. The forecast, made from the runs that had ended when this one began: the length, too short where the run needed more; "
        "when its graph stops changing; the time; and where the run could have ended, wrong where its graph changed after")


def fresh() -> dict:
    from graph_scale_dynamics.research import frozen_paper
    return {"contract": CONTRACT, "paper": frozen_paper.CONTRACT, "to": "", "by_reason": {}, "wrong": [], "wrongs": 0,
            "unlikely": {"runs": 0, "moved": 0, "seconds": 0.0}, "prices": {}, "untold": {}, "sizes": {}, "ends": {}, "late": []}


def flag_of(repo) -> str:
    mine = fleet_engine.in_use(getattr(repo, "conn", None))
    return FLAG if mine == fleet_engine.FIRST_ENGINE else f"{FLAG}:{mine}"


def kept(repo) -> dict:
    getter = getattr(repo, "get_flag", None)
    try:
        found = json.loads(getter(flag_of(repo), "") or "{}") if callable(getter) else {}
    except (TypeError, ValueError):
        found = {}
    now = fresh()
    return found if isinstance(found, dict) and all(found.get(key) == now[key] for key in ("contract", "paper")) else now


def counted(held: dict, moved: bool, seconds: float) -> None:
    held["runs"] = held.get("runs", 0) + 1
    held["moved"] = held.get("moved", 0) + int(moved)
    held["seconds"] = round(held.get("seconds", 0.0) + seconds, 3)


def of_the_paper(found: dict, row: dict, spec: dict, readings: dict) -> None:
    from graph_scale_dynamics.research import frozen_paper as FP
    law, start, n, moves = str(row["candidate_id"]), str(row["start"]), int(row["n"]), int(row["moves"])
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


def of_the_end(found: dict, row: dict, told: dict, spec: dict) -> None:
    from graph_scale_dynamics.observability.course import agree
    from graph_scale_dynamics.research import run_forecast as RF
    n, looks = int(row["n"]), row.get("looks") or []
    asked = RF.end_told(told, spec)
    if asked is None or not looks:
        return
    held = found["ends"].setdefault(str(n), {"runs": 0, "short": 0, "wrong": 0, "spared_seconds": 0.0, "seconds": 0.0})
    held["runs"], held["seconds"] = held["runs"] + 1, round(held["seconds"] + float(row.get("seconds") or 0.0), 3)
    end = RF.end_of(looks, asked, n)
    if end is None or int(end["sweeps"]) >= RF.WORTH * int(looks[-1]["sweeps"]):
        return
    held["short"] += 1
    held["spared_seconds"] = round(held["spared_seconds"] + float(row.get("seconds") or 0.0) * (1.0 - int(end["sweeps"]) / int(looks[-1]["sweeps"])), 3)
    if not agree(end, looks[-1], n):
        held["wrong"] += 1
        found["late"] = (found["late"] + [{"law": str(row["candidate_id"]), "start": str(row["start"]), "n": n, "seed": row.get("seed"), "end": end, "last": looks[-1]}])[-LISTED:]


def trusted(found: dict, n: int) -> bool:
    ends = found.get("ends") or {}
    return (not any(held["wrong"] for held in ends.values()) and sum(held["short"] for held in ends.values()) >= TRUSTED_AFTER
            and (ends.get(str(int(n))) or {"short": 0})["short"] >= TRUSTED_AT_A_SIZE)


def of_the_forecast(found: dict, row: dict, before: list[dict], spec: dict) -> None:
    from graph_scale_dynamics.research import run_forecast as RF
    n = int(row["n"])
    told = RF.tell(before, n, found["prices"], float(row.get("least") or 0.0))
    if row.get("certified"):
        if told["reason"] != RF.TOLD:
            found["untold"][told["reason"]] = found["untold"].get(told["reason"], 0) + 1
        else:
            held = found["sizes"].setdefault(str(n), {"runs": 0, "short": 0, "settled": 0, "settled_late": 0, "told_seconds": 0.0, "ran_seconds": 0.0, "off": {}})
            held["runs"] += 1
            held["short"] += float(row["moves_a_node"]) > float(told["moves_a_node"]) * (1.0 + 1e-6)
            if told["settled"] and row.get("settled"):
                held["settled"] += 1
                held["settled_late"] += int(row["settled"]) > int(told["settled"])
            if row.get("seconds"):
                held["told_seconds"], held["ran_seconds"] = round(held["told_seconds"] + told["seconds"], 3), round(held["ran_seconds"] + float(row["seconds"]), 3)
                bin_ = str(int(abs(math.log2(told["seconds"] / float(row["seconds"]))) / OFF_BIN))
                held["off"][bin_] = held["off"].get(bin_, 0) + 1
    if row.get("certified"):
        of_the_end(found, row, told, spec)
    RF.learn(found["prices"], before, row)


def typical_off(off: dict[str, int], share: float = 0.5) -> float | None:
    left = share * sum(off.values())
    for bin_ in sorted(off, key=int):
        left -= off[bin_]
        if left <= 0:
            return round(2.0 ** ((int(bin_) + 0.5) * OFF_BIN), 2)
    return None


def compared(rows, spec_of, ended_of, found: dict | None = None) -> dict:
    from graph_scale_dynamics.research import run_forecast as RF
    found, readings = fresh() if found is None else found, {}
    for row in rows:
        spec = spec_of(str(row["candidate_id"])) if int(row.get("moves") or 0) else None
        if spec is None:
            continue
        of_the_paper(found, row, spec, readings)
        if row.get("certified") is not None:
            row = dict(row, least=RF.least((spec.get("dynamics") or {}).get("sweeps") or 1, row.get("multiplier") or 1))
            of_the_forecast(found, row, [run for run in ended_of(str(row["candidate_id"]), str(row["start"])) if run["at"] < str(row.get("began") or "")], spec)
    return dict(found, said=said_of(found), forecast_said=forecast_said(found), ends_said=ends_said(found))


def said_of(found: dict) -> str:
    from graph_scale_dynamics.research import frozen_paper as FP
    runs, seconds = (sum(held[key] for held in found["by_reason"].values()) for key in ("runs", "seconds"))
    if not runs:
        return "no run set beside the paper yet"
    proved = found["by_reason"].get(FP.CANNOT) or {"runs": 0, "moved": 0, "seconds": 0.0}
    rest = ", ".join(f"{held['runs']:,} {reason}" for reason, held in sorted(found["by_reason"].items(), key=lambda kv: -kv[1]["runs"]) if reason != FP.CANNOT)
    return (f"of {runs:,} runs the paper says {proved['runs']:,} cannot move, and {proved['moved'] or 'none'} of them did; "
            f"they took {proved['seconds'] / 3600:.1f} of {seconds / 3600:.1f} core hours; the rest: {rest or 'none'}")


def ends_said(found: dict) -> str:
    ends = found.get("ends") or {}
    runs, short, wrong = (sum(held[key] for held in ends.values()) for key in ("runs", "short", "wrong"))
    if not runs:
        return "no run at zero temperature has a settling told yet"
    spared, seconds = (sum(held[key] for held in ends.values()) / 3600 for key in ("spared_seconds", "seconds"))
    return (f"of {runs:,} runs at zero temperature whose settling was told, {short:,} could have ended sooner, sparing {spared:.1f} of {seconds:.1f} core hours; "
            f"the graph of {wrong or 'none'} of them changed after")


def forecast_said(found: dict) -> str:
    if not found["sizes"]:
        return "no run told ahead has ended yet"
    return "; ".join(f"N={int(n):,}: {held['runs']:,} runs told, {held['short'] or 'none'} needed longer, their time off by a factor of {typical_off(held['off']) or '?'} typically"
                     for n, held in sorted(found["sizes"].items(), key=lambda kv: int(kv[0])))


def run_of(row: dict) -> dict | None:
    from graph_scale_dynamics.observability.course import settled
    chain = next((each for each in json.loads(row["chains_json"]) if str(each.get("start")) == str(row["start"])), None)
    if chain is None:
        return None
    moves = int((chain.get("parts") or {}).get("moves") or 0)
    return {"candidate_id": str(row["candidate_id"]), "n": int(row["n"]), "seed": int(row["seed"]), "start": str(row["start"]), "at": str(row["at"]), "began": row["began"],
            "moves": moves, "moves_a_node": moves / int(row["n"]), "multiplier": int(row["sweeps_multiplier"]), "accepted_moves": chain.get("accepted_moves"), "certified": chain.get("certified"),
            "looks": chain.get("looks") or [], "settled": settled(chain.get("looks") or [], int(row["n"])), "seconds": chain.get("whole_seconds") or chain.get("seconds"), "edges": int((chain.get("final") or {}).get("edge_count") or 0)}


RUNS_SQL = ("SELECT s.candidate_id,s.n,s.seed,s.start,s.sweeps_multiplier,s.chains_json,s.created_utc AS at,(SELECT MAX(a.started_utc) FROM attempts a WHERE a.job_id=s.job_id) AS began "
            "FROM seed_chains s WHERE ")


def runs_where(repo, where: str, values: tuple) -> list[dict]:
    found = (run_of(row) for row in repo.conn.execute(RUNS_SQL + where + " ORDER BY s.created_utc,s.job_id", values).fetchall())
    spans, mine = fleet_engine.spans(repo.conn), fleet_engine.in_use(repo.conn)
    return [run if fleet_engine.at(spans, run["at"]) == mine else dict(run, seconds=None) for run in found if run is not None]


def rows_of(repo, since: str, to: str) -> tuple[list[dict], str]:
    last = repo.conn.execute("SELECT created_utc AS at FROM seed_chains WHERE created_utc>? AND created_utc<=? ORDER BY created_utc OFFSET ? LIMIT 1",
                             (since, to, AT_ONCE - 1)).fetchone()
    to = str(last["at"]) if last else to
    return runs_where(repo, "s.created_utc>? AND s.created_utc<=?", (since, to)), to


def ended_of_laws(repo, laws: set[str]) -> dict[tuple[str, str], list[dict]]:
    out: dict[tuple[str, str], list[dict]] = {}
    for run in runs_where(repo, f"s.candidate_id IN ({','.join('?' for _ in laws)})", tuple(sorted(laws))) if laws else []:
        out.setdefault((run["candidate_id"], run["start"]), []).append(run)
    return out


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
    laws = {row["candidate_id"] for row in rows}
    ended = ended_of_laws(repo, laws)
    found = dict(compared(rows, specs_of(repo, laws).get, lambda law, start: ended.get((law, start)) or [], found), to=to)
    repo.set_flag(flag_of(repo), json.dumps(found, sort_keys=True, separators=(",", ":")))
    return found


def of_law(spec: dict | None, n: int | None = None) -> dict[str, dict]:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.research import frozen_paper as FP
    if not spec:
        return {}
    return {name: {key: found[key] for key in ("reason", "why", "untouched")} for name in C.ORDER
            for found in [FP.reading(spec, name, int(n or FP.DEFAULT_N))]}


__all__ = ["CONTRACT", "ERRORS", "EVERY_SECONDS", "FLAG", "SAID", "TRUSTED_AFTER", "TRUSTED_AT_A_SIZE", "UNLIKELY", "compared", "ended_of_laws", "ends_said", "forecast_said", "fresh", "kept", "of_law", "rows_of", "run_of",
           "runs_where", "said_of", "specs_of", "tick", "trusted", "typical_off"]
