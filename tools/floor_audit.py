#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.scheduling import run_length_floor as F  # noqa: E402

CHAINS = "tables/chains.ndjson.gz"
BY_START_FROM = 1123


def chains_of(bundle: Path):
    from graph_scale_dynamics.operations import dex as D
    from tools.behaviour_reading import lines_of
    return list(lines_of(D.files(Path(bundle), (CHAINS,))[CHAINS]))


def start_of(bundle: Path) -> int | None:
    from graph_scale_dynamics.operations import dex as D
    raw = D.files(Path(bundle), ("study.json",)).get("study.json")
    starts = set()
    for campaign in (json.loads(raw) if raw else {}).get("campaigns") or []:
        named = (campaign.get("study_design") or {}).get("design")
        if not named or not (ROOT / named).is_file():
            continue
        design = json.loads((ROOT / named).read_text(encoding="utf-8"))
        index = (campaign.get("study_design") or {}).get("campaign")
        entries = design.get("campaigns") or []
        parts = [design] + ([entries[index]] if isinstance(index, int) and 0 <= index < len(entries) else [])
        for part in parts:
            if F.armed_from(part) is not None:
                starts.add(F.armed_from(part))
    return min(starts) if starts else None


def asked_by_start(bundle: Path) -> bool:
    from graph_scale_dynamics.operations import dex as D
    raw = D.files(Path(bundle), ("study.json",)).get("study.json")
    return int((json.loads(raw) if raw else {}).get("build_number") or BY_START_FROM) >= BY_START_FROM


def said(found: dict) -> list[str]:
    under = found["under"]
    out = [f"{sum(under.values()):,} of {found['seeds']:,} seeds of a law from N={found['from']:,} on ended with their longest chain short of "
           f"the most a smaller size of the law ran"]
    out += [f"  {count:,} {why}" for why, count in under.items()]
    out += [f"  missed: {one['law'][:12]} at N={one['n']:,}, campaign {one['campaign_id']}, seed {one['seed']}: "
            f"{one['moves_a_node']:,} moves a node against {one['floor']:,}" for one in found["missed"]]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/floor_audit.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle's folder or its .tar.zst")
    parser.add_argument("--from", dest="start", type=int, help="the size the floor holds from; default: the bundle's design")
    parser.add_argument("--json", help="write the audit as JSON here")
    args = parser.parse_args(argv)
    start = args.start or start_of(Path(args.bundle))
    if start is None:
        print("the bundle's design names no size the floor holds from: give --from")
        return 2
    found = F.audit(chains_of(Path(args.bundle)), start, by_start=asked_by_start(Path(args.bundle)))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(said(found)))
    return 3 if found["under"][F.AUDIT[3]] else 0


if __name__ == "__main__":
    raise SystemExit(main())
