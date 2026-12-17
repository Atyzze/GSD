from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

CONTRACT = "gsd-stopped-by-empty-1"
EMPTY, SEEDS = "empty", 3


def stopped(laws) -> dict[tuple[str, str], int]:
    out = {}
    for row in laws:
        decision = row.get("decision") or {}
        if decision.get("action") == "stop" and decision.get("rule") == "refused" and decision.get("at_n"):
            out[(str(row["campaign_id"]), str(row["candidate_id"]))] = int(decision["at_n"])
    return out


def at_rest(chains, at: dict[tuple[str, str], int], seeds: int = SEEDS) -> dict[tuple[str, str], set[str]]:
    held: dict = collections.defaultdict(dict)
    for row in chains:
        key = (str(row["campaign_id"]), str(row["candidate_id"]))
        if at.get(key) != int(row["n"]):
            continue
        one = (str(row["chain"]), str(row["seed"]))
        before = held[key].get(one)
        if before is None or int(row.get("sweeps_multiplier") or 0) > int(before.get("sweeps_multiplier") or 0):
            held[key][one] = row
    out = {}
    for key, rows in held.items():
        by_start: dict = collections.defaultdict(list)
        for (start, _seed), row in rows.items():
            by_start[start].append(row.get("refused_alone") is None and (start == EMPTY or not row.get("ended_at_cap")))
        out[key] = {start for start, rest in by_start.items() if len(rest) >= seeds and all(rest)}
    return out


def found(laws, chains) -> dict:
    at = stopped(laws)
    rest = at_rest(chains, at)
    rows = [{"campaign_id": campaign, "law": law, "n": n, "starts_at_rest": sorted(rest[(campaign, law)])}
            for (campaign, law), n in at.items() if (campaign, law) in rest and EMPTY not in rest[(campaign, law)]]
    rows.sort(key=lambda row: (row["n"], row["law"]))
    return {"contract": CONTRACT, "stopped": len(at), "by_empty": len(rows),
            "laws": [row for row in rows if row["starts_at_rest"]],
            "by_n": dict(sorted(collections.Counter(row["n"] for row in rows if row["starts_at_rest"]).items()))}


def reading(bundle: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    from tools.behaviour_reading import lines_of
    names = ("tables/laws.ndjson.gz", "tables/chains.ndjson.gz")
    held = D.files(Path(bundle), names)
    return dict(found(*(lines_of(held[name]) for name in names)), bundle=Path(bundle).name)


def lines(read: dict) -> list[str]:
    sizes = ", ".join(f"{count} at N={n:,}" for n, count in read["by_n"].items())
    return [f"{read['stopped']} laws stopped at a size not at rest, {read['by_empty']} of them with the start from empty itself "
            f"not at rest; {len(read['laws'])} of those had another start at rest short of the degree cap" + (f" ({sizes})" if sizes else "")
            ] + [f"  {row['law'][:12]} of campaign {row['campaign_id']} at N={row['n']:,}: {', '.join(row['starts_at_rest'])}"
                 for row in read["laws"]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/stopped_by_empty.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle's folder or its .tar.zst")
    parser.add_argument("--json", help="write the laws as JSON here")
    args = parser.parse_args(argv)
    read = reading(Path(args.bundle))
    if args.json:
        Path(args.json).write_text(json.dumps(read, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(read)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
