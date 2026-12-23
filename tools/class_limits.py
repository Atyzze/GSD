#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import class_limits as CL  # noqa: E402
from graph_scale_dynamics.research import limit_sweep as LS  # noqa: E402


def one(law: str, spec: dict) -> tuple[str, dict, float]:
    from graph_scale_dynamics.services.worker import engine_rs
    began = time.monotonic()
    return law, LS.Sweep(spec, LS.OnEngine(law, engine_rs.run_simulation)).reading(), time.monotonic() - began


def chosen(document: dict, asked: list[str]) -> dict[str, dict]:
    laws = {str(entry["law"]): entry["spec"] for entry in (document["laws"].values() if isinstance(document["laws"], dict) else document["laws"])}
    if not asked:
        centres = {str(row["centre"]) for row in ((document.get("classes") or {}).get("table") or {}).get("classes") or [] if row.get("centre")}
        return {law: laws[law] for law in sorted(centres) if law in laws}
    found = {law: spec for law, spec in laws.items() if any(law.startswith(one) for one in asked)}
    if not found:
        raise SystemExit(f"no law of this dex begins with {' or '.join(asked)}")
    return found


def summed(laws: dict[str, dict], made: dict[str, dict]) -> str:
    edges = [edge for law, reading in made.items() for edge in LS.beside_paper(laws[law], reading)]
    if not edges:
        return "no edge in a weight at zero temperature"
    first = [edge for edge in edges if edge["locked_first"]]
    told = "; ".join(f"{sum(edge['kind'] == kind for edge in edges)} {kind}, {sum(edge['chance'].get(kind, 0.0) for edge in edges):.1f} by chance" for kind in (LS.LOCK, LS.UNLOCKED, LS.TURNS))
    return (f"{len(edges)} edges in the weights of the laws at zero temperature: {told}; {sum(edge['kind'] == LS.NEITHER for edge in edges)} {LS.NEITHER}. Where a locked start is the first to change, "
            f"{sum(edge['kind'] == LS.LOCK for edge in first)} of {len(first)} on its edge. {sum(edge['again'] for edge in edges)} of {len(edges)} the same on another seed")


def seeds(made: dict[str, dict]) -> str:
    found = [(law, start, by) for law, reading in made.items() for start, by in (reading.get("seeds") or {}).items()]
    if not found:
        return "no law was run on more seeds"
    split = [(law, start, by) for law, start, by in found if len(by) > 1]
    return (f"as drawn, on {sum(found[0][2].values())} seeds: {len(split)} of {len(found)} starts end more than one way, on {len({law for law, _start, _by in split})} of {len({law for law, _start, _by in found})} laws"
            + "".join(f"\n  {law[:12]} {start}: " + ", ".join(f"{word} {count}" for word, count in sorted(by.items(), key=lambda one: -one[1])) for law, start, by in split))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/class_limits.py: see docs/TOOLS.md")
    parser.add_argument("dex", help="a dex: its .zip or its folder")
    parser.add_argument("--law", action="append", default=[], help="a law's id or its first characters; without one, the centre of every class")
    parser.add_argument("--paper", action="store_true", help="only what is worked out, nothing run")
    parser.add_argument("--read", type=Path, help="count the edges of a file --json wrote, beside the ones worked out, and run nothing")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--json", type=Path, help=f"write what was run here, in the form of {LS.NAME}")
    args = parser.parse_args(argv)
    from graph_scale_dynamics.operations import dex as D
    laws = chosen(D.read_part(args.dex), args.law)
    if args.paper:
        for law, spec in laws.items():
            print(json.dumps({"law": law, **CL.page(spec)}, sort_keys=True))
        return 0
    if args.read:
        held = json.loads(args.read.read_text(encoding="utf-8"))["laws"]
        every = chosen(D.read_part(args.dex), list(held))
        print(summed(every, {law: reading for law, reading in held.items() if law in every}))
        print(seeds(held))
        return 0
    made: dict[str, dict] = {}
    with ProcessPoolExecutor(args.workers) as pool:
        for done in as_completed([pool.submit(one, law, spec) for law, spec in laws.items()]):
            law, reading, seconds = done.result()
            made[law] = reading
            print(f"{law[:12]}: {reading['runs']:,} runs, {reading['told']:,} more told by them, {seconds / 60.0:.1f} min; {len(made)} of {len(laws)} laws", flush=True)
            if args.json:
                args.json.write_text(json.dumps({"contract": LS.CONTRACT, "n": LS.AT_N, "sweeps": LS.SWEEPS, "laws": made}, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    print(summed(laws, made))
    print(seeds(made))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
