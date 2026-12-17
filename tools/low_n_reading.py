#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import low_n as L  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402

CRITERION = "low_n_criterion_1.json"


def opened(path: Path) -> tuple[dict, str]:
    from graph_scale_dynamics.operations import dex as D
    part = D.read_part(Path(path))
    if Path(path).is_file():
        sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    else:
        sha = str(json.loads((Path(path) / "manifest.json").read_text(encoding="utf-8")).get("root_sha256") or "")
    return part, sha


def seconds_of(part: dict, own: str) -> dict[tuple[str, int, str], float]:
    out: dict[tuple[str, int, str], float] = {}
    for row in part.get("chains") or []:
        if str(row.get("source")) != own or not isinstance(row.get("seconds"), (int, float)):
            continue
        start = "given" if str(row.get("chain")) == "random" else str(row.get("chain"))
        key = (str(row.get("law")), int(row.get("n") or 0), start)
        out[key] = out.get(key, 0.0) + float(row["seconds"])
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/low_n_reading.py: see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="do", required=True)
    freeze = sub.add_parser("freeze", help="grow the rules on the readings a dex imported and write the criterion")
    freeze.add_argument("dex")
    freeze.add_argument("--write", action="store_true", help=f"write {CRITERION} into the tree")
    read = sub.add_parser("read", help="judge the frozen rules on a dex's own readings")
    read.add_argument("dex")
    read.add_argument("--criterion", help=f"a criterion file; the tree's {CRITERION} by default")
    read.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    part, sha = opened(Path(args.dex))
    if args.do == "freeze":
        found = L.criterion(part.get("rungs") or [], own=L.source_of(part.get("study")), dex=str(part.get("name")),
                            sha256=sha)
        if args.write:
            committed.path(CRITERION).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({"grown_on": found["grown_on"], "rules": len(found["rules"])}))
        return 0
    frozen = json.loads(Path(args.criterion or committed.path(CRITERION)).read_text(encoding="utf-8"))
    own = L.source_of(part.get("study"))
    if own != frozen["own"]:
        frozen = dict(frozen, own=own)
    found = L.judged(frozen, part.get("rungs") or [], seconds_of(part, own))
    found["dex"] = str(part.get("name"))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(L.lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
