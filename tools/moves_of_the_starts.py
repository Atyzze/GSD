#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import frozen_paper as FP  # noqa: E402

STARTS = (FP.EMPTY, "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
SIZES = (64, 256, 1024, 4096, 16384, 65536)
SAID = "every distinct move of each start whose nodes are alike, by size: what one add, delete or swap does to each count of the graph, worked out with the engine's own counts"


def settled_from(sizes: dict[str, dict]) -> int:
    order = sorted(int(n) for n in sizes)
    last = sizes[str(order[-1])]
    return min(n for n in order if all(sizes[str(later)] == last for later in order if later >= n))


def made(starts, sizes, *, log=print) -> dict:
    out = {}
    for name in starts:
        held = {}
        for n in sizes:
            held[str(n)] = FP.worked_out(name, n)
            log(f"{name} N={n:,}: degree {held[str(n)]['degree']}, " + ", ".join(f"{len(held[str(n)][kind])} {kind}s" for kind in FP.KINDS), flush=True)
        settled = settled_from(held)
        out[name] = {"settled_from": settled, "sizes": {n: row for n, row in held.items() if int(n) <= settled}}
    return {"contract": FP.TABLE_CONTRACT, "said": SAID, "counts": list(FP.COUNTS), "near_steps": FP.NEAR_STEPS, "worked_out_to": max(sizes), "starts": out}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=SAID)
    parser.add_argument("--out", type=Path, default=None, help="where the list is written (default: the tree's own)")
    parser.add_argument("--sizes", type=int, nargs="+", default=list(SIZES))
    parser.add_argument("--starts", nargs="+", default=list(STARTS))
    args = parser.parse_args(argv)
    from graph_scale_dynamics.resources import committed
    out = args.out or committed.path(FP.TABLE)
    found = made(args.starts, sorted(args.sizes))
    out.write_text(json.dumps(found, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")
    print(f"{out}: {out.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
