from __future__ import annotations

import json
import os
import uuid
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def staged_file(path: Path, *, durable: bool = False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o666)
    os.close(fd)
    try:
        yield temporary
        if durable:
            with temporary.open("rb") as handle:
                os.fsync(handle.fileno())
        os.replace(temporary, path)
        if durable:
            fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    finally:
        temporary.unlink(missing_ok=True)


def atomic_write(path: Path, data: bytes, *, durable: bool = False, skip_unchanged: bool = False) -> bool:
    path = Path(path)
    if skip_unchanged and not durable:
        try:
            if path.stat().st_size == len(data) and path.read_bytes() == data:
                return False
        except OSError:
            pass
    with staged_file(path, durable=durable) as temporary:
        temporary.write_bytes(data)
    return True


def atomic_text(path: Path, text: str, **options) -> bool:
    return atomic_write(path, text.encode("utf-8"), **options)


def atomic_json(path: Path, document, *, durable: bool = False, skip_unchanged: bool = False, **json_options) -> bool:
    return atomic_text(path, json.dumps(document, **json_options), durable=durable, skip_unchanged=skip_unchanged)
