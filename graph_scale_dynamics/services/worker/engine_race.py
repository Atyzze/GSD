from __future__ import annotations

import hashlib
import json
import os
import signal
import time
from pathlib import Path

CONTRACT = "gsd-engine-race-1"
KEY = "engine_bench"
LOOKS_EVERY_SECONDS = 0.02
BEGUN = "race_begun"
NOT_THE_CHAIN = frozenset({"seconds", "wall_seconds", "elapsed_seconds", "started_utc", "finished_utc", "timing", "engine",
                           "resource_usage"})


def asked_of(execution: dict | None) -> dict | None:
    found = (execution or {}).get(KEY)
    return found if isinstance(found, dict) and found.get("engines") else None


def begun_file(job_file) -> Path:
    return Path(job_file).with_name(BEGUN)


def the_chain_alone(found):
    if isinstance(found, dict):
        return {key: the_chain_alone(value) for key, value in found.items() if key not in NOT_THE_CHAIN}
    if isinstance(found, (list, tuple)):
        return [the_chain_alone(value) for value in found]
    return found


def digest_of(envelope: dict) -> str:
    raw = json.dumps(the_chain_alone(envelope.get("chains") or []), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


class Answers:
    def __init__(self, ask):
        self.ask, self.given = ask, []

    def __call__(self):
        self.given.append(self.ask())
        return self.given[-1]

    def again(self, *, resumed: bool):
        if resumed:
            return lambda: self.given[-1] if self.given else None
        answers = iter(list(self.given))
        return lambda: next(answers, None)


def order_of(engines: list[str], key: str) -> list[str]:
    names = [str(name) for name in engines]
    first = int(hashlib.sha256(str(key).encode("utf-8")).hexdigest()[:8], 16) % len(names)
    return names[first:] + names[:first]


def _resident_bytes() -> int:
    try:
        return int(Path("/proc/self/statm").read_text(encoding="ascii").split()[1]) * os.sysconf("SC_PAGE_SIZE")
    except (OSError, ValueError, IndexError):
        return 0


def _in_the_fork(write: int, name: str, run, one_shot: dict | None = None) -> None:
    from graph_scale_dynamics.engine.boundary import OutsideCoverage
    from graph_scale_dynamics.operations.process_ownership import set_parent_death_signal
    from graph_scale_dynamics.services.worker.quiet_phase import simulate_of
    try:
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        set_parent_death_signal(signal.SIGKILL)
        simulate, before = simulate_of(name, one_shot), _resident_bytes()
        wall, cpu = time.monotonic(), time.process_time()
        try:
            envelope = run(simulate)
            found = {"cpu_seconds": round(time.process_time() - cpu, 6), "wall_seconds": round(time.monotonic() - wall, 6),
                     "resident_before_bytes": before, "digest": digest_of(envelope)}
        except OutsideCoverage as refused:
            found = {"outside": str(refused)[:300]}
    except BaseException as failed:  # noqa: BLE001
        found = {"error": f"{type(failed).__name__}: {failed}"[:300]}
    try:
        os.write(write, json.dumps(found).encode("utf-8"))
    finally:
        os._exit(0)


def timed(name: str, run, stop_file: str | None, one_shot: dict | None = None) -> dict:
    read, write = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(read)
        _in_the_fork(write, name, run, one_shot)
    os.close(write)
    stopped = False
    try:
        while True:
            ended, _status, usage = os.wait4(pid, os.WNOHANG)
            if ended:
                break
            if stop_file and not stopped and os.path.exists(stop_file):
                os.kill(pid, signal.SIGKILL)
                stopped = True
            time.sleep(LOOKS_EVERY_SECONDS)
        said = os.read(read, 65536)
    finally:
        os.close(read)
    if stopped:
        return {"stopped": True}
    if not said:
        return {"error": "the engine's process ended with no answer"}
    found = json.loads(said)
    if "digest" in found:
        found["peak_rss_bytes"] = int(usage.ru_maxrss) * 1024
    return found


def race(asked: dict, envelope: dict, run, *, key: str, stop_file: str | None = None, begun: Path | None = None, one_shot: dict | None = None) -> dict:
    if begun is not None:
        begun.touch()
    started, mine, found = time.monotonic(), digest_of(envelope), {}
    order = order_of(list(asked["engines"]), key)
    for name in order:
        if stop_file and os.path.exists(stop_file):
            found[name] = {"stopped": True}
            continue
        try:
            found[name] = timed(name, run, stop_file, one_shot)
        except OSError as failed:
            found[name] = {"error": f"{type(failed).__name__}: {failed}"[:300]}
        if "digest" in found[name]:
            found[name]["same"] = found[name].pop("digest") == mine
    return {"contract": CONTRACT, "bench": asked.get("bench"), "order": order, "engines": found, "chain": mine,
            "seconds": round(time.monotonic() - started, 3)}


__all__ = ["CONTRACT", "KEY", "Answers", "asked_of", "begun_file", "digest_of", "order_of", "race", "timed"]
