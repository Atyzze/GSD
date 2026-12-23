from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import time
from pathlib import Path

import numpy as np

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import heat_bath

CONTRACT = "gsd-heat-bath-beside-1"
SURVEY = Path(__file__).resolve().parents[1] / "resources" / "configs" / "campaign_engine_survey.json"
ENGINES = ("rust", "c", "vector")
CAP = 32.0
BATCHES = 20
APART = 4.0
SWEEPS = 16_000
POINTS_A_SWEEP = 16
SECONDS = 1.5
BATH = {"first": 10, "tried": 5, "read": 40, "least_seconds": 3.0, "most_seconds": 60.0}
RESOLVED = 1e-3
AT_REST = {"mean_degree": 8.0, "sweeps": 2000, "events_a_node": 60, "seconds": 60.0}
READ = ("edges", "degree_square_sum", "energy")


def drawn(count: int, seed: int, *, zero_temperature: bool) -> list[dict]:
    from graph_scale_dynamics.services.proposer import blind
    survey, rng, found = json.loads(SURVEY.read_text(encoding="utf-8")), random.Random(int(seed)), []
    whitelist = [op for op in survey["operator_whitelist"] if op in heat_bath.TERMS]
    while len(found) < int(count):
        law = blind.blind_law(rng, whitelist, survey["search_policy"]["grid"], complexity_budget=int(survey["complexity_budget"]))
        if bool(law["dynamics"].get("zero_temperature")) == bool(zero_temperature):
            found.append(law)
    return found


def runner_of(engine: str):
    if engine == "python":
        return E.run_chain
    from graph_scale_dynamics.services.worker import engine_registry, engine_rs
    return engine_rs.ChainsThroughTheBoundary(engine_registry.door_of(engine, "c_abi"))


def ready(engines=ENGINES) -> list[str]:
    from graph_scale_dynamics.services.worker import engine_registry
    found = engine_registry.available_engines()
    return [name for name in engines if found[name]["available"]]


def chain(runner, spec: dict, n: int, edges, rng, moves: int, points: int = 1, cap: float | None = None) -> dict:
    node_terms, _empty, apply_edge = E._energy_model(spec, n)
    asked, mix, ops = E.dynamics_settings(spec), spec["dynamics"]["move_mix"], {term["op"] for term in spec["terms"]}
    ctx = E.ChainContext(n=n, total_moves=int(moves), mean_degree_cap=cap, proposal_locality=0.0, apply_edge=apply_edge, locality=asked["locality"],
                         zero_temperature=asked["zero_temperature"], p_add=mix["add"], p_del=mix["delete"], p_swap=mix.get("swap", 0.0),
                         beta=float(spec["dynamics"]["beta"]), max_edges=n * (n - 1) // 2, cooling_from_beta=None, cooling_moves=None,
                         candidate_spec=spec, spec_ops=ops, node_terms=node_terms, local_walk=False)
    state = E.GraphState(n)
    state.require_ops(ops)
    energy = 0.0
    for u, v in edges:
        deltas, rise = apply_edge(state, u, v, True, energy)
        state.apply(u, v, True, deltas)
        energy += rise
    tally, began = E.new_accounting(), time.process_time()
    ended = runner(ctx, rng, state, energy + _empty, points, enforce_limits=cap is not None, accounting=tally)
    seconds = time.process_time() - began
    return {"edges": [tuple(edge) for edge in ended[0].edge_list], "energy": ended[1], "points": ended[2], "seconds": seconds,
            "capped": bool(ended[8]) and ended[8].get("reason") == "mean_degree_cap", "last_fall": int(tally.get("last_decrease_move") or 0),
            "taken": sum(ended[5].values())}


def _read(batches) -> dict:
    rows = np.asarray(batches, dtype=float)
    return {"mean": rows.mean(axis=0).tolist(), "error": (rows.std(axis=0, ddof=1) / math.sqrt(len(rows))).tolist() if len(rows) > 1 else [0.0] * rows.shape[1]}


def _by_the_engine(runner, spec, n, edges, seed) -> dict:
    rng, moves = random.Random(seed), SWEEPS * n // BATCHES
    first = chain(runner, spec, n, edges, rng, moves * BATCHES // 4, cap=CAP)
    if first["capped"]:
        return {"ended": "mean_degree_cap"}
    held, taken, batches = first["edges"], 0, []
    for _batch in range(BATCHES):
        done = chain(runner, spec, n, held, rng, moves, moves // max(1, n // POINTS_A_SWEEP))
        held, taken = done["edges"], taken + done["taken"]
        batches.append([statistics.fmean(point["edges"] for point in done["points"]), n * statistics.fmean(point["degree_second_moment"] for point in done["points"]),
                        statistics.fmean(point["energy"] for point in done["points"])])
    return {**_read(batches), "ended": "span", "moves": moves * BATCHES, "taken": taken, "held": held}


def _seconds_a_move(runner, spec, n, edges, seed) -> tuple[float, dict]:
    tried = chain(runner, spec, n, edges, random.Random(seed), 200 * n)
    moves = max(200 * n, int(SECONDS * 200 * n / max(tried["seconds"], 1e-6)))
    return chain(runner, spec, n, edges, random.Random(seed), moves)["seconds"] / moves, tried


def _by_the_heat_bath(spec, n, edges, seed, held: float) -> dict:
    turned_over, limit = int(n + 2 * held), BATH["most_seconds"]
    first = heat_bath.run(spec, n, edges, seed, span=heat_bath.FOREVER, batches=1, cap=CAP, most=BATH["first"] * turned_over, seconds=limit)
    if first["ended"] in ("mean_degree_cap", "seconds"):
        return {"ended": first["ended"]}
    began = time.process_time()
    tried = heat_bath.run(spec, n, first["edges"], seed + 1, span=heat_bath.FOREVER, batches=1, most=BATH["tried"] * turned_over)
    events_read = max(BATH["read"] * turned_over, int(BATH["least_seconds"] * tried["events"] / max(time.process_time() - began, 1e-6)))
    span = heat_bath.FOREVER if tried["ended"] == "at_rest" else float(tried["time"][0]) / tried["events"] * events_read
    began = time.process_time()
    done = heat_bath.run(spec, n, tried["edges"], seed + 2, span=span, batches=BATCHES, seconds=limit)
    seconds, begun, means = time.process_time() - began, E.configuration_energy(spec, n, tried["edges"]), done["means"]
    return {**_read(np.column_stack([means[:, 0], means[:, 1], means[:, 4] + begun])), "ended": done["ended"], "seconds": seconds,
            "events": done["events"]}


def apart(one: dict, other: dict) -> float:
    found = []
    for a, b, error_a, error_b in zip(one["mean"], other["mean"], one["error"], other["error"], strict=True):
        error, gap = math.hypot(error_a, error_b), abs(a - b)
        found.append(0.0 if gap <= RESOLVED * max(1.0, abs(a)) and gap > APART * error else gap / error if error > 0 else 0.0 if gap == 0 else math.inf)
    return max(found)


def both(one: dict, other: dict) -> dict:
    return {"mean": [(a + b) / 2 for a, b in zip(one["mean"], other["mean"], strict=True)],
            "error": [math.hypot(a, b) / 2 for a, b in zip(one["error"], other["error"], strict=True)]}


def settled(spec: dict, n: int, seed: int, engines) -> dict:
    from graph_scale_dynamics.measurements import starts
    begun = [[], [(int(u), int(v)) for u, v in starts.named("square").edges(n)]]
    known = [_by_the_engine(runner_of(engines[0]), spec, n, edges, seed) for edges in begun]
    row = {"terms": [term["op"] for term in spec["terms"]], "beta": spec["dynamics"]["beta"], "nodes": n}
    if any(run["ended"] == "mean_degree_cap" for run in known):
        return {**row, "word": "fills"}
    held = [run.pop("held") for run in known][0]
    bath = [_by_the_heat_bath(spec, n, edges, seed, run["mean"][0]) for edges, run in zip(begun, known, strict=True)]
    timed = {name: _seconds_a_move(runner_of(name), spec, n, held, seed) for name in engines}
    row |= {"engine": known, "heat_bath": bath, "seconds_a_move": {name: seconds for name, (seconds, _tried) in timed.items()},
            "engines_alike": len({(tuple(sorted(tried["edges"])), tried["energy"], tried["taken"]) for _seconds, tried in timed.values()}) == 1}
    if any(run["ended"] == "seconds" for run in bath):
        return {**row, "word": "too slow for the heat bath"}
    if any(run["ended"] == "mean_degree_cap" for run in bath) or apart(*known) > APART or apart(*bath) > APART:
        return {**row, "word": "not settled"}
    pooled = both(*known), both(*bath)
    row["errors_apart"] = apart(*pooled)
    if row["errors_apart"] > APART:
        return {**row, "word": "apart"}
    if max(pooled[0]["error"][0], pooled[1]["error"][0]) <= RESOLVED / APART:
        return {**row, "word": "hardly moves"}
    worth = sum(run["seconds"] for run in bath) * pooled[1]["error"][0] ** 2
    known_worth = sum(run["moves"] for run in known) * pooled[0]["error"][0] ** 2
    if known_worth > 0:
        row["times_the_engine_s_time"] = {name: worth / (known_worth * seconds) for name, seconds in row["seconds_a_move"].items()}
    return {**row, "word": "alike"}


def at_rest(spec: dict, n: int, seed: int, engines) -> dict:
    from graph_scale_dynamics.measurements import random_starts
    row = {"terms": [term["op"] for term in spec["terms"]], "nodes": n, "seconds": {}}
    begun = [(int(u), int(v)) for u, v in random_starts.build(n, AT_REST["mean_degree"], seed)]
    moves, most = AT_REST["sweeps"] * n, AT_REST["events_a_node"] * n
    first = chain(runner_of(engines[0]), spec, n, begun, random.Random(seed), moves, cap=CAP)
    if first["capped"]:
        return {**row, "word": "fills"}
    whole = heat_bath.run(spec, n, begun, seed, span=heat_bath.FOREVER, batches=1, most=most, cap=CAP, seconds=AT_REST["seconds"])
    if whole["ended"] == "mean_degree_cap":
        return {**row, "word": "fills"}
    row |= {"ended": whole["ended"], "moves": first["last_fall"] + 1, "taken": first["taken"], "events": whole["last_fall"], "seconds_of_the_budget": first["seconds"],
            "mean_degree": [2 * len(ended["edges"]) / n for ended in (first, whole)],
            "energy_a_node": [E.configuration_energy(spec, n, ended["edges"]) / n for ended in (first, whole)]}
    if first["last_fall"] > 0.9 * moves or whole["ended"] == "seconds" or whole["last_fall"] > 0.9 * most:
        return {**row, "word": "still falling"}
    for name in engines:
        row["seconds"][name] = chain(runner_of(name), spec, n, begun, random.Random(seed), first["last_fall"] + 1, cap=CAP)["seconds"]
    began = time.process_time()
    heat_bath.run(spec, n, begun, seed, span=heat_bath.FOREVER, batches=1, most=whole["last_fall"])
    row["seconds"]["heat_bath"] = time.process_time() - began
    return {**row, "word": "rests"}


def main() -> None:
    asked = argparse.ArgumentParser(prog="python3 -m graph_scale_dynamics.research.heat_bath_beside")
    asked.add_argument("what", choices=("settled", "at_rest"))
    asked.add_argument("--nodes", type=int, default=64)
    asked.add_argument("--laws", type=int, default=24)
    asked.add_argument("--seed", type=int, default=1)
    args = asked.parse_args()
    engines, compared = ready(), {"settled": settled, "at_rest": at_rest}[args.what]
    for number, law in enumerate(drawn(args.laws, args.seed, zero_temperature=args.what == "at_rest")):
        print(json.dumps({"contract": CONTRACT, "law": number, **compared(law, args.nodes, args.seed + number, engines)}), flush=True)


if __name__ == "__main__":
    main()


__all__ = ["CONTRACT", "apart", "at_rest", "both", "chain", "drawn", "ready", "runner_of", "settled"]
