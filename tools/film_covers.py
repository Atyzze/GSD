#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import film as F  # noqa: E402

SAID = "give films already made their last frame as their cover, the picture a file manager shows; no frame is encoded again"


def films_in(paths: list[Path]) -> list[Path]:
    return [film for path in paths for film in (sorted(path.glob("*.mp4")) if path.is_dir() else [path])]


def covered(film: Path, *, again: bool = False) -> bool:
    if F.has_cover(film) and not again:
        return False
    was = film.stat()
    F.cover(film)
    os.utime(film, (was.st_atime, was.st_mtime + 1))
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=SAID)
    parser.add_argument("paths", type=Path, nargs="+", help="a folder of films, such as a study's video/, or films by name")
    parser.add_argument("--again", action="store_true", help="also those that have a cover")
    args = parser.parse_args(argv)
    films, failed = films_in(args.paths), 0
    if not films:
        print("no .mp4 film there", file=sys.stderr)
        return 2
    for film in films:
        try:
            print(f"{film.name}: {'its last frame is its cover' if covered(film, again=args.again) else 'had a cover, left as it is'}")
        except (OSError, ValueError) as why:
            failed += 1
            print(f"{film.name}: left as it was: {why}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
