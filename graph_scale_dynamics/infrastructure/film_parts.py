from __future__ import annotations

import os
import re
from pathlib import Path

PATHS = ("/api/focus/film",)
PART_BYTES = 2 << 20
ASKED = re.compile(r"bytes=(\d*)-(\d*)")
PASSED = ("Content-Range", "Accept-Ranges", "Content-Disposition", "ETag")
ASKED_WITH = ("Range", "If-Range")
SAID = (f"a video is sent in parts of {PART_BYTES >> 20} MB at the most, each an answer of its own, to whoever asks for a range of it, as every browser does that plays one: a browser stops reading once it has a few seconds in hand, so a video sent as one answer "
        "keeps its connection and its place among the web's few large answers for as long as it plays. A download asks for no range and gets the whole file")


def tag_of(stat: os.stat_result) -> str:
    return f'"{stat.st_size:x}-{stat.st_mtime_ns:x}"'


def part_of(asked: str | None, size: int, most: int = PART_BYTES) -> tuple[int, int] | None:
    found = ASKED.fullmatch(str(asked or "").strip())
    if found is None or not any(found.groups()):
        return None
    first, last = found.groups()
    if not first:
        begin, end = max(0, size - int(last)), size
    else:
        begin, end = int(first), size if not last else min(size, int(last) + 1)
        if last and int(last) < begin:
            return None
    return begin, min(end, begin + most)


def send(handler, path: Path, content_type: str, *, download: str | None, whole, most: int = PART_BYTES) -> bool:
    asked = handler.headers.get("Range")
    try:
        with Path(path).open("rb") as source:
            stat = os.fstat(source.fileno())
            part, tag = part_of(asked, stat.st_size, most), tag_of(stat)
            if part is None or handler.headers.get("If-Range") not in (None, tag):
                return whole(path, content_type, download=download)
            begin, end = part
            source.seek(min(begin, stat.st_size))
            body = source.read(max(0, end - begin))
            handler.send_response(206 if body else 416)
            handler.send_header("Content-Type", content_type)
            handler.send_header("Content-Length", str(len(body)))
            handler.send_header("Content-Range", f"bytes {begin}-{begin + len(body) - 1}/{stat.st_size}" if body else f"bytes */{stat.st_size}")
            handler.send_header("Accept-Ranges", "bytes")
            handler.send_header("ETag", tag)
            if download:
                handler.send_header("Content-Disposition", f'attachment; filename="{download}"')
            handler.send_header("Cache-Control", "no-store")
            handler.end_headers()
            handler.wfile.write(body)
        return True
    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
        return False


def asked_with(path: str, headers) -> dict[str, str]:
    return {key: headers[key] for key in ASKED_WITH if headers.get(key)} if path.split("?", 1)[0] in PATHS else {}


def relayed(handler, response) -> bool:
    if response.status not in (206, 416) or not response.getheader("Content-Range"):
        return False
    said = {key: value for key in PASSED if (value := response.getheader(key))}
    handler._send(response.read(PART_BYTES + 1), response.getheader("Content-Type") or "application/octet-stream", response.status, extra_headers=said)
    return True


__all__ = ["PART_BYTES", "PATHS", "SAID", "asked_with", "part_of", "relayed", "send", "tag_of"]
