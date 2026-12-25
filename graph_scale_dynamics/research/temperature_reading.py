from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from graph_scale_dynamics.research import temperature_profile as T
from graph_scale_dynamics.research import temperature_search as S
from graph_scale_dynamics.resources import committed

CONTRACT, ROWS = "gsd-temperature-reading-1", "gsd-temperature-rows-1"
AS_RUN = "temperature_1_as_run.json"
KEPT, DIGITS = ("seed", "first", "ran", "held", "changes"), 6
A_TENTH = 0.1
SAID = ("every number here is counted again from the committed rows: python3 -m graph_scale_dynamics.research.temperature_reading. Beta is one over the temperature, so a low beta is hot. In brackets: where the 90% interval begins and ends")


def _short(value):
    return float(f"{value:.{DIGITS}g}") if isinstance(value, float) else value


def packed(parts: dict[str, list[dict]]) -> dict:
    out = {}
    for name, rows in parts.items():
        arms: dict[tuple, dict] = {}
        for row in sorted(rows, key=lambda one: (one["contract"], one["n"], one["start"], one["arm"], one["seed"])):
            held = arms.setdefault((row["contract"], row["n"], row["start"], row["arm"]), {"contract": row["contract"], "n": row["n"], "start": row["start"], "profile": row["profile"], "rows": []})
            if row["contract"] == T.STAYS:
                held["sweeps"] = max(held.get("sweeps", 0.0), row["sweeps"])
                held["rows"].append([row["seed"], _short(row["held"]), row["left_it"], _short(row["at_the_end"]), row["changes"]])
            else:
                held["longest"], held["closed"], held["seconds"] = max(held.get("longest", 0.0), row["longest"]), held.get("closed", 0) + int(row["closed"]), round(held.get("seconds", 0.0) + row["seconds"], 1)
                held["rows"].append([_short(row[key]) for key in KEPT])
        out[name] = list(arms.values())
    return {"contract": ROWS, "said": f"runs by arm; of each seed: {', '.join(KEPT)}; of a sheet put there: seed, share of the time on the lowest energy, how often it left it, energy above it at the end, changes", "parts": out}


def unpacked(held: dict) -> dict[str, list[dict]]:
    out = {}
    for name, arms in held["parts"].items():
        rows = out.setdefault(name, [])
        for arm in arms:
            common = {"contract": arm["contract"], "n": arm["n"], "start": arm["start"], "profile": arm["profile"], "arm": T.name_of(arm["profile"])}
            if arm["contract"] == T.STAYS:
                rows += [dict(common, seed=seed, held=share, left_it=left, at_the_end=end, changes=changes, sweeps=arm["sweeps"]) for seed, share, left, end, changes in arm["rows"]]
            else:
                rows += [dict(common, **dict(zip(KEPT, row, strict=True)), longest=arm["longest"], seconds=arm["seconds"] / len(arm["rows"])) for row in arm["rows"]]
    return out


def held_from(betas: list[float], shares: list[float], bar: float) -> float | None:
    found = None
    for (cold, up), (hot, down) in zip(zip(betas[1:], shares[1:], strict=True), zip(betas, shares, strict=False), strict=False):
        if down < bar <= up:
            found = hot + (cold - hot) * (bar - down) / (up - down)
    return found


def of_size(n: int, rows: list[dict], stays: list[dict], bars: dict) -> dict:
    arms: dict[float, list[dict]] = defaultdict(list)
    for row in rows:
        if row["n"] == n and row["start"] == "empty" and row["profile"]["shape"] == T.STEADY and row["seed"] < T.SURE_SEEDS:
            arms[row["profile"]["to_beta"]].append(row)
    table = {beta: T.told(arms[beta], sure=True) for beta in sorted(arms)}
    served = [beta for beta, found in table.items() if T.serves(found, bars)]
    best = min(served, key=lambda beta: table[beta]["slow"])
    against = {beta: T.beside(arms[best], arms[beta]) for beta in table if beta != best}
    put: dict[float, list[float]] = defaultdict(list)
    for row in stays:
        if row["n"] == n:
            put[row["profile"]["to_beta"]].append(row["held"])
    shares = {beta: {"seeds": len(put[beta]), "held": float(np.mean(put[beta])), "least": float(min(put[beta])), "most": float(max(put[beta]))} for beta in sorted(put)}
    curve = [beta for beta in served if len(arms[beta]) >= 24]
    times = [T.times_of(arms[beta])[0] for beta in curve]
    return {"n": n, "table": {f"{beta:g}": found for beta, found in table.items()}, "best": best, "best_beside": {f"{beta:g}": found for beta, found in against.items()},
            "bottom": {name: T.bottom(curve, times, of=of) for name, of in (("slow", T._slow_log), ("typical", T._typical_log))} if len(curve) >= 5 else None,
            "still_to_wait": {f"{beta:g}": T.still_to_wait(held) for beta, held in sorted(arms.items()) if len(held) >= 24 and table[beta]["there"] >= bars["there"] * len(held)}, "put_there": {f"{beta:g}": found for beta, found in shares.items()}, "stays_from": held_from(list(shares), [one["held"] for one in shares.values()], bars["held"])}


def within_a_tenth(profile: dict, best: float, sweeps: float) -> float:
    begins, inside = 0.0, 0.0
    for until, beta in T.stages(profile):
        ends = sweeps if until is None else min(until, sweeps)
        inside += max(0.0, ends - begins) if abs(beta / best - 1.0) <= A_TENTH else 0.0
        begins = max(begins, ends)
    return inside / sweeps


def judge(criterion: dict, as_run: dict, rows: dict[str, list[dict]]) -> dict:
    bars, own = T.PLAN["bars"], 4.0
    mapped = [row for row in rows["map"] if row["contract"] == T.ROW]
    stays = [row for row in rows["map"] if row["contract"] == T.STAYS]
    sizes = {str(n): of_size(n, mapped, stays, bars) for n in sorted({row["n"] for row in mapped})}
    cards, carried = {}, []
    for n in sorted({row["n"] for row in rows["search"]}):
        looked = T.Search(own, S.latest([row for row in rows["search"] if row["n"] == n]), S.plan_of(n, as_run["search"]), carried=carried)
        cards[str(n)] = dict(looked.run(), n=n)
        carried = S.carried_over([cards[str(n)]])
    small, large = sizes["64"], sizes["256"]
    told = {"T1": small["best"] < own and small["table"][f"{own:g}"]["slow"] / small["table"][f"{small['best']:g}"]["slow"] >= 1.5,
            "T2": large["best"] > small["best"],
            "T3": all(found["held"] < bars["held"] for beta, found in small["put_there"].items() if float(beta) <= 2.75) and large["stays_from"] is not None and small["stays_from"] is not None and large["stays_from"] > small["stays_from"]}
    first = cards.get("64", {})
    if first.get("phase") == T.DONE:
        told["P1"] = first["chosen"] == "steady"
        kinds = {way: [one["typical"] for one in first["raced"][0] if (profile := _profile_named(rows["search"], one["arm"]))["shape"] != T.STEADY and (profile["from_beta"] < profile["to_beta"]) == way] for way in (True, False)}
        first["begun_warm"], first["begun_cold"] = ({"profiles": len(kinds[way]), "middle": float(np.median(kinds[way])) if kinds[way] else None} for way in (True, False))
        told["P3"] = first["begun_warm"]["middle"] < first["begun_cold"]["middle"]
        first["near_the_best_steady"] = within_a_tenth(first["moving"], first["steady"]["to_beta"], first["sure"]["moving"]["middle"])
        told["P4"] = first["near_the_best_steady"] > 0.5
    if cards.get("256", {}).get("phase") == T.DONE:
        told["P2"] = cards["256"]["chosen"] == "steady"
    return {"contract": CONTRACT, "criterion": criterion["contract"], "law": criterion["law"], "said": SAID, "changed": as_run["changed"], "sizes": sizes, "searches": cards, "predictions": {name: {"held": bool(told[name]), "said": criterion["predictions"][name]} for name in criterion["predictions"] if name in told}}


def _profile_named(rows: list[dict], arm: str) -> dict:
    return next(row["profile"] for row in rows if row["arm"] == arm)


def _number(value: float | None) -> str:
    if value is None:
        return "-"
    if value < 1e6:
        return f"{value:,.0f}"
    power = min(9, 3 * int(math.log10(value) // 3))
    return f"{value / 10 ** power:.3g} {({6: 'million', 9: 'billion'})[power]}"


def _between(pair) -> str:
    return f"({_number(pair[0])} to {_number(pair[1])})"


def page(judged: dict, criterion: dict, notes: str = "") -> str:
    lines = [f"# {criterion['question']}", "", f"{judged['said'][0].upper()}{judged['said'][1:]}.", "", notes.strip(), ""]
    for size in judged["sizes"].values():
        lines += [f"## Steady temperatures at N={size['n']}", "", "| beta | seeds | came there | sweeps, middle seed | sweeps, slowest quarter | nine in ten by | stands on it | the best is so many times as fast | seconds a seed |", "|---|---|---|---|---|---|---|---|---|"]
        for beta, found in size["table"].items():
            beside = size["best_beside"].get(beta)
            lines.append("| " + " | ".join([f"**{beta}**" if beside is None else beta, str(found["seeds"]), f"{found['there'] / found['seeds']:.0%}", f"{_number(found['middle'])} {_between(found['middle_in'])}", f"{_number(found['slow'])} {_between(found['slow_in'])}", _number(found["nine_in_ten"]),
                                            "-" if found["held"] is None else f"{found['held']:.1%}", "" if beside is None else f"{beside['slow_times']:.2f} ({beside['slow_in'][0]:.2f} to {beside['slow_in'][1]:.2f}), p {beside['p_sooner']:.2g}", f"{found['seconds'] / found['seeds']:.2g}"]) + " |")
        bottom, waits = size["bottom"], size["still_to_wait"]
        lines += ["", "A sheet put there stands on it for: " + ", ".join(f"{found['held']:.0%} at {beta}" for beta, found in size["put_there"].items()) + (f". Nine tenths from beta {size['stays_from']:.2f} on." if size["stays_from"] else "."),
                  *([] if bottom is None else [f"The bottom of the curve: beta {bottom['slow']['beta']:.2f} ({bottom['slow']['in'][0]:.2f} to {bottom['slow']['in'][1]:.2f}) by the slowest quarter, {bottom['typical']['beta']:.2f} ({bottom['typical']['in'][0]:.2f} to {bottom['typical']['in'][1]:.2f}) by the geometric mean of all seeds."]), "",
                  "How much longer a run waits, on average, once it has waited longer than so many of the others (looked at after the runs, no bar):", "", "| beta | at the start | " + " | ".join(f"after {one['share']:.0%}" for one in next(iter(waits.values()))[1:]) + " |", "|---|" + "---|" * len(next(iter(waits.values()))),
                  *(f"| {beta} | " + " | ".join(f"{_number(one['rest'])} {_between(one['in'])}" for one in found) + " |" for beta, found in waits.items()), ""]
    for card in judged["searches"].values():
        lines += [f"## Changing temperatures at N={card['n']}", ""]
        if card["phase"] != T.DONE:
            lines += [f"The search stands at: {card['phase']}.", ""]
            continue
        lines += ["| on fresh seeds | seeds | came there | sweeps, middle seed | sweeps, slowest quarter | nine in ten by | stands on it |", "|---|---|---|---|---|---|---|"]
        for name, words in (("own", "as drawn"), ("steady", "best steady"), ("moving", "best changing")):
            found, profile = card["sure"][name], T.steady(card["own_beta"]) if name == "own" else card[name]
            lines.append("| " + " | ".join([f"{words}: {T.name_of(profile)}", str(found["seeds"]), f"{found['there'] / found['seeds']:.0%}", f"{_number(found['middle'])} {_between(found['middle_in'])}", f"{_number(found['slow'])} {_between(found['slow_in'])}", _number(found["nine_in_ten"]), f"{found['held']:.1%}"]) + " |")
        for name, words in (("steady_beside_own", "The best steady one against the law as drawn"), ("moving_beside_own", "The best changing one against the law as drawn"), ("moving_beside_steady", "The best changing one against the best steady one")):
            found = card[name]
            lines += ["", f"{words}: {found['slow_times']:.2f} times as fast by the slowest quarter ({found['slow_in'][0]:.2f} to {found['slow_in'][1]:.2f}), {found['middle_times']:.2f} at the middle seed ({found['middle_in'][0]:.2f} to {found['middle_in'][1]:.2f}), sooner in {found['sooner']:.0%} of all pairs of seeds (p {found['p_sooner']:.2g})."]
        lines += ["", f"**Taken by the rule: {T.name_of(card['profile'])}.**", ""]
        last = card["raced"][-1]
        lines += ["The last round of the race, " + f"{last[0]['seeds']} seeds each: " + "; ".join(f"{one['arm']}, {_number(one['slow'])}" for one in last) + ".", ""]
        if "begun_warm" in card:
            lines += [f"In the first round {card['begun_warm']['profiles']} profiles began warmer than they ended, their middle one with a geometric mean of {_number(card['begun_warm']['middle'])} sweeps; {card['begun_cold']['profiles']} began colder, {_number(card['begun_cold']['middle'])}. "
                      f"The best changing one spends {card['near_the_best_steady']:.0%} of a middle seed's time within a tenth of the best steady beta.", ""]
    lines += ["## The predictions", "", "| | said before the runs | held |", "|---|---|---|", *(f"| {name} | {found['said']} | {'yes' if found['held'] else '**no**'} |" for name, found in judged["predictions"].items()), ""]
    return "\n".join(line for line in lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python3 -m graph_scale_dynamics.research.temperature_reading", description="reads the rows of the temperature study again and judges them by its criterion")
    parser.add_argument("--criterion", default=str(committed.path(S.CRITERION)))
    parser.add_argument("--rows", default=str(committed.path("temperature_1_rows.json")))
    parser.add_argument("--map", action="append", help="rows as they were made, to be packed into --rows")
    parser.add_argument("--search", action="append")
    parser.add_argument("--notes")
    parser.add_argument("--judged")
    parser.add_argument("--page")
    args = parser.parse_args(argv)
    if args.map or args.search:
        parts = {"map": [row for path in args.map or [] for row in S.kept(path)], "search": S.latest([row for path in args.search or [] for row in S.kept(path) if row["contract"] == T.ROW])}
        Path(args.rows).write_text(json.dumps(packed(parts), separators=(",", ":")).replace('{"contract":"gsd-temperature', '\n{"contract":"gsd-temperature') + "\n", encoding="utf-8")
    criterion = json.loads(Path(args.criterion).read_text(encoding="utf-8"))
    judged = judge(criterion, committed.read(AS_RUN), unpacked(json.loads(Path(args.rows).read_text(encoding="utf-8"))))
    if args.judged:
        Path(args.judged).write_text(json.dumps(judged, indent=1) + "\n", encoding="utf-8")
    written = page(judged, criterion, Path(args.notes).read_text(encoding="utf-8") if args.notes else "")
    if args.page:
        Path(args.page).write_text(written.rstrip() + "\n", encoding="utf-8")
    print(written)
    return 0


__all__ = ["AS_RUN", "CONTRACT", "ROWS", "SAID", "held_from", "judge", "of_size", "packed", "page", "unpacked", "within_a_tenth"]


if __name__ == "__main__":
    sys.exit(main())
