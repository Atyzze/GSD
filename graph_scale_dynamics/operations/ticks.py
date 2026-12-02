from __future__ import annotations

import json

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-ticks-1"
FLAG, EVER_FLAG = "controller_ticks_failing", "controller_ticks_failed"
PUSH, PAPER, SCOUTS, DEX = "the push's ladder", "the paper's shadow", "the scouts", "the dex pass"
NAMES = (PUSH, PAPER, SCOUTS, DEX)
OWN_FILE = "ticks.py"


def _read(repo, flag: str) -> dict:
    try:
        found = json.loads(repo.get_flag(flag, "") or "{}")
    except (TypeError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def failing(repo) -> dict:
    return _read(repo, FLAG)


def ever(repo) -> dict:
    return _read(repo, EVER_FLAG)


def _settled(repo) -> None:
    roll_back = getattr(getattr(repo, "conn", None), "rollback_if_open", None)
    if callable(roll_back):
        try:
            roll_back()
        except Exception:  # noqa: BLE001
            pass


def place_of(exc: BaseException) -> str | None:
    import traceback

    from graph_scale_dynamics.operations import step_parts
    frames = [frame for frame in traceback.extract_tb(exc.__traceback__)
              if step_parts.PACKAGE in str(frame.filename)
              and not str(frame.filename).endswith((OWN_FILE, step_parts.OWN_FILE))]
    if not frames:
        return None
    last = frames[-1]
    path = str(last.filename).replace("\\", "/").split(step_parts.PACKAGE + "/", 1)[-1]
    return f"{path}, {last.name}, line {last.lineno}"


def note(repo, tick: str, exc: BaseException) -> dict:
    from graph_scale_dynamics.operations import step_parts
    _settled(repo)
    now = failing(repo)
    seen = now.get(tick) or {}
    found = {"since": seen.get("since") or utc_now(), "last": utc_now(), "times": int(seen.get("times") or 0) + 1,
             "error": step_parts.error_of(exc), "where": place_of(exc)}
    now[tick] = found
    repo.set_flag(FLAG, json.dumps(now, sort_keys=True))
    kept = ever(repo)
    kept["times"] = int(kept.get("times") or 0) + 1
    kept.setdefault("first", found["last"])
    kept.setdefault("ticks", {})[tick] = int((kept.get("ticks") or {}).get(tick) or 0) + 1
    kept.update(last=found["last"], error=found["error"], where=found["where"], tick=tick)
    repo.set_flag(EVER_FLAG, json.dumps(kept, sort_keys=True))
    return found


def passed(repo, tick: str) -> None:
    now = failing(repo)
    if now.pop(tick, None) is not None:
        repo.set_flag(FLAG, json.dumps(now, sort_keys=True) if now else "")


def run(repo, log, tick: str, act, *, event: str, errors=(Exception,)):
    try:
        found = act()
    except errors as exc:
        held = note(repo, tick, exc)
        log.write(event, error=held["error"], where=held["where"] or "", times=held["times"])
        return None
    passed(repo, tick)
    return found


def words(now: dict | None) -> str | None:
    if not now:
        return None
    said = []
    for tick, found in sorted(now.items()):
        where = f" at {found['where']}" if found.get("where") else ""
        times = int(found.get("times") or 1)
        said.append(f"{tick} has failed {times:,} time{'' if times == 1 else 's'} since {found.get('since')} "
                    f"({found.get('error')}{where})")
    return "; ".join(said) + "; the controller's other work goes on, and it is tried again on every pass"


def for_the_bundle(repo) -> dict:
    return {"contract": CONTRACT, "failing": failing(repo), "ever": ever(repo)}


__all__ = ["CONTRACT", "DEX", "EVER_FLAG", "FLAG", "NAMES", "OWN_FILE", "PAPER", "PUSH", "SCOUTS", "ever", "failing",
           "for_the_bundle", "note", "passed", "place_of", "run", "words"]
