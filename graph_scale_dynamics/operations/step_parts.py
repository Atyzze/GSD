from __future__ import annotations

import json
import traceback

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-step-parts-1"
KEY = "parts_failing"
EVER = "parts_failed"
PACKAGE = "graph_scale_dynamics"
OWN_FILE = "step_parts.py"
GIVEN_UP_AFTER = 3
ZONE, NEXT, SHOWN = "the search of", "choosing the next law", "what the pages read"


def ours(filename) -> bool:
    path = str(filename).replace("\\", "/")
    return f"/{PACKAGE}/" in path and not path.endswith(OWN_FILE)


def place_of(exc: BaseException) -> str | None:
    frames = [frame for frame in traceback.extract_tb(exc.__traceback__) if ours(frame.filename)]
    if not frames:
        return None
    last = frames[-1]
    path = str(last.filename).replace("\\", "/").rsplit(f"/{PACKAGE}/", 1)[-1]
    return f"{path}, {last.name}, line {last.lineno}"


def error_of(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {exc}"[:400]


def passes_through(exc: BaseException) -> bool:
    from graph_scale_dynamics.db.connection import DatabaseOperationalError
    return isinstance(exc, DatabaseOperationalError)


def failing(state: dict | None) -> dict:
    return dict((state or {}).get(KEY) or {})


def note(state: dict, part: str, exc: BaseException, **more) -> dict:
    held = state.setdefault(KEY, {})
    seen = held.get(part) or {}
    held[part] = {"since": seen.get("since") or utc_now(), "last": utc_now(), "times": int(seen.get("times") or 0) + 1,
                  "error": error_of(exc), "where": place_of(exc), **more}
    ever = state.setdefault(EVER, {"times": 0, "parts": {}})
    ever["times"] = int(ever.get("times") or 0) + 1
    ever.setdefault("parts", {})[part] = int((ever.get("parts") or {}).get(part) or 0) + 1
    ever.setdefault("first", held[part]["last"])
    ever.update(last=held[part]["last"], error=held[part]["error"], where=held[part]["where"])
    return held[part]


def ever_failed(state: dict | None) -> dict:
    return dict((state or {}).get(EVER) or {})


def clear(state: dict, part: str) -> None:
    held = state.get(KEY) or {}
    if held.pop(part, None) is not None and not held:
        state.pop(KEY, None)


def kept(state: dict) -> str | None:
    try:
        return json.dumps(state)
    except (TypeError, ValueError):
        return None


def put_back(state: dict, was: str) -> None:
    state.clear()
    state.update(json.loads(was))


def settled(repo) -> None:
    roll_back = getattr(getattr(repo, "conn", None), "rollback_if_open", None)
    if callable(roll_back):
        try:
            roll_back()
        except Exception:  # noqa: BLE001
            pass


def guarded(repo, state: dict, part: str, call, *, default=None, undo: bool = True, **more):
    was = kept(state) if undo else None
    try:
        out = call()
    except Exception as exc:
        if passes_through(exc):
            raise
        settled(repo)
        if was is not None:
            put_back(state, was)
        note(state, part, exc, **more)
        return default
    clear(state, part)
    return out


def hours_failing(entry: dict | None) -> float:
    from graph_scale_dynamics.operations import zone_live
    since, now = zone_live.when((entry or {}).get("since")), zone_live.when(utc_now())
    return 0.0 if since is None or now is None else max(0.0, (now - since).total_seconds() / 3600.0)


def said(entry: dict) -> str:
    times = int(entry.get("times") or 1)
    where = f" at {entry['where']}" if entry.get("where") else ""
    return f"failed {times:,} time{'' if times == 1 else 's'} since {entry.get('since')}: {entry.get('error')}{where}"


def words(state: dict | None) -> str | None:
    held = failing(state)
    if not held:
        return None
    return "; ".join(f"{part} has {said(entry)}" for part, entry in sorted(held.items()))


__all__ = ["CONTRACT", "EVER", "GIVEN_UP_AFTER", "KEY", "NEXT", "SHOWN", "ZONE", "clear", "error_of", "ever_failed", "failing", "guarded", "ours",
           "hours_failing", "kept", "note", "passes_through", "place_of", "put_back", "said", "settled", "words"]
