from __future__ import annotations

import os
import signal
import socket
import sys
import threading
import time
from pathlib import Path


def ticks_of(pid: int) -> int | None:
    from graph_scale_dynamics.operations.folder_guard import process_start_ticks
    return process_start_ticks(int(pid))


def mark(pid: int | None = None) -> dict:
    pid = os.getpid() if pid is None else int(pid)
    return {"pid": pid, "host": socket.gethostname(), "ticks": ticks_of(pid)}


def _state(pid: int) -> str | None:
    try:
        stat = Path(f"/proc/{int(pid)}/stat").read_text()
    except OSError:
        return None
    return stat[stat.rindex(")") + 2:].split()[0] if ")" in stat else None


def names_no_process(found: dict | None) -> bool:
    return isinstance(found, dict) and not isinstance(found.get("pid"), int)


def gone(found: dict | None) -> bool:
    if not isinstance(found, dict):
        return False
    if names_no_process(found):
        return True
    if found.get("host") != socket.gethostname():
        return False
    state = _state(found["pid"])
    if state is None or state in ("Z", "X"):
        return True
    return found.get("ticks") is not None and ticks_of(found["pid"]) != found["ticks"]


def _command(pid: int, *, looks: int = 20) -> str:
    for _look in range(looks):
        try:
            line = Path(f"/proc/{int(pid)}/cmdline").read_bytes()
        except OSError:
            return ""
        if line:
            return line.replace(b"\0", b" ").decode("utf-8", "replace")
        time.sleep(0.05)
    return ""


def runs(module: str, found: dict | None) -> bool:
    if gone(found) or not isinstance((found or {}).get("pid"), int) or found.get("host") != socket.gethostname():
        return False
    return module in _command(found["pid"])


def stop(module: str, found: dict | None, *, wait: float = 10.0) -> bool:
    if not runs(module, found):
        return False
    try:
        os.kill(found["pid"], signal.SIGTERM)
    except OSError:
        return False
    ends = time.monotonic() + wait
    while time.monotonic() < ends and not gone(found):
        time.sleep(0.1)
    if not gone(found):
        try:
            os.kill(found["pid"], signal.SIGKILL)
        except OSError:
            pass
    return True


def start(module: str, arguments: list[str], root: Path, *, log: str) -> dict:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations.process_ownership import owned_env, popen_owned
    logs = Path(root) / "var" / "log"
    logs = logs if logs.is_dir() else Path(root)
    with open(logs / log, "ab") as said:
        child = popen_owned([sys.executable, "-m", module, *map(str, arguments)], cwd=str(PROJECT_ROOT), stdout=said,
                            stderr=said, env=owned_env(), start_new_session=True)
    threading.Thread(target=child.wait, name=f"gsd-{log.removesuffix('.log')}-reaper", daemon=True).start()
    return mark(child.pid)


__all__ = ["gone", "mark", "names_no_process", "runs", "start", "stop", "ticks_of"]
