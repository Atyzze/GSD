from __future__ import annotations

import json
import os
import time

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.operations.films import DONE, FAILED, RUNNING, STALE_SECONDS, SUBMITTED, _age, _alive, resident_bytes

CONTRACT = "gsd-limit-sweeps-1"
WORK_KIND, KEY, ENTRY = "limits", "limit_sweeps_share", "limits"
BYTES, TOLD_EVERY_SECONDS, LOOKED_EVERY_SECONDS, TYPICAL_RUNS = 384 * 1024 ** 2, 5.0, 60.0, 450
SAID = ("the limits of a law in every parameter are found by one worker in one go: every start run at N=1,024 with one parameter changed, stepped out until a start's word is another and "
        "halved (`research/limit_sweep.py`). The central law of every class goes first, then every other law with a class that is not archived, each once. No more than the design's share of "
        "the workers does this at a time, a seed pressed for goes before it, and a sweep that is stopped goes on from the words it has")


class Stopped(Exception):
    pass


_SEEN: dict[str, tuple[float, object]] = {}


def _kept_for(seconds: float, key: str, make):
    now, held = time.monotonic(), _SEEN.get(key)
    if held is None or now - held[0] >= seconds:
        held = _SEEN[key] = (now, make())
    return held[1]


def share_of(repo) -> float:
    return max((float(((row.get("spec") or {}).get("limits") or {}).get(KEY) or 0.0) for row in repo.all_campaigns() if row.get("status") == "active"), default=0.0)


def problems(limits: dict) -> list[str]:
    asked = limits.get(KEY)
    return [] if asked is None or (isinstance(asked, (int, float)) and not isinstance(asked, bool) and 0.0 < float(asked) <= 1.0) else [f"limits.{KEY} is a share of the workers, above 0 and at most 1"]


def attempt_id(law: str) -> str:
    return f"limits-{str(law)[:32]}"


def _rows(repo, status: str | None = None) -> list[dict]:
    more, values = ("", ()) if status is None else (" AND status=?", (status,))
    return [dict(row) for row in repo.conn.execute(f"SELECT * FROM auxiliary_attempts WHERE work_kind=?{more} ORDER BY started_utc, auxiliary_attempt_id", (WORK_KIND, *values)).fetchall()]


def _meta(row: dict) -> dict:
    return json.loads(row.get("metadata_json") or "{}")


def readings(repo) -> dict[str, dict]:
    from graph_scale_dynamics.research import limit_sweep as LS
    return {str(row["candidate_id"]): meta["reading"] for row in _rows(repo, DONE) if (meta := _meta(row)).get("made_as") == LS.CONTRACT and meta.get("reading")}


def reading_of(repo, law: str) -> dict | None:
    row = repo.conn.execute("SELECT metadata_json FROM auxiliary_attempts WHERE auxiliary_attempt_id=? AND status=?", (attempt_id(law), DONE)).fetchone()
    return None if row is None else _meta(dict(row)).get("reading")


def of_parts(parts: list[dict]) -> dict[str, dict]:
    from graph_scale_dynamics.research import limit_sweep as LS
    out = dict(LS.committed())
    for part in parts:
        laws = part.get("laws") or {}
        for entry in laws.values() if isinstance(laws, dict) else laws:
            if isinstance(entry.get(ENTRY), dict):
                out[str(entry["law"])] = entry[ENTRY]
    return out


def put(repo, dex: dict, parts: list[dict]) -> dict:
    found = {**of_parts(parts), **(readings(repo) if hasattr(repo, "conn") else {})}
    for entry in dex.get("laws") or []:
        if str(entry["law"]) in found:
            entry[ENTRY] = found[str(entry["law"])]
    return dex


def take_in(repo, dex: dict) -> int:
    from graph_scale_dynamics.research import limit_sweep as LS
    held, taken = {str(row["candidate_id"]) for row in _rows(repo) if row["status"] == DONE}, 0
    for entry in dex.get("laws") or []:
        law = str(entry["law"])
        if law in held or not isinstance(entry.get(ENTRY), dict):
            continue
        home = home_of(repo, law)
        if home is not None:
            taken += int(getattr(repo.conn.execute(
                "INSERT INTO auxiliary_attempts(auxiliary_attempt_id,campaign_id,candidate_id,work_kind,status,submitted_utc,finished_utc,metadata_json) VALUES(?,?,?,?,?,?,?,?) "
                "ON CONFLICT(auxiliary_attempt_id) DO UPDATE SET status=excluded.status,metadata_json=excluded.metadata_json,finished_utc=excluded.finished_utc "
                "WHERE auxiliary_attempts.status<>?", (attempt_id(law), home, law, WORK_KIND, DONE, utc_now(), utc_now(),
                                                       json.dumps({"contract": CONTRACT, "made_as": LS.CONTRACT, "reading": entry[ENTRY], "carried": True}), RUNNING)), "rowcount", 1))
    return taken


def home_of(repo, law: str) -> str | None:
    row = repo.conn.execute("SELECT campaign_id FROM candidates WHERE candidate_id=? ORDER BY campaign_id LIMIT 1", (str(law),)).fetchone()
    return None if row is None else str(row["campaign_id"])


def shown(repo, law: str, spec: dict | None) -> dict | None:
    from graph_scale_dynamics.research import class_limits, limit_sweep
    if not (spec or {}).get("terms"):
        return None
    ran = (reading_of(repo, law) if hasattr(repo, "conn") else None) or limit_sweep.committed().get(str(law))
    return dict(class_limits.page(spec), **({"run": ran, "run_rule": limit_sweep.RULE} if ran else {}))


def centres(repo) -> list[str]:
    from graph_scale_dynamics.classes import pages
    return [str(row["centre"]) for row in repo.conn.execute(f"SELECT body_json::jsonb->>'centre' AS centre FROM study_state WHERE key LIKE '{pages.PAGE}:%' ORDER BY key").fetchall() if row["centre"]]


def archived(repo) -> set[str]:
    from graph_scale_dynamics.operations import focus, retired
    return set(retired.here(focus.load(repo)))


def owed(repo) -> list[str]:
    from graph_scale_dynamics.classes import pages
    from graph_scale_dynamics.operations import names
    if repo.conn.execute("SELECT 1 FROM study_state WHERE key=?", (pages.LIST,)).fetchone() is None:
        return []
    kept = {str(row["candidate_id"]) for row in _rows(repo) if row["status"] in (DONE, FAILED, RUNNING)}
    first, apart = centres(repo), archived(repo)
    return [law for law in dict.fromkeys([*first, *sorted(law for law in names.law_numbers(repo) if law not in apart)]) if law not in kept]


def recover(repo, *, alive=_alive) -> int:
    given = 0
    for row in _rows(repo, RUNNING):
        quiet = _age((_meta(row).get("progress") or {}).get("at") or row["started_utc"])
        if alive(row["child_pid"]) and (quiet is None or quiet < STALE_SECONDS):
            continue
        given += int(getattr(repo.conn.execute("UPDATE auxiliary_attempts SET status=?,worker=NULL,child_pid=NULL WHERE auxiliary_attempt_id=? AND status=? AND worker IS NOT DISTINCT FROM ?",
                                               (SUBMITTED, row["auxiliary_attempt_id"], RUNNING, row["worker"])), "rowcount", 1))
    return given


def room(repo, share: float, slots: int) -> int:
    return max(1, int(share * slots)) - len(_rows(repo, RUNNING)) if share > 0 else 0


def claim(repo, owner: str, *, slots: int, build: int | None = None, alive=_alive) -> dict | None:
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.scheduling.memory import MEMORY_CLAIM_LOCK
    share = _kept_for(LOOKED_EVERY_SECONDS, "share", lambda: share_of(repo))
    if share <= 0 or not _kept_for(LOOKED_EVERY_SECONDS, "owed", lambda: owed(repo)) or room(repo, share, slots) <= 0 or pressed.waiting(repo):
        return None
    repo.acquire_blocking_lock(MEMORY_CLAIM_LOCK)
    try:
        recover(repo, alive=alive)
        if room(repo, share, slots) <= 0:
            return None
        for law in owed(repo):
            home = home_of(repo, law)
            if home is None:
                continue
            row = repo.conn.execute(
                "INSERT INTO auxiliary_attempts(auxiliary_attempt_id,campaign_id,candidate_id,work_kind,status,worker,child_pid,build_number,submitted_utc,started_utc,metadata_json) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(auxiliary_attempt_id) DO UPDATE SET status=excluded.status,worker=excluded.worker,child_pid=excluded.child_pid,"
                "build_number=excluded.build_number,started_utc=excluded.started_utc,finished_utc=NULL WHERE auxiliary_attempts.status=? RETURNING *",
                (attempt_id(law), home, law, WORK_KIND, RUNNING, str(owner), os.getpid(), build, utc_now(), utc_now(),
                 json.dumps({"contract": CONTRACT, "price": {"bytes": BYTES}}), SUBMITTED)).fetchone()
            if row is not None:
                _SEEN.pop("owed", None)
                return dict(row)
    finally:
        repo.release_service_lock(MEMORY_CLAIM_LOCK)
    return None


def _merged(repo, attempt: str, owner: str, more: dict, **columns) -> bool:
    sets = "".join(f",{key}=?" for key in columns)
    return bool(getattr(repo.conn.execute(
        f"UPDATE auxiliary_attempts SET metadata_json=(COALESCE(metadata_json,'{{}}')::jsonb || ?::jsonb)::text{sets} WHERE auxiliary_attempt_id=? AND worker=? AND status=?",
        (json.dumps(more, sort_keys=True), *columns.values(), attempt, str(owner), RUNNING)), "rowcount", 1))


def make(repo, owner: str, row: dict, *, stop_requested=lambda: False, run_simulation=None, heartbeat=None) -> dict:
    from graph_scale_dynamics.research import limit_sweep as LS
    from graph_scale_dynamics.scheduling import pressed
    attempt, law, meta = str(row["auxiliary_attempt_id"]), str(row["candidate_id"]), _meta(row)
    began, cpu, told = time.monotonic(), time.process_time(), [0.0]
    candidate = repo.candidate(law, str(row["campaign_id"])) or repo.candidate(law)
    if run_simulation is None:
        from graph_scale_dynamics.services.worker.engine_registry import resolve_engine
        run_simulation = resolve_engine(None)[1]

    def tell(sweep) -> None:
        now = time.monotonic()
        stopped = stop_requested() or (now - told[0] >= TOLD_EVERY_SECONDS and bool(pressed.waiting(repo, older_than=pressed.WAIT_SECONDS)))
        if stopped or now - told[0] >= TOLD_EVERY_SECONDS:
            told[0] = now
            _merged(repo, attempt, owner, {"words": sweep.words(), "numbers": LS.NUMBERS, "progress": {"phase": sweep.at, "done": sweep.runs, "of": TYPICAL_RUNS, "at": utc_now()}})
            if heartbeat is not None:
                heartbeat({"limits": attempt, "runs": sweep.runs})
        if stopped:
            raise Stopped(attempt)

    def ended(status: str, more: dict) -> dict:
        _merged(repo, attempt, owner, dict(more, progress=None, words=None, numbers=None), status=status, finished_utc=utc_now(),
                wall_seconds=round(float(row.get("wall_seconds") or 0.0) + time.monotonic() - began, 3), process_cpu_seconds=round(float(row.get("process_cpu_seconds") or 0.0) + time.process_time() - cpu, 3))
        return {"status": status, "attempt": attempt}

    try:
        if candidate is None:
            raise ValueError("the law is not in this folder")
        reading = LS.Sweep(candidate["spec"], LS.OnEngine(law, run_simulation), said=meta.get("words") if meta.get("numbers") == LS.NUMBERS else None, tell=tell).reading()
    except Stopped:
        _merged(repo, attempt, owner, {"progress": None}, status=SUBMITTED, wall_seconds=round(float(row.get("wall_seconds") or 0.0) + time.monotonic() - began, 3),
                process_cpu_seconds=round(float(row.get("process_cpu_seconds") or 0.0) + time.process_time() - cpu, 3))
        return {"status": SUBMITTED, "attempt": attempt}
    except Exception as exc:  # noqa: BLE001
        return ended(FAILED, {"error": f"{type(exc).__name__}: {exc}"[:500]})
    return ended(DONE, {"reading": reading, "made_as": LS.CONTRACT})


def one_if_owed(repo, owner: str, *, slots: int, stop_requested=lambda: False, build: int | None = None, heartbeat=None, run_simulation=None) -> dict | None:
    row = claim(repo, owner, slots=slots, build=build)
    return None if row is None else make(repo, owner, row, stop_requested=stop_requested, run_simulation=run_simulation, heartbeat=heartbeat)


def leases(conn) -> list[dict]:
    return [{"kind": "film", "id": str(row["auxiliary_attempt_id"]), "n": 0, "reserved_bytes": BYTES, "observed_bytes": None, "current_bytes": resident_bytes(row["child_pid"]),
             "started_utc": row["started_utc"]} for row in conn.execute(
                 "SELECT auxiliary_attempt_id, child_pid, started_utc FROM auxiliary_attempts WHERE work_kind=? AND status=?", (WORK_KIND, RUNNING)).fetchall()]


def making(repo) -> list[dict]:
    out = []
    for row in _rows(repo, RUNNING):
        progress = _meta(row).get("progress") or {}
        done = int(progress.get("done") or 0)
        out.append({"kind": WORK_KIND, "attempt": str(row["auxiliary_attempt_id"]), "status": RUNNING, "law": str(row["candidate_id"]), "campaign": str(row["campaign_id"]), "n": 1024,
                    "start": None, "seed": None, "worker": row.get("worker"), "started_utc": row["started_utc"], "phase": progress.get("phase"), "runs": done,
                    "share": min(0.99, done / TYPICAL_RUNS)})
    return out


def table_rows(repo):
    for row in _rows(repo):
        meta = _meta(row)
        yield {"law": str(row["candidate_id"]), "campaign_id": str(row["campaign_id"]), "status": str(row["status"]), "started_utc": row["started_utc"], "finished_utc": row["finished_utc"],
               "wall_seconds": row["wall_seconds"], "process_cpu_seconds": row["process_cpu_seconds"], "carried": bool(meta.get("carried")), "error": meta.get("error"), "reading": meta.get("reading")}


def standing(repo) -> dict:
    counts = {str(row["status"]): int(row["c"]) for row in repo.conn.execute("SELECT status, COUNT(*) AS c FROM auxiliary_attempts WHERE work_kind=? GROUP BY status", (WORK_KIND,)).fetchall()}
    spent = repo.conn.execute("SELECT COALESCE(SUM(wall_seconds),0) AS s, COUNT(*) AS c FROM auxiliary_attempts WHERE work_kind=? AND status=? AND wall_seconds IS NOT NULL", (WORK_KIND, DONE)).fetchone()
    left = len(owed(repo))
    typical = float(spent["s"]) / int(spent["c"]) if int(spent["c"]) else None
    return {"contract": CONTRACT, "share": share_of(repo), "done": counts.get(DONE, 0), "running": counts.get(RUNNING, 0), "failed": counts.get(FAILED, 0), "owed": left,
            "seconds_a_law": None if typical is None else round(typical, 1), "core_seconds_left": None if typical is None else round(typical * left, 1), "said": SAID}


__all__ = ["CONTRACT", "ENTRY", "KEY", "SAID", "WORK_KIND", "archived", "attempt_id", "centres", "claim", "leases", "make", "making", "of_parts", "one_if_owed", "owed", "problems", "put", "reading_of", "readings",
           "recover", "room", "share_of", "shown", "standing", "table_rows", "take_in"]
