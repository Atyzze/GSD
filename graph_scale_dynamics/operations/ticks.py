from __future__ import annotations

from graph_scale_dynamics.operations import failures

from graph_scale_dynamics.db.control_documents import ControlDocument

CONTRACT = "gsd-ticks-1"
FLAG, EVER_FLAG = "controller_ticks_failing", "controller_ticks_failed"
PUSH, PAPER, SCOUTS, DEX = "the push's ladder", "the paper's shadow", "the scouts", "the dex pass"
KEPT, GRAPHS, CENTRAL = "the kept runs", "the graph archive's laws", "the central laws' readings"
LIST = "the list of behaviours"
CRAFTED = "the hand-crafted laws' films"
JOINED = "the hand-crafted laws that join the dex's list"
FILMS = "the films deleted from video/"
DUE = "the films whose run goes on first"
TO_THE_END = "the runs carried on to their end"
OWN_FILMS = "the films the folder makes by itself"
OWN_LOG = "the log the folder keeps by itself"
EDGES = "how far each parameter of a law can go"
NAMES = (PUSH, PAPER, SCOUTS, DEX, KEPT, GRAPHS, CENTRAL, LIST, CRAFTED, JOINED, FILMS, DUE, TO_THE_END, OWN_FILMS, OWN_LOG, EDGES)
OWN_FILE = "ticks.py"


def _read(repo, flag: str) -> dict:
    return ControlDocument(repo, flag, default={}).read()


def failing(repo) -> dict:
    return _read(repo, FLAG)


def ever(repo) -> dict:
    return _read(repo, EVER_FLAG)


def _settled(repo) -> None:
    failures.settled(repo)


def place_of(exc: BaseException) -> str | None:
    return failures.place_of(exc, exclude=(OWN_FILE, "step_parts.py"))


def note(repo, tick: str, exc: BaseException) -> dict:
    _settled(repo)
    now, kept = failing(repo), ever(repo)
    tracker = failures.FailureTracker(now, kept, counts="ticks", latest_name="tick", exclude=(OWN_FILE, "step_parts.py"))
    found = tracker.record(tick, exc)
    ControlDocument(repo, FLAG).write(now, sort_keys=True)
    ControlDocument(repo, EVER_FLAG).write(kept, sort_keys=True)
    return found


def passed(repo, tick: str) -> None:
    now = failing(repo)
    if failures.FailureTracker(now, {}, counts="ticks").clear(tick):
        ControlDocument(repo, FLAG).write(now, clear_empty=True, sort_keys=True)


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


__all__ = ["CONTRACT", "CRAFTED", "DEX", "EVER_FLAG", "FILMS", "FLAG", "GRAPHS", "KEPT", "NAMES", "OWN_FILE", "PAPER", "PUSH", "SCOUTS", "TO_THE_END", "ever", "failing",
           "for_the_bundle", "note", "passed", "place_of", "run", "words"]
