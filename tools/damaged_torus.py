#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import damaged_torus as D  # noqa: E402

CRITERION = ROOT / "graph_scale_dynamics" / "resources" / "readings" / D.CRITERION
STARTS = {D.EMPTY: "from empty", D.WHOLE: "the torus whole", "one_in_256": "1 in 256 rewired",
          "one_in_64": "1 in 64 rewired", "one_in_16": "1 in 16 rewired", "one_in_4": "1 in 4 rewired",
          D.ALL: "every edge rewired"}


def criterion() -> dict:
    return json.loads(CRITERION.read_text(encoding="utf-8"))


def jobs(found: dict) -> list[tuple]:
    out = {}
    for arm in found["arms"]:
        for n in arm["sizes"]:
            for way in arm["ways"]:
                for beta in arm["betas"]:
                    for sweeps in arm["sweeps"]:
                        for seed in found["seeds"]:
                            probe = bool(arm.get("probe_first_seed")) and seed == found["seeds"][0]
                            key = (int(n), way, D.temperature(beta), int(sweeps), int(seed))
                            out[key] = (int(n), way, beta, int(sweeps), int(seed), probe or out.get(key, (0,) * 6)[5])
    return sorted(out.values(), key=lambda job: (job[0] * job[3] * (4 if job[1] == D.WALK else 1), job[1], job[4],
                                                 D.temperature(job[2])))


def key_of(record: dict) -> tuple:
    return (int(record["n"]), record["way"], D.temperature(record["beta"]), int(record["sweeps"]), int(record["seed"]))


def _one(job: tuple) -> dict:
    n, way, beta, sweeps, seed, probe = job
    return D.run_one(n, seed, way, beta, sweeps, criterion()["ladder"], probe=probe)


def run(args) -> int:
    from multiprocessing import Pool
    found = criterion()
    wanted = jobs(found)
    out = Path(args.out)
    done = json.loads(out.read_text(encoding="utf-8"))["records"] if out.is_file() else []
    have = {key_of(record) for record in done}
    left = [job for job in wanted if (job[0], job[1], D.temperature(job[2]), job[3], job[4]) not in have]
    print(f"{len(wanted)} runs named by the criterion, {len(have)} done, {len(left)} to run on {args.jobs} cores", flush=True)
    with Pool(processes=int(args.jobs)) as pool:
        for record in pool.imap_unordered(_one, left):
            done.append(record)
            out.write_text(json.dumps({"contract": D.CONTRACT, "criterion": found["contract"], "records": done}) + "\n",
                           encoding="utf-8")
            whole = record["chains"][D.WHOLE]
            light = record["chains"]["one_in_256"]
            print(f"N={record['n']} seed {record['seed']} {D.WAYS[record['way']]}, {heat(D.temperature(record['beta']))}, "
                  f"{record['sweeps']} sweeps on the {record['engine']} engine: the whole torus ends with "
                  f"{whole['differ']} edges differing; 1 in 256, {light['differed']} at the start and "
                  f"{light['differ']} at the end", flush=True)
    return 0


def heat(temperature: str) -> str:
    return "zero temperature" if temperature == D.ZERO else f"beta {temperature}"


def _number(value, digits: int = 2) -> str:
    return "none" if value is None else f"{value:.{digits}f}"


def table(rows: list[dict]) -> list[str]:
    lines = ["| moved by | temperature | sweeps | N | start | edges differing, start | at the end: median (least to most) "
             "| seeds edge for edge | seeds at the torus's energy | share of the torus's energy, start | at the end "
             "| squares a node | nodes of degree 4 | d_s (plain) | half-volume radius (plain) |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        probes = ("", "") if r["radius"] is None else (
            f"{'refused' if r['d_s'] is None else _number(r['d_s'])} ({_number(r['plain_d_s'])})",
            f"{_number(r['radius'], 1)} ({_number(r['plain_radius'], 1)})")
        lines.append(f"| {D.WAYS[r['way']]} | {heat(r['temperature'])} | {r['sweeps']:,} | {r['n']:,} | "
                     f"{STARTS.get(r['start'], r['start'])} | {int(r['differed']):,} | {r['differ']:,.0f} "
                     f"({r['differ_least']:,} to {r['differ_most']:,}) | {r['whole']} of {r['seeds']} | "
                     f"{r['at_the_torus_energy']} of {r['seeds']} | {_number(r['energy_share_at_start'], 3)} | "
                     f"{_number(r['energy_share'], 3)} | {_number(r['squares_a_node'], 3)} | "
                     f"{r['degree_four_share']:.1%} | {probes[0]} | {probes[1]} |")
    return lines


def _order(rows: list[dict]) -> list[dict]:
    names = list(STARTS)
    return sorted(rows, key=lambda r: (r["way"], r["sweeps"], r["temperature"] == D.ZERO, r["temperature"], r["n"],
                                       names.index(r["start"]) if r["start"] in names else len(names)))


def render(judged: dict, found: dict, source: str) -> str:
    said = {True: "holds", False: "fails", None: "not read"}
    verdict = ("every prediction holds" if judged["passes"] else
               "not read: " + ", ".join(judged["not_read"]) if not judged["failing"] else
               "failing: " + ", ".join(judged["failing"]))
    lines = ["# The lattice law from damaged tori, judged", "",
             f"Read by `tools/damaged_torus.py judge` from `{source}` against "
             f"`graph_scale_dynamics/resources/readings/{D.CRITERION}` (committed {found['committed_utc']}, before any "
             "run of its seeds).", "", f"**{verdict[0].upper()}{verdict[1:]}.**", "",
             "| | prediction | |", "|---|---|---|"]
    lines += [f"| {name} | {found['predictions'][name]} | **{said[judged['holds'][name]]}** |"
              for name in found["predictions"]]
    if judged.get("broken"):
        lines += ["", "## Where a prediction fails", ""]
        for name, places in judged["broken"].items():
            for at in places:
                sizes = ", ".join(f"{n:,}" for n in at["n"]) if isinstance(at["n"], list) else f"{at['n']:,}"
                lines.append(f"* **{name}**, {D.WAYS[at['way']]}, {heat(at['temperature'])}, {at['sweeps']:,} sweeps, "
                             f"N={sizes}, {STARTS.get(at['start'], at['start'])}: {at['found']}.")
    lines += ["", "## What is mended", "",
              "For each way of moving, temperature and length, over the sizes run: on how many runs the whole torus "
              "ends edge for edge, and of the starts from 1 in 256 to 1 in 4 rewired the largest damage whose "
              "median ends nearer the torus than it began and the largest that ends edge for edge on every seed.", "",
              "| moved by | temperature | sweeps | sizes | the whole torus ends edge for edge, of runs | its most "
              "edges differing | largest damage ending nearer | largest damage mended whole |",
              "|---|---|---|---|---|---|---|---|"]
    lines += [f"| {D.WAYS[m['way']]} | {heat(m['temperature'])} | {m['sweeps']:,} | "
              f"{', '.join(f'{n:,}' for n in m['sizes'])} | {m['whole_torus_kept']} of {m['whole_torus_runs']} | "
              f"{m['whole_torus_differ_most']:,} | "
              f"{STARTS.get(m['largest_ending_nearer'], 'none')} | {STARTS.get(m['largest_mended_whole'], 'none')} |"
              for m in judged["mended"]]
    rows = judged["summary"]
    shortest = min((r["sweeps"] for r in rows), default=None)
    arms = (("The damage ladder, at beta 2", [r for r in rows if r["temperature"] == "2" and r["sweeps"] == shortest]),
            ("The temperature profile", [r for r in rows if r["temperature"] != "2" and r["sweeps"] == shortest]),
            ("Ten times the sweeps", [r for r in rows if r["sweeps"] != shortest]))
    for title, part in arms:
        if part:
            lines += ["", f"## {title}", ""] + table(_order(part))
    lines += ["", "## How to read the columns", "",
              "The edges that differ count the torus's edges that are missing and the edges that are not the torus's, "
              "by label, so a torus whose labels have moved differs though it is a torus: the walk does that to the "
              "whole torus at beta 2, and the energy, the squares, the degrees and the probes say it is one still. "
              "The torus's energy is the law's lowest, 4 below zero a node; a chain at it holds a square a node and "
              "every node at degree 4, and 923's check stands: several small tori reach that energy too, so the "
              "probes are what say one lattice. The probes read the first seed's end graphs of the ladder.", "",
              f"What follows, as the criterion committed it: {found['what_follows']}.", ""]
    return "\n".join(lines)


def judge(args) -> int:
    found = criterion()
    records = json.loads(Path(args.results).read_text(encoding="utf-8"))["records"]
    wanted = {(job[0], job[1], D.temperature(job[2]), job[3], job[4]) for job in jobs(found)}
    have = {key_of(record) for record in records}
    if wanted - have:
        print(f"{len(wanted - have)} of the criterion's {len(wanted)} runs are not in {args.results}: not judged")
        return 1
    judged = D.judged([record for record in records if key_of(record) in wanted], found)
    text = render(judged, found, Path(args.results).name)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(judged, indent=1) + "\n", encoding="utf-8")
    print(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/damaged_torus.py: see docs/TOOLS.md")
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
