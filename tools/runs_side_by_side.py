#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import side_by_side as SS  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402


def lines(found: dict) -> list[str]:
    first, second = (" and ".join(names) or "nothing" for names in found["engines"])
    as_long = sum(row["as_long"] for row in found["sizes"])
    out = [f"{found['runs']:,} runs in both, on {first} and on {second}; {as_long:,} ran as long in both, {len(found['apart']):,} of them with another count"]
    out += [f"  {law[:12]} {start} N={n:,} seed {seed}: {apart}" for law, start, n, seed, apart in found["apart"][:20]]
    for row in found["sizes"]:
        middle = "" if row["middle"] is None else f", the middle run {row['middle']:.2f} (of {row['timed']:,} long enough to time)"
        out.append(f"N={row['n']:,}: {row['runs']:,} runs, {row['seconds'][0] / 3600.0:.2f} and {row['seconds'][1] / 3600.0:.2f} core hours" + (f"; {row['times_as_fast']:.2f} times as fast{middle}" if row["times_as_fast"] else ""))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/runs_side_by_side.py: see docs/TOOLS.md")
    parser.add_argument("log", type=Path, help="a folder's log: its .zip or its folder")
    parser.add_argument("later", type=Path, help="the log of the folder that made the runs again")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    found = SS.compared(*(SS.runs(S194.table(path, "chains")) for path in (args.log, args.later)))
    print("\n".join(lines(found)))
    if args.json:
        args.json.write_text(json.dumps(found, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
