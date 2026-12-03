#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

sys.path.insert(0, str(ROOT / "tools"))

from graph_scale_dynamics.research import islands_effect as I  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/islands_effect.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle, a folder or its archive, whose design is in this tree")
    parser.add_argument("--at-most", type=int, default=1024, help="the largest N of a seed run again")
    parser.add_argument("--per-size", type=int, default=4, help="seeds run again at each size, each of its own law")
    parser.add_argument("--engine", default="rust")
    parser.add_argument("--json", help="write the reading here")
    args = parser.parse_args(argv)
    from read_bundle import scratch_dir, unpacked
    root = Path(args.bundle)
    root = unpacked(root, scratch_dir("gsd-islands-")) if root.is_file() else unpacked(root, root)
    found = I.measured(root, ROOT, at_most_n=args.at_most, per_size=args.per_size, engine=args.engine)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(f"{found['coupled_seeds']:,} seeds of {found['bundle']} to N={found['at_most_n']:,} skipped a chain when the "
          f"chain from empty reached the cap ({', '.join(f'{int(n):,}: {c:,}' for n, c in found['by_size'].items())}); "
          f"{found['run']} run again both ways: {found['tied_to_the_bit']} tied to the bit with the record; as islands "
          f"{found['recorded_chains_the_same']} of {found['recorded_chains']} recorded chains the same and "
          f"{found['chains_run_only_as_islands']} of {found['chains_skipped_tied']} skipped chains run")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
