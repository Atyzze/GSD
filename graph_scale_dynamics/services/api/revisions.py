from __future__ import annotations

import hashlib

from graph_scale_dynamics.services.api import deltas

HEADER, ASKED = "ETag", "If-None-Match"


def tag_of(body: bytes) -> str:
    return '"' + hashlib.blake2b(bytes(body), digest_size=12).hexdigest() + '"'


def unchanged(asked: str | None, tag: str) -> bool:
    if not asked or not tag:
        return False
    return any(part.strip().removeprefix("W/") == tag for part in str(asked).split(",")) or asked.strip() == "*"


def answer(method: str, code: int, body: bytes, asked: str | None, takes: str | None = None,
           ) -> tuple[int, bytes, str | None]:
    if str(method).upper() != "GET" or int(code) != 200:
        return int(code), body, None
    tag = tag_of(body)
    if unchanged(asked, tag):
        return 304, b"", tag
    changes = deltas.HELD.answer(takes, asked, tag, body)
    return (200, body, tag) if changes is None else (deltas.STATUS, changes, tag)
