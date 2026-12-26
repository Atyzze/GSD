from __future__ import annotations

import argparse
import base64
import html
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from graph_scale_dynamics.research import temperature_curve as K
from graph_scale_dynamics.research import temperature_curve_study as S

CONTRACT = "gsd-temperature-curve-reading-1"
SWEEPS, CPU, CHANGES, BOTH = "sweeps", "cpu_even", "changes", "both"
MEASURES = {SWEEPS: "sweeps", CPU: "processor seconds"}
TOLD_BY = {**MEASURES, BOTH: "both together"}
DRAWS, FIT_WITHIN, FIT_LEAST = 1000, 4.0, 4
NOT_RUN = (S.LEFT_OUT,)


def interval(values, share: float = 0.9) -> list[float]:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    return [float(one) for one in np.quantile(values, [(1 - share) / 2, (1 + share) / 2])] if len(values) else [math.nan, math.nan]


def evened(rows: list[dict]) -> list[dict]:
    yards = [statistics.fmean(row["yard"]) for row in rows if row.get("yard")]
    usual = statistics.median(yards) if yards else 1.0
    return [dict(row, cpu_even=row["cpu"] * (usual / statistics.fmean(row["yard"]) if row.get("yard") else 1.0)) for row in rows]


def cost(rows: list[dict], key: str) -> float:
    there = sum(row["ended"] == K.THERE for row in rows)
    return sum(float(row.get(key) or 0.0) for row in rows) / there if there else math.inf


def costs_again(rows: list[dict], key: str, seed: int, draws: int = DRAWS) -> np.ndarray:
    spent, there = np.array([float(row.get(key) or 0.0) for row in rows]), np.array([row["ended"] == K.THERE for row in rows], dtype=float)
    at = np.random.default_rng(seed).integers(len(rows), size=(draws, len(rows)))
    with np.errstate(divide="ignore"):
        return spent[at].sum(axis=1) / there[at].sum(axis=1)


def lowest_point(factors: np.ndarray, values: np.ndarray, there: np.ndarray | None = None) -> tuple[float, float, float] | None:
    fine, there = np.isfinite(values), np.ones(len(values)) if there is None else np.asarray(there, dtype=float)
    if fine.sum() < 3:
        return None
    x, y = np.log(factors[fine]), np.log(values[fine])
    best = int(np.argmin(y))
    near = y <= y[best] + math.log(FIT_WITHIN)
    if near.sum() < FIT_LEAST:
        near = np.isin(np.arange(len(y)), np.argsort(np.abs(x - x[best]))[:FIT_LEAST])
    if near.sum() < 3:
        return None
    a, b, c = np.polyfit(x[near] - x[best], y[near], 2, w=np.sqrt(np.maximum(1.0, there[fine][near])))
    if a <= 0:
        return float(math.exp(x[best])), float(math.exp(y[best])), math.nan
    at = float(np.clip(-b / (2 * a), (x[near] - x[best]).min(), (x[near] - x[best]).max()))
    curve_at = -x[best]
    return float(math.exp(at + x[best])), float(math.exp(a * at * at + b * at + c)), float(math.exp(a * curve_at ** 2 + b * curve_at + c)) if x[near].min() - 1e-9 <= 0.0 <= x[near].max() + 1e-9 else math.nan


def of_cell(rows: list[dict], seed: int = 1) -> dict:
    arms: dict[float, list[dict]] = defaultdict(list)
    for row in rows:
        if row["ended"] not in NOT_RUN:
            arms[float(row["factor"])].append(row)
    factors = sorted(arms)
    out = {"runs": sum(map(len, arms.values())), "there": sum(row["ended"] == K.THERE for held in arms.values() for row in held), "arms": [], "best": {}, "starts": {}, "ends": {}}
    for factor in factors:
        held = arms[factor]
        stays = [row["held"] for row in held if row.get("held") is not None]
        out["arms"].append({"factor": factor, "beta": next((row["beta"] for row in held if row.get("beta")), None), "runs": len(held), "there": sum(row["ended"] == K.THERE for row in held), "held": statistics.fmean(stays) if stays else None,
                            **{key: cost(held, key) for key in (*MEASURES, CHANGES)}, **{f"{key}_in": interval(costs_again(held, key, seed + at)) for at, key in enumerate(MEASURES)}})
    seen = {key: np.array([cost(arms[factor], key) for factor in factors]) for key in MEASURES}
    drawn_again = {key: [costs_again(arms[factor], key, seed + place) for place, factor in enumerate(factors)] for key in MEASURES}
    seen[BOTH], drawn_again[BOTH] = np.sqrt(seen[SWEEPS] * seen[CPU]), [np.sqrt(one * other) for one, other in zip(drawn_again[SWEEPS], drawn_again[CPU], strict=True)]
    there = np.array([sum(row["ended"] == K.THERE for row in arms[factor]) for factor in factors])
    for key in TOLD_BY:
        whole = lowest_point(np.array(factors), seen[key], there) if factors else None
        if whole is None:
            continue
        again = drawn_again[key]
        drawn = [found for one in range(DRAWS) if (found := lowest_point(np.array(factors), np.array([values[one] for values in again]), there)) is not None]
        beta = next(row["beta"] / row["factor"] for held in arms.values() for row in held if row.get("beta"))
        on_it = next((float(value) for factor, value in zip(factors, seen[key], strict=True) if abs(factor - 1.0) < 1e-9 and math.isfinite(value)), None)
        out["best"][key] = {"factor": whole[0], "factor_in": interval([one[0] for one in drawn]), "beta": whole[0] * beta, "beta_in": [one * beta for one in interval([one[0] for one in drawn])], "cost": whole[1], "sd_log": float(np.std(np.log([one[0] for one in drawn]))),
                            "curve_costs": whole[2] / whole[1] if whole[2] == whole[2] else None if on_it is None else on_it / whole[1], "curve_costs_in": interval([one[2] / one[1] for one in drawn if one[2] == one[2]])}
    both = sorted({row["start"] for held in arms.values() for row in held})
    if len(both) == 2 and out["best"]:
        close = [row for held in arms.values() for row in held if abs(math.log(row["factor"] / out["best"][SWEEPS]["factor"])) <= math.log(1.12)]
        parts = {start: [row for row in close if row["start"] == start] for start in both}
        for start, held in parts.items():
            out["starts"][start] = {"runs": len(held), "there": sum(row["ended"] == K.THERE for row in held), **{key: cost(held, key) for key in MEASURES}}
        if all(one["there"] >= 3 for one in out["starts"].values()):
            out["random_over_empty"] = {key: {"times": out["starts"][K.RANDOM][key] / out["starts"][K.EMPTY][key], "in": interval(costs_again(parts[K.RANDOM], key, seed + 7) / costs_again(parts[K.EMPTY], key, seed + 8))} for key in MEASURES}
    ends = Counter(name if row["pieces"] == 1 else f"{row['pieces']} pieces" for held in arms.values() for row in held if row["ended"] == K.THERE for name in [next(iter(row["as"])).split(",")[0].removeprefix("a closed sheet of squares: ")])
    out["ends"] = dict(ends.most_common(6))
    return out


def line_of(cells: dict[int, dict], key: str) -> dict | None:
    seen = [(n, cell["best"][key]) for n, cell in sorted(cells.items()) if key in cell["best"] and cell["best"][key]["sd_log"] > 0]
    if len(seen) < 3:
        return None
    x, beta, sd = np.log([n for n, _one in seen]), np.array([one["beta"] for _n, one in seen]), np.array([one["beta"] * one["sd_log"] for _n, one in seen])
    rate, own = np.polyfit(x, beta, 1, w=1 / sd)
    drawn = np.polyfit(x, (beta + np.random.default_rng(3).normal(size=(DRAWS, len(x))) * sd).T, 1, w=1 / sd)
    return {"own": float(own), "rate": float(rate), "own_in": interval(drawn[1]), "rate_in": interval(drawn[0]), "sizes": [n for n, _one in seen], "off": {str(n): float(one["beta"] - own - rate * math.log(n)) for n, one in seen}}


def _said(value) -> str:
    return "yes" if value else "no" if value is not None else "cannot be told yet"


def on_the_curve(best: dict | None, bar: float) -> bool | None:
    if best is None:
        return None
    if best["curve_costs"] is None:
        return False
    if best["curve_costs"] <= bar:
        return True
    low = best["curve_costs_in"][0]
    return None if low <= bar else False


def verdicts(design: dict, cells: dict[int, dict[int, dict]], lines: dict) -> list[dict]:
    bars, out = design["bars"], []
    for degree in design["degrees"]:
        held, sizes = cells.get(degree, {}), design["sizes"]
        costs = {key: [held.get(n, {}).get("best", {}).get(key, {}).get("curve_costs") if held.get(n, {}).get("best", {}).get(key) else math.nan for n in sizes] for key in TOLD_BY}
        for key, words in TOLD_BY.items():
            told = [on_the_curve(held.get(n, {}).get("best", {}).get(key), bars["curve_costs_at_most"]) for n in sizes]
            answer = False if False in told else True if all(told) else None
            out.append({"degree": degree, "asks": f"is the curve within {bars['curve_costs_at_most']:g} times the best at every size, by {words}", "answer": _said(answer),
                        "seen": ", ".join(f"N={n:,}: " + ("none there on it" if one is None else f"{one:.2f} times") for n, one in zip(sizes, costs[key], strict=True) if one is None or one == one) or "nothing yet"})
        apart = {n: held[n]["best"][CPU]["factor"] / held[n]["best"][SWEEPS]["factor"] for n in sizes if n in held and all(key in held[n]["best"] for key in MEASURES)}
        met = {n: held[n]["best"][CPU]["factor_in"][0] <= held[n]["best"][SWEEPS]["factor_in"][1] and held[n]["best"][SWEEPS]["factor_in"][0] <= held[n]["best"][CPU]["factor_in"][1] or abs(math.log(apart[n])) <= math.log(bars["measures_apart_at_most"]) for n in apart}
        out.append({"degree": degree, "asks": "do sweeps and processor time name the same best temperature", "answer": _said(None if not met else False if not all(met.values()) else True if len(met) == len(sizes) else None),
                    "seen": ", ".join(f"N={n:,}: the clock's beta is {ratio:.2f} times the sweeps'" for n, ratio in apart.items()) or "nothing yet"})
        ways = {n: held[n]["random_over_empty"][SWEEPS] for n in sizes if n in held and "random_over_empty" in held[n]}
        out.append({"degree": degree, "asks": "does it get there from both starts, as soon from the one as from the other", "answer": _said(None if not ways else False if any(one["in"][0] > bars["starts_apart_at_most"] or one["in"][1] < 1 / bars["starts_apart_at_most"] for one in ways.values()) else True if len(ways) == len(sizes) else None),
                    "seen": ", ".join(f"N={n:,}: from the dense start {one['times']:.2f} times the sweeps ({one['in'][0]:.2f} to {one['in'][1]:.2f})" for n, one in ways.items()) or "nothing yet"})
    return out


def judge(design: dict, rows: list[dict]) -> dict:
    by: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in evened(rows):
        by[(row["degree"], row["n"])].append(row)
    cells = {degree: {n: of_cell(by[(degree, n)]) for n in design["sizes"] if by.get((degree, n))} for degree in design["degrees"]}
    lines = {degree: {key: line_of(held, key) for key in TOLD_BY} for degree, held in cells.items()}
    return {"contract": CONTRACT, "curve": design["curve"], "rows": len(rows), "cells": {str(degree): {str(n): cell for n, cell in held.items()} for degree, held in cells.items()}, "lines": {str(degree): found for degree, found in lines.items()}, "verdicts": verdicts(design, cells, lines)}


def _number(value: float) -> str:
    if value is None or not math.isfinite(value):
        return "none there"
    for unit, size in (("B", 1e9), ("M", 1e6), ("k", 1e3)):
        if value >= size:
            return f"{value / size:.3g}{unit}"
    return f"{value:.3g}"


def words(design: dict, judged: dict, far: dict | None = None) -> str:
    curve = design["curve"]
    out = ["# The temperature curve, tried", "", f"The curve: beta = {curve['own']:g} + {curve['rate']:g} x ln N. A factor of 1 is the curve; under 1 is hotter, over 1 colder. What a temperature costs is all that its runs spent, divided by the runs that came to the lowest energy.", ""]
    if far:
        out += [f"So far: {sum(far['ended'].values()):,} runs ended ({', '.join(f'{count:,} {name}' for name, count in far['ended'].items()) or 'none'}), {far['running']} running, {far['core_hours']:g} core hours, {far['cells_closed']} of {far['cells']} parts done" + (f"; now at {', '.join(far['now'])}" if far["now"] else "") + "." + (f" No temperature brought three graphs there at {', '.join(far['nothing_there'])}, so no larger one of that degree is tried." if far.get("nothing_there") else ""), ""]
    out += ["## The answers", "", "| degree | question | answer | seen |", "|---|---|---|---|", *(f"| {one['degree']} | {one['asks']} | **{one['answer']}** | {one['seen']} |" for one in judged["verdicts"]), "",
            "## The best temperature at each size", "", "| degree | N | the curve's beta | best by sweeps | best by processor time | best by both | sweeps at the best | seconds at the best |", "|---|---|---|---|---|---|---|---|"]
    for degree, held in judged["cells"].items():
        for n, cell in held.items():
            told = {key: (f"{one['beta']:.2f} ({one['beta_in'][0]:.2f} to {one['beta_in'][1]:.2f})", _number(one["cost"])) if (one := cell["best"].get(key)) else ("not yet", "") for key in TOLD_BY}
            out.append(f"| {degree} | {int(n):,} | {K.curve(int(n), curve['own'], curve['rate']):.2f} | {told[SWEEPS][0]} | {told[CPU][0]} | {told[BOTH][0]} | {told[SWEEPS][1]} | {told[CPU][1]} |")
    out += ["", "## The line through the best ones", ""]
    for degree, found in judged["lines"].items():
        for key, name in TOLD_BY.items():
            line = found[key]
            out.append(f"- Degree {degree}, by {name}: " + ("three sizes are needed for a line." if line is None else f"beta = {line['own']:.2f} ({line['own_in'][0]:.2f} to {line['own_in'][1]:.2f}) + {line['rate']:.3f} ({line['rate_in'][0]:.3f} to {line['rate_in'][1]:.3f}) x ln N."))
    for degree, held in judged["cells"].items():
        for n, cell in held.items():
            out += ["", f"## Degree {degree}, N={int(n):,}", "", f"What the finished graphs are: {', '.join(f'{count} {name}' for name, count in cell['ends'].items()) or 'none yet'}.", "", "| factor | beta | there | sweeps for one | seconds for one | changes for one | it stays |", "|---|---|---|---|---|---|---|"]
            out += [f"| {arm['factor']:g} | {'' if arm['beta'] is None else format(arm['beta'], '.3f')} | {arm['there']} of {arm['runs']} | {_number(arm[SWEEPS])} | {_number(arm[CPU])} | {_number(arm[CHANGES])} | {'' if arm['held'] is None else format(arm['held'], '.0%')} |" for arm in cell["arms"]]
    return "\n".join(out) + "\n"


def figure(design: dict, judged: dict, rows: list[dict], path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    ink, clock, wide = "#0F766E", "#C2410C", len(design["sizes"]) + 1
    drawn, panels = plt.subplots(len(design["degrees"]), wide, figsize=(3.0 * wide, 2.9 * len(design["degrees"])), layout="constrained", squeeze=False)
    for line, degree in zip(panels, design["degrees"], strict=True):
        held = judged["cells"].get(str(degree), {})
        for panel, n in zip(line, design["sizes"], strict=False):
            panel.set_title(f"degree {degree}, N = {n:,}", fontsize=9)
            cell = held.get(str(n))
            if not cell:
                panel.set(xticks=[], yticks=[])
                panel.text(0.5, 0.5, "not yet", transform=panel.transAxes, ha="center", color="#6B7280")
                continue
            panel.axvline(1.0, color="#6B7280", linewidth=1.0, linestyle=(0, (4, 2)))
            panel.set_xlabel("beta over the curve's beta", fontsize=8)
            for key, color, marker in ((SWEEPS, ink, "o"), (CPU, clock, "s")):
                told = [(arm["factor"], arm[key], *arm[f"{key}_in"]) for arm in cell["arms"] if math.isfinite(arm[key])]
                if not told:
                    continue
                best = cell["best"][key]["cost"] if key in cell["best"] else min(one[1] for one in told)
                x, y, low, high = (np.array(one, dtype=float) / (best if at else 1.0) for at, one in enumerate(zip(*told, strict=True)))
                panel.errorbar(x, y, yerr=[np.maximum(0, y - low), np.where(np.isfinite(high), np.maximum(0, high - y), 0)], color=color, marker=marker, markersize=4, linewidth=1.3, elinewidth=0.8, label=MEASURES[key])
                none = [arm["factor"] for arm in cell["arms"] if not arm["there"]]
                panel.plot(none, [0.97] * len(none), marker="x", markersize=5, linestyle="none", color="#6B7280", transform=panel.get_xaxis_transform(), label="none came there" if key == CPU and none else None)
                if key in cell["best"]:
                    panel.axvspan(*cell["best"][key]["factor_in"], color=color, alpha=0.12, linewidth=0)
            panel.set_yscale("log")
            panel.tick_params(labelsize=7)
        line[0].set_ylabel("cost of one, over the best", fontsize=8)
        both, last = [row for row in rows if row["degree"] == degree and row["ended"] == K.THERE and row.get("course") and abs(row["factor"] - 1) < 1e-9 or row["degree"] == degree and row["ended"] == K.THERE and row.get("course") and row["seed"] == design["first_seed"]], line[-1]
        for row in both[-60:]:
            sweeps, links, _energy = zip(*row["course"], strict=True)
            last.plot(np.maximum(sweeps, 0.5), np.maximum(links, 0.02), color=clock if row["start"] == K.RANDOM else ink, linewidth=0.7, alpha=0.5)
        last.set(xscale="log", yscale="log", title=f"degree {degree}: from both sides")
        last.title.set_fontsize(9)
        last.set_xlabel("sweeps", fontsize=8)
        last.set_ylabel("links a node", fontsize=8)
        last.tick_params(labelsize=7, which="both")
    named = {label: handle for panel in panels.flat for handle, label in zip(*panel.get_legend_handles_labels(), strict=True)}
    if named:
        drawn.legend(list(named.values()), list(named), loc="outside upper center", ncols=3, fontsize=9, frameon=False)
    drawn.savefig(path, dpi=130)
    plt.close(drawn)


def _table(lines: list[str]) -> str:
    cells = [[html.escape(one.strip()).replace("**", "") for one in line.strip().strip("|").split("|")] for line in lines if not set(line) <= set("|- ")]
    return "<table>" + "".join("<tr>" + "".join(f"<{'th' if at == 0 else 'td'}>{one}</{'th' if at == 0 else 'td'}>" for one in row) + "</tr>" for at, row in enumerate(cells)) + "</table>"


def page(text: str, picture: Path, running: bool) -> str:
    out, table = [], []
    for line in [*text.split("\n"), ""]:
        if line.startswith("|"):
            table.append(line)
            continue
        if table:
            out.append(_table(table))
            table = []
        if line.startswith("## "):
            out.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif line.startswith("# "):
            out.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.strip():
            out.append(f"<p>{html.escape(line)}</p>")
    image = f"<img alt='what each temperature costs, by size and degree' src='data:image/png;base64,{base64.b64encode(picture.read_bytes()).decode()}'>" if picture.is_file() else ""
    at = next((place for place, one in enumerate(out) if one.startswith("<h2>")), len(out))
    return ("<!DOCTYPE html><html lang='en'><meta charset='utf-8'><title>The temperature curve</title>" + ("<meta http-equiv='refresh' content='60'>" if running else "")
            + "<style>body{font:15px/1.5 system-ui,sans-serif;max-width:1200px;margin:24px auto;padding:0 16px;color:#111;background:#fff}img{width:100%}table{border-collapse:collapse;margin:8px 0;font-size:13px}td,th{border-bottom:1px solid #ddd;padding:4px 10px;text-align:left;vertical-align:top}h2{margin-top:28px}</style>"
            + "".join([*out[:at], image, *out[at:]]) + "</html>")


def write(folder: Path, design: dict, rows: list[dict], far: dict | None = None) -> dict:
    judged = judge(design, rows)
    text, picture = words(design, judged, far), folder / "curve.png"
    figure(design, judged, rows, picture)
    (folder / "reading.md").write_text(text, encoding="utf-8")
    (folder / "reading.json").write_text(json.dumps(judged, indent=1, default=float), encoding="utf-8")
    (folder / S.PAGE).write_text(page(text, picture, bool(far and far["running"])), encoding="utf-8")
    return judged


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="the temperature curve's reading of a folder of rows")
    parser.add_argument("folder", type=Path)
    args = parser.parse_args(argv)
    design = json.loads((args.folder / S.COPY).read_text(encoding="utf-8"))
    rows, states = S.kept(args.folder)
    write(args.folder, design, list(rows.values()), S.how_far(design, rows, states, S.stands(design, rows, states), 0))
    return 0


__all__ = ["BOTH", "CONTRACT", "MEASURES", "TOLD_BY", "cost", "evened", "figure", "judge", "line_of", "lowest_point", "main", "of_cell", "page", "verdicts", "words", "write"]

if __name__ == "__main__":
    raise SystemExit(main())
