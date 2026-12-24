#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.resources import committed  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402
from tools import study_195_reading as S195  # noqa: E402
from tools import study_199_reading as S199  # noqa: E402
from tools import study_200_reading as S200  # noqa: E402

STUDY = "201"
NAMES = {"Q1": "no run is recorded before its end", "Q2": "the lattice law ends as a closed square lattice from every start", "Q3": "a run of the dex at its record's own length that never went quiet is its record to the bit",
         "Q4": "197's V1, V3, V4 and V5 hold here"}
BARS = tuple(NAMES)
QUIET = "quiet_from_sweep"


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def quiet(chains: list[dict]) -> dict:
    out = {}
    for n in sorted({int(row["n"]) for row in chains if row.get("ran")}):
        ran = [row for row in chains if row.get("ran") and int(row["n"]) == n]
        went = sorted(int(row[QUIET]) for row in ran if row.get(QUIET) is not None)
        out[str(n)] = {"runs": len(ran), "quiet": len(went), "middle_sweep": None if not went else int(statistics.median(went)), "core_hours": round(sum(float(row.get("seconds") or 0.0) for row in ran) / 3600.0, 2)}
    return out


def reading(bundle: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    bundle = Path(bundle)
    tables = {name: list(S194.table(bundle, name)) for name in ("chains", "readings", "laws", "runs")}
    found = D.files(bundle, ("study.json", "focus.json"))
    study, focus = json.loads(found["study.json"]), json.loads(found.get("focus.json") or "{}")
    members = {str(row["candidate_id"]): row for row in tables["laws"]}
    out = {"study": STUDY, "bundle": bundle.name, "Q1": S200.y1(tables["chains"]), "Q2": S199.x2(S199.seeds_of(tables["chains"]), criterion()["bars"]["Q2"]),
           "Q3": S195.t1(focus.get("dex_check") or {}, members), "Q4": S199.x4(tables, study, members), "reported": dict(S200.reported(tables["chains"], tables["runs"]), quiet=quiet(tables["chains"]))}
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar])
    return out


def lines(found: dict) -> list[str]:
    more = found["reported"]
    out = [f"{bar}, {NAMES[bar]}, {S194.word(found[bar], True)}: {found[bar]['read']}" for bar in BARS]
    out.append(f"{more['core_hours']:g} core hours; engines {more['engines']}")
    out += [f"N={int(n):,}: {one['quiet']:,} of {one['runs']:,} runs went quiet" + ("" if one["middle_sweep"] is None else f", half of them by sweep {one['middle_sweep']:,}") + f"; {one['core_hours']:g} core hours" for n, one in more["quiet"].items()]
    return out + [f"longest: {law[:8]} N={n:,} {start} seed {seed}, {sweeps:,} sweeps in {seconds:,.0f} s" for law, n, start, seed, sweeps, seconds in more["longest"][:5]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_201_reading.py: see docs/TOOLS.md")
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
