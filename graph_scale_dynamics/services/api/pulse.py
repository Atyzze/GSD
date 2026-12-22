from __future__ import annotations

import threading
import time

from graph_scale_dynamics.domain.cadence import ticks

CONTRACT = "gsd-pulse-1"
FOLLOWED_SECONDS = ticks(3)
GIB, MIB = float(1 << 30), float(1 << 20)
SHOWN_TO = {"cpu_percent": 1.0, "cpu_power_watts": 1.0, "cpu_temperature_celsius": 1.0, "memory_load_percent": 1.0,
            "memory_total_bytes": 0.01 * GIB, "memory_used_bytes": 0.01 * GIB, "memory_free_bytes": 0.01 * GIB,
            "disk_read_bytes_per_second": 0.1 * MIB, "disk_write_bytes_per_second": 0.1 * MIB}
BANDWIDTH = ("bandwidth_gbps", "utilization_percent", "history_gbps")


def shown(resources: dict | None) -> dict:
    found = resources or {}
    said = {name: None if found.get(name) is None else round(round(float(found[name]) / step) * step, 3)
            for name, step in SHOWN_TO.items() if name in found}
    bandwidth = found.get("memory_bandwidth")
    if isinstance(bandwidth, dict):
        said["memory_bandwidth"] = {name: bandwidth.get(name) for name in BANDWIDTH}
    return said


class Moves:
    def __init__(self):
        self._counts: dict[str, int] = {}
        self._lock = threading.Lock()

    def moved(self, kind: str, key) -> None:
        with self._lock:
            name = f"{kind}:{key}"
            self._counts[name] = self._counts.get(name, 0) + 1

    def now(self) -> dict[str, int]:
        with self._lock:
            return dict(self._counts)


class Asked:
    def __init__(self, *, seconds: float = FOLLOWED_SECONDS, clock=time.monotonic):
        self.seconds, self.clock = float(seconds), clock
        self._at: dict[str, float] = {}
        self._lock = threading.Lock()

    def ask(self, key) -> None:
        with self._lock:
            self._at[str(key)] = self.clock()

    def still(self) -> list[str]:
        with self._lock:
            old = self.clock() - self.seconds
            self._at = {key: at for key, at in self._at.items() if at >= old}
            return list(self._at)


class Pulse:
    def __init__(self, host, moves: Moves, *, keep=lambda: None, clock=time.time):
        self.host, self.moves, self.keep, self.clock = host, moves, keep, clock

    def follow(self) -> Following:
        return Following(self)


class Following:
    def __init__(self, pulse: Pulse):
        self.pulse, self.host, self.seen, self.at = pulse, {}, pulse.moves.now(), None

    def beat(self) -> dict | None:
        self.pulse.keep()
        host, seen, at = shown(self.pulse.host()), self.pulse.moves.now(), int(self.pulse.clock())
        said = {name: value for name, value in host.items() if self.host.get(name, self) != value}
        moved = sorted(name for name, count in seen.items() if self.seen.get(name) != count)
        quiet = not said and not moved and at == self.at
        self.host, self.seen, self.at = {**self.host, **host}, seen, at
        return None if quiet else {"at": 1000 * at, **({"host": said} if said else {}), **({"moved": moved} if moved else {})}


__all__ = ["CONTRACT", "FOLLOWED_SECONDS", "Asked", "Following", "Moves", "Pulse", "shown"]
