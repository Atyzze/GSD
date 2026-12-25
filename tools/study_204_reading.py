#!/usr/bin/env python3
from __future__ import annotations

import argparse
import functools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.resources import committed  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402
from tools import study_200_reading as S200  # noqa: E402
from tools import study_202_reading as S202  # noqa: E402

STUDY = "204"
NAMES = {"H1": "no run is recorded before its end", "H2": "at its own temperature the law does not come to the sheet at N=1,024", "H3": "colder it does, from nothing and from random, in half the seeds or more",
         "H4": "a sheet put there stays, at every temperature"}
BARS = tuple(NAMES)


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def laws() -> dict[str, float]:
    return {str(law): float(beta) for law, beta in criterion()["laws"].items()}


@functools.cache
def seen_before() -> frozenset:
    law_at = {beta: law for law, beta in laws().items()}
    return frozenset((law_at[float(beta)], int(n), str(start), int(seed)) for beta, n, start, seed in criterion()["seen_before"])


def judged(runs: dict[tuple, dict]) -> dict[tuple, dict]:
    return {key: row for key, row in runs.items() if tuple(key[:4]) not in seen_before()}


def picked(runs: dict[tuple, dict], law: str, n: int, starts) -> dict[tuple, dict]:
    return {key: row for key, row in runs.items() if key[0] == law and key[1] == n and key[2] in starts}


def waiting(asked: dict[tuple, bool], runs: dict[tuple, dict], law: str, n: int, starts, *, but=frozenset()) -> int:
    return sum(1 for own, size, seed in asked if own == law and size == n for start in starts if (law, n, start, seed) not in runs and (law, n, start, seed) not in but)


def share_at(runs: dict[tuple, dict], asked: dict[tuple, bool], law: str, n: int, starts) -> dict:
    rows = picked(judged(runs), law, n, starts)
    return {"yes": sum(S202.closed(row) for row in rows.values()), "of": len(rows), "waiting": waiting(asked, runs, law, n, starts, but=seen_before())}


def h2(runs, asked, bar: dict, betas: dict[str, float]) -> dict:
    law = next(law for law, beta in betas.items() if beta == float(bar["beta"]))
    found = share_at(runs, asked, law, int(bar["n"]), bar["starts"])
    most = found["yes"] + found["waiting"]
    whole = found["of"] + found["waiting"]
    return {"holds": None if not whole else True if most <= float(bar["share_at_most"]) * whole and found["of"] else False if found["yes"] > float(bar["share_at_most"]) * whole else None, **found,
            "read": f"{found['yes']} of {found['of']} seeds ended as closed sheets, {found['waiting']} have not ended"}


def h3(runs, asked, bar: dict, betas: dict[str, float]) -> dict:
    found = {betas[law]: share_at(runs, asked, law, int(bar["n"]), bar["starts"]) for law in betas if betas[law] > float(bar["colder_than"])}
    there = [beta for beta, one in found.items() if one["of"] + one["waiting"] and one["yes"] >= float(bar["share"]) * (one["of"] + one["waiting"])]
    could = [beta for beta, one in found.items() if beta not in there and (not one["of"] or one["yes"] + one["waiting"] >= float(bar["share"]) * (one["of"] + one["waiting"]))]
    return {"holds": True if there else None if could else False, "there": there, "by_beta": {str(beta): one for beta, one in found.items()},
            "read": "; ".join(f"beta {beta:g}: {one['yes']} of {one['of']}" + (f", {one['waiting']} to come" if one["waiting"] else "") for beta, one in sorted(found.items()))}


def h4(runs, asked, bar: dict, betas: dict[str, float]) -> dict:
    left, to_come, seen = [], 0, 0
    for law, beta in betas.items():
        for n in bar["sizes"]:
            rows = picked(judged(runs), law, int(n), [bar["start"]])
            seen += len(rows)
            to_come += waiting(asked, runs, law, int(n), [bar["start"]], but=seen_before())
            left += [[beta, int(n), key[3], (row.get(S202.REPORT) or {}).get("words")] for key, row in rows.items() if not S202.closed(row)]
    return {"holds": False if left else None if to_come or not seen else True, "left": left, "read": f"{seen - len(left)} of {seen} seeds from the square lattice still are closed sheets at their end" + (f"; {to_come} have not ended" if to_come else "")}


def table(runs: dict[tuple, dict], asked: dict[tuple, bool], betas: dict[str, float]) -> list[dict]:
    out = []
    for law, beta in sorted(betas.items(), key=lambda one: one[1]):
        for n in sorted({key[1] for key in [*runs, *asked] if key[0] == law}):
            for name, starts in (("nothing", ("empty",)), ("random", ("given",)), ("the square lattice", ("square",)), ("five other lattices", ("triangular", "cubic", "bcc", "fcc", "tesseract"))):
                rows = picked(runs, law, n, starts)
                above = sorted(float(value) / n for row in rows.values() if (value := (row.get(S202.REPORT) or {}).get("above_the_lowest")) is not None)
                out.append({"beta": beta, "n": n, "from": name, "ended": len(rows), "waiting": waiting(asked, runs, law, n, starts), "one_sheet": sum(map(S202.one_sheet, rows.values())), "closed": sum(map(S202.closed, rows.values())),
                            "above_a_node": above[(len(above) - 1) // 2] if above else None, "there": S202.middle_and_tail([S202.there_at(row) for row in rows.values()])})
    return out


def reading(bundle: Path) -> dict:
    bundle, bars, betas = Path(bundle), criterion()["bars"], laws()
    tables = {name: list(S194.table(bundle, name)) for name in ("chains", "runs")}
    runs, asked = S202.runs_of(tables["chains"]), S202.seeds_asked(tables["runs"])
    out = {"study": STUDY, "bundle": bundle.name, "H1": S200.y1(S202.made_once(tables["chains"])), "H2": h2(runs, asked, bars["H2"], betas), "H3": h3(runs, asked, bars["H3"], betas), "H4": h4(runs, asked, bars["H4"], betas), "table": table(runs, asked, betas),
           "engines": {law: S202.race(runs, law, ()) for law in betas}}
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar])
    return out


def lines(found: dict) -> list[str]:
    out = [f"{bar}, {NAMES[bar]}, {S194.word(found[bar], True)}: {found[bar]['read']}" for bar in BARS]
    for row in found["table"]:
        if not row["ended"] and not row["waiting"]:
            continue
        above = "" if row["above_a_node"] is None else f"; {row['above_a_node']:.3f} a node above the sheet in the middle"
        out.append(f"beta {row['beta']:g}, N={row['n']:,}, from {row['from']}: {row['closed']} of {row['ended']} ended as closed sheets, {row['one_sheet']} as one" + (f", {row['waiting']} have not ended" if row["waiting"] else "") + above
                   + (f"; there from sweep: {S202.spread(row['there'], 'sweeps')}" if row["there"] else ""))
    for law, rows in found["engines"].items():
        out += [f"engine, {law[:8]} at N={one['n']:,}, {one['engine']}: {one['runs']:,} runs, {one['core_hours']:g} core hours; a run {S202.spread(one['seconds'], 'seconds of a core')}" for one in rows]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_204_reading.py: see docs/TOOLS.md")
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
