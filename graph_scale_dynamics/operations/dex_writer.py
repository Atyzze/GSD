from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from graph_scale_dynamics.domain import clock
from graph_scale_dynamics.operations import helper_program

MODULE = "graph_scale_dynamics.operations.dex_writer"
LOG = "dex_writer.log"
STOPPED = "stopped on the Dex page, to write again"


def stop(found: dict | None, *, wait: float = 10.0) -> bool:
    return helper_program.stop(MODULE, found, wait=wait)


def start(db: str, root: Path, *, blobs: Path | None, why: str) -> dict:
    given = ["--db", db, "--root", Path(root), "--why", why] + (["--blobs", blobs] if blobs is not None else [])
    return helper_program.start(MODULE, given, Path(root), log=LOG)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=MODULE)
    parser.add_argument("--db", required=True)
    parser.add_argument("--root", required=True)
    parser.add_argument("--blobs", default=None)
    parser.add_argument("--why", default="written on the Dex page")
    args = parser.parse_args(argv)
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    die_with_owner()
    from graph_scale_dynamics.db.repo import Repo
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import dex
    with Repo(args.db) as repo:
        try:
            path = dex.write_folder(repo, Path(args.root), blobs=Path(args.blobs) if args.blobs else None,
                                   build=BUILD_NUMBER, why=args.why)
        except Exception as exc:  # noqa: BLE001
            repo.set_flag(dex.WRITE_FAILED, json.dumps({"at": time.time(), "why": f"{type(exc).__name__}: {exc}"[:300]}))
            print(f"{clock.line_stamp()} dex writer failed: {type(exc).__name__}: {exc}",
                  flush=True)
            return 1
    print(f"{clock.line_stamp()} dex written: {path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
