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
BATCHES = 40
APART = 4.0
SETTLED = {"sweeps_first": 3000, "sweeps": 40000, "points": 20, "time_first": 60.0, "time": 1200.0, "events": 400_000}
AT_REST = {"sweeps": 2000, "events_a_node": 60}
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
    rng = random.Random(seed)
    held, seconds, taken, batches = chain(runner, spec, n, edges, rng, SETTLED["sweeps_first"] * n)["edges"], 0.0, 0, []
    moves = SETTLED["sweeps"] * n // BATCHES
    for _batch in range(BATCHES):
        done = chain(runner, spec, n, held, rng, moves, SETTLED["points"])
        held, seconds, taken = done["edges"], seconds + done["seconds"], taken + done["taken"]
        batches.append([statistics.fmean(point["edges"] for point in done["points"]), n * statistics.fmean(point["degree_second_moment"] for point in done["points"]),
                        statistics.fmean(point["energy"] for point in done["points"])])
    return {**_read(batches), "seconds": seconds, "steps": moves * BATCHES, "taken": taken}


def _by_the_heat_bath(spec, n, edges, seed) -> dict:
    began = time.process_time()
    done = heat_bath.run(spec, n, edges, seed, burn=SETTLED["time_first"], span=SETTLED["time"], batches=BATCHES, most=SETTLED["events"])
    seconds, begun = time.process_time() - began, E.configuration_energy(spec, n, edges)
    means = done["means"]
    if not len(means):
        return {"mean": None, "error": None, "seconds": seconds, "steps": done["events"], "taken": done["events"]}
    return {**_read(np.column_stack([means[:, 0], means[:, 1], means[:, 4] + begun])), "seconds": seconds, "steps": done["events"], "taken": done["events"]}


def apart(one: dict, other: dict) -> float:
    found = []
    for a, b, error_a, error_b in zip(one["mean"], other["mean"], one["error"], other["error"], strict=True):
        error, gap = math.hypot(error_a, error_b), abs(a - b)
        found.append(gap / error if error > 0 else (0.0 if gap <= 1e-9 * max(1.0, abs(a)) else math.inf))
    return max(found)


def both(one: dict, other: dict) -> dict:
    return {"mean": [(a + b) / 2 for a, b in zip(one["mean"], other["mean"], strict=True)],
            "error": [math.hypot(a, b) / 2 for a, b in zip(one["error"], other["error"], strict=True)]}


def settled(spec: dict, n: int, seed: int, engines) -> dict:
    from graph_scale_dynamics.measurements import starts
    begun = [[], [(int(u), int(v)) for u, v in starts.named("square").edges(n)]]
    by_engine = {name: [_by_the_engine(runner_of(name), spec, n, edges, seed) for edges in begun] for name in engines}
    known, bath = by_engine[engines[0]], [_by_the_heat_bath(spec, n, edges, seed) for edges in begun]
    row = {"terms": [term["op"] for term in spec["terms"]], "nodes": n, "engine": known, "heat_bath": bath,
           "seconds": {name: sum(run["seconds"] for run in runs) for name, runs in by_engine.items()},
           "engines_alike": all([run["mean"] for run in runs] == [run["mean"] for run in known] for runs in by_engine.values())}
    if any(run["mean"] is None for run in bath) or apart(*known) > APART or apart(*bath) > APART:
        return {**row, "word": "not settled"}
    pooled = both(*known), both(*bath)
    if not any(pooled[0]["error"]) and not any(pooled[1]["error"]):
        return {**row, "word": "one graph" if apart(*pooled) == 0 else "apart"}
    cost = sum(run["seconds"] for run in bath) * pooled[1]["error"][0] ** 2
    row["times_the_engine_s_cost"] = {name: cost / (seconds * pooled[0]["error"][0] ** 2) for name, seconds in row["seconds"].items()
                                      if pooled[0]["error"][0] > 0 and cost > 0}
    return {**row, "word": "alike" if apart(*pooled) <= APART else "apart", "errors_apart": apart(*pooled)}


def at_rest(spec: dict, n: int, seed: int, engines) -> dict:
    row = {"terms": [term["op"] for term in spec["terms"]], "nodes": n, "seconds": {}}
    first = chain(runner_of(engines[0]), spec, n, [], random.Random(seed), AT_REST["sweeps"] * n, cap=CAP)
    if first["capped"]:
        return {**row, "word": "fills"}
    if not first["edges"] and not first["taken"]:
        return {**row, "word": "never moves"}
    for name in engines:
        again = chain(runner_of(name), spec, n, [], random.Random(seed), first["last_fall"] + 1, cap=CAP)
        row["seconds"][name] = again["seconds"]
    whole = heat_bath.run(spec, n, [], seed, span=heat_bath.FOREVER, batches=1, most=AT_REST["events_a_node"] * n)
    began = time.process_time()
    again = heat_bath.run(spec, n, [], seed, span=heat_bath.FOREVER, batches=1, most=whole["last_fall"])
    row["seconds"]["heat_bath"] = time.process_time() - began
    return {**row, "word": "rests", "moves": first["last_fall"] + 1, "events": again["events"], "known_to_rest": whole["rate_left"] == 0,
            "mean_degree": [2 * len(first["edges"]) / n, 2 * len(whole["edges"]) / n],
            "energy_a_node": [E.configuration_energy(spec, n, ended["edges"]) / n for ended in (first, whole)]}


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
