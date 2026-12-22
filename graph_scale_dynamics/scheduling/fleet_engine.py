from __future__ import annotations

import json

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-fleet-engine-1"
FLAG = "fleet_engine"
FIRST_ENGINE = "rust"
SAID = ("a run's time is told from runs of the engine that will make it and of no other: the fleet notes which engine it runs on and since when, a "
        "chain in a dex names the engine that made it (one that names none is Rust's, which made every run before this was noted), and where the "
        "engine in use has timed nothing yet, no time is told until it has. A run's length in moves and its memory are read from every engine's runs, "
        "since each makes the same chain. The bench of the Engines page alone sets engines side by side")


def spans(conn) -> list[dict]:
    try:
        row = conn.execute("SELECT value FROM control WHERE key=?", (FLAG,)).fetchone()
        found = json.loads(row["value"]) if row else {}
    except (AttributeError, KeyError, IndexError, TypeError, ValueError):
        found = {}
    held = found.get("spans") if isinstance(found, dict) and found.get("contract") == CONTRACT else None
    return held or [{"engine": FIRST_ENGINE, "since_utc": ""}]


def note(repo, engine: str | None = None) -> str:
    from graph_scale_dynamics.services.worker.engine_registry import requested_engine
    runs_on, held = engine or requested_engine(None), spans(repo.conn)
    if held[-1]["engine"] != runs_on:
        repo.set_flag(FLAG, json.dumps({"contract": CONTRACT, "spans": [*held, {"engine": runs_on, "since_utc": utc_now()}]},
                                       sort_keys=True, separators=(",", ":")))
    return runs_on


def in_use(conn) -> str:
    return str(spans(conn)[-1]["engine"])


def at(held: list[dict], utc) -> str:
    return str(next((span["engine"] for span in reversed(held) if str(span["since_utc"]) <= str(utc or "")), held[0]["engine"]))


def of_chain(row: dict) -> str:
    return str(row.get("engine") or FIRST_ENGINE)


def same_sql(conn, column: str) -> tuple[str, tuple]:
    held = spans(conn)
    mine = held[-1]["engine"]
    if all(span["engine"] == mine for span in held):
        return "", ()
    untils = [str(span["since_utc"]) for span in held[1:]] + ["9999"]
    windows = [(str(span["since_utc"]), until) for span, until in zip(held, untils, strict=True) if span["engine"] == mine]
    return f" AND ({' OR '.join(f'({column}>=? AND {column}<?)' for _ in windows)})", tuple(value for window in windows for value in window)


__all__ = ["CONTRACT", "FIRST_ENGINE", "FLAG", "SAID", "at", "in_use", "note", "of_chain", "same_sql", "spans"]
