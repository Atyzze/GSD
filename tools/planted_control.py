#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import planted_control as P  # noqa: E402

CRITERION = ROOT / "graph_scale_dynamics" / "resources" / "readings" / P.CRITERION


def criterion() -> dict:
    return json.loads(CRITERION.read_text(encoding="utf-8"))


def jobs(found: dict, sizes: list[int] | None = None) -> list[tuple[str, int, int]]:
    out = []
    for kind in P.KINDS:
        for size, count in (found["runs"].get(kind) or {}).items():
            if sizes and int(size) not in sizes:
                continue
            out.extend((kind, int(size), int(seed)) for seed in found["seeds"][:int(count)])
    return sorted(out, key=lambda job: (job[1], job[0], job[2]))


def _one(job: tuple[str, int, int]) -> dict:
    kind, n, seed = job
    record = P.run_one(kind, n, seed)
    record["stages"] = record["stages"][:1] + record["stages"][-1:] if len(record["stages"]) > 2 else record["stages"]
    return record


def run(args) -> int:
    from multiprocessing import Pool
    found = criterion()
    wanted = jobs(found, args.sizes)
    out = Path(args.out)
    done = json.loads(out.read_text(encoding="utf-8"))["records"] if out.is_file() else []
    have = {(r["kind"], int(r["n"]), int(r["seed"])) for r in done}
    left = [job for job in wanted if job not in have]
    print(f"{len(wanted)} runs named by the criterion, {len(have)} done, {len(left)} to run on {args.jobs} cores", flush=True)
    with Pool(processes=int(args.jobs)) as pool:
        for record in pool.imap_unordered(_one, left):
            keep = record["kind"] == P.TORUS and int(record["n"]) == max(int(n) for n in found["runs"][P.TORUS]) \
                and int(record["seed"]) == int(found["seeds"][0])
            if not keep:
                record["edges"] = None
            done.append(record)
            out.write_text(json.dumps({"contract": P.CONTRACT, "criterion": found["contract"], "records": done}) + "\n",
                           encoding="utf-8")
            print(f"{record['kind']} N={record['n']} seed {record['seed']}: {record['ended']} after {record['moves']:,} "
                  f"moves ({record['moves'] / record['expected_moves']:.2f} of the count), "
                  f"{record['units'] / record['budget']:.1%} of the budget", flush=True)
    return 0


def probes_of(records: list[dict], found: dict) -> dict | None:
    import math
    top = max(int(n) for n in found["runs"][P.TORUS])
    kept = next((r for r in records if r["kind"] == P.TORUS and int(r["n"]) == top and r.get("edges")), None)
    if kept is None:
        return None
    return P.relabelled_reads_alike(math.isqrt(top), int(kept["seed"]), [tuple(edge) for edge in kept["edges"]])


def render(judged: dict, found: dict, source: str) -> str:
    said = {True: "holds", False: "fails", None: "not read"}
    lines = ["# The planted control, judged", "",
             f"Read by `tools/planted_control.py judge` from `{source}` against "
             f"`graph_scale_dynamics/resources/readings/{P.CRITERION}` (committed {found['committed_utc']}, before any "
             "run of its seeds).", "",
             f"**The first failure is: {judged['first_failure'] or 'not said: a prediction is not read'}.**", "",
             "| | prediction | |", "|---|---|---|"]
    lines += [f"| {name} | {found['predictions'][name]} | **{said[judged['holds'][name]]}** |" for name in found["predictions"]]
    lines += ["", "## Each graph at each size", "",
              "A run's moves are counted where the harness found the graph whole, at the end of a step, each step a "
              "quarter longer than the run so far, and that is what C5 is judged on; the move the last target edge "
              "went in is the chain's own record of the last move that lowered its energy.", "",
              "| graph | N | seeds | recovered | stopped at the budget (whole when stopped) | share present as drawn "
              "(counted) | moves where found whole, median (counted) | of the count | the move it came whole, of "
              "the count: least, median, most | most of the budget used | unwanted, most |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in judged["summary"]:
        moves = "none" if row["moves_median"] is None else f"{int(row['moves_median']):,}"
        exact = row.get("whole_at_over_expected")
        lines.append(f"| {row['kind']} | {row['n']:,} | {row['seeds']} | {row['recovered']} | "
                     f"{row.get('stopped', 0)} ({row.get('stopped_whole', 0)}) | "
                     f"{row['as_drawn_share']:.1%} ({row['as_drawn_expected']:.1%}) | {moves} "
                     f"({int(row['moves_expected']):,}) | "
                     f"{'none' if row['moves_over_expected'] is None else format(row['moves_over_expected'], '.2f')} | "
                     f"{'not recorded' if not exact else ', '.join(f'{value:.2f}' for value in exact)} | "
                     f"{row['budget_share_most']:.1%} | {row['unwanted_most']} |")
    for row in judged["summary"]:
        if row.get("stopped"):
            lines += ["", f"At N={row['n']:,} the engine stopped {row['stopped']} of the {row['kind']}'s {row['seeds']} "
                          f"runs when the seed's budget was spent, {row['stopped_whole']} of them with the graph "
                          "already whole: the engine does not know the target and runs on to the end of its step."]
    if any(row.get("built_by") for row in judged["summary"]):
        lines += ["", "## Which moves built the target, and the chain beside it", "",
                  "Every move the chain from empty took that lowered its energy, over the seeds; and the seed's second "
                  "chain, from a random graph of mean degree 8, under the same energy and inside the same budget.", "",
                  "| graph | N | target edges, all seeds | put in by a global add | by a local add | by a swap | swaps "
                  "taken at no change | the second chain whole, of seeds | its most missing | its most unwanted |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for row in judged["summary"]:
            built = row.get("built_by") or {}
            swaps = sum(count for key, count in built.items() if key.startswith("swap."))
            lines.append(f"| {row['kind']} | {row['n']:,} | {sum(built.values()):,} | {built.get('add.global', 0):,} | "
                         f"{built.get('add.local', 0):,} | {swaps:,} | {row.get('level_moves', 0):,} | "
                         f"{row.get('given_whole', 0)} of {row.get('given_seeds', 0)} | {row.get('given_missing_most')} | "
                         f"{row.get('given_unwanted_most')} |")
        lines += ["", "The local move toggles the edge between two neighbours of one node, so the only target edge it "
                      "can put in is one that closes a triangle, and the square torus has none. A swap takes two "
                      "edges a-b and c-d and puts a-c and b-d, or a-d and b-c, in their place; on a target full of "
                      "squares it trades two sides of a square for the other two at no change of energy."]
    if judged.get("beyond"):
        lines += ["", "## By count alone, at the survey's sizes from the largest run (not run above it)", "",
                  "The count that C5 tests, carried to the survey's larger sizes for a target of 2N edges, with the "
                  f"work a move cost at the largest size run ({judged['units_a_move']:,.0f} units, each of the seed's "
                  "two chains). A projection from a count that held where it was tested, not a measurement.", "",
                  "| N | moves from empty to the whole target | sweeps | chains as drawn, of 30 sweeps | the survey's "
                  "budget for a seed | budgets a recovery would take |", "|---|---|---|---|---|---|"]
        lines += [f"| {row['n']:,} | {row['moves']:,} | {row['sweeps']:,} | {row['chains_as_drawn']:,} | "
                  f"{row['budget']:,} | {format(row['budgets'], ',.2f' if row['budgets'] < 10 else ',.0f')} |"
                  for row in judged["beyond"]]
    probes = judged.get("probes")
    if probes:
        lines += ["", f"The torus recovered at N={probes['n']:,} on seed {probes['seed']}, read by the probes: d_s "
                      f"{probes['recovered']['local_d_s']:.3f}, half-volume radius {probes['recovered']['half_volume_radius']:g}; "
                      f"the unpermuted torus on the same probe seed: d_s {probes['plain']['local_d_s']:.3f}, radius "
                      f"{probes['plain']['half_volume_radius']:g}."]
    lines += ["", "## What this control can say, and what it cannot", "",
              "The target is one labelled graph: of all the pairs of nodes exactly 2N are right, and the energy says "
              "nothing of a pair until it is tried. A proposal that does not know the labels has to find a node's "
              "first right edge by drawing pairs, so the count above is the price of a labelled target and not of a "
              "geometry. P1 asks for less: every torus on every labelling lowers its energy alike. A failure here "
              "names what the moves and the budget cannot reach where the landscape gives no slope; it does not say "
              "a law cannot make a torus of its own, and holding here does not say that one can."]
    lines += ["", f"What follows, as the criterion committed it: {found['what_follows']}.", ""]
    return "\n".join(lines)


def judge(args) -> int:
    found = criterion()
    records = json.loads(Path(args.results).read_text(encoding="utf-8"))["records"]
    wanted = set(jobs(found))
    have = {(r["kind"], int(r["n"]), int(r["seed"])) for r in records}
    if wanted - have:
        print(f"{len(wanted - have)} of the criterion's {len(wanted)} runs are not in {args.results}: not judged")
        return 1
    judged = P.judged([r for r in records if (r["kind"], int(r["n"]), int(r["seed"])) in wanted], probes_of(records, found), found)
    text = render(judged, found, Path(args.results).name)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(judged, indent=1) + "\n", encoding="utf-8")
    print(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/planted_control.py: see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    ran = sub.add_parser("run", help="run the criterion's seeds; a run already in the file is not run again")
    ran.add_argument("--out", required=True)
    ran.add_argument("--jobs", type=int, default=2)
    ran.add_argument("--sizes", type=lambda text: [int(n) for n in text.split(",")])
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
