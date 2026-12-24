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
from tools import study_196_reading as S196  # noqa: E402
from tools import study_197_reading as S197  # noqa: E402

STUDY = "199"
NAMES = {"X1": "no chain is given up", "X2": "the lattice law ends as the closed square lattice from every start", "X3": "a chain of the dex at its record's own length is its record to the bit",
         "X4": "197's V1, V3, V4 and V5 hold here"}
BARS = tuple(NAMES)
SETTLED, AT_THE_CAP, GOES_ON = "settled", "hit the degree cap", "go on"


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def _verdict(holds, read: str, **more) -> dict:
    return dict({"holds": holds, "read": read}, **more)


def seeds_of(chains: list[dict]) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = {}
    for row in chains:
        if row.get("ran"):
            out.setdefault((str(row["candidate_id"]), int(row["n"]), str(row["chain"]), row.get("seed")), []).append(row)
    return {key: sorted(rows, key=lambda row: int(row.get("moves") or 0)) for key, rows in out.items()}


def ends_as(rows: list[dict]) -> str:
    return SETTLED if any(row.get("certified") for row in rows) else AT_THE_CAP if any(row.get("ended_at_cap") for row in rows) else GOES_ON


def x1(seeds: dict[tuple, list[dict]], runs: list[dict]) -> dict:
    from graph_scale_dynamics.operations import to_the_end
    counts = collections.Counter(ends_as(rows) for rows in seeds.values())
    failed = sorted({(str(row["candidate_id"]), int(row["n"]), row.get("seed")) for row in runs if row.get("requested_by") == to_the_end.BY and row.get("status") == "failed"})
    holds = False if failed else None if counts[GOES_ON] or not seeds else True
    return _verdict(holds, f"of {len(seeds):,} chains {counts[SETTLED]:,} settled, {counts[AT_THE_CAP]:,} hit the degree cap and {counts[GOES_ON]:,} go on; {len(failed):,} failed on the way",
                    failed=[list(one) for one in failed[:20]], ends=dict(counts))


def x2(seeds: dict[tuple, list[dict]], bar: dict) -> dict:
    ran, open_, other, starts = 0, 0, [], set()
    for (law, n, start, seed), rows in seeds.items():
        if not law.startswith(str(bar["law"])) or n not in bar["sizes"]:
            continue
        ran += 1
        if ends_as(rows) != SETTLED:
            open_ += 1
            continue
        end = next(row for row in reversed(rows) if row.get("certified"))
        if int(end.get("final_edges") or 0) != int(bar["links_a_node"]) * n // 2 or int(end.get("max_degree") or 0) != int(bar["links_a_node"]):
            other.append([start, n, seed, end.get("final_edges"), end.get("max_degree")])
        elif n == min(bar["sizes"]):
            starts.add(start)
    whole = len(starts) == int(bar["starts"]) and not open_
    return _verdict(False if other else True if whole else None, f"{ran:,} chains of it ran, {open_:,} go on, {len(other):,} settled as something else; at N={min(bar['sizes']):,} {len(starts)} of {bar['starts']} starts "
                    "ended as the closed lattice", other=other[:20])


def x4(tables: dict, study: dict, members: dict[str, dict]) -> dict:
    mine, ended = S196.drawn(tables["laws"], study)
    drawn = {str(row["candidate_id"]) for row in mine}
    blind, said = [row for row in tables["chains"] if str(row["candidate_id"]) in drawn], S197.paper(tables["chains"], members)
    found = {"V1": S197.v1(S197.by_law(blind), ended, [int(n) for n in S197.criterion()["bars"]["V1"]["sizes"]]), "V3": S197.v3(said), "V4": S197.v4(said),
             "V5": S195.t7(tables["chains"], tables["readings"], members, {}, False)}
    failed = [name for name, one in found.items() if one["holds"] is False]
    return _verdict(False if failed else None if any(one["holds"] is None for one in found.values()) else True, "; ".join(f"{name} {S194.word(one, True)}: {one['read']}" for name, one in found.items()), bars=found)


def reported(seeds: dict[tuple, list[dict]]) -> dict:
    rounds, hours = collections.Counter(len(rows) for rows in seeds.values()), collections.Counter()
    for rows in seeds.values():
        for at, row in enumerate(rows, 1):
            hours[at] += float(row.get("seconds") or 0.0) / 3600.0
    longest = sorted(seeds.items(), key=lambda item: -int(item[1][-1].get("moves") or 0) / max(1, item[0][1]))[:20]
    return {"chains_by_runs": {str(k): v for k, v in sorted(rounds.items())}, "core_hours_by_run": {str(k): round(v, 2) for k, v in sorted(hours.items())},
            "longest": [[law, n, start, seed, int(rows[-1].get("moves") or 0) // n, ends_as(rows)] for (law, n, start, seed), rows in longest]}


def reading(bundle: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    bundle, bars = Path(bundle), criterion()["bars"]
    tables = {name: list(S194.table(bundle, name)) for name in ("chains", "readings", "laws", "runs")}
    found = D.files(bundle, ("study.json", "focus.json"))
    study, focus = json.loads(found["study.json"]), json.loads(found.get("focus.json") or "{}")
    members, seeds = {str(row["candidate_id"]): row for row in tables["laws"]}, seeds_of(tables["chains"])
    out = {"study": STUDY, "bundle": bundle.name, "X1": x1(seeds, tables["runs"]), "X2": x2(seeds, bars["X2"]), "X3": S195.t1(focus.get("dex_check") or {}, members), "X4": x4(tables, study, members),
           "reported": reported(seeds)}
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar])
    return out


def lines(found: dict) -> list[str]:
    more = found["reported"]
    out = [f"{bar}, {NAMES[bar]}, {S194.word(found[bar], True)}: {found[bar]['read']}" for bar in BARS]
    out.append("chains by how many runs they took: " + ", ".join(f"{k}: {v:,} ({more['core_hours_by_run'][k]:g} core hours in that run)" for k, v in more["chains_by_runs"].items()))
    return out + [f"longest: {law[:8]} N={n:,} {start} seed {seed}, {sweeps:,} sweeps, {end}" for law, n, start, seed, sweeps, end in more["longest"][:5]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_199_reading.py: see docs/TOOLS.md")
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
