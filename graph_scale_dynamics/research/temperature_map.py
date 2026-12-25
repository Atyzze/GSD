from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from graph_scale_dynamics.research import temperature_profile as T
from graph_scale_dynamics.research import temperature_reading as R
from graph_scale_dynamics.research import temperature_search as S
from graph_scale_dynamics.resources import committed

CONTRACT = "gsd-temperature-map-1"
INK, GREY, WARM = "#1B1B1B", "#6B6B6B", "#C2410C"
OF_SIZE = {64: ("#0F766E", "o"), 256: ("#7C3AED", "s")}
OF_ARM = {"own": ("#6B6B6B", (0, (4, 2))), "steady": ("#0F766E", "-"), "moving": ("#C2410C", (0, (6, 1.5, 1.2, 1.5)))}
STYLE = {"font.size": 10, "axes.titlesize": 11, "axes.labelsize": 11, "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9, "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "savefig.dpi": 200}


def there_by(rows: list[dict], sweeps: np.ndarray) -> np.ndarray:
    times, there = T.times_of(rows)
    return np.array([(there & (times <= sweep)).mean() for sweep in sweeps])


def not_told(rows: list[dict], sweeps: np.ndarray, most: float = 0.2) -> np.ndarray:
    times, there = T.times_of(rows)
    return np.array([(~there & (times < sweep)).mean() > most for sweep in sweeps])


def _edges(values: list[float]) -> np.ndarray:
    held = np.asarray(values, dtype=float)
    middle = (held[1:] + held[:-1]) / 2
    return np.concatenate([[held[0] - (middle[0] - held[0])], middle, [held[-1] + (held[-1] - middle[-1])]])


def _arms(rows: list[dict], n: int) -> dict[float, list[dict]]:
    out: dict[float, list[dict]] = {}
    for row in rows:
        if row["contract"] == T.ROW and row["n"] == n and row["start"] == "empty" and row["profile"]["shape"] == T.STEADY and row["seed"] < T.SURE_SEEDS:
            out.setdefault(row["profile"]["to_beta"], []).append(row)
    return dict(sorted(out.items()))


def _by_powers(axis) -> None:
    from matplotlib.ticker import FuncFormatter, LogLocator
    axis.set_major_locator(LogLocator(base=10, numticks=12))
    axis.set_major_formatter(FuncFormatter(lambda value, _at: "" if value <= 0 else f"{value / 1e9:g}B" if value >= 1e9 else f"{value / 1e6:g}M" if value >= 1e6 else f"{value / 1e3:g}k" if value >= 1e3 else f"{value:g}"))


def steady_map(judged: dict, rows: list[dict]):
    import matplotlib
    matplotlib.use("Agg", force=False)
    import matplotlib.pyplot as plt
    plt.rcParams.update(STYLE)
    figure, panels = plt.subplots(2, 2, figsize=(9.4, 8.2), layout="constrained")
    for panel, (name, size) in zip(panels[0], judged["sizes"].items(), strict=False):
        n, arms = int(name), _arms(rows, int(name))
        betas = list(arms)
        low = min(min(T.times_of(held)[0]) for held in arms.values())
        high = max(size["table"][f"{beta:g}"]["slow_in"][1] for beta in betas) * 1.2
        sweeps = np.geomspace(max(low, high / 1e5), high, 160)
        shares = np.array([there_by(arms[beta], sweeps[1:]) for beta in betas]).T
        shares = np.ma.masked_where(np.array([not_told(arms[beta], sweeps[1:]) for beta in betas]).T, shares)
        panel.set_facecolor("#D9D9D9")
        drawn = panel.pcolormesh(_edges(betas), sweeps, shares, cmap="YlGnBu", vmin=0, vmax=1, shading="flat", rasterized=True)
        panel.set_yscale("log")
        _by_powers(panel.yaxis)
        for key, label, marker, line in (("slow", "slowest quarter", "D", "-"), ("middle", "middle seed", "o", (0, (3, 1.5)))):
            found = [(beta, size["table"][f"{beta:g}"]) for beta in betas if size["table"][f"{beta:g}"]["there"] >= (0.9 if key == "slow" else 0.5) * size["table"][f"{beta:g}"]["seeds"]]
            middle = np.array([one[key] for _beta, one in found])
            sides = np.abs(np.array([one[f"{key}_in"] for _beta, one in found]).T - middle)
            panel.errorbar([beta for beta, _one in found], middle, yerr=sides, color=INK, marker=marker, markersize=4.5, markerfacecolor="white", linewidth=1.4, linestyle=line, elinewidth=1.0, label=label)
        panel.axvline(4.0, color=GREY, linewidth=1.0, linestyle=(0, (2, 2)))
        panel.axvline(size["best"], color=WARM, linewidth=1.6)
        if size["stays_from"]:
            panel.axvspan(_edges(betas)[0], size["stays_from"], facecolor="none", edgecolor=GREY, hatch="///", linewidth=0.0, alpha=0.55)
        panel.set_xlim(_edges(betas)[0], _edges(betas)[-1])
        panel.set_ylim(sweeps[0], sweeps[-1])
        panel.set_title(f"N = {n}: soonest at beta {size['best']:g}" + (", as drawn" if size["best"] == 4.0 else ""))
        panel.set_xlabel("beta (hot on the left, cold on the right)")
        panel.set_ylabel("sweeps from the empty graph")
        for spine in ("top", "right"):
            panel.spines[spine].set_visible(True)
    figure.colorbar(drawn, ax=list(panels[0]), shrink=0.9, label="share of seeds at the sheet by then")
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles, _labels = panels[0][0].get_legend_handles_labels()
    figure.legend(handles=[*handles, Line2D([], [], color=WARM, linewidth=1.6, label="the best steady beta"), Line2D([], [], color=GREY, linewidth=1.0, linestyle=(0, (2, 2)), label="as drawn, beta 4"),
                           Patch(facecolor="none", edgecolor=GREY, hatch="///", linewidth=0.0, label="a finished sheet does not stay"), Patch(facecolor="#D9D9D9", label="not run so long")], loc="outside upper center", ncols=3, columnspacing=1.6, handlelength=1.8)
    stays, slower = panels[1]
    for name, size in judged["sizes"].items():
        color, marker = OF_SIZE.get(int(name), (INK, "^"))
        put = size["put_there"]
        betas = [float(beta) for beta in put]
        middle = np.array([one["held"] for one in put.values()])
        stays.vlines(betas, [one["least"] for one in put.values()], [one["most"] for one in put.values()], color=color, linewidth=1.0, alpha=0.6)
        stays.plot(betas, middle, color=color, marker=marker, markersize=5, linewidth=1.6, label=f"N = {name}")
        found = [(float(beta), one) for beta, one in size["best_beside"].items() if size["table"][beta]["there"] >= 0.9 * size["table"][beta]["seeds"]]
        times = np.array([one["slow_times"] for _beta, one in found] + [1.0])
        sides = np.abs(np.array([one["slow_in"] for _beta, one in found] + [[1.0, 1.0]]).T - times)
        order = np.argsort([beta for beta, _one in found] + [size["best"]])
        slower.errorbar(np.array([beta for beta, _one in found] + [size["best"]])[order], times[order], yerr=sides[:, order], color=color, marker=marker, markersize=5, linewidth=1.6, elinewidth=1.0, label=f"N = {name}")
    stays.axhline(0.9, color=GREY, linewidth=1.0, linestyle=(0, (2, 2)))
    stays.text(stays.get_xlim()[1], 0.875, "nine tenths", ha="right", va="top", color=GREY, fontsize=9)
    stays.set_ylim(0, 1.03)
    stays.set_title("Does a finished sheet stay?")
    stays.set_xlabel("beta")
    stays.set_ylabel("share of the time it is the sheet")
    stays.legend(loc="lower right")
    slower.set_yscale("log")
    slower.set_yticks([1, 2, 5, 10, 20, 50, 100, 200], ["1", "2", "5", "10", "20", "50", "100", "200"])
    slower.minorticks_off()
    slower.set_title("How much slower than the best steady beta?")
    slower.set_xlabel("beta")
    slower.set_ylabel("times as many sweeps (slowest quarter)")
    slower.legend(loc="upper left")
    return figure


def profiles_beside(judged: dict, rows: list[dict]):
    import matplotlib
    matplotlib.use("Agg", force=False)
    import matplotlib.pyplot as plt
    plt.rcParams.update(STYLE)
    cards = {name: card for name, card in judged["searches"].items() if card["phase"] == T.DONE}
    figure, panels = plt.subplots(2, len(cards), figsize=(4.7 * len(cards), 7.4), layout="constrained", squeeze=False, height_ratios=[1, 1.25])
    for column, (name, card) in enumerate(cards.items()):
        n, own = int(name), T.steady(card["own_beta"])
        arms = {"own": own, "steady": card["steady"], "moving": card["moving"]}
        fresh = {key: [row for row in rows if row["n"] == n and row["seed"] >= T.SURE_SEEDS and row["arm"] == T.name_of(profile)] for key, profile in arms.items()}
        high = max(card["sure"][key]["slow"] for key in arms) * 2
        sweeps = np.geomspace(high / 1e4, high, 400)
        course, came = panels[0][column], panels[1][column]
        for at, one in enumerate(card["raced"][-1][1:]):
            profile = R._profile_named(rows, one["arm"])
            course.plot(sweeps, [T.beta_at(profile, sweep) for sweep in sweeps], color="#D6A48A", linewidth=1.0, label=None if at else "next best changing ones")
        for key, words in (("own", "as drawn"), ("steady", "best steady"), ("moving", "best changing")):
            color, line = OF_ARM[key]
            if key != "own" or arms["own"] != arms["steady"]:
                course.plot(sweeps, [T.beta_at(arms[key], sweep) for sweep in sweeps], color=color, linestyle=line, linewidth=2.0, label=words)
                came.plot(sweeps, there_by(fresh[key], sweeps), color=color, linestyle=line, linewidth=2.0, label=f"{words}, {len(fresh[key]):,} seeds")
        for panel in (course, came):
            panel.set_xscale("log")
            _by_powers(panel.xaxis)
            panel.set_xlim(sweeps[0], sweeps[-1])
        course.set_ylabel("beta (cold is up)")
        course.set_title(f"N = {n}: the temperatures")
        course.legend(loc="best")
        came.set_ylim(0, 1.02)
        came.set_ylabel("share of fresh seeds at the sheet")
        came.set_xlabel("sweeps from the empty graph")
        came.set_title(f"N = {n}: how soon they bring it there")
        came.legend(loc="upper left")
    return figure


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python3 -m graph_scale_dynamics.research.temperature_map", description="draws the phase map of a law's temperatures, and its best profiles, from the committed rows")
    parser.add_argument("--rows", default=str(committed.path("temperature_1_rows.json")))
    parser.add_argument("--map")
    parser.add_argument("--profiles")
    args = parser.parse_args(argv)
    held = R.unpacked(json.loads(Path(args.rows).read_text(encoding="utf-8")))
    judged = R.judge(committed.read(committed.path(S.CRITERION)), committed.read(committed.path(R.AS_RUN)), held)
    if args.map:
        steady_map(judged, held["map"]).savefig(args.map)
    if args.profiles:
        profiles_beside(judged, held["search"]).savefig(args.profiles)
    return 0


__all__ = ["CONTRACT", "profiles_beside", "steady_map", "there_by"]


if __name__ == "__main__":
    sys.exit(main())
