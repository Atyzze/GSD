#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/record_by_replay.py", description="see docs/TOOLS.md")
    parser.add_argument("spec", help="a zone benchmark's spec, as tools/zone_benchmark.py spec writes it")
    parser.add_argument("--engine", action="append", help="an engine to replay on; more than one may be named")
    parser.add_argument("--n", type=int, action="append", help="only the runs of this size; more than one may be named")
    parser.add_argument("--jobs", type=int, help="only the first this many runs the spec holds")
    parser.add_argument("--no-record", action="store_true", help="replay alone: no probe group measured at the stops")
    parser.add_argument("--out", required=True, help="where the record is written, as JSON")
    args = parser.parse_args(argv)
    from graph_scale_dynamics.research import replay_grid as R
    held = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    found = R.replay_spec(held, args.engine or ["python"], sizes=args.n, jobs=args.jobs, record=not args.no_record,
                          root=ROOT)
    Path(args.out).write_text(json.dumps(found, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    print(R.words(found))
    return 0 if all(kept["replayed"] and kept["to_the_bit"] == kept["replayed"]
                    for kept in found["engines"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
