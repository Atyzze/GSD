from __future__ import annotations

import hashlib
import json
import os
import statistics
import time

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.operations import limit_sweeps
from graph_scale_dynamics.operations.films import DONE, FAILED, RUNNING, STALE_SECONDS, SUBMITTED, _age, _alive, resident_bytes

CONTRACT = "gsd-temperature-profiles-1"
WORK_KIND, KEY, ENTRY, ASKED = "temperature", "temperature_share", "temperature", "temperature_asked"
BYTES, TOLD_EVERY_SECONDS, LOOKED_EVERY_SECONDS = 384 * 1024 ** 2, 5.0, 60.0
A_BATCH_SECONDS, FIRST_BATCH, LARGEST_BATCH, AHEAD = 60.0, 4, 64, 4
SAID = ("the temperature a law comes soonest to its final form at, and stays, is looked for by whatever workers are free, a small batch of runs at a time (research/temperature_profile.py): a law asked for by hand first, then the laws of the import folder, the central law of every class, then every other law with a class, each once. "
        "What is owed next is worked out from the runs that ended, so a stop loses the run under way and nothing else. No more than the design's share of the workers does this at a time, and a seed pressed for goes before it. A law with no temperature, with a term no quick engine counts, or whose lowest energy is not known is "
        "left alone, and says why. What is found stands beside the law and changes no run of it by itself")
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


def _rows(repo, law: str | None = None, *statuses: str) -> list[dict]:
    more, values = "", []
    if law is not None:
        more, values = " AND candidate_id=?", [str(law)]
    if statuses:
        more, values = more + f" AND status IN ({','.join('?' * len(statuses))})", [*values, *statuses]
    return [dict(row) for row in repo.conn.execute(f"SELECT * FROM auxiliary_attempts WHERE work_kind=?{more} ORDER BY started_utc, auxiliary_attempt_id", (WORK_KIND, *values)).fetchall()]


def _meta(row: dict) -> dict:
    return json.loads(row.get("metadata_json") or "{}")


def card_id(law: str) -> str:
    return f"temperature-{str(law)[:32]}"


def batch_id(law: str, n: int, asks: list[dict]) -> str:
    from graph_scale_dynamics.research import temperature_profile as T
    named = "|".join(f"{T.name_of(one['profile'])}/{one['seed']}/{one['longest']:.6g}" for one in asks)
    return f"{card_id(law)}-{int(n)}-{hashlib.sha256(named.encode()).hexdigest()[:16]}"


def reading_of(repo, law: str) -> dict | None:
    row = repo.conn.execute("SELECT metadata_json FROM auxiliary_attempts WHERE auxiliary_attempt_id=? AND status=?", (card_id(law), DONE)).fetchone()
    return None if row is None else _meta(dict(row)).get("reading")


def readings(repo) -> dict[str, dict]:
    return {str(row["candidate_id"]): meta["reading"] for row in _rows(repo, None, DONE) if (meta := _meta(row)).get("reading")}


def ask(repo, law: str) -> list[str]:
    held = [one for one in asked(repo) if one != str(law)]
    repo.put_study_state(ASKED, json.dumps([str(law), *held]))
    _SEEN.clear()
    return [str(law), *held]


def asked(repo) -> list[str]:
    found = repo.conn.execute("SELECT body_json FROM study_state WHERE key=?", (ASKED,)).fetchone()
    return [] if found is None else [str(one) for one in json.loads(found["body_json"] if isinstance(found["body_json"], str) else json.dumps(found["body_json"]))]


def owed(repo) -> list[str]:
    from graph_scale_dynamics.operations import focus, law_edges
    told = {str(row["candidate_id"]) for row in _rows(repo, None, DONE, FAILED) if str(row["auxiliary_attempt_id"]) == card_id(row["candidate_id"])}
    put_in = [law for law, _spec in law_edges.mapped(repo, focus.load(repo))]
    return [law for law in dict.fromkeys([*asked(repo), *put_in, *limit_sweeps.owed(repo), *limit_sweeps.centres(repo)]) if law not in told]


def _spec(repo, law: str) -> tuple[str | None, dict | None]:
    home = limit_sweeps.home_of(repo, law)
    found = None if home is None else repo.candidate(law, home) or repo.candidate(law)
    return home, None if found is None else found["spec"]


def stands(repo, law: str, spec: dict) -> dict:
    from graph_scale_dynamics.research import temperature_profile as T
    from graph_scale_dynamics.research import temperature_search as S
    rows, under_way = [], set()
    for row in _rows(repo, law, DONE, RUNNING):
        meta = _meta(row)
        rows += meta.get("rows") or []
        if row["status"] == RUNNING:
            under_way |= {(meta["n"], T.name_of(one["profile"]), one["seed"]) for one in meta.get("asks") or []}
    cards: list[dict] = []
    for n in S.SIZES:
        why = S.refused(spec, n)
        if why is not None:
            cards.append({"contract": T.CONTRACT, "law": law, "n": n, "phase": "refused", "why": why})
            break
        looked = T.Search(float(spec["dynamics"]["beta"]), S.latest([row for row in rows if row["n"] == n]), S.plan_of(n), carried=S.carried_over(cards))
        card = dict(looked.run(), law=law, n=n)
        if looked.asks:
            return {"card": card, "n": n, "asks": [one for one in looked.asks if (n, T.name_of(one["profile"]), one["seed"]) not in under_way], "seconds": [row["seconds"] for row in rows if row["n"] == n], "cards": cards}
        cards.append(card)
        if card["phase"] != T.DONE:
            break
    return {"card": None, "cards": cards, "asks": [], "with_size": T.with_size([card["n"] for card in cards if card["phase"] == T.DONE], S.latest(rows), T.PLAN["bars"])}


def batch_of(found: dict) -> list[dict]:
    typical = statistics.fmean(found["seconds"]) if found["seconds"] else None
    count = FIRST_BATCH if typical is None else max(1, min(LARGEST_BATCH, int(A_BATCH_SECONDS / max(typical, 1e-3))))
    return found["asks"][:count]


def recover(repo, *, alive=_alive) -> int:
    given = 0
    for row in _rows(repo, None, RUNNING):
        meta = _meta(row)
        quiet = _age((meta.get("progress") or {}).get("at") or row["started_utc"])
        if alive(row["child_pid"]) and (quiet is None or quiet < STALE_SECONDS):
            continue
        given += int(getattr(repo.conn.execute("UPDATE auxiliary_attempts SET status=?,worker=NULL,child_pid=NULL WHERE auxiliary_attempt_id=? AND status=? AND worker IS NOT DISTINCT FROM ?",
                                               (DONE if meta.get("rows") else SUBMITTED, row["auxiliary_attempt_id"], RUNNING, row["worker"])), "rowcount", 1))
    return given


def room(repo, share: float, slots: int) -> int:
    return max(1, int(share * slots)) - len(_rows(repo, None, RUNNING)) if share > 0 else 0


def _written(repo, law: str, home: str, found: dict) -> None:
    from graph_scale_dynamics.research import temperature_profile as T
    reading = {"contract": CONTRACT, "law": law, "made_utc": utc_now(), "sizes": found["cards"], "with_size": found["with_size"]}
    repo.conn.execute("INSERT INTO auxiliary_attempts(auxiliary_attempt_id,campaign_id,candidate_id,work_kind,status,submitted_utc,finished_utc,metadata_json) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(auxiliary_attempt_id) DO NOTHING",
                      (card_id(law), home, law, WORK_KIND, DONE, utc_now(), utc_now(), json.dumps({"contract": CONTRACT, "made_as": T.CONTRACT, "reading": reading})))
    _SEEN.pop("owed", None)


def claim(repo, owner: str, *, slots: int, build: int | None = None, alive=_alive) -> dict | None:
    from graph_scale_dynamics.scheduling import pressed
    share = _kept_for(LOOKED_EVERY_SECONDS, "share", lambda: share_of(repo))
    if share <= 0 or not _kept_for(LOOKED_EVERY_SECONDS, "owed", lambda: owed(repo)) or pressed.waiting(repo):
        return None
    recover(repo, alive=alive)
    if room(repo, share, slots) <= 0:
        return None
    ahead = 0
    for law in owed(repo):
        home, spec = _spec(repo, law)
        if home is None or spec is None:
            continue
        found = stands(repo, law, spec)
        if found["card"] is None:
            _written(repo, law, home, found)
            continue
        asks = batch_of(found)
        if asks:
            row = repo.conn.execute(
                "INSERT INTO auxiliary_attempts(auxiliary_attempt_id,campaign_id,candidate_id,work_kind,status,worker,child_pid,build_number,submitted_utc,started_utc,metadata_json) VALUES(?,?,?,?,?,?,?,?,?,?,?) "
                "ON CONFLICT(auxiliary_attempt_id) DO UPDATE SET status=excluded.status,worker=excluded.worker,child_pid=excluded.child_pid,build_number=excluded.build_number,started_utc=excluded.started_utc,finished_utc=NULL "
                "WHERE auxiliary_attempts.status=? OR auxiliary_attempts.status=? AND NOT jsonb_exists(auxiliary_attempts.metadata_json::jsonb,'rows') RETURNING *",
                (batch_id(law, found["n"], asks), home, law, WORK_KIND, RUNNING, str(owner), os.getpid(), build, utc_now(), utc_now(),
                 json.dumps({"contract": CONTRACT, "price": {"bytes": BYTES}, "n": found["n"], "phase": found["card"]["phase"], "asks": asks, "left": len(found["asks"])}), SUBMITTED, FAILED)).fetchone()
            if row is not None:
                return dict(row)
        ahead += 1
        if ahead >= AHEAD:
            return None
    return None


def make(repo, owner: str, row: dict, *, stop_requested=lambda: False, heartbeat=None, run_one=None) -> dict:
    from graph_scale_dynamics.research import temperature_profile as T
    from graph_scale_dynamics.scheduling import pressed
    attempt, law, meta = str(row["auxiliary_attempt_id"]), str(row["candidate_id"]), _meta(row)
    began, cpu, rows, told, run_one = time.monotonic(), time.process_time(), [], time.monotonic(), run_one or T.one
    _home, spec = _spec(repo, law)

    def ended(status: str, more: dict) -> dict:
        limit_sweeps._merged(repo, attempt, owner, dict(more, progress=None), status=status, finished_utc=utc_now(), wall_seconds=round(time.monotonic() - began, 3), process_cpu_seconds=round(time.process_time() - cpu, 3))
        return {"status": status, "attempt": attempt, "runs": len(rows)}
    try:
        for given in meta["asks"]:
            if stop_requested() or bool(pressed.waiting(repo, older_than=pressed.WAIT_SECONDS)):
                break
            rows.append(run_one(spec, int(meta["n"]), given["profile"], given["seed"], longest=given["longest"]))
            if time.monotonic() - told >= TOLD_EVERY_SECONDS:
                told = time.monotonic()
                limit_sweeps._merged(repo, attempt, owner, {"rows": rows, "progress": {"phase": meta.get("phase"), "done": len(rows), "of": len(meta["asks"]), "at": utc_now()}})
                if heartbeat is not None:
                    heartbeat({"temperature": attempt, "runs": len(rows)})
    except Exception as exc:  # noqa: BLE001
        return ended(FAILED, {"error": f"{type(exc).__name__}: {exc}"[:500]})
    return ended(DONE, {"rows": rows}) if rows else ended(SUBMITTED, {})


def one_if_owed(repo, owner: str, *, slots: int, stop_requested=lambda: False, build: int | None = None, heartbeat=None, run_one=None) -> dict | None:
    row = claim(repo, owner, slots=slots, build=build)
    return None if row is None else make(repo, owner, row, stop_requested=stop_requested, heartbeat=heartbeat, run_one=run_one)


def put(repo, dex: dict, parts: list[dict]) -> dict:
    found = {}
    for part in parts:
        laws = part.get("laws") or {}
        found.update({str(entry["law"]): entry[ENTRY] for entry in (laws.values() if isinstance(laws, dict) else laws) if isinstance(entry.get(ENTRY), dict)})
    if hasattr(repo, "conn"):
        found.update(readings(repo))
    for entry in dex.get("laws") or []:
        if str(entry["law"]) in found:
            entry[ENTRY] = found[str(entry["law"])]
    return dex


def take_in(repo, dex: dict) -> int:
    held, taken = readings(repo), 0
    for entry in dex.get("laws") or []:
        law = str(entry["law"])
        home = limit_sweeps.home_of(repo, law) if isinstance(entry.get(ENTRY), dict) and law not in held else None
        if home is not None:
            _written_from(repo, law, home, entry[ENTRY])
            taken += 1
    return taken


def _written_from(repo, law: str, home: str, reading: dict) -> None:
    from graph_scale_dynamics.research import temperature_profile as T
    repo.conn.execute("INSERT INTO auxiliary_attempts(auxiliary_attempt_id,campaign_id,candidate_id,work_kind,status,submitted_utc,finished_utc,metadata_json) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(auxiliary_attempt_id) DO NOTHING",
                      (card_id(law), home, law, WORK_KIND, DONE, utc_now(), utc_now(), json.dumps({"contract": CONTRACT, "made_as": T.CONTRACT, "reading": reading, "carried": True})))


def leases(conn) -> list[dict]:
    return [{"kind": "film", "id": str(row["auxiliary_attempt_id"]), "n": 0, "reserved_bytes": BYTES, "observed_bytes": None, "current_bytes": resident_bytes(row["child_pid"]), "started_utc": row["started_utc"]}
            for row in conn.execute("SELECT auxiliary_attempt_id, child_pid, started_utc FROM auxiliary_attempts WHERE work_kind=? AND status=?", (WORK_KIND, RUNNING)).fetchall()]


def shown(repo, law: str) -> dict:
    from graph_scale_dynamics.research import temperature_search as S
    reading = reading_of(repo, law)
    if reading is not None:
        return {"contract": CONTRACT, "status": DONE, "said": SAID, "sizes": [dict(card, words=S.words(card)) for card in reading["sizes"]], **({"with_size": reading["with_size"], "with_size_words": S.follows(reading["with_size"])} if reading.get("with_size") else {})}
    _home, spec = _spec(repo, law)
    rows = [one for row in _rows(repo, law, DONE, RUNNING) for one in _meta(row).get("rows") or []]
    return {"contract": CONTRACT, "status": RUNNING if rows else SUBMITTED if law in asked(repo) else None, "said": SAID, "runs": len(rows), "sizes": []} if spec is not None else {"contract": CONTRACT, "status": None, "said": SAID, "sizes": []}


__all__ = ["ASKED", "CONTRACT", "ENTRY", "KEY", "SAID", "WORK_KIND", "ask", "asked", "batch_id", "batch_of", "card_id", "claim", "leases", "make", "one_if_owed", "owed", "problems", "put", "reading_of", "readings", "recover", "room", "share_of", "shown", "stands", "take_in"]
