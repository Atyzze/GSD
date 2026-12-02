#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def zones_of(path) -> list[dict]:
    from graph_scale_dynamics.operations import dex as D
    path = Path(path)
    held = D.files(path, (D.NAME, D.FOCUS))
    if D.NAME in held:
        return list(json.loads(held[D.NAME]).get("zones") or [])
    if D.FOCUS in held:
        return list(json.loads(held[D.FOCUS]).get("zones") or [])
    raise ValueError(f"{path} is neither a dex nor a study's bundle: it holds no {D.NAME} and no {D.FOCUS}")


def main(argv=None) -> int:
    from graph_scale_dynamics.operations import seed_edges, zone_search
    parser = argparse.ArgumentParser(prog="tools/seed_edges.py", description="see docs/TOOLS.md")
    parser.add_argument("recorded", help="the dex (or a study's bundle) whose zones' edges were found on the first seeds")
    parser.add_argument("again", help="the dex (or a study's bundle) that searched the same zones on other seeds")
    parser.add_argument("--n", type=int, default=zone_search.JUDGE_N, help="the size the edges were found at")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    try:
        found = seed_edges.compare(zones_of(args.recorded), zones_of(args.again), n=args.n)
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    print(seed_edges.words(found))
    for zone in found["zones"]:
        if not zone["read"]:
            continue
        said = ", ".join(f"{edge['param']} {'+' if edge['sign'] > 0 else '-'}: {edge['verdict']}"
                         + (f" ({edge['steps_apart']:g} steps)" if edge.get("steps_apart") else "")
                         for edge in zone["edges"])
        print(f"  zone {zone['zone']} {zone['label'] or str(zone['centre'])[:12]}: {said}")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
