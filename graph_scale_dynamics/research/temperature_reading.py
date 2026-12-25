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
KEPT, DIGITS = ("seed", "first", "ran", "held", "changes"), 12
AT_LEAST = 12
SAYS_AT = (512, 1024, 4096, 16384, 65536, 1048576)
BY = (("slow", T._slow_log), ("typical", T._typical_log))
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


def steady_arms(n: int, rows: list[dict]) -> dict[float, list[dict]]:
    arms: dict[float, list[dict]] = defaultdict(list)
    for row in rows:
        if row["n"] == n and row["start"] == "empty" and row["profile"]["shape"] == T.STEADY and row["seed"] < T.SURE_SEEDS:
            arms[row["profile"]["to_beta"]].append(row)
    return dict(sorted(arms.items()))


def curve_of(arms: dict[float, list[dict]], bars: dict) -> tuple[list[float], list[np.ndarray]]:
    betas = [beta for beta, held in arms.items() if len(held) >= AT_LEAST and T.serves(T.told(held, sure=True), bars)]
    return betas, [T.times_of(arms[beta])[0] for beta in betas]


def with_size(sizes: list[int], rows: list[dict], bars: dict) -> dict | None:
    curves = {n: curve_of(steady_arms(n, rows), bars) for n in sizes}
    curves = {n: (betas, times) for n, (betas, times) in curves.items() if len(betas) >= 4}
    return {name: T.follows_size({n: T.bottoms(betas, times, of=of, seed=n) for n, (betas, times) in curves.items()}, sizes=SAYS_AT) for name, of in BY} if len(curves) >= 2 else None


def of_size(n: int, rows: list[dict], stays: list[dict], bars: dict) -> dict:
    arms = steady_arms(n, rows)
    table = {beta: T.told(arms[beta], sure=True) for beta in sorted(arms)}
    served = [beta for beta, found in table.items() if T.serves(found, bars)]
    best = min(served, key=lambda beta: table[beta]["slow"])
    against = {beta: T.beside(arms[best], arms[beta]) for beta in table if beta != best}
    put: dict[float, list[float]] = defaultdict(list)
    for row in stays:
        if row["n"] == n:
            put[row["profile"]["to_beta"]].append(row["held"])
    shares = {beta: {"seeds": len(put[beta]), "held": float(np.mean(put[beta])), "least": float(min(put[beta])), "most": float(max(put[beta]))} for beta in sorted(put)}
    curve, times = curve_of(arms, bars)
    return {"n": n, "table": {f"{beta:g}": found for beta, found in table.items()}, "best": best, "best_beside": {f"{beta:g}": found for beta, found in against.items()},
            "bottom": {name: T.bottom(curve, times, of=of) for name, of in BY} if len(curve) >= 4 else None,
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
    return {"contract": CONTRACT, "criterion": criterion["contract"], "law": criterion["law"], "said": SAID + ". k, M and B are thousands, millions and billions of sweeps", "changed": as_run["changed"], "sizes": sizes, "with_size": with_size([int(n) for n in sizes], mapped, bars), "searches": cards, "cooled": cooled(rows, cards), "starts": from_other_starts(rows["map"]), "predictions": {name: {"held": bool(told[name]), "said": criterion["predictions"][name]} for name in criterion["predictions"] if name in told}}


def cooled(rows: dict[str, list[dict]], cards: dict) -> list[dict]:
    out = []
    for name, card in cards.items():
        if card["phase"] != T.DONE:
            continue
        steady = [row for row in rows["search"] if row["n"] == int(name) and row["seed"] >= T.SURE_SEEDS and row["arm"] == T.name_of(card["steady"])]
        for arm, held in T.by_arm([row for row in rows["map"] if row["contract"] == T.ROW and row["n"] == int(name) and row["profile"]["shape"] != T.STEADY], sure=True).items():
            out.append({"n": int(name), "arm": arm, "profile": held[0]["profile"], "told": T.told(held, sure=True), "beside_steady": T.beside(held, steady)})
    return out


def from_other_starts(rows: list[dict]) -> dict:
    out: dict = {}
    for row in rows:
        if row["contract"] == T.ROW and row["start"] != "empty":
            out.setdefault((row["n"], row["start"]), {}).setdefault(row["arm"], []).append(row)
    return {f"N={n}, {start}": {"arms": {arm: T.told(held) for arm, held in arms.items()}} for (n, start), arms in sorted(out.items())}


def _profile_named(rows: list[dict], arm: str) -> dict:
    return next(row["profile"] for row in rows if row["arm"] == arm)


def _number(value: float | None) -> str:
    if value is None:
        return "-"
    for size, sign in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if value >= size * 0.9995:
            return f"{value / size:.3g}{sign}"
    return f"{value:.3g}"


def _between(pair) -> str:
    return f"({_number(pair[0])} to {_number(pair[1])})"


def _two(pair) -> str:
    return f"({pair[0]:.2f} to {pair[1]:.2f})"


def page(judged: dict, criterion: dict, notes: str = "") -> str:
    lines = [f"# {criterion['question']}", "", f"{judged['said'][0].upper()}{judged['said'][1:]}.", "", *([notes.strip(), ""] if notes.strip() else []), *(["What was not done as the criterion says:", "", *(f"- {one}" for one in judged["changed"]), ""] if judged["changed"] else [])]
    for size in judged["sizes"].values():
        lines += [f"## Steady temperatures at N={size['n']}", "", "| beta | seeds | came there | sweeps, middle seed | sweeps, slowest quarter | nine in ten by | stands on it | the best is so many times as fast | seconds a seed |", "|---|---|---|---|---|---|---|---|---|"]
        for beta, found in size["table"].items():
            beside, came = size["best_beside"].get(beta), found["there"] >= T.PLAN["bars"]["there"] * found["seeds"]
            lines.append("| " + " | ".join([f"**{beta}**" if beside is None else beta, str(found["seeds"]), f"{found['there'] / found['seeds']:.0%}", f"{_number(found['middle'])} {_between(found['middle_in'])}", f"{_number(found['slow'])} {_between(found['slow_in'])}", _number(found["nine_in_ten"]),
                                            "-" if found["held"] is None else f"{found['held']:.1%}", "" if beside is None else "too few came to say" if not came else f"{beside['slow_times']:.2f} ({beside['slow_in'][0]:.2f} to {beside['slow_in'][1]:.2f}), p {beside['p_sooner']:.2g}", f"{found['seconds'] / found['seeds']:.2g}"]) + " |")
        bottom, waits = size["bottom"], size["still_to_wait"]
        lines += ["", "A sheet put there stands on it for: " + ", ".join(f"{found['held']:.0%} at {beta}" for beta, found in size["put_there"].items()) + (f". Nine tenths from beta {size['stays_from']:.2f} on." if size["stays_from"] else "."),
                  *([] if bottom is None else [f"The bottom of the curve: beta {bottom['slow']['beta']:.2f} ({bottom['slow']['in'][0]:.2f} to {bottom['slow']['in'][1]:.2f}) by the slowest quarter, {bottom['typical']['beta']:.2f} ({bottom['typical']['in'][0]:.2f} to {bottom['typical']['in'][1]:.2f}) by the geometric mean of all seeds."]), "",
                  "How much longer a run waits, on average, once it has waited longer than so many of the others (looked at after the runs, no bar):", "", "| beta | at the start | " + " | ".join(f"after {one['share']:.0%}" for one in next(iter(waits.values()))[1:]) + " |", "|---|" + "---|" * len(next(iter(waits.values()))),
                  *(f"| {beta} | " + " | ".join(f"{_number(one['rest'])} {_between(one['in'])}" for one in found) + " |" for beta, found in waits.items() if float(beta) in (size["best"], 4.0) or beta == list(waits)[-1]), ""]
    if judged["with_size"]:
        by, sizes = judged["with_size"]["slow"], judged["sizes"]
        line, power = by["plus_log_N"], by["power"]
        lines += ["## How the best steady temperature follows the size", "", f"A line through the bottoms at N={', '.join(map(str, by['sizes']))}, by the slowest quarter: beta {line['beta']:.2f} at N={by['at']} ({line['beta_in'][0]:.2f} to {line['beta_in'][1]:.2f}) and {line['rate']:+.2f} x ln(N/{by['at']}) ({line['rate_in'][0]:.2f} to {line['rate_in'][1]:.2f}), "
                  f"which is {line['rate'] * math.log(2):+.2f} at every doubling. By the geometric mean of all seeds the rate is {judged['with_size']['typical']['plus_log_N']['rate']:.2f} ({judged['with_size']['typical']['plus_log_N']['rate_in'][0]:.2f} to {judged['with_size']['typical']['plus_log_N']['rate_in'][1]:.2f}). As a power it is {power['beta']:.2f} x (N/{by['at']})^{power['rate']:.3f} ({power['rate_in'][0]:.3f} to {power['rate_in'][1]:.3f}). "
                  "Past the largest size run, each row is what the line says and not what was seen.", "", "| N | the bottom seen | the line in ln N | the power |", "|---|---|---|---|",
                  *(f"| {n} | {sizes[str(n)]['bottom']['slow']['beta']:.2f} {_two(sizes[str(n)]['bottom']['slow']['in'])} | {sizes[str(n)]['bottom']['slow']['beta'] - line['off_the_line'][str(n)]:.2f} | {sizes[str(n)]['bottom']['slow']['beta'] - power['off_the_line'][str(n)]:.2f} |" for n in by["sizes"]),
                  *(f"| {int(n):,} | not run | {said['beta']:.2f} {_two(said['in'])} | {power['says'][n]['beta']:.2f} {_two(power['says'][n]['in'])} |" for n, said in line["says"].items()), ""]
    for card in judged["searches"].values():
        lines += [f"## Changing temperatures at N={card['n']}", ""]
        if card["phase"] != T.DONE:
            lines += [f"The search stands at: {card['phase']}.", ""]
            continue
        lines += ["| on fresh seeds | seeds | came there | sweeps, middle seed | sweeps, slowest quarter | nine in ten by | stands on it |", "|---|---|---|---|---|---|---|"]
        same = card["steady"] == T.steady(card["own_beta"])
        for name, words in (("own", "as drawn"), ("steady", "best steady, and as drawn" if same else "best steady"), ("moving", "best changing")):
            if name == "own" and same:
                continue
            found, profile = card["sure"][name], T.steady(card["own_beta"]) if name == "own" else card[name]
            lines.append("| " + " | ".join([f"{words}: {T.name_of(profile)}", str(found["seeds"]), f"{found['there'] / found['seeds']:.0%}", f"{_number(found['middle'])} {_between(found['middle_in'])}", f"{_number(found['slow'])} {_between(found['slow_in'])}", _number(found["nine_in_ten"]), f"{found['held']:.1%}"]) + " |")
        for name, words in (("steady_beside_own", "The best steady one against the law as drawn"), ("moving_beside_own", "The best changing one against the law as drawn"), ("moving_beside_steady", "The best changing one against the best steady one")):
            if same and name != "moving_beside_steady":
                continue
            found = card[name]
            lines += ["", f"{words}: {found['slow_times']:.2f} times as fast by the slowest quarter ({found['slow_in'][0]:.2f} to {found['slow_in'][1]:.2f}), {found['middle_times']:.2f} at the middle seed ({found['middle_in'][0]:.2f} to {found['middle_in'][1]:.2f}), sooner in {found['sooner']:.0%} of all pairs of seeds (p {found['p_sooner']:.2g})."]
        lines += ["", f"**Taken by the rule: {T.name_of(card['profile'])}.**", ""]
        last = card["raced"][-1]
        lines += ["The last round of the race, " + f"{last[0]['seeds']} seeds each: " + "; ".join(f"{one['arm']}, {_number(one['slow'])}" for one in last) + ".", ""]
        if "begun_warm" in card:
            lines += [f"In the first round {card['begun_warm']['profiles']} profiles began warmer than they ended, their middle one with a geometric mean of {_number(card['begun_warm']['middle'])} sweeps; {card['begun_cold']['profiles']} began colder, {_number(card['begun_cold']['middle'])}. "
                      f"The best changing one spends {card['near_the_best_steady']:.0%} of a middle seed's time within a tenth of the best steady beta.", ""]
    if judged["cooled"]:
        lines += ["## Profiles that are plainly cooled, on fresh seeds", "", "Chosen after the race was seen, so no bar rests on them.", "", "| N | profile | seeds | sweeps, middle seed | sweeps, slowest quarter | stands on it | times as fast as the best steady one, slowest quarter | sooner in so many pairs of seeds |", "|---|---|---|---|---|---|---|---|",
                  *(f"| {one['n']} | {one['arm']} | {one['told']['seeds']} | {_number(one['told']['middle'])} {_between(one['told']['middle_in'])} | {_number(one['told']['slow'])} {_between(one['told']['slow_in'])} | {one['told']['held']:.1%} | {one['beside_steady']['slow_times']:.2f} ({one['beside_steady']['slow_in'][0]:.2f} to {one['beside_steady']['slow_in'][1]:.2f}) | {one['beside_steady']['sooner']:.0%} |" for one in judged["cooled"]), ""]
    if judged["starts"]:
        arms = list(next(iter(judged["starts"].values()))["arms"])
        lines += ["## From other starts", "", "| start | " + " | ".join(f"{arm}: middle seed, slowest quarter" for arm in arms) + " |", "|---|" + "---|" * len(arms),
                  *(f"| {start} | " + " | ".join(f"{_number(found['arms'][arm]['middle'])}, {_number(found['arms'][arm]['slow'])} ({found['arms'][arm]['there']} of {found['arms'][arm]['seeds']})" if arm in found["arms"] else "-" for arm in arms) + " |" for start, found in judged["starts"].items()), ""]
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
    judged = judge(criterion, committed.read(committed.path(AS_RUN)), unpacked(json.loads(Path(args.rows).read_text(encoding="utf-8"))))
    if args.judged:
        Path(args.judged).write_text(json.dumps(judged, indent=1) + "\n", encoding="utf-8")
    written = page(judged, criterion, Path(args.notes).read_text(encoding="utf-8") if args.notes else "")
    if args.page:
        Path(args.page).write_text(written.rstrip() + "\n", encoding="utf-8")
    print(written)
    return 0


__all__ = ["AS_RUN", "CONTRACT", "ROWS", "SAID", "SAYS_AT", "curve_of", "held_from", "judge", "of_size", "packed", "page", "steady_arms", "unpacked", "with_size", "within_a_tenth"]


if __name__ == "__main__":
    sys.exit(main())
