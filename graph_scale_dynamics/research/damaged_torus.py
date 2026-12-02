from __future__ import annotations

import copy
import json
import math
import random
from pathlib import Path

from graph_scale_dynamics.research.planted_control import plain_torus

CONTRACT = "gsd-damaged-torus-1"
CRITERION = "damaged_torus_criterion.json"
LAW_FILE = "positive_control_criterion.json"
LAW_LABEL = "P1"
OWN, WALK = "own", "walk"
WAYS = {OWN: "the law's own moves", WALK: "the local walk"}
EMPTY, GIVEN = "empty", "given"
WHOLE, ALL = "whole", "all"
FAMILY = "damaged_square_torus"
ZERO = "zero"
PROBED = ("local_d_s", "half_volume_radius", "giant_fraction")


def start_name(one_in: int | None) -> str:
    return WHOLE if one_in is None else ALL if int(one_in) == 1 else f"one_in_{int(one_in)}"


def torus_of(n: int) -> frozenset:
    side = math.isqrt(int(n))
    if side * side != int(n) or side < 3:
        raise ValueError(f"a square torus has a square number of nodes, at least 9: not {n}")
    return plain_torus(side)[1]


def damaged(n: int, one_in: int | None, seed: int) -> list[tuple[int, int]]:
    whole = sorted(torus_of(n))
    if one_in is None:
        return whole
    count = round(len(whole) / int(one_in))
    rng = random.Random(f"gsd-damaged-torus:{int(n)}:{int(one_in)}:{int(seed)}")
    target = set(whole)
    held = set(whole)
    for edge in rng.sample(whole, count):
        held.discard(edge)
    added = 0
    while added < count:
        a, b = rng.randrange(int(n)), rng.randrange(int(n))
        edge = (a, b) if a < b else (b, a)
        if a == b or edge in held or edge in target:
            continue
        held.add(edge)
        added += 1
    return sorted(held)


def base_law() -> dict:
    from graph_scale_dynamics import PROJECT_ROOT
    path = Path(PROJECT_ROOT) / "graph_scale_dynamics" / "resources" / "readings" / LAW_FILE
    laws = json.loads(path.read_text(encoding="utf-8"))["laws"]
    return copy.deepcopy(next(law for law in laws if law["label"] == LAW_LABEL)["spec"])


def law(beta: float | None, sweeps: int) -> dict:
    spec = base_law()
    spec["dynamics"]["sweeps"] = int(sweeps)
    if beta is None:
        spec["dynamics"]["zero_temperature"] = True
    else:
        spec["dynamics"]["beta"] = float(beta)
    return spec


def starts(n: int, ladder, seed: int, way: str) -> list[dict]:
    if way not in WAYS:
        raise ValueError(f"a chain moves by one of {sorted(WAYS)}: not {way!r}")
    walk = {"kernel": "local_walk"} if way == WALK else {}
    return [{"name": start_name(one_in), "family": FAMILY, **walk, "edges": damaged(n, one_in, seed)}
            for one_in in ladder]


def squares_and_fours(n: int, edges) -> tuple[int, int]:
    adj: list[set] = [set() for _ in range(int(n))]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    corners = 0
    for u in range(int(n)):
        across: dict[int, int] = {}
        for v in adj[u]:
            for w in adj[v]:
                if w > u:
                    across[w] = across.get(w, 0) + 1
        corners += sum(count * (count - 1) // 2 for count in across.values())
    return corners // 2, sum(1 for near in adj if len(near) == 4)


def probed(n: int, edges, seed: int) -> dict:
    from graph_scale_dynamics.research import chained_family
    found = chained_family.read_graph(int(n), sorted(edges), seed=int(seed))
    return {key: found.get(key) for key in PROBED}


def reading(n: int, whole: frozenset, begun: set, block: dict, energy_at_start: float) -> tuple[dict, set]:
    edges = {(int(a), int(b)) if int(a) < int(b) else (int(b), int(a)) for a, b in block["edge_list"]}
    squares, fours = squares_and_fours(n, edges)
    return {"edges": len(edges), "differed": len(begun ^ whole), "differ": len(edges ^ whole),
            "kept": len(edges & whole), "other": len(edges - whole), "energy": float(block["energy"]),
            "energy_at_start": float(energy_at_start), "squares": squares, "degree_four": fours}, edges


def run_one(n: int, seed: int, way: str, beta: float | None, sweeps: int, ladder, *, simulate=None,
            engine: str | None = None, probe: bool = False) -> dict:
    from graph_scale_dynamics.engine import engine as E
    if simulate is None:
        from graph_scale_dynamics.services.worker.engine_registry import resolve_engine
        engine, simulate, _fingerprint = resolve_engine({})
    whole = torus_of(n)
    spec = law(beta, sweeps)
    given = starts(n, list(ladder), seed, way)
    out = simulate(spec, int(n), int(seed), given_start=given[0], more_given=given[1:])
    begun = {EMPTY: [], GIVEN: given[0]["edges"], **{start["name"]: start["edges"] for start in given[1:]}}
    named = {GIVEN: given[0]["name"]}
    chains = {}
    for block in out["sampling_checkpoint"]["chains"]:
        start = block["start"]
        found, edges = reading(n, whole, set(begun[start]), block, E.configuration_energy(spec, int(n), begun[start]))
        if probe:
            found.update(probed(n, edges, seed))
        chains[named.get(start, start)] = found
    record = {"n": int(n), "seed": int(seed), "way": way, "beta": None if beta is None else float(beta),
              "sweeps": int(sweeps), "engine": engine, "torus_edges": len(whole),
              "torus_energy": float(E.configuration_energy(spec, int(n), sorted(whole))), "chains": chains}
    if probe:
        record["plain"] = probed(n, whole, seed)
    return record


def temperature(beta: float | None) -> str:
    return ZERO if beta is None else f"{float(beta):g}"


def _median(values: list[float]) -> float | None:
    ordered = sorted(values)
    if not ordered:
        return None
    middle = len(ordered) // 2
    return float(ordered[middle]) if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2.0


def key_of(record: dict) -> tuple:
    return (record["way"], temperature(record["beta"]), int(record["sweeps"]), int(record["n"]))


def summary(records: list[dict]) -> list[dict]:
    out = []
    for key in sorted({key_of(r) for r in records}, key=lambda k: (k[0], k[2], k[3], k[1] == ZERO, k[1])):
        rows = [r for r in records if key_of(r) == key]
        way, heat, sweeps, n = key
        names = list(rows[0]["chains"])
        for name in names:
            ends = [r["chains"][name] for r in rows]
            floor = [float(r["torus_energy"]) for r in rows]
            probes = [e for e in ends if "local_d_s" in e]
            out.append({
                "way": way, "temperature": heat, "sweeps": sweeps, "n": n, "start": name, "seeds": len(rows),
                "differed": _median([float(e["differed"]) for e in ends]),
                "differ": _median([float(e["differ"]) for e in ends]),
                "differ_least": min(int(e["differ"]) for e in ends), "differ_most": max(int(e["differ"]) for e in ends),
                "whole": sum(1 for e in ends if int(e["differ"]) == 0),
                "nearer": sum(1 for e in ends if int(e["differ"]) < int(e["differed"])),
                "at_the_torus_energy": sum(1 for e, f in zip(ends, floor, strict=True) if abs(e["energy"] - f) < 0.5),
                "energy_share": round(_median([e["energy"] / f for e, f in zip(ends, floor, strict=True)]), 4),
                "energy_share_least": round(min(e["energy"] / f for e, f in zip(ends, floor, strict=True)), 4),
                "energy_share_at_start": round(_median([e["energy_at_start"] / f
                                                        for e, f in zip(ends, floor, strict=True)]), 4),
                "squares_a_node": round(_median([e["squares"] / n for e in ends]), 4),
                "degree_four_share": round(_median([e["degree_four"] / n for e in ends]), 4),
                "d_s": None if not probes else probes[0].get("local_d_s"),
                "radius": None if not probes else probes[0].get("half_volume_radius"),
                "giant": None if not probes else probes[0].get("giant_fraction"),
                "plain_d_s": next((r["plain"].get("local_d_s") for r in rows if r.get("plain")), None),
                "plain_radius": next((r["plain"].get("half_volume_radius") for r in rows if r.get("plain")), None)})
    return out


DAMAGES = ("one_in_256", "one_in_64", "one_in_16", "one_in_4")
HOT = "1"


def one_in_of(name: str) -> int | None:
    return None if name in (WHOLE, EMPTY) else 1 if name == ALL else int(name.rsplit("_", 1)[1])


def mended(rows: list[dict]) -> list[dict]:
    out = []
    for way, heat, sweeps in sorted({(r["way"], r["temperature"], r["sweeps"]) for r in rows},
                                    key=lambda k: (k[0], k[2], k[1] == ZERO, k[1])):
        here = [r for r in rows if (r["way"], r["temperature"], r["sweeps"]) == (way, heat, sweeps)]
        damages = sorted({r["start"] for r in here if r["start"] in DAMAGES}, key=lambda name: -one_in_of(name))
        nearer = [name for name in damages
                  if all(r["differ"] < r["differed"] for r in here if r["start"] == name)]
        whole = [name for name in damages
                 if all(r["whole"] == r["seeds"] for r in here if r["start"] == name)]
        kept = [r for r in here if r["start"] == WHOLE]
        out.append({"way": way, "temperature": heat, "sweeps": sweeps, "sizes": sorted({r["n"] for r in here}),
                    "whole_torus_kept": sum(r["whole"] for r in kept), "whole_torus_runs": sum(r["seeds"] for r in kept),
                    "whole_torus_differ_most": max((r["differ_most"] for r in kept), default=None),
                    "largest_ending_nearer": nearer[-1] if nearer else None,
                    "largest_mended_whole": whole[-1] if whole else None})
    return out


def _rows(rows: list[dict], **want) -> list[dict]:
    return [r for r in rows if all(r[key] == value for key, value in want.items())]


def _near(row: dict, bands: dict) -> bool:
    return (row["d_s"] is not None and row["plain_d_s"] is not None and row["radius"] is not None
            and abs(row["d_s"] - row["plain_d_s"]) <= bands["plain_d_s_within"]
            and abs(row["radius"] - row["plain_radius"]) <= bands["plain_radius_within"])


def _at(row: dict, found: str, start: str | None = None) -> dict:
    return {"way": row["way"], "temperature": row["temperature"], "sweeps": row["sweeps"], "n": row["n"],
            "start": row["start"] if start is None else start, "found": found}


def _read(row: dict) -> str:
    d_s = "refused" if row["d_s"] is None else f"{row['d_s']:.2f}"
    return (f"d_s {d_s} beside the plain torus's {row['plain_d_s']:.2f}, half-volume radius {row['radius']:.1f} "
            f"beside {row['plain_radius']:.1f}")


def checks(rows: list[dict], bands: dict) -> dict[str, list[tuple[bool, dict]]]:
    cold = [r for r in rows if r["temperature"] != HOT]
    longest = max((r["sweeps"] for r in rows), default=None)
    out: dict[str, list[tuple[bool, dict]]] = {f"D{i}": [] for i in range(1, 10)}
    for r in _rows(cold, way=OWN, start=WHOLE):
        ok = (r["differ_most"] <= r["n"] * bands["kept_at_beta_2_differ_at_most_a_node"] if r["temperature"] == "2"
              else r["whole"] == r["seeds"])
        out["D1"].append((ok, _at(r, f"{r['whole']} of {r['seeds']} seeds end edge for edge, at most "
                                     f"{r['differ_most']} edges differing")))
    for r in _rows(rows, temperature=HOT, start=WHOLE):
        out["D2"].append((r["differ_least"] > r["n"] * bands["melted_differ_above_a_node"],
                          _at(r, f"at least {r['differ_least']} edges differing")))
    for name, way in (("D3", OWN), ("D4", WALK)):
        for r in _rows(cold, way=way):
            if r["start"] in DAMAGES:
                out[name].append((r["at_the_torus_energy"] == 0 and r["differ"] > r["differed"],
                                  _at(r, f"{r['at_the_torus_energy']} of {r['seeds']} seeds at the torus's energy, a "
                                         f"median of {r['differ']:.0f} edges differing from {r['differed']:.0f}")))
    for r in _rows(cold, start="one_in_16"):
        out["D5"].append((r["differ"] > bands["spread_from_one_in_16_at_least"] * r["differed"],
                          _at(r, f"a median of {r['differ']:.0f} edges differing from {r['differed']:.0f}")))
    for n in sorted({r["n"] for r in _rows(rows, way=OWN, sweeps=longest, temperature="2")}):
        here = [r for r in _rows(rows, way=OWN, sweeps=longest, temperature="2", n=n)
                if r["start"] in ("one_in_4", ALL, EMPTY)]
        shares = [r["energy_share"] for r in here]
        out["D6"].append((len(shares) == 3 and max(shares) - min(shares) <= bands["forgotten_within"],
                          _at(here[0], "shares of the torus's energy " + ", ".join(f"{x:.3f}" for x in shares),
                              "one_in_4, all and empty")))
    from_empty = _rows(rows, way=OWN, start=EMPTY)
    for r in from_empty:
        out["D7"].append((r["energy_share"] < bands["from_empty_below"],
                          _at(r, f"{r['energy_share']:.3f} of the torus's energy")))
    for heat, sweeps in sorted({(r["temperature"], r["sweeps"]) for r in from_empty}):
        line = sorted(_rows(from_empty, temperature=heat, sweeps=sweeps), key=lambda r: r["n"])
        shares = [r["energy_share"] for r in line]
        out["D7"].append((all(a > b for a, b in zip(shares, shares[1:], strict=False)),
                          dict(_at(line[0], "by size " + ", ".join(f"{x:.3f}" for x in shares)), n=[r["n"] for r in line])))
    for n in sorted({r["n"] for r in _rows(rows, way=OWN, temperature="2") if r["radius"] is not None}):
        here = {r["start"]: r for r in _rows(rows, way=OWN, temperature="2", n=n) if r["radius"] is not None}
        steps = [here[name]["radius"] for name in (WHOLE, "one_in_256", "one_in_64", "one_in_16") if name in here]
        ok = (len(steps) == 4 and _near(here[WHOLE], bands)
              and all(a > b for a, b in zip(steps, steps[1:], strict=False))
              and here["one_in_256"]["radius"] < bands["radius_one_in_256_below"] * here[WHOLE]["plain_radius"])
        out["D8"].append((ok, _at(here[WHOLE], f"the whole torus's end reads {_read(here[WHOLE])}; the radius by step "
                                               + ", ".join(f"{x:.1f}" for x in steps))))
    walked = _rows(rows, way=WALK, temperature="2", start=WHOLE)
    if any(r["radius"] is not None for r in walked):
        for r in walked:
            out["D9"].append((r["differ_least"] > 0 and r["energy_share_least"] >= bands["walk_keeps_energy_share_at_least"],
                              _at(r, f"at least {r['differ_least']} edges differing, at least "
                                     f"{r['energy_share_least']:.4f} of the torus's energy")))
            if r["radius"] is not None:
                out["D9"].append((_near(r, bands), _at(r, _read(r))))
    return out


def judged(records: list[dict], criterion: dict) -> dict:
    rows = summary(records)
    found = checks(rows, criterion["bands"])
    holds = {name: (None if not each else all(ok for ok, _ in each)) for name, each in found.items()}
    return {"contract": CONTRACT, "criterion": criterion.get("contract"), "holds": holds,
            "passes": all(value is True for value in holds.values()),
            "failing": [name for name, value in holds.items() if value is False],
            "not_read": [name for name, value in holds.items() if value is None],
            "broken": {name: [where for ok, where in each if not ok] for name, each in found.items()
                       if any(not ok for ok, _ in each)},
            "mended": mended(rows), "summary": rows}


__all__ = ["ALL", "CONTRACT", "CRITERION", "EMPTY", "FAMILY", "GIVEN", "OWN", "WALK", "WAYS", "WHOLE", "ZERO",
           "base_law", "checks", "damaged", "judged", "key_of", "law", "mended", "one_in_of", "probed", "reading", "run_one",
           "squares_and_fours", "start_name", "starts", "summary", "temperature", "torus_of"]
