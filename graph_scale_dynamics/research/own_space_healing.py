from __future__ import annotations

import math
import random
import time

from graph_scale_dynamics.research import mender_screen as S

CONTRACT = "gsd-own-space-healing-1"
CRITERION = "own_space_healing_criterion_3.json"
FIRST_CRITERION = "own_space_healing_criterion.json"
SECOND_CRITERION = "own_space_healing_criterion_2.json"
THIRD_CRITERION = "own_space_healing_criterion_3.json"
VERSION = f"{CONTRACT}+{CRITERION.removesuffix('.json')}"
SCATTERED, LOCAL, NONE = "scattered", "local", "none"
DAMAGES = ((SCATTERED, 256), (SCATTERED, 16), (LOCAL, 256), (LOCAL, 16))
SWEEPS, LONG, LONGEST = 250, 2500, 25000
LENGTHS = (SWEEPS, LONG)
THREE = (SWEEPS, LONG, LONGEST)
BAND = 2.0
AT_START = "at_start"
OWN = "own"
RESTORES, EASES, FROZEN, SPREADS, COLLAPSES = "restores", "eases", "frozen", "spreads", "collapses"
WORDS = {RESTORES: "every readout is back within two seed spreads of the undamaged run",
         EASES: "it ends nearer the undamaged run than the damage put it, not all the way back",
         FROZEN: "nothing moved: the damage stays as it was put",
         SPREADS: "it ends farther from the undamaged run than the damage put it",
         COLLAPSES: "the largest component loses more than half of its nodes"}
READOUTS = ("mean_degree", "giant", "triangles", "squares", "curvature", "half_volume_radius", "d_s", "d_V", "d_B",
            "d_w")
PROBE_KEYS = {"d_s": "d_s", "d_V": "d_V", "d_B": "d_B", "d_w": "d_w"}


def damage_name(kind: str, one_in: int) -> str:
    return f"{kind}_{int(one_in)}"


def _pairs(edges) -> list[tuple[int, int]]:
    return sorted({S._pair(int(a), int(b)) for a, b in edges})


def holed(edges, n: int, one_in: int, seed: int, start: str = "") -> dict:
    whole = _pairs(edges)
    neighbours: dict[int, list[int]] = {}
    for a, b in whole:
        neighbours.setdefault(a, []).append(b)
        neighbours.setdefault(b, []).append(a)
    rng = random.Random(f"gsd-own-space-hole:{start}:{int(n)}:{int(one_in)}:{int(seed)}")
    if not neighbours:
        return {"edges": whole, "removed": [], "added": [], "centre": None, "radius": 0, "ball": 0}
    centre = rng.choice(sorted(neighbours))
    wanted = max(1, math.ceil(int(n) / int(one_in)))
    ball, shell, radius = {centre}, [centre], 0
    while len(ball) < wanted and shell:
        following = sorted({b for a in shell for b in neighbours.get(a, ()) if b not in ball})
        if not following:
            break
        ball.update(following)
        shell, radius = following, radius + 1
    removed = [edge for edge in whole if edge[0] in ball and edge[1] in ball]
    gone = set(removed)
    return {"edges": [edge for edge in whole if edge not in gone], "removed": removed, "added": [], "centre": centre,
            "radius": radius, "ball": len(ball)}


def damaged(edges, n: int, kind: str, one_in: int, seed: int, start: str = "") -> dict:
    if kind == NONE:
        return {"edges": _pairs(edges), "removed": [], "added": []}
    if kind == SCATTERED:
        found = S.rewired(_pairs(edges), int(n), int(one_in), int(seed), f"own:{start}")
        return dict(found, edges=_pairs(found["edges"]))
    if kind == LOCAL:
        return holed(edges, n, one_in, seed, start)
    raise ValueError(f"no damage of kind {kind!r}")


def readouts(n: int, edges, seed: int, name: str, *, probes: bool = True) -> dict:
    from graph_scale_dynamics.measurements import curvature_probe
    from graph_scale_dynamics.measurements.structure_census import census
    from graph_scale_dynamics.scaleflow.one_shot import chain_probes
    pairs = _pairs(edges)
    began = time.monotonic()
    found = census(int(n), pairs, gap_max_n=0)
    giant = found.get("largest_component") or {}
    cliques = found.get("cliques") or {}
    curvature = curvature_probe.read(int(n), pairs) if pairs else {}
    out = {"mean_degree": 2 * len(pairs) / int(n), "giant": int(giant.get("size") or 0) / int(n),
           "triangles": None if cliques.get("triangles") is None else int(cliques["triangles"]) / int(n),
           "squares": None if found.get("squares") is None else int(found["squares"]) / int(n),
           "curvature": curvature.get("mean") if curvature.get("measured") else None}
    if probes:
        read = chain_probes(int(n), pairs, seed=int(seed), name=str(name)) if pairs else {}
        out["half_volume_radius"] = read.get("half_volume_radius")
        for key, probe in PROBE_KEYS.items():
            block = read.get(probe) or {}
            out[key] = block.get("value") if block.get("valid") else None
    out["seconds"] = round(time.monotonic() - began, 3)
    return out


def continued(spec: dict, n: int, seed: int, edges, *, simulate, label: str, lengths=LENGTHS) -> dict:
    law = S.law_at(spec, SWEEPS)
    start = {"name": OWN, "family": f"own_space_{label}", "edges": _pairs(edges)}
    limits = dict(S.job_limits(int(n)), work_rooms={S.EMPTY: 0})
    began = time.monotonic()
    runs = [(SWEEPS, simulate(law, int(n), int(seed), given_start=start, **limits))]
    for length in lengths[1:]:
        runs.append((int(length), simulate(law, int(n), int(seed), given_start=start,
                                           resume_checkpoint=runs[-1][1]["sampling_checkpoint"],
                                           target_sweeps=int(length), **limits)))
    out = {"seconds": round(time.monotonic() - began, 3)}
    for length, ran in runs:
        block = next(b for b in ran["sampling_checkpoint"]["chains"] if b["start"] == S.GIVEN)
        out[length] = {"edges": _pairs(block["edge_list"]), "energy": float(block["energy"]),
                       "moves": ((block.get("accounting") or {}).get("parts") or {}).get("moves"),
                       "ended": (block.get("ended") or {}).get("reason")}
    return out


def run_start(spec: dict, n: int, seed: int, start: str, edges, *, simulate, engine: str | None = None,
              damages=DAMAGES, read=readouts, probes_at=None, lengths=LENGTHS) -> dict:
    began = time.monotonic()
    own = _pairs(edges)
    probed = None if probes_at is None else {probes_at} if isinstance(probes_at, (int, str)) else set(probes_at)

    def reading(graph, at):
        if probed is None or at in probed:
            return read(n, graph, seed, OWN)
        return read(n, graph, seed, OWN, probes=False)

    whole = continued(spec, n, seed, own, simulate=simulate, label=f"{start}_whole", lengths=lengths)
    record = {"contract": CONTRACT, "start": start, "n": int(n), "seed": int(seed), "engine": engine,
              "edges": len(own), "probes_at": probes_at, "whole": {AT_START: reading(own, AT_START)}, "damages": {}}
    for length in lengths:
        record["whole"][str(length)] = reading(whole[length]["edges"], length)
    for kind, one_in in damages:
        hurt = damaged(own, n, kind, one_in, seed, start)
        ran = continued(spec, n, seed, hurt["edges"], simulate=simulate, label=f"{start}_{damage_name(kind, one_in)}",
                        lengths=lengths)
        put = set(hurt["edges"])
        found = {"kind": kind, "one_in": int(one_in), "removed": len(hurt["removed"]), "added": len(hurt["added"]),
                 "radius": hurt.get("radius"), "ball": hurt.get("ball"), AT_START: reading(hurt["edges"], AT_START),
                 "unchanged": {}, "seconds": ran["seconds"]}
        for length in lengths:
            found[str(length)] = reading(ran[length]["edges"], length)
            found["unchanged"][str(length)] = set(ran[length]["edges"]) == put
        record["damages"][damage_name(kind, one_in)] = found
    record["seconds"] = round(time.monotonic() - began, 3)
    return record


def _values(cells: list[dict], key: str) -> list[float] | None:
    values = [cell.get(key) for cell in cells]
    if any(v is None or (isinstance(v, float) and not math.isfinite(v)) for v in values):
        return None
    return [float(v) for v in values]


def _not_read(cells: list[dict], key: str) -> bool:
    return all(key not in cell for cell in cells)


def pooled(first: list[float], second: list[float]) -> float | None:
    from graph_scale_dynamics.observability.seed_spread import spread
    parts = [(found["k"], found["s"]) for found in (spread(first), spread(second)) if found is not None]
    freedom = sum(k - 1 for k, _ in parts)
    if freedom < 1:
        return None
    return math.sqrt(sum((k - 1) * s * s for k, s in parts) / freedom)


def _mean(values: list[float]) -> float:
    return math.fsum(values) / len(values)


def word_of(records: list[dict], damage: str, length: int) -> dict:
    kept = [r for r in records if damage in (r.get("damages") or {})]
    if len(kept) < 2:
        return {"damage": damage, "length": int(length), "seeds": len(kept), "word": None,
                "why": "fewer than two seeds"}
    whole_start = [r["whole"][AT_START] for r in kept]
    whole_end = [r["whole"][str(length)] for r in kept]
    hurt_start = [r["damages"][damage][AT_START] for r in kept]
    hurt_end = [r["damages"][damage][str(length)] for r in kept]
    distances, unread, not_read = {}, [], []
    for key in READOUTS:
        if _not_read(whole_end + hurt_end, key):
            not_read.append(key)
            continue
        ends = [_values(cells, key) for cells in (whole_end, hurt_end)]
        begins = (None if _not_read(whole_start + hurt_start, key)
                  else [_values(cells, key) for cells in (whole_start, hurt_start)])
        if any(c is None for c in ends) or (begins is not None and any(c is None for c in begins)):
            unread.append(key)
            continue
        s = pooled(ends[0], ends[1])
        floor = 1e-12 * max(1.0, abs(_mean(ends[0])))
        s = max(s or 0.0, floor)
        gap = abs(_mean(ends[1]) - _mean(ends[0]))
        found = {"end": gap / s, "spread": s, "absolute": gap}
        if begins is not None:
            found["put"] = abs(_mean(begins[1]) - _mean(begins[0])) / s
        distances[key] = found
    put = max((d["put"] for d in distances.values() if "put" in d), default=None)
    end = max((d["end"] for d in distances.values()), default=None)
    frozen = (any(int(r["damages"][damage].get("removed") or 0) > 0 for r in kept)
              and all(r["damages"][damage]["unchanged"][str(length)] for r in kept))
    giant_whole, giant_hurt = _mean([c["giant"] for c in whole_end]), _mean([c["giant"] for c in hurt_end])
    if giant_hurt < 0.5 * giant_whole:
        word = COLLAPSES
    elif frozen:
        word = FROZEN
    elif end is None:
        word = None
    elif end <= BAND:
        word = RESTORES
    elif put is not None and end < put:
        word = EASES
    else:
        word = SPREADS
    worst = max(distances, key=lambda key: distances[key]["end"], default=None)
    return {"damage": damage, "length": int(length), "seeds": len(kept), "word": word,
            "put": None if put is None else round(min(put, 1e9), 3),
            "end": None if end is None else round(min(end, 1e9), 3),
            "worst": worst, "absolute": None if worst is None else float(f"{distances[worst]['absolute']:.4g}"),
            "spread": None if worst is None else float(f"{distances[worst]['spread']:.4g}"),
            "giant": [round(giant_whole, 4), round(giant_hurt, 4)],
            "removed": sum(int(r["damages"][damage].get("removed") or 0) for r in kept),
            "added": sum(int(r["damages"][damage].get("added") or 0) for r in kept),
            "seen": put is not None and put > BAND, "unread": unread, **({"not_read": not_read} if not_read else {}),
            "distances": {k: {part: round(min(v, 1e9), 4) for part, v in d.items()} for k, d in distances.items()}}


def words(records: list[dict], damages=DAMAGES, lengths=LENGTHS) -> list[dict]:
    out = []
    for kind, one_in in damages:
        name = damage_name(kind, one_in)
        cells = [word_of(records, name, length) for length in lengths]
        recovered = next((cell["length"] for cell in cells if cell["word"] == RESTORES), None)
        out.extend(dict(cell, recovered_by=recovered) for cell in cells)
    return out


def gas(c0: float = 6.0) -> dict:
    from graph_scale_dynamics.dsl import dsl
    return dsl.normalize({"dsl_version": 1, "init": "empty",
                          "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": float(c0), "scale": "one"}}],
                          "dynamics": {"kind": "equilibrium", "beta": 1.0, "sweeps": SWEEPS,
                                       "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}})


def law_of(case: dict) -> dict:
    if case["law"] == "gas":
        return gas(float(case.get("c0", 6.0)))
    if case["law"] == "P1":
        from graph_scale_dynamics.research import damaged_torus
        return damaged_torus.law(case.get("beta"), SWEEPS)
    raise ValueError(f"no known answer's law named {case['law']!r}")


def graph_of(case: dict, spec: dict, n: int, seed: int, *, simulate) -> tuple[str, list]:
    if case["graph"] == "own":
        return "empty", continued(spec, n, seed, [], simulate=simulate, label="empty")[SWEEPS]["edges"]
    from graph_scale_dynamics.measurements import starts as the_starts
    return case["graph"], _pairs(the_starts.named(case["graph"]).edges(int(n)))


def known_answers(criterion: dict, engine: str, *, sizes=None, cases=None) -> dict:
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    simulate = simulate_of(engine)
    out = {"contract": CONTRACT, "engine": engine, "criterion": criterion.get("contract"), "runs": []}
    for case in criterion["cases"]:
        if cases and case["name"] not in cases:
            continue
        spec = law_of(case)
        damages = [tuple(d) for d in case["damages"]]
        for n in case["sizes"]:
            if sizes and int(n) not in {int(v) for v in sizes}:
                continue
            for seed in case["seeds"]:
                start, graph = graph_of(case, spec, int(n), int(seed), simulate=simulate)
                record = run_start(spec, int(n), int(seed), start, graph, simulate=simulate, engine=engine,
                                   damages=damages, probes_at=criterion.get("probes_at"))
                out["runs"].append(dict(record, case=case["name"]))
    return out


def judged(runs: dict, criterion: dict) -> dict:
    found = {"contract": CONTRACT, "criterion": criterion.get("contract"), "cases": {}, "holds": True}
    for case in criterion["cases"]:
        damages = [tuple(d) for d in case["damages"]]
        cells = {}
        for n in case["sizes"]:
            records = [r for r in runs["runs"] if r.get("case") == case["name"] and int(r["n"]) == int(n)]
            if records:
                cells[str(n)] = words(records, damages)
        checks = []
        for check in case["checks"]:
            hit = [c for size in cells.values() for c in size
                   if c["damage"] in check["damages"] and int(c["length"]) == int(check["length"])]
            if check["kind"] == "exact":
                ok = bool(hit) and all(c["word"] == RESTORES and c["end"] == 0 for c in hit)
            elif check["kind"] == "restores":
                ok = bool(hit) and sum(1 for c in hit if c["word"] != RESTORES) <= int(check.get("misses", 0))
            elif check["kind"] == "not_restores":
                ok = bool(hit) and all(c["word"] not in (RESTORES, None) for c in hit)
            else:
                raise ValueError(f"no check of kind {check['kind']!r}")
            checks.append({"says": check["says"], "holds": ok, "cells": len(hit),
                           "words": [(c["damage"], c["length"], c["word"], c["end"]) for c in hit]})
            found["holds"] = found["holds"] and ok
        found["cases"][case["name"]] = {"cells": cells, "checks": checks}
    return found


PRICED_FROM = "a move costs at a size the law did not run what it cost at the largest size it ran"


def laws_to_price(path, *, sizes=(4096, 16384)) -> list[dict]:
    import statistics

    from graph_scale_dynamics.operations import dex as D
    part = D.read_part(path)
    merged = D.merge([part], science=dict(part.get("science") or {}),
                     made_by={"study": part.get("study"), "folder": "own_space_healing.laws_to_price"})
    classed = set(((D.with_classes(D.with_trails(merged)).get("classes") or {}).get("numbers") or {}))
    held: dict[str, dict] = {}
    for row in part.get("chains") or []:
        law = str(row.get("law"))
        if law not in classed or row.get("n") is None:
            continue
        found = held.setdefault(law, {"rates": {}, "starts": set()})
        if row.get("moves") and row.get("seconds"):
            found["rates"].setdefault(int(row["n"]), []).append(float(row["seconds"]) / float(row["moves"]))
        if row.get("ran") and row.get("certified") and int(row.get("accepted_moves") or 0) > 0:
            found["starts"].add(str(row.get("chain")))
    rows = []
    for law, found in sorted(held.items()):
        if not found["rates"] or not found["starts"]:
            continue
        rates = {n: statistics.median(v) for n, v in found["rates"].items()}
        top = max(rates)
        rows.append({"law": law, "starts": len(found["starts"]), "from_n": top,
                     "seconds_per_move": {int(n): rates.get(int(n), rates[top]) for n in sizes}})
    return rows


def price(rows: list[dict], *, sizes=(4096, 16384), seeds: int = 3, read_seconds: dict | None = None,
          probes_at: int | None = None) -> dict:
    per_size: dict = {}
    for row in rows:
        for n in sizes:
            per_move = (row.get("seconds_per_move") or {}).get(int(n))
            if per_move is None:
                continue
            continuations = (1 + len(DAMAGES)) * int(row["starts"]) * int(seeds)
            moves = continuations * LONG * int(n)
            reads = (1 + len(DAMAGES)) * (1 if probes_at else 1 + len(LENGTHS)) * int(row["starts"]) * int(seeds)
            held = per_size.setdefault(int(n), {"laws": 0, "starts": 0, "core_seconds": 0.0, "read_seconds": 0.0})
            held["laws"] += 1
            held["starts"] += int(row["starts"])
            held["core_seconds"] += moves * float(per_move)
            held["read_seconds"] += reads * float((read_seconds or {}).get(int(n)) or 0.0)
    for held in per_size.values():
        held["core_hours"] = round((held.pop("core_seconds") + held.pop("read_seconds")) / 3600.0, 2)
    return {"contract": CONTRACT, "sizes": per_size, "seeds": int(seeds), "damages": len(DAMAGES),
            "lengths": list(LENGTHS), "probes_at": probes_at}


__all__ = ["LONGEST", "THREE", "AT_START", "BAND", "COLLAPSES", "CONTRACT", "CRITERION", "DAMAGES", "FIRST_CRITERION", "SECOND_CRITERION",
           "THIRD_CRITERION", "VERSION", "EASES", "FROZEN", "LENGTHS", "LOCAL",
           "LONG", "NONE", "OWN", "READOUTS", "RESTORES", "SCATTERED", "SPREADS", "SWEEPS", "WORDS", "continued",
           "damage_name", "damaged", "gas", "graph_of", "holed", "judged", "known_answers", "law_of", "laws_to_price",
           "PRICED_FROM", "pooled", "price",
           "readouts", "run_start", "word_of", "words"]
