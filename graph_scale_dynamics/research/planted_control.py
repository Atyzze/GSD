from __future__ import annotations

import json
import math
import random
from pathlib import Path

CONTRACT = "gsd-planted-control-1"
CRITERION = "planted_control_criterion.json"
TORUS, REGULAR = "square torus", "random 4-regular"
KINDS = (TORUS, REGULAR)
LOCALITY = 0.3
MOVE_MIX = {"add": 0.244, "delete": 0.244, "swap": 0.512}
SWEEPS = 30
GROWTH = 1.25
EMPTY, GIVEN = "empty", "given"
MOVE_SET, PROBES, NEITHER = "the move set", "the probes", "neither"
BUDGET_SPENT = "the budget was spent"


def _pair(a: int, b: int) -> tuple[int, int]:
    return (a, b) if a < b else (b, a)


def torus(side: int, seed: int) -> tuple[int, frozenset]:
    n = int(side) * int(side)
    names = list(range(n))
    random.Random(int(seed)).shuffle(names)
    edges = set()
    for x in range(side):
        for y in range(side):
            here = names[x * side + y]
            edges.add(_pair(here, names[((x + 1) % side) * side + y]))
            edges.add(_pair(here, names[x * side + (y + 1) % side]))
    return n, frozenset(edges)


def plain_torus(side: int) -> tuple[int, frozenset]:
    n = int(side) * int(side)
    edges = set()
    for x in range(side):
        for y in range(side):
            edges.add(_pair(x * side + y, ((x + 1) % side) * side + y))
            edges.add(_pair(x * side + y, x * side + (y + 1) % side))
    return n, frozenset(edges)


def regular(n: int, seed: int, degree: int = 4) -> tuple[int, frozenset]:
    rng = random.Random(int(seed))
    while True:
        stubs = [node for node in range(int(n)) for _ in range(int(degree))]
        rng.shuffle(stubs)
        edges: set = set()
        for first, second in zip(stubs[0::2], stubs[1::2], strict=True):
            if first == second or _pair(first, second) in edges:
                break
            edges.add(_pair(first, second))
        else:
            return int(n), frozenset(edges)


def target(kind: str, n: int, seed: int) -> frozenset:
    if kind == TORUS:
        side = math.isqrt(int(n))
        if side * side != int(n):
            raise ValueError(f"a square torus has a square number of nodes, not {n}")
        return torus(side, seed)[1]
    if kind == REGULAR:
        return regular(n, seed)[1]
    raise ValueError(f"no planted graph is called {kind!r}: {KINDS}")


def law(sweeps: int = SWEEPS) -> dict:
    from graph_scale_dynamics.dsl import dsl
    return dsl.normalize({"dsl_version": 1, "init": "empty",
                          "dynamics": {"kind": "equilibrium", "beta": 1.0, "sweeps": int(sweeps), "locality": LOCALITY,
                                       "zero_temperature": True, "move_mix": dict(MOVE_MIX)},
                          "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}]})


def planted_state(wanted: frozenset):
    from graph_scale_dynamics.engine import engine as E

    class Planted(E.GraphState):
        def op_deltas(self, u: int, v: int, adding: bool) -> dict:
            deltas = super().op_deltas(u, v, adding)
            if _pair(u, v) in wanted:
                deltas["edge_count"] = -deltas["edge_count"]
            return deltas

    return Planted


def survey(n: int) -> dict:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.engine import engine as E
    from graph_scale_dynamics.scheduling import limits
    spec = json.loads((Path(PROJECT_ROOT) / "graph_scale_dynamics" / "resources" / "configs"
                       / "campaign_engine_survey.json").read_text(encoding="utf-8"))
    unit = limits.work_unit(spec)
    return {"budget": int(limits.work_budget(spec, int(n))), "weights": [int(unit["weights"][part]) for part in E.WORK_PARTS]}


def expected_moves(n: int, edges: int) -> float:
    pairs = int(n) * (int(n) - 1) / 2.0
    harmonic = sum(1.0 / k for k in range(1, int(edges) + 1))
    return pairs * harmonic / ((1.0 - LOCALITY) * MOVE_MIX["add"])


def expected_share_as_drawn(n: int) -> float:
    pairs = int(n) * (int(n) - 1) / 2.0
    return min(1.0, SWEEPS * int(n) * (1.0 - LOCALITY) * MOVE_MIX["add"] / pairs)


def _block(checkpoint: dict, start: str) -> dict:
    return next(c for c in checkpoint["chains"] if c.get("start") == start)


def held(checkpoint: dict, wanted: frozenset, start: str = EMPTY) -> tuple[int, int, set]:
    edges = {_pair(int(a), int(b)) for a, b in _block(checkpoint, start)["edge_list"]}
    return len(edges & wanted), len(edges - wanted), edges


def moves_of(checkpoint: dict, start: str = EMPTY) -> int:
    return int(((_block(checkpoint, start).get("accounting") or {}).get("parts") or {}).get("moves") or 0)


LOWERED = ".neg.accepted"
LEVEL = ".zero.accepted"


def built_by(checkpoint: dict, start: str = EMPTY) -> dict:
    counts = (_block(checkpoint, start).get("accounting") or {}).get("counts") or {}
    return {key[:-len(LOWERED)]: int(count) for key, count in sorted(counts.items())
            if count and key.endswith(LOWERED)}


def level_moves(checkpoint: dict, start: str = EMPTY) -> int:
    counts = (_block(checkpoint, start).get("accounting") or {}).get("counts") or {}
    return sum(int(count) for key, count in counts.items() if key.endswith(LEVEL))


def whole_at(checkpoint: dict, wanted: frozenset, start: str = EMPTY) -> int | None:
    present, unwanted, _edges = held(checkpoint, wanted, start)
    last = (_block(checkpoint, start).get("accounting") or {}).get("last_decrease_move")
    return int(last) + 1 if present == len(wanted) and not unwanted and last is not None else None


def beside(checkpoint: dict, wanted: frozenset, weights) -> dict:
    from graph_scale_dynamics.engine import engine as E
    block = _block(checkpoint, GIVEN)
    present, unwanted, _edges = held(checkpoint, wanted, GIVEN)
    return {"init": block.get("init"), "present": present, "unwanted": unwanted,
            "moves": moves_of(checkpoint, GIVEN), "whole_at_move": whole_at(checkpoint, wanted, GIVEN),
            "most_edges": int(block.get("peak_edge_count") or 0), "built_by": built_by(checkpoint, GIVEN),
            "units": int(E.units_of_an_accounting(block.get("accounting"), weights))}


def run_one(kind: str, n: int, seed: int, *, sweeps_cap: int | None = None, budget: int | None = None) -> dict:
    from graph_scale_dynamics.engine import engine as E
    wanted = target(kind, n, seed)
    found = survey(n)
    limit = int(found["budget"] if budget is None else budget)
    real = E.GraphState
    E.GraphState = planted_state(wanted)
    stages, checkpoint, total, units, ended, edges, stopped_in = [], None, SWEEPS, 0, "the cap of sweeps", set(), None
    try:
        while True:
            out = E.run_simulation(law(), int(n), int(seed), target_sweeps=int(total), resume_checkpoint=checkpoint,
                                   work_budget=limit, work_weights=found["weights"])
            checkpoint = out["sampling_checkpoint"]
            present, unwanted, edges = held(checkpoint, wanted)
            stopped = bool(out.get("stopped"))
            stopped_in = (out.get("termination") or {}).get("chain_stopped") if stopped else None
            units = max(units, sum(int(E.units_of_an_accounting(block.get("accounting"), found["weights"]))
                                   for block in checkpoint["chains"]))
            moves = moves_of(checkpoint)
            stages.append({"sweeps": moves // int(n), "moves": moves, "present": present, "unwanted": unwanted,
                           "units": units})
            if present == len(wanted) and not unwanted:
                ended = "recovered"
                break
            if stopped or out["termination"]["reason"] != "completed":
                ended = BUDGET_SPENT if out["termination"]["reason"] == "work_budget" else (
                    f"the engine stopped: {out['termination']['reason']}")
                break
            if sweeps_cap is not None and total >= int(sweeps_cap):
                break
            total = max(total + SWEEPS, int(math.ceil(total * GROWTH)))
    finally:
        E.GraphState = real
    first = stages[0]
    return {"kind": kind, "n": int(n), "seed": int(seed), "target_edges": len(wanted), "ended": ended,
            "recovered": ended == "recovered", "moves": stages[-1]["moves"], "sweeps": stages[-1]["sweeps"],
            "units": units, "budget": limit, "as_drawn": {"present": first["present"], "unwanted": first["unwanted"],
                                                          "moves": first["moves"]},
            "unwanted_most": max(stage["unwanted"] for stage in stages), "missing": len(wanted) - stages[-1]["present"],
            "expected_moves": round(expected_moves(n, len(wanted))), "stages": stages,
            "stopped_in": stopped_in, "whole_at_move": whole_at(checkpoint, wanted),
            "built_by": built_by(checkpoint), "level_moves": level_moves(checkpoint),
            "units_from_empty": int(E.units_of_an_accounting(_block(checkpoint, EMPTY).get("accounting"),
                                                            found["weights"])),
            "given": beside(checkpoint, wanted, found["weights"]),
            "edges": sorted(edges) if ended == "recovered" else None}


def relabelled_reads_alike(side: int, seed: int, edges) -> dict:
    from graph_scale_dynamics.research import chained_family
    n, plain = plain_torus(side)
    ours = chained_family.read_graph(n, sorted(edges), seed=int(seed))
    theirs = chained_family.read_graph(n, sorted(plain), seed=int(seed))
    return {"n": n, "seed": int(seed), "recovered": {k: ours.get(k) for k in ("local_d_s", "half_volume_radius", "giant_fraction")},
            "plain": {k: theirs.get(k) for k in ("local_d_s", "half_volume_radius", "giant_fraction")}}


def _median(values: list[float]) -> float | None:
    kept = sorted(values)
    return None if not kept else kept[len(kept) // 2] if len(kept) % 2 else (kept[len(kept) // 2 - 1] + kept[len(kept) // 2]) / 2.0


def _over(value: float | None, expected: float) -> float | None:
    return None if value is None else round(float(value) / float(expected), 2)


def summary(records: list[dict]) -> list[dict]:
    out = []
    for kind in KINDS:
        for n in sorted({int(r["n"]) for r in records if r["kind"] == kind}):
            rows = [r for r in records if r["kind"] == kind and int(r["n"]) == n]
            done = [r for r in rows if r["recovered"]]
            share = _median([r["as_drawn"]["present"] / r["target_edges"] for r in rows])
            moves = _median([float(r["moves"]) for r in done])
            expected = rows[0]["expected_moves"]
            exact = sorted(float(r["whole_at_move"]) for r in done if r.get("whole_at_move"))
            built: dict[str, int] = {}
            for r in rows:
                for key, count in (r.get("built_by") or {}).items():
                    built[key] = built.get(key, 0) + int(count)
            beside_it = [r["given"] for r in rows if r.get("given")]
            out.append({"kind": kind, "n": n, "seeds": len(rows), "recovered": len(done),
                        "as_drawn_share": None if share is None else round(share, 4),
                        "as_drawn_expected": round(expected_share_as_drawn(n), 4),
                        "moves_median": moves, "moves_expected": expected,
                        "moves_over_expected": _over(moves, expected),
                        "whole_at_median": _median(exact),
                        "whole_at_over_expected": [_over(value, expected) for value in
                                                   (exact[0], _median(exact), exact[-1])] if exact else None,
                        "sweeps_median": _median([float(r["sweeps"]) for r in done]),
                        "budget_share_most": round(max(r["units"] / r["budget"] for r in rows), 4),
                        "stopped": sum(1 for r in rows if r.get("stopped_in")),
                        "stopped_whole": sum(1 for r in done if r.get("stopped_in")),
                        "built_by": built, "level_moves": sum(int(r.get("level_moves") or 0) for r in rows),
                        "given_seeds": len(beside_it),
                        "given_whole": sum(1 for g in beside_it if g.get("whole_at_move")),
                        "given_missing_most": max((int(r["target_edges"]) - int(r["given"]["present"])
                                                   for r in rows if r.get("given")), default=None),
                        "given_unwanted_most": max((int(g["unwanted"]) for g in beside_it), default=None),
                        "unwanted_most": max(r["unwanted_most"] for r in rows),
                        "missing_most": max(r["missing"] for r in rows)})
    return out


BEYOND = (1_024, 4_096, 16_384, 65_536, 262_144, 1_048_576)


def units_a_move(records: list[dict]) -> float | None:
    top = max((int(r["n"]) for r in records), default=None)
    rows = [r for r in records if int(r["n"]) == top and (r.get("given") or {}).get("moves") and r.get("units")]
    return _median([float(r["units"]) / float(int(r["moves"]) + int(r["given"]["moves"])) for r in rows])


def beyond(records: list[dict], sizes=BEYOND) -> list[dict]:
    each = units_a_move(records)
    if each is None:
        return []
    out = []
    for n in sizes:
        moves = expected_moves(int(n), 2 * int(n))
        budget = survey(int(n))["budget"]
        out.append({"n": int(n), "moves": round(moves), "sweeps": round(moves / int(n)),
                    "chains_as_drawn": round(moves / (SWEEPS * int(n))), "budget": int(budget),
                    "budgets": round(2.0 * moves * each / float(budget), 2)})
    return out


def judged(records: list[dict], probes: dict | None, criterion: dict) -> dict:
    rows = summary(records)
    bands = criterion["bands"]
    drawn = all(row["as_drawn_share"] is not None and row["as_drawn_expected"] / bands["as_drawn_within"]
                <= row["as_drawn_share"] <= row["as_drawn_expected"] * bands["as_drawn_within"] for row in rows)
    clean = all(row["unwanted_most"] == 0 for row in rows)
    whole = {kind: all(row["recovered"] == row["seeds"] for row in rows if row["kind"] == kind) for kind in KINDS
             if any(row["kind"] == kind for row in rows)}
    counted = all(row["moves_over_expected"] is not None and 1.0 / bands["moves_within"] <= row["moves_over_expected"]
                  <= bands["moves_within"] for row in rows if row["recovered"])
    alike = None
    if probes is not None:
        ours, theirs = probes["recovered"], probes["plain"]
        alike = (ours["local_d_s"] is not None and theirs["local_d_s"] is not None
                 and abs(ours["local_d_s"] - theirs["local_d_s"]) <= bands["d_s_apart_at_most"]
                 and ours["half_volume_radius"] == theirs["half_volume_radius"]
                 and ours["giant_fraction"] == theirs["giant_fraction"] == 1.0)
    holds = {"C1": drawn, "C2": clean, "C3": whole.get(TORUS), "C4": whole.get(REGULAR), "C5": counted, "C6": alike}
    first = (MOVE_SET if False in (holds["C1"], holds["C2"], holds["C3"], holds["C4"], holds["C5"])
             else PROBES if holds["C6"] is False else NEITHER if all(value is True for value in holds.values()) else None)
    return {"contract": CONTRACT, "criterion": criterion.get("contract"), "holds": holds, "first_failure": first,
            "summary": rows, "probes": probes, "units_a_move": units_a_move(records), "beyond": beyond(records)}


__all__ = ["BEYOND", "BUDGET_SPENT", "CONTRACT", "CRITERION", "KINDS", "MOVE_SET", "NEITHER", "PROBES", "REGULAR", "TORUS", "expected_moves",
           "expected_share_as_drawn", "held", "judged", "law", "plain_torus", "planted_state", "regular",
           "relabelled_reads_alike", "run_one", "summary", "survey", "target", "torus"]
