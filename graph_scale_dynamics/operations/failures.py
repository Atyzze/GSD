from __future__ import annotations

import traceback

from graph_scale_dynamics.domain.model import utc_now

PACKAGE = "graph_scale_dynamics"
OWN_FILE = "failures.py"


def ours(filename, *, exclude=()) -> bool:
    path = str(filename).replace("\\", "/")
    return f"/{PACKAGE}/" in path and not path.endswith((OWN_FILE, *exclude))


def place_of(exc: BaseException, *, exclude=()) -> str | None:
    frames = [frame for frame in traceback.extract_tb(exc.__traceback__) if ours(frame.filename, exclude=exclude)]
    if not frames:
        return None
    last = frames[-1]
    path = str(last.filename).replace("\\", "/").rsplit(f"/{PACKAGE}/", 1)[-1]
    return f"{path}, {last.name}, line {last.lineno}"


def error_of(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {exc}"[:400]


def settled(repo) -> None:
    rollback = getattr(getattr(repo, "conn", None), "rollback_if_open", None)
    if callable(rollback):
        try:
            rollback()
        except Exception:
            pass


def occurrence(seen: dict, exc: BaseException, *, exclude=(), **context) -> dict:
    now = utc_now()
    return {"since": seen.get("since") or now, "last": now, "times": int(seen.get("times") or 0) + 1,
            "error": error_of(exc), "where": place_of(exc, exclude=exclude), **context}


def recovered(earlier: dict, found: dict) -> dict:
    return {"since": earlier.get("since") or found.get("since"), "last": found.get("last"),
            "times": int(earlier.get("times") or 0) + int(found.get("times") or 0), "error": found.get("error"),
            "where": found.get("where"), "passed_utc": utc_now()}


class FailureTracker:
    def __init__(self, active: dict, history: dict, *, counts: str, latest_name: str | None = None, exclude=()):
        self.active, self.history = active, history
        self.counts, self.latest_name, self.exclude = counts, latest_name, exclude

    def record(self, name: str, exc: BaseException, **context) -> dict:
        found = occurrence(self.active.get(name) or {}, exc, exclude=self.exclude, **context)
        self.active[name] = found
        kept = self.history
        kept["times"] = int(kept.get("times") or 0) + 1
        counts = kept.setdefault(self.counts, {})
        counts[name] = int(counts.get(name) or 0) + 1
        kept.setdefault("first", found["last"])
        kept.update(last=found["last"], error=found["error"], where=found["where"])
        if self.latest_name:
            kept[self.latest_name] = name
        return found

    def clear(self, name: str) -> bool:
        return self.active.pop(name, None) is not None
