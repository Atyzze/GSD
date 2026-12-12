#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CONTRACT = "gsd-repeat-reading-1"
SHOWN = ("d_s", "d_V", "d_B", "d_w", "mean_degree")
RULE = ("two readings of one law at one size on the same seeds repeat each other only where their chains ran the same "
        "moves: where the twin chains of a seed ran another length, or the readings read another number of chains, "
        "they are two runs, not a repeat; a repeat that differs on the same moves is what does not reproduce")


def shown(reading: dict) -> tuple:
    return tuple(None if reading.get(key) is None else round(float(reading[key]), 9) for key in SHOWN)


def reading(dex: dict) -> dict:
    chains: dict[tuple, dict] = defaultdict(dict)
    for row in dex.get("chains") or []:
        if row.get("ran") and row.get("moves"):
            for seen in [row] + list(row.get("again") or []):
                key = (str(seen.get("folder")), str(seen.get("campaign_id")), str(row.get("law")), int(row.get("n") or 0))
                chains[key][(row.get("seed"), str(row.get("chain")))] = int(row.get("moves") or 0)
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in dex.get("rungs") or []:
        groups[(str(row.get("law")), int(row.get("n") or 0))].append(row)
    repeated = {key: rows for key, rows in groups.items() if len(rows) > 1}
    differ = {key: rows for key, rows in repeated.items() if len({shown(row) for row in rows}) > 1}
    why: Counter = Counter()
    same_moves = []
    for (law, n), rows in sorted(differ.items()):
        ran = [chains.get((str(row.get("folder")), str(row.get("campaign_id")), law, n), {}) for row in rows]
        if len({row.get("seeds") for row in rows}) > 1:
            why["another number of seeds"] += 1
        elif any(not found for found in ran):
            why["a reading with no chain in the dex"] += 1
        elif len({frozenset(found) for found in ran}) > 1:
            why["other seeds or starts"] += 1
        elif len({tuple(sorted(found.items())) for found in ran}) > 1:
            why["the same seeds, another run length"] += 1
        else:
            why["the same moves: does not reproduce"] += 1
            same_moves.append({"law": law, "n": n, "campaigns": [str(row.get("campaign_id")) for row in rows]})
    untimed = Counter((str(c.get("campaign_id")), int(c.get("n") or 0)) for c in dex.get("chains") or []
                      if c.get("ran") and c.get("moves") and not c.get("seconds"))
    ran = sum(1 for c in dex.get("chains") or [] if c.get("ran") and c.get("moves"))
    return {"contract": CONTRACT, "rule": RULE, "groups": len(groups), "repeated": len(repeated),
            "differ": len(differ), "laws": len({key[0] for key in differ}), "why": dict(why),
            "does_not_reproduce": same_moves, "untimed": sum(untimed.values()), "ran": ran,
            "untimed_by": [[c, n, k] for (c, n), k in untimed.most_common(10)]}


def said(found: dict) -> str:
    lines = [f"{found['repeated']:,} law-and-size cells are read more than once; "
             f"{found['differ']:,} of them read otherwise ({found['laws']:,} laws):"]
    lines += [f"  {why}: {count:,}" for why, count in sorted(found["why"].items(), key=lambda kv: -kv[1])]
    lines.append(f"chains that ran with no time recorded: {found['untimed']:,} of {found['ran']:,}; the most by campaign "
                 f"and size: " + ", ".join(f"C{c} N={n:,}: {k:,}" for c, n, k in found["untimed_by"][:6]))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="which repeat readings of a dex are repeats, and which chains have no time")
    parser.add_argument("dex", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    from graph_scale_dynamics.operations import dex as D
    found = reading(D.read_in(args.dex))
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(said(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
