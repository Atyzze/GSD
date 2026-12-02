#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def laws_of(path) -> list[dict]:
    from graph_scale_dynamics.operations import dex as D
    held = D.files(path, (D.NAME,))
    if D.NAME not in held:
        raise ValueError(f"{path} is not a dex: it holds no {D.NAME}")
    out = []
    for zone in json.loads(held[D.NAME]).get("zones") or []:
        for law, entry in (zone.get("laws") or {}).items():
            starts = ((entry.get("conditions") or {}).get("starts")) or {}
            if entry.get("spec") and starts:
                out.append({"law": law, "zone": zone.get("zone"), "spec": entry["spec"],
                            "recorded": {start: (read or {}).get("state") for start, read in starts.items()},
                            "n": (entry.get("conditions") or {}).get("n")})
    return out


def main(argv=None) -> int:
    from graph_scale_dynamics.operations import paper_keepers as P
    parser = argparse.ArgumentParser(prog="tools/paper_keepers.py", description="see docs/TOOLS.md")
    parser.add_argument("dex")
    parser.add_argument("--n", type=int, default=64, help="the lattices' size on paper")
    parser.add_argument("--zero-only", action="store_true", help="only the laws at zero temperature")
    parser.add_argument("--new-since", help="only the laws this other dex does not hold (the criterion's new laws)")
    parser.add_argument("--json", required=True)
    args = parser.parse_args(argv)
    try:
        laws = laws_of(args.dex)
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    if args.new_since:
        held = {entry["law"] for entry in laws_of(args.new_since)}
        laws = [entry for entry in laws if entry["law"] not in held]
    rows, began = [], time.monotonic()
    for entry in laws:
        if args.zero_only and not (entry["spec"].get("dynamics") or {}).get("zero_temperature"):
            continue
        try:
            read = P.read_law(entry["spec"], args.n)
        except (KeyError, ValueError) as exc:
            rows.append(dict(entry, paper=None, refused=str(exc)[:200]))
            continue
        rows.append(dict(entry, paper=read))
    found = P.scored(rows)
    from graph_scale_dynamics.operations import compressed_classes as C
    from graph_scale_dynamics.operations import dex as D
    dark = C.compress(json.loads(D.files(args.dex, (D.NAME,))[D.NAME]).get("zones") or [])["dark"]
    judged = P.judged(found, dark)
    Path(args.json).write_text(json.dumps({"contract": P.CONTRACT, "n": args.n, "laws": rows, "scored": found,
                                           "dark": dark, "judged": judged}, indent=1, default=str) + "\n",
                               encoding="utf-8")
    print(f"{len(rows)} laws read on paper at N={args.n} in {time.monotonic() - began:.0f} s")
    print(P.words(found))
    said = {True: "holds", False: "fails", None: "not judged"}
    print(f"by {P.CRITERION}: " + ", ".join(f"{name} {said[holds]}" for name, holds in judged.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
