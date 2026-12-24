#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.resources import committed  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402
from tools import study_195_reading as S195  # noqa: E402
from tools import study_199_reading as S199  # noqa: E402

STUDY = "200"
NAMES = {"Y1": "no run is recorded before its end", "Y2": "the lattice law ends as the closed square lattice from every start", "Y3": "a run of the dex at its record's own length is its record to the bit",
         "Y4": "197's V1, V3, V4 and V5 hold here"}
BARS = tuple(NAMES)


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def y1(chains: list[dict]) -> dict:
    ran = [row for row in chains if row.get("ran")]
    ends = collections.Counter(S199.ends_as([row]) for row in ran)
    early = [[str(row["candidate_id"]), int(row["n"]), str(row["chain"]), row.get("seed"), row.get("seed_ended")] for row in ran if S199.ends_as([row]) == S199.GOES_ON]
    return {"holds": False if early else True if ran else None, "early": early[:20],
            "read": f"of {len(ran):,} runs recorded {ends[S199.SETTLED]:,} settled, {ends[S199.AT_THE_CAP]:,} hit the degree cap and {len(early):,} were recorded before their end"}


def reported(chains: list[dict], attempts: list[dict]) -> dict:
    ran = [row for row in chains if row.get("ran")]
    turns = collections.Counter(collections.Counter(str(row.get("job_id")) for row in attempts).values())
    longest = sorted(ran, key=lambda row: -float(row.get("seconds") or 0.0))[:20]
    return {"core_hours": round(sum(float(row.get("seconds") or 0.0) for row in ran) / 3600.0, 2), "runs_by_turns": {str(k): v for k, v in sorted(turns.items())},
            "sources": dict(sorted(collections.Counter(str(row.get("random_source")) for row in ran).items())), "engines": dict(sorted(collections.Counter(str(row.get("engine")) for row in ran).items())),
            "longest": [[str(row["candidate_id"]), int(row["n"]), str(row["chain"]), row.get("seed"), int(row.get("moves") or 0) // int(row["n"]), round(float(row.get("seconds") or 0.0), 1)] for row in longest]}


def reading(bundle: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    bundle = Path(bundle)
    tables = {name: list(S194.table(bundle, name)) for name in ("chains", "readings", "laws", "runs")}
    found = D.files(bundle, ("study.json", "focus.json"))
    study, focus = json.loads(found["study.json"]), json.loads(found.get("focus.json") or "{}")
    members = {str(row["candidate_id"]): row for row in tables["laws"]}
    out = {"study": STUDY, "bundle": bundle.name, "Y1": y1(tables["chains"]), "Y2": S199.x2(S199.seeds_of(tables["chains"]), criterion()["bars"]["Y2"]),
           "Y3": S195.t1(focus.get("dex_check") or {}, members), "Y4": S199.x4(tables, study, members), "reported": reported(tables["chains"], tables["runs"])}
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar])
    return out


def lines(found: dict) -> list[str]:
    more = found["reported"]
    out = [f"{bar}, {NAMES[bar]}, {S194.word(found[bar], True)}: {found[bar]['read']}" for bar in BARS]
    out.append(f"{more['core_hours']:g} core hours; engines {more['engines']}; random numbers from {more['sources']}")
    return out + [f"longest: {law[:8]} N={n:,} {start} seed {seed}, {sweeps:,} sweeps in {seconds:,.0f} s" for law, n, start, seed, sweeps, seconds in more["longest"][:5]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_200_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study's log: its folder or its .zip")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = reading(Path(args.bundle))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
