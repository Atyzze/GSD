from __future__ import annotations

import argparse
import json
import os
import signal
import socket
import sys
import threading
import time
from pathlib import Path

MODULE = "graph_scale_dynamics.operations.dex_writer"
LOG = "dex_writer.log"
STOPPED = "stopped on the Dex page, to write again"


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


def is_writer(found: dict | None) -> bool:
    if gone(found) or not isinstance((found or {}).get("pid"), int) or found.get("host") != socket.gethostname():
        return False
    try:
        line = Path(f"/proc/{found['pid']}/cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace")
    except OSError:
        return False
    return MODULE in line


def stop(found: dict | None, *, wait: float = 10.0) -> bool:
    if not is_writer(found):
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


def start(db: str, root: Path, *, blobs: Path | None, why: str, merge: list[Path] | None = None) -> dict:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations.process_ownership import owned_env, popen_owned
    root = Path(root)
    command = [sys.executable, "-m", MODULE, "--db", str(db), "--root", str(root), "--why", str(why)]
    if blobs is not None:
        command += ["--blobs", str(blobs)]
    if merge:
        command += ["--merge", *[str(path) for path in merge]]
    logs = root / "var" / "log"
    logs = logs if logs.is_dir() else root
    with open(logs / LOG, "ab") as log:
        child = popen_owned(command, cwd=str(PROJECT_ROOT), stdout=log, stderr=log, env=owned_env(),
                            start_new_session=True)
    threading.Thread(target=child.wait, name="gsd-dex-writer-reaper", daemon=True).start()
    return mark(child.pid)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=MODULE)
    parser.add_argument("--db", required=True)
    parser.add_argument("--root", required=True)
    parser.add_argument("--blobs", default=None)
    parser.add_argument("--why", default="written on the Dex page")
    parser.add_argument("--merge", nargs="*", default=None)
    args = parser.parse_args(argv)
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    die_with_owner()
    from graph_scale_dynamics.db.repo import Repo
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import dex
    if args.merge:
        from graph_scale_dynamics.operations import dex_press
        with Repo(args.db) as repo:
            said = dex_press.press_folder(repo, Path(args.root), [Path(path) for path in args.merge], build=BUILD_NUMBER)
        stamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        print(f"{stamp} dex merge {'failed: ' + said['failed'] if said.get('failed') else 'written: ' + str(said.get('path'))}",
              flush=True)
        return 1 if said.get("failed") else 0
    with Repo(args.db) as repo:
        try:
            path = dex.write_folder(repo, Path(args.root), blobs=Path(args.blobs) if args.blobs else None,
                                   build=BUILD_NUMBER, why=args.why)
        except Exception as exc:  # noqa: BLE001
            repo.set_flag(dex.WRITE_FAILED, json.dumps({"at": time.time(), "why": f"{type(exc).__name__}: {exc}"[:300]}))
            print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} dex writer failed: {type(exc).__name__}: {exc}",
                  flush=True)
            return 1
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} dex written: {path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
