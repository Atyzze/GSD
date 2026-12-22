from __future__ import annotations

import os
import sys
import threading
import time

import psutil

from graph_scale_dynamics.domain.cadence import SAMPLE_SECONDS
from graph_scale_dynamics.observability.host_resources import cpu_iowait_sampled, cpu_percent_sampled, system_resources

_SERVICE_PROC_SAMPLES: dict[int, tuple[float, float, int | None, int | None]] = {}
_SAMPLES_KEPT = 64
_SAMPLES_LOCK = threading.Lock()


def _service_process_sample(pid: int) -> dict:
    now = time.monotonic()
    try:
        proc = psutil.Process(int(pid))
        cpu = proc.cpu_times()
        cpu_total = float(cpu.user + cpu.system)
        mem = proc.memory_info()
        io_available = True
        try:
            io = proc.io_counters()
            read_bytes, write_bytes = int(io.read_bytes), int(io.write_bytes)
        except (psutil.AccessDenied, AttributeError):
            io_available = False
            read_bytes = write_bytes = None
        with _SAMPLES_LOCK:
            prior = _SERVICE_PROC_SAMPLES.get(int(pid))
        cpu_percent = read_bps = write_bps = None
        if prior is not None:
            then, prior_cpu, prior_read, prior_write = prior
            dt = max(1e-6, now - then)
            cpu_percent = max(0.0, 100.0 * (cpu_total - prior_cpu) / dt)
            if read_bytes is not None and prior_read is not None:
                read_bps = max(0.0, (read_bytes - prior_read) / dt)
            if write_bytes is not None and prior_write is not None:
                write_bps = max(0.0, (write_bytes - prior_write) / dt)
        with _SAMPLES_LOCK:
            _SERVICE_PROC_SAMPLES[int(pid)] = (now, cpu_total, read_bytes, write_bytes)
            known = list(_SERVICE_PROC_SAMPLES) if len(_SERVICE_PROC_SAMPLES) > _SAMPLES_KEPT else []
        gone = [p for p in known if not psutil.pid_exists(p)]
        if gone:
            with _SAMPLES_LOCK:
                for p in gone:
                    _SERVICE_PROC_SAMPLES.pop(p, None)
        return {
            "pid": int(pid), "process_state": proc.status(), "rss_bytes": int(mem.rss),
            "cpu_percent_one_core": None if cpu_percent is None else round(cpu_percent, 2),
            "read_bytes_per_second": None if read_bps is None else round(read_bps, 1),
            "write_bytes_per_second": None if write_bps is None else round(write_bps, 1),
            "io_counters_available": io_available,
            "io_rate_ready": read_bps is not None or write_bps is not None,
        }
    except (psutil.NoSuchProcess, psutil.AccessDenied, ProcessLookupError, ValueError):
        with _SAMPLES_LOCK:
            _SERVICE_PROC_SAMPLES.pop(int(pid), None)
        return {"pid": int(pid), "process_state": "missing", "rss_bytes": None,
                "cpu_percent_one_core": None, "read_bytes_per_second": None,
                "write_bytes_per_second": None, "io_counters_available": False,
                "io_rate_ready": False}

_SWALLOWED_LOG: dict[str, float] = {}


def _note_swallowed(where: str, exc: BaseException) -> None:
    now = time.monotonic()
    last = _SWALLOWED_LOG.get(where)
    if last is not None and now - last < 60.0:
        return
    _SWALLOWED_LOG[where] = now
    frame = exc.__traceback__
    while frame is not None and frame.tb_next is not None:
        frame = frame.tb_next
    origin = (f"{frame.tb_frame.f_code.co_filename.rsplit('/', 1)[-1]}:{frame.tb_lineno}"
              if frame is not None else "?")
    print(f"[api] {where}: swallowed {type(exc).__name__}: "
          f"{str(exc).splitlines()[0][:160] if str(exc) else ''} (at {origin})",
          file=sys.stderr, flush=True)


cpu_percent_sampled()


def _cpu_iowait_percent() -> float | None:
    return cpu_iowait_sampled()


_HOST_SNAPSHOT: dict = {"at": 0.0, "value": None}
_HOST_SNAPSHOT_LOCK = threading.Lock()
_HOST_SNAPSHOT_INTERVAL_SECONDS = max(
    0.1, float(os.environ.get("GSD_HOST_SNAPSHOT_INTERVAL_SECONDS", str(SAMPLE_SECONDS))))


def host_snapshot(now: float | None = None) -> dict:
    now = time.monotonic() if now is None else now
    with _HOST_SNAPSHOT_LOCK:
        cached = _HOST_SNAPSHOT["value"]
        if cached is not None and now - _HOST_SNAPSHOT["at"] < _HOST_SNAPSHOT_INTERVAL_SECONDS:
            return cached
        try:
            value = system_resources()
        except Exception as exc:
            _note_swallowed("host_snapshot", exc)
            return cached if cached is not None else {}
        _HOST_SNAPSHOT.update(at=now, value=value)
        return value
