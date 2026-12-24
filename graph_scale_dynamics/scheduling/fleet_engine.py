from __future__ import annotations

import json
import os

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.services.worker import random_sources

CONTRACT = "gsd-fleet-engine-1"
FLAG = "fleet_engine"
FIRST_ENGINE, WITHOUT_NEEDS, REFERENCE_ENGINE = "rust", "base_asm", "python"
KEY = "runs_on_engine"
SAID = ("a run's time is told from runs of the engine that will make it and of no other: the fleet notes which engine it runs on and since when, a "
        "chain in a dex names the engine that made it (one that names none is Rust's, which made every run before this was noted), and where the "
        "engine in use has timed nothing yet, no time is told until it has. A run's length in moves and its memory are read from every engine's runs, "
        "since each makes the same chain. The bench of the Engines page alone sets engines side by side")


def problems(limits: dict) -> list[str]:
    from graph_scale_dynamics.services.worker.engine_registry import DEFAULT_ENGINE, ENGINES
    asked, source = limits.get(KEY), limits.get(random_sources.KEY)
    if asked is not None and asked not in ENGINES:
        return [f"limits.{KEY} names no engine of this build ({', '.join(ENGINES)})"]
    if source is None:
        return []
    if source not in random_sources.SOURCES:
        return [f"limits.{random_sources.KEY} names no random source of this build ({', '.join(random_sources.SOURCES)})"]
    engine = ENGINES[asked or DEFAULT_ENGINE]
    return [] if source in engine.draws else [
        f"limits.{random_sources.KEY} asks for {source}, and the {engine.name} engine draws from {', '.join(engine.draws)} only: "
        f"limits.{KEY} must name one of {', '.join(name for name, one in ENGINES.items() if source in one.draws)}"]


def asked(repo) -> str | None:
    return next((str(name) for row in repo.active_campaigns() if (name := ((row.get("spec") or {}).get("limits") or {}).get(KEY))), None)


def source_asked(repo) -> str:
    return next((random_sources.of_limits(limits) for row in repo.active_campaigns() if (limits := (row.get("spec") or {}).get("limits") or {}).get(random_sources.KEY)),
                random_sources.TWISTER)


def without(name: str, tried) -> dict:
    from graph_scale_dynamics.services.worker import engine_registry
    lacks = f"this study asks for the {name} engine, which this processor or its compiler cannot make"
    if name != WITHOUT_NEEDS and engine_registry.available_engines()[WITHOUT_NEEDS]["available"]:
        found = tried(WITHOUT_NEEDS, FIRST_ENGINE)
        if found.get("same"):
            return {"engine": WITHOUT_NEEDS, "said": f"{lacks}: every run is made by {WITHOUT_NEEDS}, which made {found['runs']} runs here the same as {FIRST_ENGINE}", "trial": found}
    return {"engine": FIRST_ENGINE, "said": f"{lacks}: every run is made by {FIRST_ENGINE}"}


def choose(repo, *, tried=None) -> dict:
    from graph_scale_dynamics.services.worker import engine_registry, engine_trial
    given, name, tried = os.environ.get(engine_registry.ENGINE_ENV), asked(repo), tried or engine_trial.tried
    if given or name is None or name == FIRST_ENGINE:
        return {"engine": engine_registry.requested_engine(None), "said": None}
    if not engine_registry.available_engines()[name]["available"]:
        return without(name, tried)
    found = tried(name, FIRST_ENGINE)
    if not found.get("same"):
        why = found.get("why") or f"{len(found.get('apart') or [])} of {found.get('runs')} runs came out otherwise ({', '.join(found.get('apart') or [])})"
        return {"engine": FIRST_ENGINE, "said": f"this study asks for the {name} engine, and here it did not make {FIRST_ENGINE}'s runs: {why}. Every run is made by {FIRST_ENGINE}", "trial": found}
    source = source_asked(repo)
    if source != random_sources.TWISTER:
        other = tried(name, REFERENCE_ENGINE, source)
        if not other.get("same"):
            return {"engine": REFERENCE_ENGINE, "said": f"this study draws from {source}, and here the {name} engine did not make the reference's runs on it: every run is made by {REFERENCE_ENGINE}", "trial": other}
    return {"engine": name, "said": f"the {name} engine made {found['runs']} runs here the same as {FIRST_ENGINE}, in {found['seconds']} s: it makes this study's runs", "trial": found}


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


def made_by(held: list[dict], utc, seed) -> dict:
    from graph_scale_dynamics.services.worker.engine_registry import maker_of
    return {"engine": maker_of(at(held, utc), seed), random_sources.KEY_IN_RECORDS: random_sources.source_of(seed)}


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


__all__ = ["CONTRACT", "FIRST_ENGINE", "FLAG", "KEY", "SAID", "asked", "at", "choose", "in_use", "made_by", "note", "of_chain", "problems", "same_sql", "source_asked", "spans"]
