from __future__ import annotations

import gzip
import http.client
import json
import os
import threading
from contextlib import contextmanager
from pathlib import Path

from graph_scale_dynamics.domain.cadence import ticks

CHUNK_BYTES = 1 << 20
LARGE_BODY_BYTES = 4 << 20
LARGE_BODY_SLOTS = 2
LARGE_SLOT_WAIT_SECONDS = 2.0
RETRY_AFTER_SECONDS = int(ticks(1))
ERROR_BODY_BYTES = 64 * 1024
BODY_KINDS = ("file", "api")
NO_BODY_STATUSES = frozenset({204, 304})
GZIP_FROM_BYTES = 1024
GZIP_LEVEL = 5
GZIP_TYPES = ("application/json", "text/", "application/javascript", "image/svg+xml")
LARGE_GZIP_LEVEL = 1

SECURITY_HEADERS = (
    ("X-Content-Type-Options", "nosniff"),
    ("X-Frame-Options", "DENY"),
    ("Referrer-Policy", "no-referrer"),
    ("Content-Security-Policy",
     "default-src 'self'; script-src 'self' 'unsafe-inline'; "
     "style-src 'self' 'unsafe-inline'; connect-src 'self'; "
     "img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'"),
)

JSON = "application/json; charset=utf-8"


class LargeBodies:
    def __init__(self, slots: int | None = None):
        self.count = int(LARGE_BODY_SLOTS if slots is None else slots)
        self.slots = {kind: threading.BoundedSemaphore(self.count) for kind in BODY_KINDS}

    def snapshot(self) -> dict:
        return {kind: {"limit": self.count, "busy": self.count - int(slot._value)}
                for kind, slot in self.slots.items()}

    @contextmanager
    def held(self, kind: str, size: int | None):
        if size is not None and int(size) <= LARGE_BODY_BYTES:
            yield True
            return
        slot = self.slots[kind]
        if not slot.acquire(timeout=LARGE_SLOT_WAIT_SECONDS):
            yield False
            return
        try:
            yield True
        finally:
            slot.release()


def compressed(handler, body: bytes, content_type: str, code: int, extra_headers: dict | None):
    headers = getattr(handler, "headers", None)
    accepted = str(headers.get("Accept-Encoding") or "") if headers is not None else ""
    if (int(code) != 200 or len(body) < GZIP_FROM_BYTES or "gzip" not in accepted.lower()
            or not str(content_type).startswith(GZIP_TYPES) or "Content-Encoding" in (extra_headers or {})):
        return body, extra_headers
    said = dict(extra_headers or {})
    tag = said.get("ETag")
    if tag and not str(tag).startswith("W/"):
        said["ETag"] = "W/" + str(tag)
    said.update({"Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
    return gzip.compress(body, compresslevel=GZIP_LEVEL, mtime=0), said


def send_head(handler, code: int, content_type: str, length: int | None, *, cache_control: str = "no-store",
              extra_headers: dict | None = None) -> str:
    framing = "length" if length is not None else ("chunked" if handler.request_version == "HTTP/1.1" else "close")
    handler.send_response(code)
    handler.send_header("Content-Type", content_type)
    for header, value in (extra_headers or {}).items():
        handler.send_header(str(header), str(value))
    if framing == "length":
        handler.send_header("Content-Length", str(int(length)))
    elif framing == "chunked":
        handler.send_header("Transfer-Encoding", "chunked")
    else:
        handler.send_header("Connection", "close")
    handler.send_header("Cache-Control", cache_control)
    for header, value in SECURITY_HEADERS:
        handler.send_header(header, value)
    handler.end_headers()
    return framing


def takes_gzip(handler, content_type: str, code: int, encoded: str | None = None) -> bool:
    headers = getattr(handler, "headers", None)
    accepted = str(headers.get("Accept-Encoding") or "") if headers is not None else ""
    return (int(code) == 200 and "gzip" in accepted.lower() and not (encoded or "").strip()
            and str(content_type).startswith(GZIP_TYPES))


def gzip_headers(extra_headers: dict | None) -> dict:
    said = dict(extra_headers or {})
    tag = said.get("ETag")
    if tag and not str(tag).startswith("W/"):
        said["ETag"] = "W/" + str(tag)
    said.update({"Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
    return said


def copy_gzipped(handler, source, length: int | None, framing: str) -> bool:
    import zlib
    packer = zlib.compressobj(LARGE_GZIP_LEVEL, zlib.DEFLATED, 31)
    read = 0

    def put(data: bytes) -> None:
        if not data:
            return
        if framing == "chunked":
            handler.wfile.write(b"%x\r\n" % len(data))
            handler.wfile.write(data)
            handler.wfile.write(b"\r\n")
        else:
            handler.wfile.write(data)

    try:
        while length is None or read < length:
            chunk = source.read(CHUNK_BYTES if length is None else min(CHUNK_BYTES, length - read))
            if not chunk:
                break
            read += len(chunk)
            put(packer.compress(chunk))
        complete = length is None or read == length
        if complete:
            put(packer.flush())
            if framing == "chunked":
                handler.wfile.write(b"0\r\n\r\n")
    except (OSError, http.client.HTTPException):
        complete = False
    if not complete or framing == "close":
        handler.close_connection = True
    return complete


def copy_body(handler, source, length: int | None, framing: str) -> bool:
    sent = 0
    try:
        while length is None or sent < length:
            chunk = source.read(CHUNK_BYTES if length is None else min(CHUNK_BYTES, length - sent))
            if not chunk:
                break
            if framing == "chunked":
                handler.wfile.write(b"%x\r\n" % len(chunk))
                handler.wfile.write(chunk)
                handler.wfile.write(b"\r\n")
            else:
                handler.wfile.write(chunk)
            sent += len(chunk)
        complete = length is None or sent == length
        if complete and framing == "chunked":
            handler.wfile.write(b"0\r\n\r\n")
    except (OSError, http.client.HTTPException):
        complete = False
    if not complete or framing == "close":
        handler.close_connection = True
    return complete


def refuse(handler, code: int, error: str, **extra) -> None:
    handler.close_connection = True
    handler._send(json.dumps({"error": error, **extra}).encode(), JSON, code,
                  extra_headers={"Connection": "close"})


def busy(handler) -> None:
    handler._send(json.dumps({
        "error": f"busy: {LARGE_BODY_SLOTS} large answers of this kind are already being sent; ask again shortly",
        "retryable": True, "retry_after_ms": RETRY_AFTER_SECONDS * 1000,
    }).encode(), JSON, 503, extra_headers={"Retry-After": RETRY_AFTER_SECONDS})


def body_length(handler, limit: int) -> int | None:
    coding = str(handler.headers.get("Transfer-Encoding") or "").strip().lower()
    if coding and coding != "identity":
        refuse(handler, 411, "a request body must carry a Content-Length")
        return None
    declared = {str(value).strip() for value in (handler.headers.get_all("Content-Length") or [])}
    try:
        if len(declared) > 1:
            raise ValueError("Content-Length declared twice")
        length = int(next(iter(declared), "") or 0)
    except ValueError as exc:
        refuse(handler, 400, "malformed request", detail=type(exc).__name__)
        return None
    if length < 0 or length > int(limit):
        refuse(handler, 413, f"a request body must be 0 to {int(limit):,} bytes")
        return None
    return length


def send_request_body(handler, conn, length: int) -> bool:
    left = int(length)
    while left > 0:
        chunk = handler.rfile.read(min(CHUNK_BYTES, left))
        if not chunk:
            handler.close_connection = True
            return False
        conn.send(chunk)
        left -= len(chunk)
    return True


def read_request_body(handler, limit: int) -> tuple[bool, bytes]:
    length = body_length(handler, limit)
    if length is None:
        return False, b""
    body = handler.rfile.read(length) if length else b""
    if len(body) != length:
        handler.close_connection = True
        return False, b""
    return True, body


def serve_file(handler, large: LargeBodies, target: Path, content_type: str, *,
               extra_headers: dict | None = None) -> None:
    try:
        source = open(target, "rb")
    except OSError:
        handler._send(b'{"error":"not found"}', "application/json", 404)
        return
    with source:
        size = os.fstat(source.fileno()).st_size
        packed = size > LARGE_BODY_BYTES and takes_gzip(handler, content_type, 200)
        with large.held("file", size) as held:
            if not held:
                return busy(handler)
            try:
                framing = send_head(handler, 200, content_type, None if packed else size,
                                    extra_headers=gzip_headers(extra_headers) if packed else extra_headers)
            except OSError:
                handler.close_connection = True
                return
            (copy_gzipped if packed else copy_body)(handler, source, size, framing)


def upstream_length(response) -> int | None:
    if response.status in NO_BODY_STATUSES or 100 <= response.status < 200:
        return 0
    if (response.getheader("Transfer-Encoding") or "").strip().lower() not in ("", "identity"):
        return None
    try:
        length = int(response.getheader("Content-Length") or "")
    except ValueError:
        return None
    return length if length >= 0 else None


EVENTS_TIMEOUT_SECONDS = 60.0
EVENTS_PATH = "/api/events"


def relay(handler, large: LargeBodies, response, *, scrub) -> None:
    content_type = response.getheader("Content-Type") or "application/octet-stream"
    if scrub is not None:
        handler._send(*scrub(response.read(ERROR_BODY_BYTES)), response.status)
        return
    length = upstream_length(response)
    tag = response.getheader("ETag")
    passed = {"ETag": tag} if tag else None
    if length is not None and length <= LARGE_BODY_BYTES:
        handler._send(response.read(length) if length else b"", content_type, response.status, extra_headers=passed)
        return
    packed = takes_gzip(handler, content_type, response.status, response.getheader("Content-Encoding"))
    with large.held("api", length) as held:
        if not held:
            return busy(handler)
        try:
            framing = send_head(handler, response.status, content_type, None if packed else length,
                                extra_headers=gzip_headers(passed) if packed else passed)
        except OSError:
            handler.close_connection = True
            return
        (copy_gzipped if packed else copy_body)(handler, response, length, framing)
