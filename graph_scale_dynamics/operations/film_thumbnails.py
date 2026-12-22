from __future__ import annotations

import hashlib
import os
import struct
import tempfile
import zlib
from pathlib import Path
from urllib.parse import quote

SIZES = {"normal": 128, "large": 256, "x-large": 512, "xx-large": 1024}
MADE_BY = "GSD film_covers"
SECOND = 10 ** 9
PNG_HEAD = 33
UNQUOTED = "/!$&'()*+,;=:@~"


def thumbnails_folder() -> Path:
    given = Path(os.environ.get("XDG_CACHE_HOME") or "")
    return (given if given.is_absolute() else Path.home() / ".cache") / "thumbnails"


def a_desktop_keeps_them() -> bool:
    return thumbnails_folder().is_dir()


def addresses(film: Path) -> list[str]:
    return ["file://" + quote(os.fsencode(path), safe=UNQUOTED) for path in dict.fromkeys((os.path.abspath(film), os.path.realpath(film)))]


def thumbnail_of(address: str, size: str) -> Path:
    return thumbnails_folder() / size / f"{hashlib.md5(address.encode(), usedforsecurity=False).hexdigest()}.png"


def chunk(kind: bytes, held: bytes) -> bytes:
    return struct.pack(">I", len(held)) + kind + held + struct.pack(">I", zlib.crc32(kind + held))


def said_in(picture: Path) -> dict[str, str]:
    try:
        png = picture.read_bytes()
    except OSError:
        return {}
    said, at = {}, 8
    while at + 8 <= len(png):
        length, kind = struct.unpack(">I4s", png[at:at + 8])
        if kind == b"tEXt":
            key, _, value = png[at + 8:at + 8 + length].partition(b"\0")
            said[key.decode("latin-1")] = value.decode("latin-1")
        at += length + 12
    return said


def stands_for(changed: int, size: int) -> dict[str, str]:
    return {"Thumb::MTime": str(changed // SECOND), "Thumb::Size": str(size)}


def stands_now(film: Path) -> dict[str, str]:
    now = film.stat()
    return stands_for(now.st_mtime_ns, now.st_size)


def is_shown(film: Path) -> bool:
    wanted = {**stands_now(film), "Software": MADE_BY}
    return all(wanted.items() <= said_in(thumbnail_of(address, size)).items() for address in addresses(film) for size in SIZES)


def kept_before(film: Path) -> str:
    kept = [said for size in SIZES if (said := said_in(thumbnail_of(addresses(film)[0], size)))]
    if not kept:
        return "none kept"
    now = stands_now(film)
    current = [said for said in kept if said.get("Thumb::MTime") == now["Thumb::MTime"] and said.get("Thumb::Size", now["Thumb::Size"]) == now["Thumb::Size"]]
    return f"{(current or kept)[0].get('Software', 'a program that gives no name')}, {'made of the film as it was' if current else 'out of date'}"


def keep(film: Path, read: Path, changed: int) -> None:
    from graph_scale_dynamics.research import film as F
    with tempfile.TemporaryDirectory() as held:
        last, pictures = Path(held) / "last.jpg", {size: Path(held) / f"{size}.png" for size in SIZES}
        F.last_frame(read, last)
        F.scaled(last, {pictures[size]: side for size, side in SIZES.items()})
        for address in addresses(film):
            said = {"Thumb::URI": address, **stands_for(changed, read.stat().st_size), "Thumb::Mimetype": "video/mp4", "Software": MADE_BY}
            words = b"".join(chunk(b"tEXt", key.encode("latin-1") + b"\0" + value.encode("latin-1")) for key, value in said.items())
            for size in SIZES:
                there, png = thumbnail_of(address, size), pictures[size].read_bytes()
                there.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                part = there.with_name(f".{there.stem}.{os.getpid()}.png")
                try:
                    part.write_bytes(png[:PNG_HEAD] + words + png[PNG_HEAD:])
                    part.chmod(0o600)
                    os.replace(part, there)
                finally:
                    part.unlink(missing_ok=True)


def shown(film: Path) -> bool:
    if is_shown(film):
        return False
    was = film.stat()
    keep(film, film, was.st_mtime_ns + SECOND)
    os.utime(film, ns=(was.st_atime_ns, was.st_mtime_ns + SECOND))
    return True


__all__ = ["MADE_BY", "SIZES", "a_desktop_keeps_them", "addresses", "is_shown", "keep", "kept_before", "said_in", "shown", "stands_now", "thumbnail_of",
           "thumbnails_folder"]
