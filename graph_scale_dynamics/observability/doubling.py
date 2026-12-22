from __future__ import annotations

import math
import statistics

from graph_scale_dynamics.domain.names import PROBES
from graph_scale_dynamics.observability import course

CONTRACT = "gsd-doubling-2"
DOUBLED, SLACK = 2.0, 0.01
SEEDS_LEAST = 3
PROBES_FROM = 1024
CENSUS = tuple(name for name in (*course.READ, "kept") if name != "edges")
COUNTED = ("cells", "no_move", "count_unchanged", "rearranged", "same_way", "past_its_seeds")
RULE = ("a chain's course is read at each chunk's end, its length having doubled: its last two points are the run "
        "at half its moves and at its end. A cell is a law at a size from one start over its seeds, each seed "
        "certified and off the cap. Over the last doubling it made no move where no seed accepted one, kept its count where every "
        "seed ended with as many edges as before, was rearranged where the count stayed and what else the course reads of the "
        "graph (its pieces, loops, degrees, width, the edges left of its start) did not, moved the same way where every seed's mean degree went up or every seed's went down (a quarter of cells "
        "would by chance at three seeds), and moved past its seeds where the mean move is more than twice the "
        "standard error of the seeds' mean degree at the end. A cell that moved is not shown at rest by its "
        "course: it is shown to have been moving until its end.")


def counted(row: dict) -> bool:
    return bool(row.get("certified")) and not row.get("held_back") and not row.get("ended_at_cap")


def last_doubling(row: dict) -> dict | None:
    points = [p for p in row.get("course") or [] if p.get("edges") is not None and p.get("sweeps")]
    if len(points) < 2 or abs(points[-1]["sweeps"] / points[-2]["sweeps"] - DOUBLED) > SLACK:
        return None
    if row.get("final_edges") is not None and int(points[-1]["edges"]) != int(row["final_edges"]):
        return None
    n = int(row["n"])
    before = None
    accepted = [points[at].get("accepted") for at in (-2, -1)]
    both = [name for name in CENSUS if points[-2].get(name) is not None and points[-1].get(name) is not None]
    if len(points) >= 3 and abs(points[-2]["sweeps"] / points[-3]["sweeps"] - DOUBLED) <= SLACK:
        before = 2.0 * (points[-2]["edges"] - points[-3]["edges"]) / n
    return {"moved": 2.0 * (points[-1]["edges"] - points[-2]["edges"]) / n, "end": 2.0 * points[-1]["edges"] / n,
            "before": before, "moves_a_node": points[-1]["sweeps"],
            "accepted": None if None in accepted else int(accepted[1]) - int(accepted[0]),
            "rearranged": any(points[-2][name] != points[-1][name] for name in both) if both else None}


def probes_doubled(row: dict) -> dict[str, tuple[float, float, float]]:
    points = row.get("along") or []
    if len(points) < 2 or not points[-2].get("sweeps") or abs(points[-1]["sweeps"] / points[-2]["sweeps"] - DOUBLED) > SLACK:
        return {}
    out = {}
    for probe in PROBES:
        a, b = points[-2].get(probe), points[-1].get(probe)
        if isinstance(a, list) and isinstance(b, list) and len(a) >= 3 and len(b) >= 3 and a[2] and b[2] \
                and a[0] is not None and b[0] is not None:
            out[probe] = (float(a[0]), float(b[0]), math.hypot(float(a[1] or 0.0), float(b[1] or 0.0)))
    return out


def cells_of(rows) -> tuple[dict, dict]:
    course: dict[tuple, dict[int, dict]] = {}
    along: dict[tuple, dict[int, tuple]] = {}
    for row in rows:
        if not counted(row) or row.get("seed") is None:
            continue
        key = (str(row.get("candidate_id") or row.get("law")), int(row["n"]), str(row["chain"]))
        found = last_doubling(row)
        if found is not None:
            course.setdefault(key, {})[int(row["seed"])] = found
        for probe, values in (probes_doubled(row) if int(row["n"]) >= PROBES_FROM else {}).items():
            along.setdefault(key + (probe,), {})[int(row["seed"])] = values
    return course, along


def cell_reading(seeds: dict[int, dict]) -> dict | None:
    if len(seeds) < SEEDS_LEAST:
        return None
    moved = [s["moved"] for s in seeds.values()]
    ends = [s["end"] for s in seeds.values()]
    count = len(moved)
    error = statistics.stdev(ends) / math.sqrt(count)
    mean = statistics.fmean(moved)
    before = [s["before"] for s in seeds.values()]
    earlier = statistics.fmean(before) if all(b is not None for b in before) else None
    return {"seeds": count, "moved": mean, "end": statistics.fmean(ends), "seeds_error": error,
            "no_move": all(s["accepted"] == 0 for s in seeds.values()),
            "count_unchanged": all(m == 0 for m in moved),
            "rearranged": all(m == 0 for m in moved) and any(s["rearranged"] for s in seeds.values()),
            "same_way": all(m > 0 for m in moved) or all(m < 0 for m in moved),
            "past_its_seeds": abs(mean) > 2.0 * error and any(m != 0 for m in moved),
            "moved_before": earlier,
            "moves_a_node": statistics.fmean(s["moves_a_node"] for s in seeds.values())}


def probe_reading(seeds: dict[int, tuple]) -> dict | None:
    if len(seeds) < SEEDS_LEAST:
        return None
    moved = [b - a for a, b, _e in seeds.values()]
    ends = [b for _a, b, _e in seeds.values()]
    error = statistics.stdev(ends) / math.sqrt(len(ends))
    mean = statistics.fmean(moved)
    return {"seeds": len(ends), "moved": mean, "end": statistics.fmean(ends), "seeds_error": error,
            "past_its_seeds": abs(mean) > 2.0 * error}


def reading(rows) -> dict:
    course, along = cells_of(rows)
    cells = []
    for (law, n, start), seeds in sorted(course.items()):
        found = cell_reading(seeds)
        if found is not None:
            cells.append(dict(found, law=law, n=n, start=start))
    by_size: dict[int, dict] = {}
    for cell in cells:
        held = by_size.setdefault(cell["n"], dict.fromkeys(COUNTED, 0) | {"moves_a_node": []})
        for name in COUNTED:
            held[name] += 1 if name == "cells" else int(cell[name])
        held["moves_a_node"].append(cell["moves_a_node"])
    for held in by_size.values():
        held["moves_a_node"] = statistics.median(held["moves_a_node"])
    probes: dict[str, dict] = {}
    for (law, n, start, probe), seeds in sorted(along.items()):
        found = probe_reading(seeds)
        if found is None:
            continue
        held = probes.setdefault(probe, {"cells": 0, "past_its_seeds": 0, "by_a_tenth": 0, "most": []})
        held["cells"] += 1
        held["past_its_seeds"] += int(found["past_its_seeds"])
        held["by_a_tenth"] += int(found["past_its_seeds"] and abs(found["moved"]) > 0.1)
        held["most"].append(dict(found, law=law, n=n, start=start))
    for held in probes.values():
        held["most"] = sorted(held["most"], key=lambda cell: -abs(cell["moved"]))[:10]
    total = {key: sum(held[key] for held in by_size.values()) for key in COUNTED}
    return {"contract": CONTRACT, "rule": RULE, "cells": total, "laws": len({cell["law"] for cell in cells}),
            "by_size": {str(n): by_size[n] for n in sorted(by_size)}, "probes": probes,
            "most": sorted((cell for cell in cells if cell["same_way"]), key=lambda cell: -abs(cell["moved"]))[:20]}


def said(found: dict) -> str:
    total = found["cells"]
    lines = [f"the last doubling of {total['cells']:,} certified cells of {found['laws']:,} laws (a law at a size "
             f"from one start, {SEEDS_LEAST} or more seeds, off the cap):",
             f"  no move accepted: {total['no_move']:,}",
             f"  as many edges as before: {total['count_unchanged']:,}, {total['rearranged']:,} of them rearranged",
             f"  every seed moved the same way: {total['same_way']:,}",
             f"  the mean degree moved past twice its seeds' error: {total['past_its_seeds']:,}", "by size:"]
    for n, held in found["by_size"].items():
        lines.append(f"  N={int(n):>9,}: {held['cells']:>5,} cells, {held['no_move']:>5,} without a move, "
                     f"{held['count_unchanged']:>5,} of an unchanged count, {held['rearranged']:>5,} of them rearranged, "
                     f"{held['same_way']:>5,} the same way, {held['past_its_seeds']:>5,} past their seeds; {held['moves_a_node']:,.0f} moves "
                     f"a node (median)")
    for probe, held in found["probes"].items():
        lines.append(f"{probe} read at both ends of the last doubling, N={PROBES_FROM:,} and up: {held['cells']:,} cells, {held['past_its_seeds']:,} "
                     f"moved past their seeds, {held['by_a_tenth']:,} of them by more than 0.1")
    lines.append("the cells that moved most, every seed the same way:")
    for cell in found["most"]:
        lines.append(f"  {cell['law'][:12]} N={cell['n']:,} {cell['start']}: mean degree {cell['end']:.4f} at the end, "
                     f"{cell['moved']:+.4f} over the doubling (its seeds' error {cell['seeds_error']:.4f}), "
                     f"{cell['moves_a_node']:,.0f} moves a node")
    return "\n".join(lines)


def of_dex(dex: dict) -> dict:
    try:
        chains = [row for row in dex.get("chains") or [] if row.get("course") or row.get("along")]
        if not any(row.get("course") for row in chains):
            return {"contract": CONTRACT, "cells": None, "said": "no chain of this dex carries its course"}
        found = reading(chains)
        return {key: found[key] for key in ("contract", "cells", "laws", "by_size")} | {"most": found["most"][:8]}
    except Exception as exc:  # noqa: BLE001
        return {"contract": CONTRACT, "failed": f"{type(exc).__name__}: {exc}"[:300]}


__all__ = ["CONTRACT", "DOUBLED", "PROBES", "PROBES_FROM", "RULE", "SEEDS_LEAST", "SLACK", "cell_reading", "cells_of",
           "counted", "last_doubling", "of_dex", "probe_reading", "probes_doubled", "reading", "said"]
