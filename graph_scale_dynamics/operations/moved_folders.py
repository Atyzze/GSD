from __future__ import annotations

import os
import shutil
from pathlib import Path

INTO = "engines"
MOVED = ("engine_rs", "engine_c", "engine_base_asm", "engine_vector", "engine_watch", "engine_sheet")
MADE_THERE = ("target", "__pycache__")
SAID = "a build laid over an older one adds files and takes none away, so the engines' folders of before 1155, now under engines/, are taken out at the start: every file that stands in the new place, and what a compiler left there. A file of anyone else's stays, and is named"


def cleared(root: Path) -> list[str]:
    said = []
    for name in MOVED:
        old, new = Path(root) / name, Path(root) / INTO / name
        if old.is_symlink() or not old.is_dir() or not new.is_dir():
            continue
        for part in MADE_THERE:
            for made in [*old.rglob(part)]:
                if made.is_dir() and not made.is_symlink():
                    shutil.rmtree(made, ignore_errors=True)
        for directory, _folders, files in os.walk(old, topdown=False):
            for file in files:
                here = Path(directory) / file
                if (new / here.relative_to(old)).is_file():
                    here.unlink(missing_ok=True)
            if not any(Path(directory).iterdir()):
                Path(directory).rmdir()
        left = [path.relative_to(root).as_posix() for path in sorted(old.rglob("*")) if not path.is_dir()] if old.exists() else []
        said.append(f"{name}/ is now {INTO}/{name}/, and the old one is gone" if not left else
                    f"{name}/ is now {INTO}/{name}/; the old one stays for {len(left)} file{'' if len(left) == 1 else 's'} that {'is' if len(left) == 1 else 'are'} not the program's: {', '.join(left[:3])}{' and more' if len(left) > 3 else ''}")
    return said


def at_start(root: Path) -> None:
    for said in cleared(root):
        print(said, flush=True)


__all__ = ["INTO", "MADE_THERE", "MOVED", "SAID", "at_start", "cleared"]
