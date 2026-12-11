from __future__ import annotations

import json
import os
import threading
import time
from collections import deque
from pathlib import Path

from graph_scale_dynamics.observability.console import iso_utc_now

CONTRACT = "gsd-dashboard-record-1"
MINUTE_SECONDS = 60.0
KEPT_MINUTES = 24 * 60
MOST_ROUTES = 64
MOST_TIMES = 20000
FILE = "dashboard_record.jsonl"
MOST_FILE_BYTES = 8 << 20
OTHER = "other"
STREAMED = ("/api/events",)
READING = ("the dashboard measuring itself, a row a minute for each of its processes: its CPU in cores, its resident "
           "memory, its threads, its door (busy, refused since the start) and, route by route, how many it answered, "
           "how many with a 4xx or a 5xx, and their median, 99th percentile and slowest time from the request read to "
           "the answer sent; an event stream is counted, its time not kept")


def route_of(path: str) -> str:
    bare = str(path or "").split("?", 1)[0].split("#", 1)[0]
    parts = ["*" if any(ch.isdigit() or ch in "~% " for ch in part) else part for part in bare.split("/")]
    return "/".join(parts) or "/"


def cpu_seconds(pid: int | str = "self") -> float | None:
    if pid == "self":
        return time.process_time()
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")
    except (OSError, ValueError, IndexError):
        return None


def resident_bytes(pid: int | str = "self") -> int | None:
    try:
        return int(Path(f"/proc/{pid}/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
    except (OSError, ValueError, IndexError):
        return None


def megabytes(value: int | None) -> float | None:
    return None if value is None else round(value / 1048576.0, 1)


def _percentile_ms(ordered: list[float], share: float) -> float | None:
    if not ordered:
        return None
    return round(1000.0 * ordered[min(len(ordered) - 1, int(share * len(ordered)))], 1)


def _route_row(said: list[int], times: list[float] | None) -> dict:
    ordered = sorted(times or [])
    return {"n": said[0], "4xx": said[1], "5xx": said[2], "p50_ms": _percentile_ms(ordered, 0.5),
            "p99_ms": _percentile_ms(ordered, 0.99), "max_ms": _percentile_ms(ordered, 1.0)}


class Record:
    def __init__(self, process: str, *, minute: float = MINUTE_SECONDS, kept: int = KEPT_MINUTES):
        self.process, self.minute, self.kept = str(process), float(minute), int(kept)
        self.lock = threading.Lock()
        self.rows: deque = deque(maxlen=self.kept)
        self.beside: dict[str, deque] = {}
        self.rolled = 0
        self.extra = None
        self.file: Path | None = None
        self._file_lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._open(time.monotonic())

    def _open(self, now: float) -> None:
        self._began, self._cpu = now, cpu_seconds()
        self._times: dict[str, list[float]] = {}
        self._said: dict[str, list[int]] = {}
        self._timed = 0

    def answered(self, path: str, status, seconds: float) -> None:
        route = route_of(path)
        code = int(status or 0)
        with self.lock:
            if route not in self._said and len(self._said) >= MOST_ROUTES:
                route = OTHER
            said = self._said.setdefault(route, [0, 0, 0])
            said[0] += 1
            said[1] += int(400 <= code < 500)
            said[2] += int(code >= 500)
            if route not in STREAMED and self._timed < MOST_TIMES:
                self._times.setdefault(route, []).append(float(seconds))
                self._timed += 1

    def roll(self, now: float | None = None) -> dict | None:
        now = time.monotonic() if now is None else float(now)
        with self.lock:
            if now - self._began < self.minute:
                return None
            began, cpu, times, said = self._began, self._cpu, self._times, self._said
            self._open(now)
            spent_to = self._cpu
        wall = max(1e-9, now - began)
        row = {"contract": CONTRACT, "process": self.process, "at_utc": iso_utc_now(), "seconds": round(wall, 1),
               "cpu_cores": None if cpu is None or spent_to is None else round((spent_to - cpu) / wall, 3),
               "rss_mb": megabytes(resident_bytes()), "threads": threading.active_count(),
               "routes": {route: _route_row(kept, times.get(route)) for route, kept in sorted(said.items())}}
        try:
            row.update(self.extra() if callable(self.extra) else {})
        except Exception as exc:
            row["extra_error"] = type(exc).__name__
        with self.lock:
            self.rows.append(row)
            self.rolled += 1
        self._write([row])
        return row

    def keep_in(self, path: Path) -> None:
        self.file = Path(path)

    def _write(self, rows: list[dict]) -> None:
        if self.file is None or not rows:
            return
        text = "".join(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n" for row in rows)
        try:
            with self._file_lock:
                self.file.parent.mkdir(parents=True, exist_ok=True)
                with self.file.open("a", encoding="utf-8") as out:
                    out.write(text)
                if self.file.stat().st_size > MOST_FILE_BYTES:
                    kept = self.file.read_bytes()[-(MOST_FILE_BYTES // 2):]
                    staged = self.file.with_name(self.file.name + ".tmp")
                    staged.write_bytes(kept[kept.find(b"\n") + 1:])
                    staged.replace(self.file)
        except OSError:
            pass

    def since(self, rolled: int) -> tuple[list[dict], int]:
        with self.lock:
            fresh = max(0, min(len(self.rows), self.rolled - int(rolled)))
            return list(self.rows)[len(self.rows) - fresh:], self.rolled

    def keep(self, process: str, rows: list[dict]) -> None:
        with self.lock:
            held = self.beside.setdefault(str(process), deque(maxlen=self.kept))
            fresh = [dict(row, process=str(process)) for row in rows if isinstance(row, dict)]
            held.extend(fresh)
        self._write(fresh)

    def every_row(self, minutes: int | None = None) -> list[dict]:
        with self.lock:
            groups = [list(self.rows)] + [list(held) for held in self.beside.values()]
        cut = None if minutes is None else max(0, int(minutes))
        return [row for group in groups for row in (group if cut is None else group[len(group) - cut:] if cut else [])]

    def summary(self, minutes: int = 60) -> dict:
        out = {}
        for row in self.every_row(minutes):
            out.setdefault(row.get("process") or "?", []).append(row)
        return {"contract": CONTRACT, "minutes": int(minutes),
                "processes": {name: summarize(rows) for name, rows in sorted(out.items())}}

    def start(self, extra=None, *, every: float | None = None) -> None:
        self.extra = extra
        if self._thread is not None:
            return
        wait = min(5.0, self.minute / 6.0) if every is None else float(every)
        self._thread = threading.Thread(target=self._run, args=(wait,), name="gsd-dashboard-record", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _run(self, wait: float) -> None:
        while not self._stop.wait(wait):
            self.roll()


def file_of(var: Path) -> Path:
    return Path(var) / "log" / FILE


def read_rows(path: Path) -> list[dict]:
    rows = []
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError:
        return rows
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            rows.append(row)
    return rows


def summarize(rows: list[dict]) -> dict:
    cores = [float(row["cpu_cores"]) for row in rows if row.get("cpu_cores") is not None]
    memory = [float(row["rss_mb"]) for row in rows if row.get("rss_mb") is not None]
    routes: dict[str, dict] = {}
    for row in rows:
        for route, said in (row.get("routes") or {}).items():
            held = routes.setdefault(route, {"n": 0, "5xx": 0, "p99_ms": None, "max_ms": None})
            held["n"] += int(said.get("n") or 0)
            held["5xx"] += int(said.get("5xx") or 0)
            for key in ("p99_ms", "max_ms"):
                if said.get(key) is not None:
                    held[key] = max(float(said[key]), held[key] or 0.0)
    timed = [(route, held) for route, held in routes.items() if route not in STREAMED and held["p99_ms"] is not None]
    slowest = sorted(timed, key=lambda item: -item[1]["p99_ms"])[:3]
    return {"minutes": len(rows), "cpu_cores_mean": round(sum(cores) / len(cores), 3) if cores else None,
            "cpu_cores_peak": max(cores) if cores else None,
            "rss_mb_first": memory[0] if memory else None, "rss_mb_last": memory[-1] if memory else None,
            "rss_mb_peak": max(memory) if memory else None,
            "answered": sum(held["n"] for held in routes.values()),
            "server_errors": sum(held["5xx"] for held in routes.values()),
            "slowest": [{"route": route, "p99_ms": held["p99_ms"], "max_ms": held["max_ms"], "n": held["n"]}
                        for route, held in slowest]}


def timed(handler_class, record: Record):
    class Timed(handler_class):
        def parse_request(self):
            self._record_asked, self._record_said = time.monotonic(), None
            return super().parse_request()

        def send_response_only(self, code, message=None):
            self._record_said = code
            super().send_response_only(code, message)

        def handle_one_request(self):
            self._record_asked = None
            try:
                super().handle_one_request()
            finally:
                if self._record_asked is not None:
                    record.answered(getattr(self, "path", ""), self._record_said,
                                    time.monotonic() - self._record_asked)

    Timed.__name__ = Timed.__qualname__ = handler_class.__name__
    return Timed
