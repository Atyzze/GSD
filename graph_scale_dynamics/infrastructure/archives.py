from __future__ import annotations

import hashlib
import os
import shutil
import stat
import subprocess
import tarfile
import zipfile
import zlib
from collections.abc import Iterable, Iterator
from pathlib import Path

ENDING = ".zip"
OLD_ENDINGS = (".tar.zst", "_tar.zst")
ENDINGS = (ENDING, *OLD_ENDINGS)
OLD_FIRST = b"\x28\xb5\x2f\xfd"
LEVEL = 9
LARGEST = 64 * 2**30
STAMP = (1980, 1, 1, 0, 0, 0)
NEEDS_ZSTD = ("is an older archive (.tar.zst), and this host has no zstd program to open it: tools/to_zip.py makes it a .zip on a host that has one; "
              "or give its unpacked folder")


def stem(path) -> str:
    name = Path(str(path)).name
    return next((name[:-len(end)] for end in ENDINGS if name.endswith(end)), name)


def is_named(path) -> bool:
    return Path(str(path)).name.endswith(ENDINGS)


def is_old(path) -> bool:
    with open(path, "rb") as handle:
        return handle.read(4) == OLD_FIRST


def _member(path: Path, archive: zipfile.ZipFile, info: zipfile.ZipInfo) -> bytes:
    try:
        return archive.read(info)
    except (zipfile.BadZipFile, zlib.error, NotImplementedError) as exc:
        raise ValueError(f"{path.name} is damaged at {info.filename}: {exc}") from exc


def _unzipped(path: Path) -> Iterator[tuple[str, int, object]]:
    try:
        archive = zipfile.ZipFile(path)
    except zipfile.BadZipFile as exc:
        raise ValueError(f"{path.name} is no archive this reads (a .zip, or an older .tar.zst): {exc}") from exc
    with archive:
        for info in archive.infolist():
            if not info.is_dir() and not stat.S_ISLNK(info.external_attr >> 16):
                yield info.filename, int(info.file_size), lambda info=info: _member(path, archive, info)


def _untarred(path: Path) -> Iterator[tuple[str, int, object]]:
    zstd = shutil.which("zstd")
    if not zstd:
        raise ValueError(f"{path.name} {NEEDS_ZSTD}")
    with subprocess.Popen([zstd, "-dc", str(path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as opened:
        whole = False
        try:
            with tarfile.open(fileobj=opened.stdout, mode="r|") as archive:
                for member in archive:
                    if member.isfile():
                        yield member.name, int(member.size), lambda member=member: archive.extractfile(member).read()
            whole = True
        except tarfile.TarError as exc:
            raise ValueError(f"{path.name} is damaged: {exc}") from exc
        finally:
            opened.stdout.close()
            if not whole:
                opened.kill()
        if opened.wait() != 0:
            raise ValueError(f"zstd could not read {path.name} to its end")


def entries(path, *, at_most: int | None = None, refusal: str = "refused") -> Iterator[tuple[str, int, object]]:
    path, total = Path(path), 0
    for name, size, read in (_untarred(path) if is_old(path) else _unzipped(path)):
        total += size
        if at_most is not None and total > at_most:
            raise ValueError(f"{path.name} unpacks to more than {at_most:,} bytes: {refusal}")
        yield name, size, read


def inner(name: str) -> str:
    return name.split("/", 1)[-1]


def read(path, names: Iterable[str] | None = None) -> dict[str, bytes]:
    wanted, found = None if names is None else set(names), {}
    for name, _size, payload in entries(path):
        name = inner(name)
        if (wanted is None or name in wanted) and name not in found:
            found[name] = payload()
        if wanted is not None and len(found) == len(wanted):
            break
    return found


def write(target, members: Iterable[tuple[str, bytes]], *, level: int = LEVEL) -> Path:
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".partial")
    try:
        with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED, compresslevel=level) as archive:
            for name, payload in members:
                info = zipfile.ZipInfo(name, STAMP)
                info.create_system, info.external_attr, info.compress_type = 3, (stat.S_IFREG | 0o644) << 16, zipfile.ZIP_DEFLATED
                archive.writestr(info, payload)
        os.replace(partial, target)
    except BaseException:
        partial.unlink(missing_ok=True)
        raise
    return target


def unpack(path, folder, *, at_most: int = LARGEST) -> Path:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    root = folder.resolve()
    for name, _size, payload in entries(path, at_most=at_most):
        target = (root / name).resolve()
        if root not in target.parents:
            raise ValueError(f"{Path(path).name} holds {name}, a path outside its own folder: refused")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload())
    return folder


def to_zip(path, folder=None) -> Path:
    path = Path(path)
    if not is_old(path):
        raise ValueError(f"{path.name} is no .tar.zst")
    target = Path(folder or path.parent) / f"{stem(path)}{ENDING}"
    if target.exists():
        raise ValueError(f"{target.name} is there already")
    digests: dict[str, str] = {}

    def members():
        for name, _size, payload in entries(path):
            blob = payload()
            digests[name] = hashlib.sha256(blob).hexdigest()
            yield name, blob

    write(target, members())
    again = {name: hashlib.sha256(payload()).hexdigest() for name, _size, payload in entries(target)}
    if again != digests:
        target.unlink(missing_ok=True)
        raise ValueError(f"{target.name} did not hold the same as {path.name}, and is not kept")
    return target


__all__ = ["ENDING", "ENDINGS", "LARGEST", "LEVEL", "NEEDS_ZSTD", "OLD_ENDINGS", "entries", "inner", "is_named", "is_old", "read", "stem", "to_zip", "unpack", "write"]
