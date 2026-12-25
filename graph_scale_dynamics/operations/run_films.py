from __future__ import annotations

import zlib
from pathlib import Path

from graph_scale_dynamics.infrastructure.files import staged_file

CONTRACT = "gsd-run-films-1"
FOLDER, SUFFIX = "run_films", ".film"
MOST_BYTES = 4 << 30
SAID = (f"the film of every run that was filmed to its end, one small file each, in var/{FOLDER}; over {MOST_BYTES >> 30} GiB the oldest go first. "
        "No reading, score or decision looks at them, and they can be deleted at any time: the page of such a run then makes the run again")


def file_of(blob_root, job_id: str) -> Path:
    return Path(str(blob_root)).parent / FOLDER / str(job_id)[:2] / f"{job_id}{SUFFIX}"


def put(blob_root, job_id: str, film: bytes) -> int:
    path, held = file_of(blob_root, job_id), zlib.compress(film, 6)
    path.parent.mkdir(parents=True, exist_ok=True)
    with staged_file(path) as staged:
        staged.write_bytes(held)
    return len(held)


def put_quietly(blob_root, job_id: str, film: bytes) -> int | None:
    try:
        return put(blob_root, job_id, film) if job_id else None
    except OSError:
        return None


def film_of(blob_root, job_id: str) -> bytes | None:
    try:
        return zlib.decompress(file_of(blob_root, job_id).read_bytes())
    except (OSError, zlib.error):
        return None


def tidied(blob_root, *, most: int = MOST_BYTES) -> dict:
    place = Path(str(blob_root)).parent / FOLDER
    held = sorted(((path.stat().st_mtime_ns, path.stat().st_size, path) for path in place.glob(f"*/*{SUFFIX}")), reverse=True)
    kept, removed, freed = 0, 0, 0
    for _when, size, path in held:
        kept += size
        if kept > int(most):
            path.unlink(missing_ok=True)
            removed, freed = removed + 1, freed + size
    return {"examined": len(held), "removed": removed, "bytes_removed": freed}


__all__ = ["CONTRACT", "FOLDER", "MOST_BYTES", "SAID", "file_of", "film_of", "put", "put_quietly", "tidied"]
