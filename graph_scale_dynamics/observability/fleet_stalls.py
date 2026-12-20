from __future__ import annotations

import collections
import json
import os
import time
from pathlib import Path

CONTRACT = "gsd-fleet-stalls-3"
NAME = "fleet_stalls.jsonl"
FREE_AT_LEAST = 4
KEPT_LINES = 3000
SHOWN_LINES = 600
QUERY_HEAD = 200
BACKENDS = 24
DEFERRED_SECONDS = 60
RECENT_EVENTS = 2000
SLOT_SECONDS = 300
SAID = ("each moment the telemetry loop finds four slots or more standing free while seeds are queued: what the database "
        "is busy with (each busy backend's process, state, wait, how long its transaction and its query have run, the "
        "head of its query and who blocks it), the scheduler's split of the slots, any memory hold, each slot's last "
        "heartbeat and the claims deferred for memory in the minute before, by reason and size; from 1112 also why each "
        "waiting seed could not be taken, by the claim's own clauses in their order (the compute report's check, made "
        "fleet-wide), the fleet's mode and the campaigns the slots are offered, and what each slot last tried and why it "
        "took nothing; from 1116 the size the dex is open to, which leads its claims, and how many of the claimable seeds "
        "lie above it; read by tools/fleet_reading.py")

ACTIVITY_SQL = ("SELECT pid, COALESCE(NULLIF(application_name,''),'unlabeled') AS process, state, "
                "COALESCE(wait_event_type,'') AS wait_type, COALESCE(wait_event,'') AS wait_event, "
                "EXTRACT(EPOCH FROM (now()-xact_start)) AS in_transaction, EXTRACT(EPOCH FROM (now()-query_start)) AS in_query, "
                f"LEFT(query,{QUERY_HEAD}) AS query, pg_blocking_pids(pid) AS blocked_by "
                "FROM pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid() "
                "AND state IS NOT NULL AND state<>'idle' ORDER BY xact_start NULLS LAST LIMIT ?")


DEFERRED_SQL = ("SELECT payload_json FROM events WHERE event_id>(SELECT COALESCE(MAX(event_id),0) FROM events)-? "
                "AND topic='memory_admission_deferred' AND created_utc>=?")


def _before(seconds: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - seconds))


def path_of(var) -> Path:
    return Path(var) / NAME


def stalled(limit, in_flight: int, waiting: int) -> bool:
    return limit is not None and int(waiting) > 0 and int(limit) - int(in_flight) >= FREE_AT_LEAST


def _seconds(value):
    return None if value is None else round(float(value), 1)


def activity(conn) -> list[dict]:
    rows = conn.execute(ACTIVITY_SQL, (BACKENDS,)).fetchall()
    return [{"pid": int(row["pid"]), "process": str(row["process"]), "state": str(row["state"]),
             "wait": ":".join(part for part in (str(row["wait_type"]), str(row["wait_event"])) if part) or "running",
             "in_transaction": _seconds(row["in_transaction"]), "in_query": _seconds(row["in_query"]),
             "query": " ".join(str(row["query"] or "").split()), "blocked_by": [int(pid) for pid in row["blocked_by"] or []]}
            for row in rows]


def waiting_seeds(conn) -> int:
    return int(conn.execute("SELECT COUNT(*) AS c FROM jobs WHERE kind='simulate' AND status='queued'").fetchone()["c"])


def scheduler(conn) -> dict | None:
    row = conn.execute("SELECT * FROM scheduler_state WHERE singleton=TRUE").fetchone()
    if row is None:
        return None
    held = dict(row)
    return {key: held.get(key) for key in ("paused", "total_slots", "simulation_slots", "analysis_slots", "queued_simulations",
                                           "blocked_simulations", "leased_simulations", "analysis_backlog", "updated_utc")
            if key in held}


def slots(conn) -> list[dict]:
    rows = conn.execute("SELECT service, sampled_utc, detail_json FROM service_heartbeats WHERE service LIKE 'executor-%' "
                        "AND sampled_utc>=? ORDER BY service", (_before(SLOT_SECONDS),)).fetchall()
    out = []
    for row in rows:
        try:
            detail = json.loads(row["detail_json"] or "{}")
        except ValueError:
            detail = {}
        out.append({"slot": detail.get("slot"), "role": detail.get("role"), "worked": detail.get("worked"),
                    "tried": detail.get("tried"), "at": str(row["sampled_utc"])})
    return out


def deferred(conn) -> dict:
    found = collections.Counter()
    for row in conn.execute(DEFERRED_SQL, (RECENT_EVENTS, _before(DEFERRED_SECONDS))).fetchall():
        try:
            payload = json.loads(row["payload_json"] or "{}")
        except ValueError:
            payload = {}
        found[f"{payload.get('refusal') or 'unrecorded'} at N={payload.get('n')}"] += 1
    return dict(sorted(found.items()))


def waiting_by_reason(repo) -> dict | None:
    reader = getattr(repo, "queued_simulation_claimability", None)
    if not callable(reader):
        return None
    out: dict[str, dict] = {}
    for entry in reader(None):
        bucket = out.setdefault(str(entry["reason"]), {"count": 0, "by_n": {}})
        bucket["count"] += int(entry["count"])
        bucket["by_n"][str(entry["n"])] = bucket["by_n"].get(str(entry["n"]), 0) + int(entry["count"])
    return {reason: {"count": bucket["count"], "by_n": dict(sorted(bucket["by_n"].items(), key=lambda kv: int(kv[0])))}
            for reason, bucket in sorted(out.items())}


def offered(repo) -> dict | None:
    from graph_scale_dynamics.operations import modes
    from graph_scale_dynamics.scheduling import work_groups
    reader = getattr(repo, "worker_allocation", None)
    if not callable(reader):
        return None
    found = modes.here(repo)
    return {"mode": None if found is None else modes.NAMES[found["mode"]],
            "dex_open_to": work_groups.verifying(repo),
            "mode_campaigns": None if found is None else [str(c) for c in found.get("campaigns") or []],
            "campaigns": [{"campaign": str(row["campaign_id"]), "workers_target": row.get("workers_target"),
                           "group": row.get("work_group"), "queued": int(row.get("queued") or 0),
                           "leased": int(row.get("leased") or 0), "behind": int(row.get("behind") or 0)}
                          for row in reader(claimable=True)]}


def claimable_only_above_the_dex_size(row: dict) -> bool:
    found, offer = row.get("waiting_by_reason"), row.get("offered")
    if not isinstance(found, dict) or not isinstance(offer, dict) or not offer.get("dex_open_to"):
        return False
    sizes = [int(n) for n, count in ((found.get("claimable") or {}).get("by_n") or {}).items() if int(count) > 0]
    return bool(sizes) and min(sizes) > int(offer["dex_open_to"])


def _kept_apart(conn, read, repo):
    try:
        return read(repo)
    except Exception as exc:
        undo = getattr(conn, "rollback_if_open", None)
        if callable(undo):
            undo()
        return {"unread": f"{type(exc).__name__}: {exc}"[:200]}


def observe(repo, var, *, limit, in_flight: int, at: str) -> dict | None:
    from graph_scale_dynamics.scheduling import memory_hold
    conn = repo.conn
    waiting = waiting_seeds(conn)
    if not stalled(limit, in_flight, waiting):
        return None
    row = {"contract": CONTRACT, "at": at, "limit": int(limit), "in_flight": int(in_flight), "waiting": waiting,
           "scheduler": scheduler(conn), "hold": memory_hold.read(conn), "slots": slots(conn), "busy": activity(conn),
           "deferred": deferred(conn), "waiting_by_reason": _kept_apart(conn, waiting_by_reason, repo),
           "offered": _kept_apart(conn, offered, repo)}
    record(path_of(var), row)
    return row


def record(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as out:
        out.write(json.dumps(row, separators=(",", ":"), default=str) + "\n")
    if path.stat().st_size > 0 and _lines(path) > 2 * KEPT_LINES:
        kept = path.read_text(encoding="utf-8").splitlines()[-KEPT_LINES:]
        temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        temporary.write_text("\n".join(kept) + "\n", encoding="utf-8")
        os.replace(temporary, path)


def _lines(path: Path) -> int:
    with open(path, "rb") as held:
        return sum(1 for _ in held)


def kept(var, lines: int = SHOWN_LINES) -> list[dict]:
    path = path_of(var)
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[-int(lines):]:
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def summary(rows: list[dict]) -> dict:
    holding = collections.Counter()
    waiting = collections.Counter()
    oldest: dict[str, float] = {}
    for row in rows:
        for one in row.get("busy") or []:
            key = f"{one.get('process')}: {one.get('query', '')[:90]}"
            if one.get("blocked_by"):
                waiting[f"{one.get('process')} ({one.get('wait')})"] += 1
            if (one.get("in_transaction") or 0) >= 5:
                holding[key] += 1
                oldest[key] = max(oldest.get(key, 0.0), float(one.get("in_transaction") or 0.0))
    paused = sum(1 for row in rows if (row.get("scheduler") or {}).get("paused"))
    deferrals = collections.Counter()
    for row in rows:
        if row.get("deferred"):
            deferrals.update(row["deferred"].keys())
    held = sum(1 for row in rows if row.get("hold"))
    reasons: dict[str, dict] = {}
    unread = 0
    for row in rows:
        found = row.get("waiting_by_reason")
        if not isinstance(found, dict) or "unread" in found:
            unread += 1
            continue
        for reason, bucket in found.items():
            entry = reasons.setdefault(reason, {"reason": reason, "moments": 0, "most": 0})
            entry["moments"] += 1
            entry["most"] = max(entry["most"], int(bucket.get("count") or 0))
    tried = collections.Counter()
    for row in rows:
        for one in row.get("slots") or []:
            if one.get("worked") is False:
                what = one.get("tried")
                tried[str((what or {}).get("what") if isinstance(what, dict) else what or "unrecorded")] += 1
    modes_seen = collections.Counter(str(row["offered"].get("mode") or "none") for row in rows
                                     if isinstance(row.get("offered"), dict) and "unread" not in row["offered"])
    only_above = [row for row in rows if claimable_only_above_the_dex_size(row)]
    open_recorded = any(isinstance(row.get("offered"), dict) and "dex_open_to" in row["offered"] for row in rows)
    return {"moments": len(rows), "first": rows[0]["at"] if rows else None, "last": rows[-1]["at"] if rows else None,
            "paused": paused, "under_a_memory_hold": held,
            "waiting_by_reason": sorted(reasons.values(), key=lambda one: (-one["moments"], one["reason"])),
            "moments_without_reasons": unread,
            "what_idle_slots_last_tried": [{"what": key, "slot_moments": count} for key, count in tried.most_common(8)],
            "fleet_modes": dict(sorted(modes_seen.items())),
            "claimable_only_above_the_dex_size": {
                "moments": len(only_above),
                "open_to": dict(sorted(collections.Counter(str(row["offered"]["dex_open_to"]) for row in only_above).items()))}
            if open_recorded else None,
            "with_claims_deferred_in_the_minute_before": [{"what": key, "moments": count} for key, count in deferrals.most_common(8)],
            "in_a_transaction_5_s_or_more": [{"what": key, "moments": count, "longest_s": round(oldest[key], 1)}
                                             for key, count in holding.most_common(8)],
            "waiting_on_another": [{"what": key, "moments": count} for key, count in waiting.most_common(8)]}


__all__ = ["ACTIVITY_SQL", "CONTRACT", "DEFERRED_SQL", "FREE_AT_LEAST", "KEPT_LINES", "NAME", "SAID", "SHOWN_LINES", "activity",
           "claimable_only_above_the_dex_size", "deferred", "kept",
           "observe", "offered", "path_of", "record", "scheduler", "slots", "stalled", "summary", "waiting_by_reason", "waiting_seeds"]
