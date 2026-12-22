from __future__ import annotations

import json
import marshal
import threading
from collections import OrderedDict
from pathlib import Path

from graph_scale_dynamics.infrastructure.files import atomic_write

ASKED, SAID, MANNER = "A-IM", "IM", "gsd-delta-1"
STATUS = 226
VALUE, FIELDS, PLACES, RUNS = 0, 1, 2, 3
NAMES = ("candidate_id", "campaign_id", "law", "key", "name", "code", "number", "service", "role", "table", "n")
SMALLEST_BYTES = 1024
LARGEST_BYTES = 4 << 20
MOST_BYTES = 32 << 20
LARGEST_FILE_BYTES = 64 << 20
MOST_DELTAS = 64
WORTH_SENDING = 0.6
SPELLED_THE_SAME_WAY = 2


def _names(old: list, new: list) -> tuple[list, list] | None:
    if not all(isinstance(row, dict) for row in old) or not all(isinstance(row, dict) for row in new):
        return None
    for name in NAMES:
        before, after = [row.get(name) for row in old], [row.get(name) for row in new]
        if all(isinstance(value, (str, int)) for value in before + after) and len(set(before)) == len(before) \
                and len(set(after)) == len(after):
            return before, after
    return None


def _by_runs(old: list, new: list, before: list, after: list) -> list:
    place, runs, moved = {name: at for at, name in enumerate(before)}, [], {}
    for at, (name, row) in enumerate(zip(after, new, strict=True)):
        was = place.get(name)
        if was is None:
            if runs and isinstance(runs[-1], dict):
                runs[-1]["new"].append(row)
            else:
                runs.append({"new": [row]})
            continue
        if runs and isinstance(runs[-1], list) and runs[-1][0] + runs[-1][1] == was:
            runs[-1][1] += 1
        else:
            runs.append([was, 1])
        found = between(old[was], row)
        if found is not None:
            moved[str(at)] = found
    return [RUNS, runs, moved]


def _same(old, new) -> bool:
    if type(old) is not type(new) or old != new:
        return False
    return not isinstance(new, (dict, list)) or (
        marshal.dumps(old, SPELLED_THE_SAME_WAY) == marshal.dumps(new, SPELLED_THE_SAME_WAY))


def between(old, new) -> list | None:
    if _same(old, new):
        return None
    if isinstance(old, dict) and isinstance(new, dict):
        moved = {key: ([VALUE, value] if key not in old else between(old[key], value)) for key, value in new.items()}
        kept = [key for key in old if key in new]
        named = kept + [key for key in new if key not in old]
        said = [FIELDS, {key: found for key, found in moved.items() if found is not None}]
        return said if len(kept) == len(old) and named == list(new) else [*said, list(new)]
    if isinstance(old, list) and isinstance(new, list) and old and new:
        named = _names(old, new)
        if named is not None and named[0] != named[1]:
            return _by_runs(old, new, *named)
        if len(old) == len(new):
            return [PLACES, {str(at): found for at, (was, now) in enumerate(zip(old, new, strict=True))
                             if (found := between(was, now)) is not None}]
    return [VALUE, new]


def applied(old, delta: list | None):
    if delta is None:
        return old
    kind = delta[0]
    if kind == VALUE:
        return delta[1]
    if kind == FIELDS:
        made = {**old, **{key: applied(old.get(key), found) for key, found in delta[1].items()}}
        return made if len(delta) < 3 else {key: made[key] for key in delta[2]}
    made = list(old) if kind == PLACES else [
        row for run in delta[1] for row in (run["new"] if isinstance(run, dict) else old[run[0]:run[0] + run[1]])]
    for at, found in delta[-1].items():
        made[int(at)] = applied(made[int(at)], found)
    return made


class Held:
    def __init__(self, most_bytes: int = MOST_BYTES):
        self.most_bytes, self.bytes = int(most_bytes), 0
        self._bodies: OrderedDict[str, bytes] = OrderedDict()
        self._deltas: OrderedDict[tuple[str, str], bytes | None] = OrderedDict()
        self._lock = threading.Lock()
        self.sent = self.saved = 0

    def snapshot(self) -> dict:
        with self._lock:
            return {"bodies": len(self._bodies), "bytes": self.bytes, "limit": self.most_bytes, "sent": self.sent,
                    "bytes_not_sent": self.saved}

    def keep(self, tag: str, body: bytes) -> None:
        with self._lock:
            if tag in self._bodies:
                return self._bodies.move_to_end(tag)
            self._bodies[tag] = body
            self.bytes += len(body)
            while self.bytes > self.most_bytes:
                self.bytes -= len(self._bodies.popitem(last=False)[1])

    def _made(self, seen: str, tag: str, body: bytes) -> bytes | None:
        with self._lock:
            if (seen, tag) in self._deltas:
                return self._deltas[seen, tag]
            was = self._bodies.get(seen)
        if was is None:
            return None
        said = json.dumps(between(json.loads(was), json.loads(body)), separators=(",", ":")).encode("utf-8")
        found = said if len(said) <= WORTH_SENDING * len(body) else None
        with self._lock:
            self._deltas[seen, tag] = found
            while len(self._deltas) > MOST_DELTAS:
                self._deltas.popitem(last=False)
        return found

    def answer(self, takes: str | None, asked: str | None, tag: str, body: bytes) -> bytes | None:
        if MANNER not in str(takes or "") or not SMALLEST_BYTES <= len(body) <= LARGEST_BYTES:
            return None
        self.keep(tag, body)
        seen = [part.strip().removeprefix("W/") for part in str(asked or "").split(",") if part.strip()]
        found = next((made for one in seen if (made := self._made(one, tag, body)) is not None), None)
        if found is not None:
            with self._lock:
                self.sent, self.saved = self.sent + 1, self.saved + len(body) - len(found)
        return found


HELD = Held()


def beside(body_path: Path) -> Path:
    return Path(body_path).with_suffix(".delta.json")


def _head(since: str) -> bytes:
    return b'{"since":' + json.dumps(str(since)).encode("utf-8") + b","


def leave_beside(body_path: Path, before: bytes | None, document: dict, body_bytes: int) -> bool:
    try:
        old = json.loads(before or b"null")
        since = str(old["revision"])
        found = json.dumps(between(old, document), separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (KeyError, TypeError, ValueError):
        return False
    if since == str(document.get("revision")) or len(found) > WORTH_SENDING * body_bytes:
        return False
    said = _head(since) + b'"revision":' + json.dumps(str(document["revision"])).encode("utf-8") + b',"delta":' + found + b"}"
    return atomic_write(beside(body_path), said)


def read_before(body_path: Path) -> bytes | None:
    try:
        return Path(body_path).read_bytes() if Path(body_path).stat().st_size <= LARGEST_FILE_BYTES else None
    except OSError:
        return None


def since_of(body_path: Path, since: str | None) -> Path | None:
    if not since:
        return None
    path, head = beside(body_path), _head(since)
    try:
        with path.open("rb") as handle:
            return path if handle.read(len(head)) == head else None
    except OSError:
        return None
