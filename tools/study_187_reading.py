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

from tools import conditions_reading as R  # noqa: E402
from tools import study_185_reading as B  # noqa: E402

CONTRACT = "gsd-study-187-reading-1"
CRITERION = "graph_scale_dynamics/resources/readings/study_187_criterion_2.json"
FIRST_SEED = 3
LAW_SHARE, EDGES_AT_LEAST = 0.5, 20
PREDICTED = B.PREDICTED + ("P10", "P11")


def _judge(holds, read: str) -> dict:
    return {"holds": holds, "read": read}


def seeds_by_campaign(root: Path) -> dict[str, set[int]]:
    path = Path(root) / "tables" / "chains.ndjson.gz"
    found: dict[str, set[int]] = {}
    if not path.is_file():
        return found
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                row = json.loads(line)
                found.setdefault(str(row.get("campaign_id")), set()).add(int(row.get("seed") or 0))
    return found


def p10(focus: dict, seeds: dict[str, set[int]]) -> dict:
    home = str((focus.get("dex_check") or {}).get("campaign") or "")
    if not seeds:
        return _judge(None, "no chain has run yet")
    below = {campaign: sorted(s for s in held if s < FIRST_SEED) for campaign, held in seeds.items()
             if campaign != home}
    below = {campaign: held for campaign, held in below.items() if held}
    record = sorted(s for s in seeds.get(home, set()))
    ran = sum(1 for campaign in seeds if campaign != home)
    said = (f"{ran} campaigns besides the dex's ran chains, "
            + ("every one on seeds from 3" if not below else
               "on seeds below 3: " + "; ".join(f"campaign {c} on {s}" for c, s in sorted(below.items())))
            + f"; the dex's campaign ({home or 'not named'}) on seeds {record or 'none yet'}, the record's own")
    if not record:
        return _judge(None if not below else False, said)
    return _judge(not below and all(s < FIRST_SEED for s in record), said)


def p11(focus: dict, recorded: list[dict] | None, root: Path) -> dict:
    from graph_scale_dynamics.operations import seed_edges, zone_search
    if recorded is None:
        return _judge(None, "the dex the folder read in was not given (--recorded <186's dex>)")
    found = seed_edges.compare(recorded, focus.get("zones") or [], n=zone_search.JUDGE_N)
    if found["judged"] < EDGES_AT_LEAST:
        return _judge(None, f"{seed_edges.words(found)}; judged from {EDGES_AT_LEAST}")
    return _judge(found["law_share"] >= LAW_SHARE,
                  f"{seed_edges.words(found)} ({LAW_SHARE:.0%} or more the law's predicted)")


def read(root: Path, recorded: list[dict] | None = None) -> dict:
    root = Path(root)
    focus = R.focus_of(root)
    found = B.read(root)
    found.update(contract=CONTRACT, criterion=CRITERION)
    found["predictions"].update(P10=p10(focus, seeds_by_campaign(root)), P11=p11(focus, recorded, root))
    return found


def verdict(found: dict) -> str:
    judged = [found["predictions"][name]["holds"] for name in PREDICTED]
    return "fails" if False in judged else "passes" if all(h is True for h in judged) else "is not judged yet"


def render(found: dict) -> str:
    said = {True: "holds", False: "fails", None: "not yet"}
    judged = [found["predictions"][name]["holds"] for name in PREDICTED]
    head = (f"Study {found['study']} on build {found['build']} at {found['read_utc']}: by study 187's criterion it "
            f"{verdict(found)} ({sum(1 for h in judged if h is True)} of {len(PREDICTED)} hold, "
            f"{sum(1 for h in judged if h is False)} fail, {sum(1 for h in judged if h is None)} not yet)")
    lines = B.render(found).splitlines()
    body = [line for line in lines[1:] if not line.startswith(("P10 ", "P11 "))]
    extra = [f"{name} {said[found['predictions'][name]['holds']]}: {found['predictions'][name]['read']}"
             for name in ("P10", "P11")]
    at = next((i for i, line in enumerate(body) if line.startswith("P9 ")), len(body) - 1) + 1
    return "\n".join([head] + body[:at] + extra + body[at:])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_187_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a bundle of study 187, unpacked or its .tar.zst")
    parser.add_argument("--recorded", type=Path, help="the dex the folder read in (186's), for P11")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    from tools.replay_bundle import study_root
    from tools.seed_edges import zones_of
    root = args.bundle if args.bundle.is_dir() else study_root(args.bundle)
    found = read(root, zones_of(args.recorded) if args.recorded else None)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(render(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
