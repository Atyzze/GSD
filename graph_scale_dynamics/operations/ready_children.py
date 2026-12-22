from __future__ import annotations

import ctypes
import json
import os
import select
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

from graph_scale_dynamics.operations.process_ownership import die_with_owner, owned_env, popen_owned

ROOT = Path(__file__).resolve().parents[2]
MODULE = "graph_scale_dynamics.operations.ready_children"
SIMULATION, ANALYSIS = "sim", "probe"
PROGRAMS = {SIMULATION: "graph_scale_dynamics.services.worker.child", ANALYSIS: "graph_scale_dynamics.services.analyzer.child"}
PR_SET_NAME = 15
LOST = -int(signal.SIGKILL)
READY_WITHIN_SECONDS = 120.0
LOOKED_AT_EVERY_SECONDS = 0.25


def name_of(kind: str, n: int) -> str:
    return f"{kind} N{int(n)}"


def named(comm: str) -> tuple[str | None, int | None]:
    kind, _space, size = str(comm).strip().partition(" N")
    return (kind, int(size)) if kind in PROGRAMS and size.isdigit() else (None, None)


class ReadyChild:
    def __init__(self, server: "Server", pid: int):
        self.server, self.pid, self.returncode = server, int(pid), None

    def wait(self, timeout: float | None = None) -> int:
        if self.returncode is None:
            said = self.server.heard(timeout)
            if said is None:
                raise subprocess.TimeoutExpired(name_of("child", self.pid), timeout)
            self.returncode = int(said)
        return self.returncode

    def poll(self) -> int | None:
        return self.over_within(0.0)

    def over_within(self, seconds: float) -> int | None:
        try:
            return self.wait(max(0.0, float(seconds)))
        except subprocess.TimeoutExpired:
            return None

    def kill(self) -> None:
        if self.returncode is None:
            os.kill(self.pid, signal.SIGKILL)


class Server:
    def __init__(self) -> None:
        ours, theirs = socket.socketpair()
        with theirs:
            self.process = popen_owned(
                [sys.executable, "-m", MODULE, str(theirs.fileno())], cwd=ROOT, pass_fds=(theirs.fileno(),), start_new_session=True,
                env=dict(owned_env(), PYTHONPATH=str(ROOT), GSD_PROJECT_ROOT=str(ROOT)))
        self.owner, self.channel, self.held, self.last = os.getpid(), ours, b"", None

    def heard(self, timeout: float | None) -> str | None:
        limit = None if timeout is None else time.monotonic() + timeout
        while b"\n" not in self.held:
            left = None if limit is None else max(0.0, limit - time.monotonic())
            if not select.select([self.channel], [], [], left)[0]:
                return None
            more = self.channel.recv(4096)
            if not more:
                return str(LOST)
            self.held += more
        line, self.held = self.held.split(b"\n", 1)
        return line.decode()

    def start(self, asked: dict) -> ReadyChild:
        self.channel.sendall(json.dumps(asked).encode() + b"\n")
        pid = self.heard(READY_WITHIN_SECONDS)
        if pid is None or int(pid) <= 0:
            self.close()
            raise OSError("no child was started: the process that forks them is gone or silent")
        self.last = ReadyChild(self, int(pid))
        return self.last

    def serves(self) -> bool:
        return self.owner == os.getpid() and self.process.poll() is None and (self.last is None or self.last.poll() is not None)

    def close(self) -> None:
        self.channel.close()
        self.process.kill()
        self.process.wait()


_SERVER: dict[str, Server] = {}


def start(kind: str, argv: list[str], *, n: int, stdout: Path, stderr: Path) -> ReadyChild:
    held = _SERVER.get("one")
    if held is None or not held.serves():
        if held is not None and held.owner == os.getpid():
            held.close()
        held = _SERVER["one"] = Server()
    return held.start({"kind": kind, "argv": [str(word) for word in argv], "n": int(n), "stdout": str(stdout), "stderr": str(stderr),
                       "cpus": sorted(os.sched_getaffinity(0))})


def _become(asked: dict, server: int) -> None:
    from graph_scale_dynamics.observability.child_diagnostics import exit_code_of
    code = 1
    try:
        os.setsid()
        os.environ["GSD_OWNER_PID"] = str(server)
        die_with_owner()
        ctypes.CDLL(None).prctl(PR_SET_NAME, name_of(asked["kind"], asked["n"]).encode()[:15], 0, 0, 0)
        os.sched_setaffinity(0, asked["cpus"])
        for path, onto in ((asked["stdout"], 1), (asked["stderr"], 2)):
            held = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
            os.dup2(held, onto)
            os.close(held)
        module = sys.modules[PROGRAMS[asked["kind"]]]
        code = exit_code_of(lambda: module.main(asked["argv"]))
    except SystemExit as ended:
        code = ended.code if isinstance(ended.code, int) else 1
    except BaseException:
        sys.excepthook(*sys.exc_info())
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(code)


def serve(channel: int) -> None:
    die_with_owner(signal.SIGKILL)
    import importlib
    from graph_scale_dynamics.domain.version import environment_fingerprint, source_fingerprint
    from graph_scale_dynamics.services.worker.engine_registry import available_engines
    for program in PROGRAMS.values():
        importlib.import_module(program)
    available_engines()
    environment_fingerprint()
    source_fingerprint(ROOT)
    server = os.getpid()
    with socket.socket(fileno=channel) as line, line.makefile("r") as asked:
        for one in asked:
            pid = os.fork()
            if pid == 0:
                os.close(channel)
                _become(json.loads(one), server)
            line.sendall(f"{pid}\n".encode())
            _pid, status = os.waitpid(pid, 0)
            line.sendall(f"{os.waitstatus_to_exitcode(status)}\n".encode())


if __name__ == "__main__":
    serve(int(sys.argv[1]))
