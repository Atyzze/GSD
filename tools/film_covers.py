#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations import film_thumbnails as T  # noqa: E402
from graph_scale_dynamics.research import film as F  # noqa: E402

SAID = ("give films already made their last frame as their picture in a file manager: as the cover each file carries, and as the thumbnail the desktop "
        "keeps for it, which is shown before any other; no frame is encoded again")


def films_in(paths: list[Path]) -> list[Path]:
    return [film for path in paths for film in (sorted(found for found in path.glob("*.mp4") if not found.name.startswith(".")) if path.is_dir() else [path])]


def covered(film: Path, *, again: bool = False) -> bool:
    if F.has_cover(film) and not again:
        return False
    was, made = film.stat(), film.with_name(f".{film.stem}.{os.getpid()}.film.mp4")
    try:
        shutil.copy2(film, made)
        F.cover(made)
        os.utime(made, ns=(was.st_atime_ns, was.st_mtime_ns + T.SECOND))
        T.keep(film, made, was.st_mtime_ns + T.SECOND)
        os.replace(made, film)
    finally:
        made.unlink(missing_ok=True)
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=SAID)
    parser.add_argument("paths", type=Path, nargs="+", help="a folder of films, such as a study's video/, or films by name")
    parser.add_argument("--again", action="store_true", help="also those that have a cover and its thumbnail")
    args = parser.parse_args(argv)
    films, failed, before = films_in(args.paths), 0, Counter()
    if not films:
        print("no .mp4 film there", file=sys.stderr)
        return 2
    for film in films:
        try:
            kept = T.kept_before(film)
            if covered(film, again=args.again):
                did = "its last frame is its cover and its thumbnail"
            elif T.shown(film):
                did = "had a cover; its last frame is now its thumbnail too"
            else:
                print(f"{film.name}: had a cover, left as it is")
                continue
            before[kept] += 1
            print(f"{film.name}: {did}")
        except (OSError, ValueError) as why:
            failed += 1
            print(f"{film.name}: left as it was: {why}", file=sys.stderr)
    if before:
        count = sum(before.values())
        print(f"{count} thumbnail{'s' if count > 1 else ''} kept in {T.thumbnails_folder()}; there before: "
              + "; ".join(f"{times} {kept}" for kept, times in before.most_common()))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
