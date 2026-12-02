from __future__ import annotations

CONTRACT = "gsd-paper-keepers-1"
LATTICES = ("square", "triangular", "cubic", "bcc", "fcc", "tesseract")
N = 256
STRICT, NEUTRAL, DOWNHILL = "a strict minimum", "level moves", "a move downhill"


def _state(spec: dict, n: int, edges):
    from graph_scale_dynamics.engine.engine import GraphState, _energy_model
    _terms, energy, apply_edge = _energy_model(spec, n)
    state = GraphState(n)
    state.require_ops({term["op"] for term in spec["terms"]})
    for u, v in edges:
        deltas, delta_h = apply_edge(state, int(u), int(v), True, energy)
        state.apply(int(u), int(v), True, deltas)
        energy += delta_h
    return state, apply_edge, energy


def _toggle(state, apply_edge, u: int, v: int, adding: bool) -> float:
    deltas, delta_h = apply_edge(state, u, v, adding, 0.0)
    state.apply(u, v, adding, deltas)
    return float(delta_h)


def _changes(state, apply_edge, moves) -> float:
    done, total = [], 0.0
    for u, v, adding in moves:
        total += _toggle(state, apply_edge, u, v, adding)
        done.append((u, v, adding))
    for u, v, adding in reversed(done):
        _toggle(state, apply_edge, u, v, not adding)
    return total


def _mix(spec: dict) -> dict[str, float]:
    mix = (spec.get("dynamics") or {}).get("move_mix") or {}
    return {kind: float(mix.get(kind) or 0.0) for kind in ("add", "delete", "swap")}


def moves_from_a_node(spec: dict, start: str, n: int = N, *, node: int = 0) -> dict:
    from graph_scale_dynamics.engine.engine import exact_zero
    from graph_scale_dynamics.research.mender_screen import lattice
    edges = lattice(start, n)
    state, apply_edge, _energy = _state(spec, n, edges)
    mix = _mix(spec)
    seen = {"delete": [], "add": [], "swap": []}
    mine = sorted(state.adj[node])
    if mix["delete"] > 0.0:
        for b in mine:
            seen["delete"].append(_toggle(state, apply_edge, node, b, False))
            _toggle(state, apply_edge, node, b, True)
    if mix["add"] > 0.0:
        for v in range(n):
            if v != node and v not in state.adj[node]:
                seen["add"].append(_toggle(state, apply_edge, node, v, True))
                _toggle(state, apply_edge, node, v, False)
    if mix["swap"] > 0.0:
        for b in mine:
            for c, d in list(state.edge_list):
                if len({node, b, c, d}) != 4:
                    continue
                for x, y in ((c, d), (d, c)):
                    if x in state.adj[node] or y in state.adj[b]:
                        continue
                    seen["swap"].append(_changes(state, apply_edge, ((node, b, False), (x, y, False),
                                                                     (node, x, True), (b, y, True))))
    lowest = {kind: min(values) for kind, values in seen.items() if values}
    level = {kind: sum(1 for value in values if exact_zero(value, 1.0) == 0.0) for kind, values in seen.items()}
    down = {kind: sum(1 for value in values if value < 0.0 and exact_zero(value, 1.0) != 0.0)
            for kind, values in seen.items()}
    verdict = DOWNHILL if any(down.values()) else NEUTRAL if any(level.values()) else STRICT
    return {"start": start, "n": int(n), "verdict": verdict, "moves": {k: len(v) for k, v in seen.items()},
            "lowest": {k: round(v, 9) for k, v in lowest.items()}, "level": level, "downhill": down}


def read_law(spec: dict, n: int = N, lattices=LATTICES) -> dict:
    zero = bool((spec.get("dynamics") or {}).get("zero_temperature"))
    found = {start: moves_from_a_node(spec, start, n) for start in lattices}
    return {"contract": CONTRACT, "zero_temperature": zero, "n": int(n),
            "kept": [start for start, read in found.items() if read["verdict"] == STRICT] if zero else None,
            "lattices": found}


def predicts(read: dict, rule: str) -> bool:
    down, level = read["downhill"], read["level"]
    if rule == "strict":
        return read["verdict"] == STRICT
    if rule == "shape":
        return not down.get("swap") and not down.get("add")
    if rule == "shape_level":
        return not (down.get("swap") or down.get("add") or level.get("swap") or level.get("add"))
    raise ValueError(f"no rule {rule!r}")


RULES = ("strict", "shape", "shape_level")


def scored(rows: list[dict]) -> dict:
    out = {}
    for rule in RULES:
        table = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
        for row in rows:
            paper = row.get("paper")
            if not paper or not paper.get("zero_temperature"):
                continue
            for start, read in paper["lattices"].items():
                recorded = (row.get("recorded") or {}).get(start)
                if recorded is None:
                    continue
                said, kept = predicts(read, rule), recorded == "kept"
                table[("t" if said == kept else "f") + ("p" if said else "n")] += 1
        said = table["tp"] + table["fp"]
        held = table["tp"] + table["fn"]
        whole = sum(table.values())
        out[rule] = dict(table, precision=round(table["tp"] / said, 4) if said else None,
                         recall=round(table["tp"] / held, 4) if held else None,
                         agree=round((table["tp"] + table["tn"]) / whole, 4) if whole else None, pairs=whole)
    return out


def words(found: dict) -> str:
    return "; ".join(f"{rule}: of {held['pairs']} law and lattice pairs at zero temperature, {held['tp'] + held['fp']} "
                     f"called kept on paper, {held['tp']} of them kept on the fleet (precision {held['precision']}), "
                     f"{held['tp'] + held['fn']} kept on the fleet, {held['tp']} called (recall {held['recall']}), "
                     f"{held['agree']} agree" for rule, held in found.items())


CRITERION = "graph_scale_dynamics/resources/readings/paper_keepers_criterion.json"
STRICT_AT_LEAST, SHAPE_AT_LEAST, SHAPE_FINDS, JUDGED_FROM, SMALL_WORLD_SHARE = 0.97, 0.95, 0.40, 50, 0.60


def judged(found: dict, dark: dict | None) -> dict:
    strict, shape = found["strict"], found["shape_level"]
    called, kept = strict["tp"] + strict["fp"], shape["tp"] + shape["fn"]
    out = {"Q1": None if called < JUDGED_FROM else bool(strict["precision"] >= STRICT_AT_LEAST),
           "Q2": None if kept < JUDGED_FROM or not (shape["tp"] + shape["fp"]) else bool(
               shape["precision"] >= SHAPE_AT_LEAST and shape["recall"] >= SHAPE_FINDS)}
    whole = sum((dark or {}).values())
    from graph_scale_dynamics.operations.compressed_classes import SMALL_WORLD
    out["Q3"] = None if not whole else bool((dark or {}).get(SMALL_WORLD, 0) / whole >= SMALL_WORLD_SHARE)
    return out


__all__ = ["CONTRACT", "CRITERION", "DOWNHILL", "JUDGED_FROM", "LATTICES", "N", "NEUTRAL", "RULES", "SHAPE_AT_LEAST",
           "SHAPE_FINDS", "SMALL_WORLD_SHARE", "STRICT", "STRICT_AT_LEAST", "judged", "moves_from_a_node", "predicts",
           "read_law", "scored", "words"]
