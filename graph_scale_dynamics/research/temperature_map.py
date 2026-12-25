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
OF_SIZE = {64: ("#0F766E", "o"), 128: ("#2563EB", "^"), 256: ("#7C3AED", "s"), 1024: ("#9D174D", "D")}
MAPPED, LARGEST_SHOWN = (64, 256), 4096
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
    figure = plt.figure(figsize=(11.0, 8.6), layout="constrained")
    placed = figure.subplot_mosaic([["small"] * 3 + ["large"] * 3, ["stays"] * 2 + ["slower"] * 2 + ["size"] * 2], height_ratios=[1.25, 1.0])
    for panel, n in zip((placed["small"], placed["large"]), MAPPED, strict=True):
        size, arms = judged["sizes"][str(n)], _arms(rows, n)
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
    figure.colorbar(drawn, ax=[placed["small"], placed["large"]], shrink=0.9, label="share of seeds at the sheet by then")
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles, _labels = placed["small"].get_legend_handles_labels()
    figure.legend(handles=[*handles, Line2D([], [], color=WARM, linewidth=1.6, label="the best steady beta"), Line2D([], [], color=GREY, linewidth=1.0, linestyle=(0, (2, 2)), label="as drawn, beta 4"),
                           Patch(facecolor="none", edgecolor=GREY, hatch="///", linewidth=0.0, label="a finished sheet does not stay"), Patch(facecolor="#D9D9D9", label="not run so long")], loc="outside upper center", ncols=4, columnspacing=1.6, handlelength=1.8)
    stays, slower = placed["stays"], placed["slower"]
    for name, found in judged["put_there"].items():
        color, marker = OF_SIZE.get(int(name), (INK, "^"))
        put = found["shares"]
        betas = [float(beta) for beta in put]
        middle = np.array([one["held"] for one in put.values()])
        stays.vlines(betas, [one["least"] for one in put.values()], [one["most"] for one in put.values()], color=color, linewidth=1.0, alpha=0.6)
        stays.plot(betas, middle, color=color, marker=marker, markersize=5, linewidth=1.6, label=f"N = {int(name):,}")
    for name, size in judged["sizes"].items():
        color, marker = OF_SIZE.get(int(name), (INK, "^"))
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
    slower.set_yticks([1, 2, 5, 10, 30, 100, 300, 1000], ["1", "2", "5", "10", "30", "100", "300", "1000"])
    slower.minorticks_off()
    slower.set_title("How much slower than the best?")
    slower.set_xlabel("beta")
    slower.set_ylabel("times as many sweeps")
    slower.legend(loc="upper center")
    _with_size(placed["size"], judged)
    return figure


def _with_size(panel, judged: dict) -> None:
    line = judged["with_size"]["slow"]["plus_log_N"]
    seen = [(int(n), size["bottom"]["slow"]) for n, size in judged["sizes"].items() if size["bottom"]]
    said = [(int(n), one) for n, one in line["says"].items() if int(n) <= LARGEST_SHOWN]
    whole = lambda n: line["beta"] + line["rate"] * np.log(n / judged["with_size"]["slow"]["at"])
    largest = max(n for n, _one in seen)
    panel.plot([seen[0][0], largest], [whole(seen[0][0]), whole(largest)], color=WARM, linewidth=1.8)
    panel.plot([largest, LARGEST_SHOWN], [whole(largest), whole(LARGEST_SHOWN)], color=WARM, linewidth=1.8, linestyle=(0, (3, 1.5)), label=f"{line['beta']:.2f} {'+' if line['rate'] >= 0 else '-'} {abs(line['rate']):.2f} ln(N/256)")
    panel.fill_between([largest, *(n for n, _one in said)], [whole(largest), *(one["in"][0] for _n, one in said)], [whole(largest), *(one["in"][1] for _n, one in said)], color=WARM, alpha=0.15, linewidth=0.0)
    middle = np.array([one["beta"] for _n, one in seen])
    panel.errorbar([n for n, _one in seen], middle, yerr=np.abs(np.array([one["in"] for _n, one in seen]).T - middle), color=WARM, marker="o", markersize=5, linestyle="none", elinewidth=1.2, label="best steady beta, seen")
    held = [(int(n), found["from"]) for n, found in judged["put_there"].items() if found["from"]]
    panel.plot([n for n, _beta in held], [beta for _n, beta in held], color=GREY, marker="v", markerfacecolor="white", markersize=5, linewidth=1.2, label="hottest at which a sheet stays, seen")
    panel.set_xscale("log", base=2)
    panel.set_xticks([64, 128, 256, 512, 1024, 2048, 4096], ["64", "128", "256", "512", "1024", "2048", "4096"], rotation=40)
    panel.minorticks_off()
    panel.set_ylim(2.6, 7.4)
    panel.set_title("Where the best beta goes with N")
    panel.set_xlabel("N, nodes")
    panel.set_ylabel("beta")
    panel.legend(loc="upper left", handlelength=1.8)


def _against_the_valley(panel, judged: dict, rows: list[dict], n: int) -> None:
    size = judged["sizes"][str(n)]
    betas = [float(beta) for beta, found in size["table"].items() if found["there"] >= 0.9 * found["seeds"]]
    middle = np.array([size["table"][f"{beta:g}"]["typical"] for beta in betas])
    sides = np.array([size["table"][f"{beta:g}"]["typical_in"] for beta in betas])
    panel.fill_between(betas, sides[:, 0], sides[:, 1], color=OF_ARM["steady"][0], alpha=0.18, linewidth=0.0)
    panel.plot(betas, middle, color=OF_ARM["steady"][0], linewidth=2.0, label="steady temperatures")
    held = T.by_arm([row for row in rows if row["n"] == n and row["profile"]["shape"] != T.STEADY])
    for begins_warm, marker, face, words in ((True, "o", OF_ARM["moving"][0], "cooled along the run"), (False, "^", "white", "warmed along the run")):
        found = [(T.beta_at(arm[0]["profile"], told["typical"]), told) for arm in held.values() if len(arm) >= 12 and (arm[0]["profile"]["from_beta"] < arm[0]["profile"]["to_beta"]) == begins_warm and T.serves(told := T.told(arm, sure=True), {"there": 0.75, "held": 0.8})]
        if found:
            times = np.array([told["typical"] for _beta, told in found])
            panel.errorbar([beta for beta, _told in found], times, yerr=np.abs(np.array([told["typical_in"] for _beta, told in found]).T - times), color=OF_ARM["moving"][0], marker=marker, markerfacecolor=face, markersize=5, linestyle="none", elinewidth=0.7, label=words)
    panel.axhline(size["table"][f"{size['best']:g}"]["typical"], color=GREY, linewidth=1.0, linestyle=(0, (2, 2)), label="the best steady one")
    panel.set_yscale("log")
    _by_powers(panel.yaxis)
    panel.set_xlim(2.7, 5.3)
    panel.set_ylim(0.5 * middle.min(), 60 * middle.min())
    panel.set_title(f"N = {n}: does a changing one beat the steady ones?")
    panel.set_xlabel("beta at the time it comes there")
    panel.set_ylabel("sweeps to the sheet, geometric mean")
    panel.legend(loc="upper left")


def _came(panel, judged: dict, held: dict[str, list[dict]], n: int) -> None:
    card = judged["searches"][str(n)]
    same = card["steady"] == T.steady(card["own_beta"])
    lines = [("steady", card["steady"], f"steady {card['steady']['to_beta']:g}" + (", as drawn" if same else ", the best"), held["search"]), ("moving", card["moving"], "best changing one", held["search"])]
    lines = lines if same else [("own", T.steady(card["own_beta"]), f"steady {card['own_beta']:g}, as drawn", held["search"]), *lines]
    fresh = {key: [row for row in rows if row["n"] == n and row["start"] == "empty" and row["seed"] >= T.SURE_SEEDS and row["arm"] == T.name_of(profile)] for key, profile, _words, rows in lines}
    slow = T.told(fresh["steady"])["slow"]
    sweeps = np.geomspace(slow / 60, slow * 30, 500)
    for key, _profile, words, _rows in lines:
        color, line = OF_ARM[key]
        panel.plot(sweeps, there_by(fresh[key], sweeps), color=color, linestyle=line, linewidth=2.0, label=f"{words} ({len(fresh[key]):,} seeds)")
    others = [one for one in judged["cooled"] if one["n"] == n]
    for one, line in zip(others, ("-", (0, (4, 1.5)), (0, (1, 1))), strict=False):
        rows = [row for row in held["map"] if row["n"] == n and row["seed"] >= T.SURE_SEEDS and row["arm"] == one["arm"]]
        profile = one["profile"]
        panel.plot(sweeps, there_by(rows, sweeps), color="#8A5A00", linestyle=line, linewidth=1.2, label=f"cooled {profile['from_beta']:.3g} to {profile['to_beta']:.3g}, {profile['shape']} ({len(rows):,})")
    panel.set_xscale("log")
    _by_powers(panel.xaxis)
    panel.set_xlim(sweeps[0], sweeps[-1])
    panel.set_ylim(0, 1.02)
    panel.set_title(f"N = {n}: how soon fresh seeds come there")
    panel.set_xlabel("sweeps from the empty graph")
    panel.set_ylabel("share of seeds at the sheet")
    panel.legend(loc="upper center", bbox_to_anchor=(0.46, -0.13), ncols=2, columnspacing=1.0, handlelength=1.8)


def _still_to_wait(panel, judged: dict) -> None:
    for n, beta, color, marker, line in ((64, None, OF_SIZE[64][0], "o", "-"), (256, None, OF_SIZE[256][0], "s", "-"), (64, "4", GREY, "D", (0, (4, 2))), (64, "4.5", INK, "^", (0, (1, 1.2)))):
        size = judged["sizes"].get(str(n))
        if size is None:
            continue
        beta = beta or f"{size['best']:g}"
        waits = size["still_to_wait"][beta][1:]
        whole = size["still_to_wait"][beta][0]["rest"]
        shares = [one["share"] for one in waits]
        middle = np.array([one["rest"] for one in waits]) / whole
        panel.errorbar(shares, middle, yerr=np.abs(np.array([one["in"] for one in waits]).T / whole - middle), color=color, marker=marker, linestyle=line, linewidth=1.6, elinewidth=0.8, markersize=5, label=f"N = {n}, beta {beta}" + (", the best" if beta == f"{size['best']:g}" else ""))
    panel.axhline(1.0, color=GREY, linewidth=1.0, linestyle=(0, (2, 2)))
    panel.set_yscale("log")
    panel.set_ylim(0.3, 14)
    panel.set_yticks([0.5, 1, 2, 5, 10], ["0.5", "1", "2", "5", "10"])
    panel.minorticks_off()
    panel.set_xticks([0.1, 0.25, 0.5, 0.75, 0.9], ["10%", "25%", "50%", "75%", "90%"])
    panel.set_title("Does having waited help?")
    panel.set_xlabel("has waited longer than so many of the seeds")
    panel.set_ylabel("wait still to come (mean at the start = 1)")
    panel.legend(loc="upper left")


def profiles_beside(judged: dict, held: dict[str, list[dict]]):
    import matplotlib
    matplotlib.use("Agg", force=False)
    import matplotlib.pyplot as plt
    plt.rcParams.update(STYLE)
    figure, panels = plt.subplots(2, 2, figsize=(9.4, 8.8), layout="constrained")
    _against_the_valley(panels[0][0], judged, held["search"], 64)
    _came(panels[0][1], judged, held, 64)
    if judged["searches"].get("256", {}).get("phase") == T.DONE:
        _came(panels[1][0], judged, held, 256)
    _still_to_wait(panels[1][1], judged)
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
        profiles_beside(judged, held).savefig(args.profiles)
    return 0


__all__ = ["CONTRACT", "profiles_beside", "steady_map", "there_by"]


if __name__ == "__main__":
    sys.exit(main())
