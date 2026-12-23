from __future__ import annotations

import math

CONTRACT = "gsd-side-by-side-1"
COUNTS = ("moves", "accepted_moves", "final_edges", "peak_edges", "max_degree", "work_units", "termination")
TIMED_FROM = 0.05
SAID = ("the runs two folders both made: the same law, start, size and seed. A run as long in both must have the same counts. How many times as fast is the seconds a unit of work took in the first over the second, "
        "summed over the runs of a size, and the middle one of them run by run")


def runs(chains) -> dict[tuple, dict]:
    out: dict[tuple, dict] = {}
    for chain in chains:
        if chain.get("ran") is False or not chain.get("moves"):
            continue
        key = (str(chain["candidate_id"]), str(chain["chain"]), int(chain["n"]), int(chain["seed"]))
        if key not in out or int(chain["moves"]) > int(out[key]["moves"]):
            out[key] = {**{name: chain.get(name) for name in COUNTS}, "seconds": float(chain.get("seconds") or 0.0), "engine": str(chain.get("engine") or "rust")}
    return out


def _middle(values: list[float]) -> float | None:
    kept = sorted(values)
    return None if not kept else kept[len(kept) // 2] if len(kept) % 2 else math.sqrt(kept[len(kept) // 2 - 1] * kept[len(kept) // 2])


def compared(first: dict[tuple, dict], second: dict[tuple, dict]) -> dict:
    both = sorted(set(first) & set(second), key=lambda key: (key[2], *key))
    apart = [[*key, {name: [first[key][name], second[key][name]] for name in COUNTS if first[key][name] != second[key][name]}] for key in both
             if first[key]["moves"] == second[key]["moves"] and any(first[key][name] != second[key][name] for name in COUNTS)]
    sizes = []
    for n in sorted({key[2] for key in both}):
        here = [(first[key], second[key]) for key in both if key[2] == n]
        timed = [(one, two) for one, two in here if one["seconds"] > 0 and two["seconds"] > 0 and one["work_units"] and two["work_units"]]
        each = [(one["seconds"] / float(one["work_units"])) / (two["seconds"] / float(two["work_units"])) for one, two in timed if min(one["seconds"], two["seconds"]) >= TIMED_FROM]
        spent = [sum(pair[side]["seconds"] for pair in timed) / sum(float(pair[side]["work_units"]) for pair in timed) for side in (0, 1)] if timed else None
        sizes.append({"n": n, "runs": len(here), "as_long": sum(one["moves"] == two["moves"] for one, two in here), "seconds": [round(sum(pair[side]["seconds"] for pair in here), 1) for side in (0, 1)],
                      "times_as_fast": None if spent is None else round(spent[0] / spent[1], 3), "middle": None if (middle := _middle(each)) is None else round(middle, 3), "timed": len(each)})
    return {"contract": CONTRACT, "runs": len(both), "engines": [sorted({side[key]["engine"] for key in both}) for side in (first, second)], "apart": apart, "sizes": sizes}


__all__ = ["CONTRACT", "COUNTS", "SAID", "TIMED_FROM", "compared", "runs"]
