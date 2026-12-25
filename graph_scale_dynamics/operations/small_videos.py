from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
from pathlib import Path

CONTRACT = "gsd-small-videos-1"
MODULE = "graph_scale_dynamics.operations.small_videos"
FOLDER, FORM = "small_videos", "1"
FILM, PICTURE, PART = ".mp4", ".jpg", ".part"
WIDTH, QUALITY, COLOUR, MOST_A_SECOND = 432, 32, -10, "400k"
PART_BYTES = 256 << 10
EVERY_SECONDS, LOOK_SECONDS, THREADS = 3.0, 0.1, 2
NICE, NICE_ASKED = 10, 0
READY, COMING, REFUSED = "ready", "coming", "refused"
SAID = (f"a phone plays a small version of each video, {WIDTH} pixels wide with every frame of it and never above {MOST_A_SECOND[:-1]} kbit a second, and shows its last frame as small: a law's page plays every video in sight at once, "
        f"and at full size twenty of them ask for more than a phone's line carries. It goes out in parts of {PART_BYTES >> 10} kB, so that a browser, which holds six connections at the most, begins them all before it goes on with any. "
        "The dashboard makes them by itself, one at a time: first those a phone has asked for, beside the runs, and then the newest, behind them; they stand in var/small_videos, named by the size and time of the video each was made of, "
        "and one whose video is gone or has changed is deleted. Until one is there a phone plays the video itself. Every other screen, a download and the larger window play the video itself")

_ASKED: dict[str, Path] = {}
_REFUSED: set[str] = set()
_CALLED = threading.Event()
_LOCK = threading.Lock()


def name_of(film: Path) -> str:
    now = Path(film).stat()
    return f"{FORM}-{now.st_size:x}-{now.st_mtime_ns:x}"


def folder_of(var) -> Path:
    return Path(var) / FOLDER


def standing(var, film: Path) -> dict:
    name, place = name_of(film), folder_of(var)
    small, picture = place / f"{name}{FILM}", place / f"{name}{PICTURE}"
    if small.is_file() and picture.is_file():
        return {"state": READY, "film": small, "picture": picture}
    with _LOCK:
        if name in _REFUSED:
            return {"state": REFUSED, "film": None, "picture": None}
        if name not in _ASKED:
            _ASKED[name] = Path(film)
            _CALLED.set()
    return {"state": COMING, "film": None, "picture": None}


def _still(name: str, film: Path) -> bool:
    try:
        return name_of(film) == name
    except OSError:
        return False


def films_in(video) -> dict[str, Path]:
    with _LOCK:
        for name in [name for name, film in _ASKED.items() if not _still(name, film)]:
            _ASKED.pop(name)
        found = dict(_ASKED)
    newest = []
    for film in Path(video).glob(f"*{FILM}") if video is not None and Path(video).is_dir() else ():
        try:
            newest.append((film.stat().st_mtime_ns, name_of(film), film))
        except OSError:
            continue
    for _at, name, film in sorted(newest, key=lambda one: one[0], reverse=True):
        found.setdefault(name, film)
    return found


def tidied(var, films: dict[str, Path]) -> list[str]:
    place, gone = folder_of(var), []
    for path in sorted(place.iterdir()) if place.is_dir() else ():
        if path.suffix not in (FILM, PICTURE) or path.stem not in films:
            path.unlink(missing_ok=True)
            gone.append(path.name)
    return gone


def command(film: Path, out: Path, kind: str) -> list[str]:
    fits = f"scale=w='trunc(min({WIDTH},iw)/2)*2':h=-2:flags=area"
    quiet = ["-hide_banner", "-nostdin", "-v", "error", "-y"]
    if kind == PICTURE:
        return [*quiet, "-sseof", "-1", "-i", str(film), "-map", "0:v:0", "-vf", fits, "-update", "1", "-q:v", "4", "-f", "image2", str(out)]
    return [*quiet, "-threads", str(THREADS), "-i", str(film), "-map", "0:v:0", "-map_metadata", "-1", "-vf", fits, "-c:v", "libx264", "-preset", "veryfast", "-tune", "animation",
            "-crf", str(QUALITY), "-maxrate", MOST_A_SECOND, "-bufsize", MOST_A_SECOND, "-x264-params", f"chroma-qp-offset={COLOUR}", "-pix_fmt", "yuv420p", "-threads", str(THREADS),
            "-movflags", "+faststart", "-f", "mp4", str(out)]


def _run(film: Path, out: Path, kind: str, nice: int, leaves) -> bool:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations.process_ownership import owned_env, popen_owned
    child = popen_owned([sys.executable, "-m", MODULE, str(film), str(out), kind, str(nice)], cwd=str(PROJECT_ROOT), env=owned_env(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while child.poll() is None:
        time.sleep(LOOK_SECONDS)
        if leaves():
            child.terminate()
            child.wait()
            return False
    return child.returncode == 0 and out.is_file() and out.stat().st_size > 0


def make(var, name: str, film: Path, leaves, *, nice: int = NICE) -> bool:
    place = folder_of(var)
    place.mkdir(parents=True, exist_ok=True)
    for kind in (PICTURE, FILM):
        part = place / f"{name}{kind}{PART}"
        try:
            if not _run(Path(film), part, kind, nice, leaves):
                return False
            os.replace(part, place / f"{name}{kind}")
        finally:
            part.unlink(missing_ok=True)
    return True


def one(var, video, stop: threading.Event) -> str | None:
    _CALLED.clear()
    films, place = films_in(video), folder_of(var)
    if video is not None and Path(video).is_dir():
        tidied(var, films)
    for name, film in films.items():
        if name in _REFUSED or all((place / f"{name}{kind}").is_file() for kind in (FILM, PICTURE)):
            continue
        called = name in _ASKED

        def leaves(called: bool = called) -> bool:
            return stop.is_set() or not called and _CALLED.is_set()
        if not make(var, name, film, leaves, nice=NICE_ASKED if called else NICE) and not leaves() and _still(name, film):
            with _LOCK:
                _REFUSED.add(name)
        return name
    return None


def keep_ready(var_of, video_of, stop: threading.Event, *, every: float = EVERY_SECONDS) -> None:
    made = None
    while not stop.wait(0.0 if made else every):
        try:
            var = var_of()
            made = None if var is None else one(var, video_of(), stop)
        except Exception:  # noqa: BLE001
            made = None


def main(argv: list[str] | None = None) -> int:
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    film, out, kind, nice = sys.argv[1:] if argv is None else argv
    die_with_owner()
    os.nice(int(nice))
    import imageio_ffmpeg
    program = imageio_ffmpeg.get_ffmpeg_exe()
    os.execv(program, [program, *command(Path(film), Path(out), kind)])


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["COMING", "CONTRACT", "PART_BYTES", "READY", "REFUSED", "SAID", "command", "films_in", "folder_of", "keep_ready", "make", "name_of", "one", "standing", "tidied"]
