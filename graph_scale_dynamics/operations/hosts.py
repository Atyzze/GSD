from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
import time

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-host-1"
FLAG = "hosts_seen"
KEPT = 64
LOOK_SECONDS = 600.0
CPUINFO = "/proc/cpuinfo"
MEMINFO = "/proc/meminfo"
_NOTED: dict[str, tuple[float, str]] = {}


def _cpu_model(path: str = CPUINFO) -> str | None:
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for line in handle:
                key, sep, value = line.partition(":")
                if sep and key.strip() in ("model name", "Model", "Hardware", "cpu model") and value.strip():
                    return " ".join(value.split())
    except OSError:
        return None
    return platform.processor() or None


def _memory_bytes(path: str = MEMINFO) -> int | None:
    try:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("MemTotal:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def _physical_cores() -> int | None:
    try:
        import psutil
        found = psutil.cpu_count(logical=False)
        return int(found) if found else None
    except Exception:  # noqa: BLE001
        return None


def descriptor(*, cpuinfo: str = CPUINFO, meminfo: str = MEMINFO) -> dict:
    return {"contract": CONTRACT, "cpu": _cpu_model(cpuinfo), "logical_cpus": os.cpu_count(),
            "physical_cores": _physical_cores(), "memory_bytes": _memory_bytes(meminfo),
            "machine": platform.machine() or None, "system": platform.system() or None,
            "kernel": platform.release() or None, "python": ".".join(str(v) for v in sys.version_info[:3])}


def host_id(found: dict) -> str:
    kept = {key: found.get(key) for key in ("cpu", "logical_cpus", "physical_cores", "memory_bytes", "machine",
                                            "system")}
    return hashlib.sha256(json.dumps(kept, sort_keys=True).encode("utf-8")).hexdigest()[:12]


def history(repo) -> list[dict]:
    try:
        found = json.loads(repo.get_flag(FLAG, "") or "[]")
    except (TypeError, ValueError):
        return []
    return [entry for entry in found if isinstance(entry, dict) and entry.get("id")] if isinstance(found, list) else []


def due(repo, *, now: float | None = None) -> bool:
    clock = time.monotonic() if now is None else float(now)
    last = _NOTED.get(str(getattr(repo, "db_target", "") or id(repo)))
    return last is None or clock - last[0] >= LOOK_SECONDS


def note(repo, *, now: float | None = None, found: dict | None = None) -> dict | None:
    clock = time.monotonic() if now is None else float(now)
    key = str(getattr(repo, "db_target", "") or id(repo))
    if found is None and not due(repo, now=clock):
        return None
    here = dict(found or descriptor())
    here_id = host_id(here)
    _NOTED[key] = (clock, here_id)
    seen = history(repo)
    if seen and seen[-1].get("id") == here_id:
        return None
    entry = {"id": here_id, "since_utc": utc_now(), "host": here}
    repo.set_flag(FLAG, json.dumps((seen + [entry])[-KEPT:], sort_keys=True))
    return entry


def at(seen: list[dict], utc: str | None) -> str | None:
    if not seen:
        return None
    when = str(utc or "")
    chosen = seen[0]["id"]
    for entry in seen:
        if when and str(entry.get("since_utc") or "") <= when:
            chosen = entry["id"]
    return chosen


def table(seen: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for entry in seen:
        held = out.setdefault(str(entry["id"]), dict(entry.get("host") or {}, first_seen_utc=entry.get("since_utc")))
        if str(entry.get("since_utc") or "") < str(held.get("first_seen_utc") or "~"):
            held["first_seen_utc"] = entry.get("since_utc")
    return out


def words(found: dict | None) -> str:
    found = found or {}
    memory = found.get("memory_bytes")
    parts = [found.get("cpu") or "an unnamed CPU",
             f"{found['physical_cores']} cores" if found.get("physical_cores") else None,
             f"{found['logical_cpus']} threads" if found.get("logical_cpus") else None,
             f"{memory / 1024 ** 3:.0f} GiB" if memory else None]
    return ", ".join(p for p in parts if p)


__all__ = ["CONTRACT", "FLAG", "at", "descriptor", "due", "history", "host_id", "note", "table", "words"]
