#!/usr/bin/env python3
from __future__ import annotations

import argparse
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

STUDY = "203"
NAMES = {"E1": "no run is recorded before its end", "E2": "the law as drawn ends as a flat closed sheet in nine seeds of ten at N=64", "E3": "no weight holds beyond where paper says another graph has less energy",
         "E4": "a law between the edges gets there three times sooner, on seeds of its own"}
BARS = tuple(NAMES)
KEY = "law_edges"


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def e2(entry: dict | None, bar: dict) -> dict:
    if entry is None or entry.get("word") is None:
        return {"holds": None, "read": "the law as drawn has not been read yet"}
    drawn = (entry.get("told") or {}).get(entry["law"]) or {}
    return {"holds": entry["word"] == bar["word"] and float(entry["share"]) >= float(bar["share"]), "read": f"{100 * float(entry['share']):.0f}% of its seeds ended as {entry['word']} ({drawn.get('yes')} of {drawn.get('of')} by now)"}


def e3(entry: dict | None, bar: dict) -> dict:
    found, beyond, waiting = [], [], []
    for axis, side, limit, inside in bar["edges"]:
        edge = ((entry or {}).get("edges") or {}).get(axis, {}).get(side)
        if edge is None or not edge["closed"]:
            waiting.append(axis)
            continue
        held, room = abs(float(edge["held_to"])), float(bar["room"])
        found.append(f"{axis} held {side} to {edge['held_to']:g}, paper {limit:g}")
        if held > limit * (1 + room) if inside == "below" else held < limit * (1 - room):
            beyond.append(axis)
    return {"holds": False if beyond else None if waiting or not found else True, "beyond": beyond, "waiting": waiting, "read": "; ".join(found) + (f"; not closed yet: {', '.join(waiting)}" if waiting else "") or "no edge is closed yet"}


def e4(entry: dict | None, bar: dict) -> dict:
    told = (entry or {}).get("told") or {}
    best, drawn = told.get((entry or {}).get("best") or ""), told.get((entry or {}).get("law") or "")
    if not best or not drawn or not best.get("slow_sweep") or not drawn.get("slow_sweep"):
        return {"holds": None, "read": "no fastest law yet"}
    gain, sure = drawn["slow_sweep"] / best["slow_sweep"], (entry or {}).get("phase") in ("the fastest at a larger size", "done")
    return {"holds": gain >= float(bar["times"]) if sure else None, "times": round(gain, 2), "read": f"{gain:.1f} times sooner for the slowest quarter of seeds, on {best['asked']} and {drawn['asked']} seeds: " + (", ".join(f"{name} {value:g}" for name, value in best["values"].items()) or "as drawn")
            + ("" if sure else "; not yet on seeds enough")}


def reading(bundle: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    bundle, bars = Path(bundle), criterion()["bars"]
    held = json.loads(D.files(bundle, ("focus.json",)).get("focus.json") or "{}").get(KEY) or {"laws": {}}
    entry = held["laws"].get(criterion()["law"])
    out = {"study": STUDY, "bundle": bundle.name, "E1": S200.y1(S202.made_once(list(S194.table(bundle, "chains")))), "E2": e2(entry, bars["E2"]), "E3": e3(entry, bars["E3"]), "E4": e4(entry, bars["E4"]), "laws": held["laws"]}
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar])
    return out


def edge_said(edge: dict | None) -> str:
    if edge is None:
        return "it begins there"
    if edge["lost_at"] is None:
        return f"held to {edge['held_to']:g}, the furthest tried" if edge["closed"] else f"held so far to {edge['held_to']:g}"
    lost = edge.get("at_lost") or {}
    word = (lost.get("else") or [[None]])[0][0]
    return f"between {edge['held_to']:g} and {edge['lost_at']:g}" + (f", then {word}" if word else "") + ("" if edge["closed"] else " (not closed yet)")


def lines(found: dict) -> list[str]:
    out = [f"{bar}, {NAMES[bar]}, {S194.word(found[bar], True)}: {found[bar]['read']}" for bar in BARS]
    for entry in found["laws"].values():
        out.append(f"law {entry['law'][:12]} at N={int(entry.get('n') or 64)}: {entry['phase']}; {entry.get('word')} in {100 * float(entry.get('share') or 0):.0f}% of its seeds; {len(entry['asked'])} laws tried, {len(entry['given_up'])} left early, {sum(1 for one in entry['given_up'].values() if one.get('late'))} of them for runs that came too late")
        out += [f"  {axis}, as drawn {held['own']:g}: down {edge_said(held.get('down'))}; up {edge_said(held.get('up'))}" for axis, held in (entry.get("edges") or {}).items()]
        ranked = sorted((one for one in (entry.get("told") or {}).values() if one.get("slow_sweep")), key=lambda one: one["slow_sweep"])
        out += [f"  {place}. {one['slow_sweep']:,.0f} sweeps for the slowest quarter, {one['middle_sweep']:,.0f} in the middle, {one['yes']} of {one['of']}: " + (", ".join(f"{name} {value:g}" for name, value in one["values"].items()) or "as drawn")
                for place, one in enumerate(ranked, 1) if place <= 5 or not one["values"]]
        out += [f"  the fastest and the drawn at N=256: {(entry['asked'][one] or {}).get('values') or 'as drawn'}: {told['yes']} of {told['asked']}, slowest quarter {told.get('slow_sweep') or 0:,.0f} sweeps" for one, told in (entry.get("larger") or {}).items()]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_203_reading.py: see docs/TOOLS.md")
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
