#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.resources import committed  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402
from tools import study_199_reading as S199  # noqa: E402
from tools import study_200_reading as S200  # noqa: E402

STUDY = "202"
NAMES = {"B1": "no run is recorded before its end", "B2": "one law alone ran, and each of its runs says what it ended as", "B3": "at N=64 a seed ends as one closed sheet of squares",
         "B4": "at N=64 most seeds stand on it early, and nearly all by a hundred times that", "B5": "at N=256 a seed stands as closed sheets by the sweep named"}
BARS = tuple(NAMES)
REPORT = "run_report"
Z = 1.959964
SQUARES = "squares"


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def runs_of(chains: list[dict]) -> dict[tuple, dict]:
    out: dict[tuple, dict] = {}
    for row in chains:
        if not row.get("ran"):
            continue
        key = (str(row["candidate_id"]), int(row["n"]), str(row["chain"]), int(row.get("seed") or 0))
        if key not in out or (int(row.get("moves") or 0), REPORT in row) > (int(out[key].get("moves") or 0), REPORT in out[key]):
            out[key] = row
    return out


def made_once(chains: list[dict]) -> list[dict]:
    return list({str(row.get("artifact") or row.get("job_id")): row for row in chains}.values())


def one_sheet(row: dict) -> bool:
    said = row.get(REPORT) or {}
    return bool(said.get("closed")) and int(said.get("pieces") or 0) == 1 and said["sheets"][0].get("faces") == SQUARES


def closed(row: dict) -> bool:
    said = row.get(REPORT) or {}
    return bool(said.get("closed")) and all(one.get("faces") == SQUARES for one in said.get("sheets") or [])


def there_at(row: dict) -> float | None:
    return float((row.get(REPORT) or {}).get("there_from_sweep")) if closed(row) else None


def alike(groups: dict[int, list[bool]]) -> float:
    count, total = len(groups), sum(len(found) for found in groups.values())
    if count < 2 or total <= count:
        return 1.0
    share = sum(map(sum, groups.values())) / total
    if share in (0.0, 1.0):
        return 1.0
    between = count / (count - 1) * sum((sum(found) - share * len(found)) ** 2 for found in groups.values()) / total ** 2
    return max(1.0, between / (share * (1.0 - share) / total))


def share_of(yes: int, total: int, alike_by: float = 1.0) -> dict:
    if not total:
        return {"yes": 0, "of": 0, "share": None, "from": 0.0, "to": 1.0}
    n, share = total / max(1.0, alike_by), yes / total
    middle, half = (share + Z * Z / (2 * n)) / (1 + Z * Z / n), Z * math.sqrt(share * (1 - share) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return {"yes": yes, "of": total, "share": round(share, 4), "from": round(max(0.0, middle - half), 4), "to": round(min(1.0, middle + half), 4)}


def by_seed(rows: dict[tuple, dict], says) -> dict[int, list[bool]]:
    out: dict[int, list[bool]] = collections.defaultdict(list)
    for (_law, _n, _start, seed), row in rows.items():
        out[seed].append(bool(says(row)))
    return dict(out)


def middle_and_tail(values: list[float]) -> dict | None:
    held = sorted(float(value) for value in values if value is not None)
    if not held:
        return None
    at = lambda share: held[min(len(held) - 1, max(0, math.ceil(share * len(held)) - 1))]
    tail = held[math.floor(0.9 * len(held)):] or held[-1:]
    return {"of": len(held), "middle": at(0.5), "nine_in_ten": at(0.9), "slowest_tenth": round(sum(tail) / len(tail), 3), "longest": held[-1]}


def seeds_asked(runs_table: list[dict]) -> dict[tuple, bool]:
    out: dict[tuple, bool] = {}
    for row in runs_table:
        if row.get("status") != "cancelled" and row.get("n") is not None:
            key = (str(row["candidate_id"]), int(row["n"]), int(row.get("seed") or 0))
            out[key] = out.get(key, True) and row.get("status") == "done"
    return out


def not_ended(rows: dict[tuple, dict], asked: dict[tuple, bool], bar: dict, law: str, n: int) -> int:
    starts = [start for start in bar["starts"] if start not in bar["left_out"]]
    return sum(1 for own, size, seed in asked if own == law and size == n for start in starts if (law, n, start, seed) not in rows)


def judged(share: dict, bar: float, waiting: int) -> bool | None:
    if waiting:
        best, least = share_of(share["yes"] + waiting, share["of"] + waiting, share.get("alike", 1.0)), share_of(share["yes"], share["of"] + waiting, share.get("alike", 1.0))
    else:
        best = least = share
    return True if least["from"] >= bar else False if best["to"] < bar else None


def percent(share: dict) -> str:
    return "none yet" if share["share"] is None else f"{share['yes']:,} of {share['of']:,} ({100 * share['share']:.1f}%, between {100 * share['from']:.1f} and {100 * share['to']:.1f}%)"


def the_shares(rows: dict[tuple, dict], says) -> dict:
    held = by_seed(rows, says)
    factor = alike(held)
    return dict(share_of(sum(map(sum, held.values())), sum(map(len, held.values())), factor), alike=round(factor, 3))


def at_a_size(runs: dict[tuple, dict], bar: dict, law: str, n: int) -> dict[tuple, dict]:
    return {key: row for key, row in runs.items() if key[0] == law and key[1] == n and key[2] not in bar["left_out"]}


def b2(runs: dict[tuple, dict], asked: dict[tuple, bool], law: str) -> dict:
    others = sorted({key[0] for key in [*runs, *asked]} - {law})
    unsaid = [[*key[1:], (row.get(REPORT) or {}).get("error")] for key, row in runs.items() if key[0] == law and (row.get(REPORT) or {}).get("closed") is None]
    return {"holds": False if others or unsaid else True if runs else None, "others": others, "unsaid": unsaid[:20],
            "read": f"{len(runs):,} runs of {len({key[0] for key in runs}):,} law{'' if len({key[0] for key in runs}) == 1 else 's'}; {len(others):,} other laws ran or wait; {len(unsaid):,} runs do not say what they ended as"}


def b3(runs: dict[tuple, dict], asked: dict[tuple, bool], bar: dict, law: str) -> dict:
    rows = at_a_size(runs, bar, law, bar["n"])
    waiting = not_ended(rows, asked, bar, law, bar["n"])
    share = the_shares(rows, one_sheet)
    other = [[*key[1:], (row.get(REPORT) or {}).get("words"), (row.get(REPORT) or {}).get("above_the_lowest")] for key, row in rows.items() if not one_sheet(row)]
    return {"holds": judged(share, float(bar["share"]), waiting) if rows else None, "share": share, "waiting": waiting, "other": other[:40],
            "read": f"{percent(share)} ended as one closed sheet of squares, {sum(1 for row in rows.values() if closed(row) and not one_sheet(row)):,} as more sheets apart, {sum(1 for row in rows.values() if not closed(row)):,} as none; {waiting:,} have not ended"}


def by_the_sweep(runs: dict[tuple, dict], asked: dict[tuple, bool], bar: dict, law: str, sweep: float, wanted: float) -> dict:
    rows = at_a_size(runs, bar, law, bar["n"])
    waiting = not_ended(rows, asked, bar, law, bar["n"])
    share = the_shares(rows, lambda row: there_at(row) is not None and there_at(row) <= sweep)
    return {"holds": judged(share, wanted, waiting) if rows else None, "share": share, "waiting": waiting, "sweep": sweep, "bar": wanted,
            "read": f"{percent(share)} stood there by sweep {sweep:,.0f}, {100 * wanted:.0f}% asked for" + (f"; {waiting:,} have not ended" if waiting else "")}


def b4(runs: dict[tuple, dict], asked: dict[tuple, bool], bar: dict, law: str) -> dict:
    parts = [by_the_sweep(runs, asked, bar, law, float(sweep), float(share)) for sweep, share in bar["by"]]
    held = [part["holds"] for part in parts]
    return {"holds": False if False in held else None if None in held else True, "parts": parts, "read": "; ".join(part["read"] for part in parts)}


def made_by(row: dict) -> str:
    quiet = sorted(((row.get(REPORT) or {}).get("effort") or {}).get("quiet") or {})
    return " + ".join([str(row.get("engine") or "unknown"), *quiet])


def race(runs: dict[tuple, dict], law: str, left_out) -> list[dict]:
    held: dict[tuple, list[dict]] = collections.defaultdict(list)
    for (own, n, start, _seed), row in runs.items():
        if own == law and start not in left_out:
            held[n, made_by(row)].append(row)
    out = []
    for (n, engine), rows in sorted(held.items()):
        effort = [((row.get(REPORT) or {}).get("effort") or {}) for row in rows]
        quiet = [{key: sum(float(part.get(key) or 0.0) for part in (one.get("quiet") or {}).values()) for key in ("changes", "changing_seconds", "looking_seconds")} for one in effort]
        a_change = [1000.0 * one["changing_seconds"] / one["changes"] for one in quiet if one["changes"]]
        out.append({"n": n, "engine": engine, "runs": len(rows), "seconds": middle_and_tail([one.get("cpu_seconds") for one in effort]), "changes": middle_and_tail([row.get("accepted_moves") for row in rows]),
                    "ms_a_quiet_change": middle_and_tail(a_change), "core_hours": round(sum(float(one.get("cpu_seconds") or 0.0) for one in effort) / 3600.0, 3),
                    "quiet_share": None if not (whole := sum(float(one.get("cpu_seconds") or 0.0) for one in effort)) else round(sum(one["changing_seconds"] + one["looking_seconds"] for one in quiet) / whole, 3)})
    return out


def sheets(runs: dict[tuple, dict], law: str, left_out) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for (own, n, start, _seed), row in runs.items():
        if own != law or start in left_out:
            continue
        here = out.setdefault(str(n), {"runs": 0, "names": collections.Counter(), "round": collections.Counter(), "betti": collections.Counter(), "long": 0, "by_start": {}})
        here["runs"] += 1
        said = row.get(REPORT) or {}
        name = " and ".join(str(one.get("name")) for one in said.get("sheets") or []) if closed(row) else "no closed sheet"
        here["names"][name] += 1
        per = here["by_start"].setdefault(start, {"runs": 0, "one_sheet": 0, "there": []})
        per["runs"] += 1
        per["one_sheet"] += one_sheet(row)
        per["there"].append(there_at(row))
        if one_sheet(row):
            sheet = said["sheets"][0]
            here["round"][f"{sheet['width']} round, {sheet['length']:g} long"] += 1
            here["betti"][", ".join(map(str, sheet["betti"]))] += 1
            here["long"] += bool(sheet.get("long"))
    for here in out.values():
        here.update({key: dict(here[key].most_common()) for key in ("names", "round", "betti")})
        here["by_start"] = {start: {"runs": per["runs"], "one_sheet": per["one_sheet"], "there": middle_and_tail(per["there"])} for start, per in sorted(here["by_start"].items())}
    return dict(sorted(out.items(), key=lambda item: int(item[0])))


def reading(bundle: Path) -> dict:
    bundle, committed_bars = Path(bundle), criterion()
    law, starts = committed_bars["law"], {key: committed_bars[key] for key in ("starts", "left_out")}
    bars = {bar: dict(starts, **found) for bar, found in committed_bars["bars"].items()}
    tables = {name: list(S194.table(bundle, name)) for name in ("chains", "runs")}
    runs, asked, left_out = runs_of(tables["chains"]), seeds_asked(tables["runs"]), starts["left_out"]
    out = {"study": STUDY, "bundle": bundle.name, "B1": S200.y1(made_once(tables["chains"])), "B2": b2(runs, asked, law), "B3": b3(runs, asked, bars["B3"], law), "B4": b4(runs, asked, bars["B4"], law),
           "B5": b4(runs, asked, bars["B5"], law),
           "reported": {"there": {str(n): middle_and_tail([there_at(row) for row in at_a_size(runs, bars["B3"], law, n).values()]) for n in sorted({key[1] for key in runs})},
                        "waiting": {str(n): not_ended(runs, asked, starts, law, n) for n in sorted({key[1] for key in asked if key[0] == law})}, "sheets": sheets(runs, law, left_out), "race": race(runs, law, left_out),
                        "left_out": {start: sum(1 for key in runs if key[2] == start) for start in left_out}, "ended": dict(collections.Counter(S199.ends_as([row]) for row in runs.values()))}}
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar])
    return out


def number(value: float) -> str:
    return f"{value:,.0f}" if abs(value) >= 100 else f"{value:.3g}"


def spread(found: dict | None, unit: str) -> str:
    return "none" if found is None else f"middle {number(found['middle'])}, nine in ten by {number(found['nine_in_ten'])}, slowest tenth {number(found['slowest_tenth'])}, longest {number(found['longest'])} {unit}"


def lines(found: dict) -> list[str]:
    more = found["reported"]
    out = [f"{bar}, {NAMES[bar]}, {S194.word(found[bar], True)}: {found[bar]['read']}" for bar in BARS]
    out.append("the starts counted apart, as they are closed sheets already: " + ", ".join(f"{start} ({count:,} runs)" for start, count in more["left_out"].items()))
    for n, there in more["there"].items():
        here = more["sheets"].get(n)
        waiting = int(more["waiting"].get(n, 0))
        if here is None:
            continue
        out.append(f"N={int(n):,}: {here['runs']:,} runs ended, {waiting:,} have not; on its sheet from sweep: {spread(there, 'sweeps')}")
        out.append("  ended as " + ", ".join(f"{name} {count:,}" for name, count in here["names"].items()) + (f"; {here['long']:,} over four times as long as wide" if here["round"] else ""))
        out.append("  shapes: " + (", ".join(f"{name}: {count:,}" for name, count in list(here["round"].items())[:8]) or "none"))
        out += [f"  from {start}: {per['one_sheet']:,} of {per['runs']:,} one sheet; {spread(per['there'], 'sweeps')}" for start, per in here["by_start"].items()]
    for one in more["race"]:
        out.append(f"engine at N={one['n']:,}, {one['engine']}: {one['runs']:,} runs, {one['core_hours']:g} core hours")
        out.append(f"  time a run: {spread(one['seconds'], 'seconds of a core')}")
        out.append(f"  changes a run: {spread(one['changes'], 'changes')}")
        out.append(f"  a change of the quiet engine: {spread(one['ms_a_quiet_change'], 'ms')}" + ("" if one["quiet_share"] is None else f"; it is {100 * one['quiet_share']:.0f}% of the time"))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_202_reading.py: see docs/TOOLS.md")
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
