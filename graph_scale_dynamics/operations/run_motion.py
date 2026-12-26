from __future__ import annotations

import base64
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

from graph_scale_dynamics.infrastructure.files import atomic_json
from graph_scale_dynamics.research import motion as M

CONTRACT = "gsd-run-motion-1"
MODULE = "graph_scale_dynamics.operations.run_motion"
FOLDER = "run_motion"
REEL, KEPT_AT, ASK, SEEN, WHOLE, REFUSED = ".reel", M.KEPT_AT, ".ask", ".seen", ".whole", ".refused"
KEPT, AT_ONCE, TRIES, NICE, LOOKED_AT_SECONDS = 64, 2, 3, 19, 20.0
GAVE_OUT = f"the program that makes the run again for its picture ended {TRIES} times without a word"
SAID = (f"a run's page shows how its graph came to be, over and over, and turning. Its own worker films it (services/worker/camera.py). A run that has no film, because it was begun before there was a camera or its film was deleted, is made again for the page: {M.SAID}. That is done while the page is looked at, after all other work, at most {AT_ONCE} at a time, and stops {LOOKED_AT_SECONDS:g} seconds after nobody looks; it goes on from there at the next look, and a little further each time the run saves itself. "
        f"The run itself is not touched. For graphs to {M.LARGEST:,} nodes; the last {KEPT} are kept in var/{FOLDER}")
_LOCK = threading.Lock()
_MAKERS: dict[str, subprocess.Popen] = {}
_BEGAN: dict[str, tuple[tuple[int, int] | None, int]] = {}


def named(ask: dict) -> str:
    held = {key: ask[key] for key in ("spec", "n", "seed", "start", "label", "engine", "rules")}
    return hashlib.sha256(json.dumps([CONTRACT, M.CONTRACT, held], sort_keys=True).encode("utf-8")).hexdigest()[:32]


def _told(path: Path) -> dict:
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def _stands(place: Path, reel: str) -> tuple[int, int]:
    found = [path.stat() if path.is_file() else None for path in (place / f"{reel}{REEL}", place / f"{reel}{KEPT_AT}")]
    return found[0].st_size if found[0] else 0, found[1].st_mtime_ns if found[1] else 0


def refused(place: Path, reel: str) -> str | None:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    found = _told(place / f"{reel}{REFUSED}")
    return str(found["why"]) if found.get("build") == BUILD_NUMBER else None


def refuse(place: Path, reel: str, why: str) -> None:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    atomic_json(place / f"{reel}{REFUSED}", {"why": why, "build": BUILD_NUMBER})


def tidied(place: Path, keep: str) -> list[str]:
    reels = sorted(place.glob(f"*{REEL}"), key=lambda path: path.stat().st_mtime_ns, reverse=True)
    gone = [path.stem for path in reels[KEPT:] if path.stem != keep and path.stem not in _MAKERS]
    for reel in gone:
        for path in place.glob(f"{reel}.*"):
            path.unlink(missing_ok=True)
    return gone


def _program(ask: Path) -> subprocess.Popen:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations.process_ownership import owned_env, popen_owned
    return popen_owned([sys.executable, "-m", MODULE, str(ask)], cwd=str(PROJECT_ROOT), env=owned_env(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _made_further(place: Path, reel: str, ask: dict, begin) -> str:
    for name in [name for name, child in _MAKERS.items() if child.poll() is not None]:
        _MAKERS.pop(name)
    if reel in _MAKERS:
        return "making"
    if len(_MAKERS) >= AT_ONCE:
        return "waits"
    now, (before, times) = _stands(place, reel), _BEGAN.get(reel, (None, 0))
    times = times + 1 if now == before else 1
    if times > TRIES:
        refuse(place, reel, GAVE_OUT)
        return "refused"
    _BEGAN[reel] = (now, times)
    tidied(place, reel)
    atomic_json(place / f"{reel}{ASK}", ask)
    _MAKERS[reel] = begin(place / f"{reel}{ASK}")
    return "making"


def reading(var: Path, ask: dict, *, held: str | None = None, after: int = 0, begin=_program) -> dict:
    place, reel, goal, n = Path(var) / FOLDER, named(ask), ask["goal"], int(ask["n"])
    place.mkdir(parents=True, exist_ok=True)
    (place / f"{reel}{SEEN}").touch()
    whole, why = _told(place / f"{reel}{WHOLE}").get("moves") == int(goal["moves"]), refused(place, reel)
    state = "whole" if whole else "refused" if why else None
    if state is None:
        with _LOCK:
            state = _made_further(place, reel, ask, begin)
        why = refused(place, reel)
    else:
        _BEGAN.pop(reel, None)
    try:
        frames = [] if state == "refused" else M.split((place / f"{reel}{REEL}").read_bytes())[1]
    except OSError:
        frames = []
    frames = [frame for frame in frames if M.sweeps_of(frame) * n <= int(goal["moves"]) + 0.5]
    return told(reel, n, frames, int(goal["moves"]) / n, held=held, after=after, ended=goal.get("record") is not None, state=state, why=why)


def told(reel: str, n: int, frames: list[bytes], goal: float, *, held: str | None, after: int, ended: bool, state: str, why: str | None = None) -> dict:
    after = min(max(0, int(after)), len(frames)) if held == reel else 0
    return {"contract": CONTRACT, "said": SAID, "reel": reel, "n": n, "from": after, "count": len(frames), "frames": base64.b64encode(b"".join(frames[after:])).decode("ascii"),
            "reached": M.sweeps_of(frames[-1]) if frames else 0.0, "goal": goal, "ended": ended, "state": state, "why": why}


def made(path: Path) -> int:
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.research import film, shape_so_far
    place, reel, ask = path.parent, path.stem, _told(path)
    seen = place / f"{reel}{SEEN}"
    held = M.Reel(place / f"{reel}{REEL}", ask["n"], shape_so_far.degree_of(ask["spec"]))

    def watched() -> bool:
        return time.time() - seen.stat().st_mtime < LOOKED_AT_SECONDS

    for goes_on in (True, False):
        if not goes_on:
            held.beside.unlink(missing_ok=True)
        try:
            chain = film.Chain(ask["spec"], ask["n"], ask["seed"], ask["start"], ask["label"], films.made_by(ask["engine"], ask["rules"]))
            M.follow(chain, held, ask["goal"], watched=watched)
        except M.LookedAway:
            return 0
        except M.NotTheRun as exc:
            refuse(place, reel, str(exc))
            return 1
        except Exception as exc:  # noqa: BLE001
            if goes_on and held.beside.is_file():
                continue
            refuse(place, reel, f"{type(exc).__name__}: {exc}"[:300])
            return 1
        atomic_json(place / f"{reel}{WHOLE}", {"moves": int(ask["goal"]["moves"])})
        return 0
    return 1


def main(argv: list[str] | None = None) -> int:
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    [path] = sys.argv[1:] if argv is None else argv
    die_with_owner()
    os.nice(NICE)
    return made(Path(path))


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["AT_ONCE", "CONTRACT", "FOLDER", "KEPT", "SAID", "made", "named", "reading", "refuse", "refused", "tidied", "told"]
