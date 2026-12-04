#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import reach_geometry as G  # noqa: E402

CRITERION = ROOT / "graph_scale_dynamics" / "resources" / "readings" / G.CRITERION
STARTS = {G.EMPTY: "from empty", G.WHOLE: "the torus given"}


def criterion() -> dict:
    return json.loads(CRITERION.read_text(encoding="utf-8"))


def _one(job: tuple) -> dict:
    n, seed, name, probe = job
    arm = next(arm for arm in criterion()["arms"] if arm["name"] == name)
    return G.run_one(n, seed, arm, probe=probe)


def run(args) -> int:
    from multiprocessing import Pool
    found = criterion()
    wanted = G.jobs(found)
    out = Path(args.out)
    done = json.loads(out.read_text(encoding="utf-8"))["records"] if out.is_file() else []
    have = {G.key_of(record) for record in done}
    left = [job for job in wanted if job[:3] not in have]
    print(f"{len(wanted)} runs named by the criterion, {len(have)} done, {len(left)} to run on {args.jobs} cores",
          flush=True)
    with Pool(processes=int(args.jobs)) as pool:
        for record in pool.imap_unordered(_one, left):
            done.append(record)
            out.write_text(json.dumps({"contract": G.CONTRACT, "criterion": found["contract"], "records": done}) + "\n",
                           encoding="utf-8")
            empty = record["chains"][G.EMPTY]
            print(f"N={record['n']} seed {record['seed']}, {record['arm']}, on the {record['engine']} engine: from "
                  f"empty {empty['energy'] / record['torus_energy']:.3f} of the torus's energy, "
                  f"{empty['squares'] / record['n']:.3f} squares a node", flush=True)
    return 0


def _number(value, digits: int = 3) -> str:
    return "" if value is None else f"{value:.{digits}f}"


def render(judged: dict, found: dict, source: str) -> str:
    said = {True: "holds", False: "fails", None: "not read"}
    lines = ["# Can the moves reach a geometry: P1 from empty, longer and cooled", "",
             f"Read by `tools/reach_geometry.py judge` from `{source}` against "
             f"`graph_scale_dynamics/resources/readings/{G.CRITERION}` (committed {found['committed_utc']}, before any "
             "run of its seeds).", "", "| | prediction | |", "|---|---|---|"]
    lines += [f"| {name} | {found['predictions'][name]} | **{said[judged['holds'][name]]}** |"
              for name in found["predictions"]]
    lines += ["", "## The best end by size", "", "| N | arm | share of the torus's energy | squares a node | reached by |",
              "|---|---|---|---|---|"]
    lines += [f"| {int(n):,} | {b['arm']} | {b['energy_share']:.3f} | {b['squares_a_node']:.3f} | "
              f"{', '.join(b['reached_by']) or 'no arm'} |" for n, b in judged["best"].items()]
    lines += ["", "## Every arm", "",
              "| arm | N | start | seeds | share of the torus's energy, median (least to most) | at its energy | "
              "squares a node | degree 4 | mean degree | d_s (plain) | half-volume radius (plain) |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in judged["summary"]:
        probes = ("", "") if r["radius"] is None else (
            f"{'refused' if r['d_s'] is None else _number(r['d_s'], 2)} ({_number(r['plain_d_s'], 2)})",
            f"{_number(r['radius'], 1)} ({_number(r['plain_radius'], 1)})")
        lines.append(f"| {r['arm']} | {r['n']:,} | {STARTS[r['start']]} | {r['seeds']} | {r['energy_share']:.3f} "
                     f"({r['energy_share_least']:.3f} to {r['energy_share_most']:.3f}) | {r['at_the_torus_energy']} | "
                     f"{r['squares_a_node']:.3f} | {r['degree_four_share']:.1%} | {r['mean_degree']:.2f} | "
                     f"{probes[0]} | {probes[1]} |")
    lines += ["", f"What follows, as the criterion committed it: {found['what_follows']}.", ""]
    return "\n".join(lines)


def judge(args) -> int:
    found = criterion()
    records = json.loads(Path(args.results).read_text(encoding="utf-8"))["records"]
    wanted = {job[:3] for job in G.jobs(found)}
    have = {G.key_of(record) for record in records}
    if wanted - have:
        print(f"{len(wanted - have)} of the criterion's {len(wanted)} runs are not in {args.results}: not judged")
        return 1
    judged = G.judged([record for record in records if G.key_of(record) in wanted], found)
    text = render(judged, found, Path(args.results).name)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(judged, indent=1) + "\n", encoding="utf-8")
    print(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/reach_geometry.py: see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    ran = sub.add_parser("run", help="run the criterion's seeds; a run already in the file is not run again")
    ran.add_argument("--out", required=True)
    ran.add_argument("--jobs", type=int, default=2)
    ran.set_defaults(call=run)
    read = sub.add_parser("judge", help="judge a file of runs against the criterion")
    read.add_argument("results")
    read.add_argument("--out")
    read.add_argument("--json")
    read.set_defaults(call=judge)
    args = parser.parse_args(argv)
    return int(args.call(args))


if __name__ == "__main__":
    raise SystemExit(main())
