#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CONTRACT = "gsd-twin-split-reading-1"
CHAINS = "tables/chains.ndjson.gz"
CERTIFIED, UNREAD = "certified", "unread"
TWIN_ALONE, TWIN_AMONG, WITHOUT_TWIN, NONE_NAMED = (
    "the twin split alone", "the twin split among others", "refused without the twin split",
    "refused, no chain named")
VERDICTS = (CERTIFIED, TWIN_ALONE, TWIN_AMONG, WITHOUT_TWIN, NONE_NAMED, UNREAD)


def twin_codes() -> frozenset:
    from graph_scale_dynamics.scaleflow.equilibration import CHAINS_DISAGREED_CODES
    return CHAINS_DISAGREED_CODES


def rows_of(raw: bytes | None):
    if not raw:
        return
    for line in gzip.decompress(raw).decode("utf-8").splitlines():
        if line.strip():
            yield json.loads(line)


def seeds_of(rows) -> dict:
    seeds: dict = {}
    for row in rows:
        if not row.get("job_id"):
            continue
        seed = seeds.setdefault(str(row["job_id"]), {
            "n": row.get("n"), "campaign_id": row.get("campaign_id"), "law": row.get("candidate_id"),
            "ended": row.get("seed_ended"), "certified": row.get("certified"), "held_by": {}})
        if row.get("held_by"):
            seed["held_by"][str(row.get("chain"))] = sorted(str(code) for code in row["held_by"])
    return seeds


def verdict_of(seed: dict, twin: frozenset) -> str:
    if seed["certified"] is None:
        return UNREAD
    if seed["certified"]:
        return CERTIFIED
    codes = {code for held in seed["held_by"].values() for code in held}
    if not codes:
        return NONE_NAMED
    if codes & twin:
        return TWIN_ALONE if codes <= twin else TWIN_AMONG
    return WITHOUT_TWIN


def reading(rows) -> dict:
    twin = twin_codes()
    seeds = seeds_of(rows)
    by_size: dict = {}
    by_ending: dict = {}
    alone: list = []
    for job, seed in sorted(seeds.items()):
        verdict = verdict_of(seed, twin)
        size = by_size.setdefault(str(seed["n"]), {name: 0 for name in VERDICTS})
        size[verdict] += 1
        if verdict not in (CERTIFIED, UNREAD):
            ending = by_ending.setdefault(str(seed["ended"]), {name: 0 for name in VERDICTS})
            ending[verdict] += 1
        if verdict == TWIN_ALONE:
            alone.append({"job_id": job, "n": seed["n"], "law": seed["law"], "ended": seed["ended"],
                          "held_by": seed["held_by"]})
    total = {name: sum(size[name] for size in by_size.values()) for name in VERDICTS}
    refused = sum(total[name] for name in (TWIN_ALONE, TWIN_AMONG, WITHOUT_TWIN, NONE_NAMED))
    return {"contract": CONTRACT, "seeds": len(seeds), "refused": refused, "total": total,
            "share_refused_by_the_twin_split_alone": (total[TWIN_ALONE] / refused) if refused else None,
            "by_size": dict(sorted(by_size.items(), key=lambda item: int(item[0]) if item[0].isdigit() else 0)),
            "by_ending": by_ending, "twin_split_alone": alone,
            "read_on": "each refused seed's last check, the failures its chains are held back by "
                       "(`tables/chains.ndjson.gz`, `held_by`)"}


def lines(found: dict) -> list[str]:
    out = [f"{found['seeds']:,} seeds, {found['refused']:,} refused at their last check"]
    if found["refused"] and found["total"][NONE_NAMED] == found["refused"]:
        out.append("no refused seed names a chain: the records of a build before 1017 keep each failure's code "
                   "without its chains, so the twin split is not told from the rest here")
    share = found["share_refused_by_the_twin_split_alone"]
    if share is not None:
        out.append(f"the twin split alone refused {found['total'][TWIN_ALONE]:,} of them ({100.0 * share:.1f}%), "
                   f"among other failures {found['total'][TWIN_AMONG]:,}")
    out.append("N | " + " | ".join(VERDICTS))
    for n, counts in found["by_size"].items():
        out.append(f"{n} | " + " | ".join(f"{counts[name]:,}" for name in VERDICTS))
    return out


def fetch(path: Path) -> bytes | None:
    from graph_scale_dynamics.operations import dex as D
    found = D.files(Path(path), (CHAINS,))
    if CHAINS not in found:
        raise ValueError(f"{path} carries no {CHAINS}: a bundle made before 1010 names no chain's failures")
    return found[CHAINS]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/twin_split_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle, its .tar.zst or its folder")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = reading(rows_of(fetch(Path(args.bundle))))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
