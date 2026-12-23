#!/usr/bin/env python3
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import run_range as K  # noqa: E402

CONTRACT = "gsd-known-runs-1"
CRITERION = "graph_scale_dynamics/resources/readings/known_runs_criterion_2.json"
LAW_A_BLOCK = 50
RECORD_POINTS = 40


@functools.lru_cache(maxsize=None)
def campaign() -> dict:
    from graph_scale_dynamics.operations import campaign_control, study_design
    raw = (ROOT / "graph_scale_dynamics/resources/readings/study_196_design.json").read_bytes()
    design = dict(json.loads(raw), sha256=hashlib.sha256(raw).hexdigest(), path="study_196_design.json")
    left_out = set(design["terms_left_out"])
    spec = study_design.campaign_spec(design, campaign_control.shipped_spec(), design["campaigns"][0], 0)
    return dict(spec, operator_whitelist=[op for op in spec["operator_whitelist"] if op not in left_out])


def with_moves(law: dict, moves: dict) -> dict:
    dynamics = {key: value for key, value in law["dynamics"].items() if key not in ("locality", "local_move")}
    return dict(law, dynamics=dict(dynamics, **moves))


def laws_of(cell: dict) -> list[dict]:
    from graph_scale_dynamics.services.proposer import blind
    spec, rng, out = campaign(), random.Random(int(cell["search_seed"])), []
    while len(out) < int(cell["laws"]):
        law = blind.blind_law(rng, spec["operator_whitelist"], spec["search_policy"]["grid"],
                              complexity_budget=int(spec["complexity_budget"]))
        if K.zero_temperature(law) == bool(cell["zero_temperature"]):
            out.append(with_moves(law, cell["moves"]))
    return out


@functools.lru_cache(maxsize=None)
def policy_of(n: int, start: str, stream: str) -> dict:
    from graph_scale_dynamics.scheduling.job_creation import of_one_start, one_shot_policy
    return of_one_start(one_shot_policy(campaign(), n, stream, None), start)


@functools.lru_cache(maxsize=None)
def start_of(n: int, seed: int, start: str, stream: str) -> dict:
    from graph_scale_dynamics.scaleflow import one_shot
    policy = policy_of(n, start, stream)
    given = policy.get("given_start") if start == "given" else None
    more = [one for one in policy.get("more_given") or [] if one["name"] == start]
    return {"given_start": one_shot.given_start_of_the_chunk(given, None, n, seed),
            "more_given": one_shot.starts_of_the_chunk(more, None, n, seed), "only": start}


def end_of(envelope: dict, *, counts: bool = True) -> str:
    chain = envelope["sampling_checkpoint"]["chains"][0]
    edges = sorted(tuple(sorted(edge)) for edge in chain["edge_list"])
    moved = (chain["attempted"], chain["proposed"], chain["accepted"]) if counts else ()
    return hashlib.sha256(repr((edges, moved)).encode()).hexdigest()[:16]


def ended_as_the_fleet_ends(law: dict, n: int, seed: int, start: str, stream: str) -> dict:
    from graph_scale_dynamics.scaleflow import engine_door
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    simulate = engine_door.simulate_of("rust")

    def on_the_stream(spec, size, own_seed, **given):
        return simulate(spec, size, own_seed, **dict(given, identity_fingerprint=stream))

    envelope = run_one_shot(law, n, seed, one_shot=policy_of(n, start, stream), record_points=RECORD_POINTS,
                            simulate=on_the_stream)
    return {"graph": end_of(envelope, counts=False), "sweeps": int(envelope["cumulative_sweeps"]),
            "reason": envelope["rung_terminal"]["reason"]}


def of_a_start(cell: dict, start: str, stream: str, cap: float) -> dict:
    from graph_scale_dynamics.scaleflow import engine_door
    n, seed, sweeps = int(cell["n"]), int(cell["seed"]), int(cell["sweeps"])
    given = dict(start_of(n, seed, start, stream), target_sweeps=sweeps, identity_fingerprint=stream, mean_degree_cap=cap,
                 record_points=RECORD_POINTS)
    simulate = engine_door.simulate_of("rust")
    known, rows, fleet = [], [], {}
    for law in laws_of(cell):
        said = [one["range"].of(law, n) for one in known]
        told = [one for one, word in zip(known, said, strict=True) if word == K.SAME]
        end = end_of(simulate(law, n, seed, **given))
        same = [word for one, word in zip(known, said, strict=True) if one["end"] == end]
        row = {"told": bool(told), "right": all(one["end"] == end for one in told), "ran_before": bool(same),
               "tellable": any(word != K.UNCOUNTED for word in same),
               "unsure": not told and K.UNSURE in said}
        if told:
            first = told[0]
            if first["at"] not in fleet:
                fleet[first["at"]] = ended_as_the_fleet_ends(first["law"], n, seed, start, stream)
            own = ended_as_the_fleet_ends(law, n, seed, start, stream)
            row.update(fleet_graph=own["graph"] == fleet[first["at"]]["graph"], fleet_whole=own == fleet[first["at"]])
        else:
            began = time.perf_counter()
            envelope, found = K.watched(law, n, seed, **given)
            if end_of(envelope) != end:
                raise ValueError(f"the watched run of {law} from {start} is not the fleet engine's")
            known.append({"at": len(rows), "law": law, "end": end, "range": found})
            row.update(changes=len(found.changes), watched_seconds=round(time.perf_counter() - began, 3))
        rows.append(row)
    return {"cell": cell["name"], "start": start, "rows": rows}


def share(found: list) -> float | None:
    return round(sum(map(bool, found)) / len(found), 4) if found else None


def of_a_cell(cell: dict, starts: dict[str, list[dict]]) -> dict:
    each = list(zip(*starts.values(), strict=True))
    whole = [all(row["told"] for row in law) for law in each]
    rows = [row for law in each for row in law]
    told = [row for row in rows if row["told"]]
    return {"laws": len(each), "runs": len(rows), "told": len(told), "wrong": sum(not row["right"] for row in told),
            "ran_before": sum(row["ran_before"] for row in rows), "tellable": sum(row["tellable"] for row in rows),
            "tellable_and_not_told": sum(row["tellable"] and not row["told"] for row in rows),
            "unsure": sum(row["unsure"] for row in rows),
            "fleet_graph_differs": sum(not row["fleet_graph"] for row in told),
            "fleet_length_differs": sum(not row["fleet_whole"] for row in told),
            "whole_laws_told": share(whole), "runs_told": share([row["told"] for row in rows]),
            "by_block": [{"laws": f"{at + 1} to {min(at + LAW_A_BLOCK, len(each))}", "whole": share(whole[at:at + LAW_A_BLOCK]),
                          "runs": share([row["told"] for law in each[at:at + LAW_A_BLOCK] for row in law])}
                         for at in range(0, len(each), LAW_A_BLOCK)],
            "changes": {"middle": int(statistics.median(row["changes"] for row in rows if "changes" in row)),
                        "most": max(row["changes"] for row in rows if "changes" in row)},
            "by_start": {name: {"told": sum(row["told"] for row in found), "wrong": sum(row["told"] and not row["right"] for row in found)}
                         for name, found in starts.items()}}


def judged(criterion: dict, cells: dict[str, dict]) -> dict:
    bars, found = criterion["bars"], list(cells.values())
    seen, missed = (sum(cell[key] for cell in found) for key in ("tellable", "tellable_and_not_told"))
    at_rest = [cells[cell["name"]] for cell in criterion["cells"] if cell["zero_temperature"]]
    late = cells[bars["late_laws_told_whole"]["cell"]]["by_block"][-int(bars["late_laws_told_whole"]["blocks"]):]
    return {"no_wrong_call": sum(cell["wrong"] for cell in found) <= bars["wrong"],
            "at_zero_temperature_the_fleet_ends_on_the_same_graph":
                sum(cell["fleet_graph_differs"] for cell in at_rest) <= bars["fleet_graph_differs_at_zero_temperature"],
            "nearly_every_repeat_is_told": 1.0 - missed / max(1, seen) >= bars["repeats_told"],
            "many_late_laws_need_no_run":
                statistics.mean(block["whole"] for block in late) >= bars["late_laws_told_whole"]["share"]}


def measure(path: Path, out: Path, workers: int) -> dict:
    from graph_scale_dynamics.domain.campaign import start_names
    raw = path.read_bytes()
    criterion, names = json.loads(raw), list(start_names(campaign()))
    held = json.loads(out.read_text(encoding="utf-8")).get("starts", {}) if out.is_file() else {}
    asked = [(cell, name) for cell in criterion["cells"] for name in names if name not in held.get(cell["name"], {})]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        waiting = [pool.submit(of_a_start, cell, name, criterion["stream"], float(criterion["mean_degree_cap"])) for cell, name in asked]
        for done in as_completed(waiting):
            found = done.result()
            held.setdefault(found["cell"], {})[found["start"]] = found["rows"]
            out.write_text(json.dumps({"starts": held}), encoding="utf-8")
            print(f"{found['cell']}, from {found['start']}: {sum(row['told'] for row in found['rows'])} of "
                  f"{len(found['rows'])} told, {sum(row['told'] and not row['right'] for row in found['rows'])} wrong", flush=True)
    cells = {cell["name"]: of_a_cell(cell, {name: held[cell["name"]][name] for name in names}) for cell in criterion["cells"]}
    return {"contract": CONTRACT, "criterion": path.name, "criterion_sha256": hashlib.sha256(raw).hexdigest(),
            "cells": cells, "holds": judged(criterion, cells)}


def edges(law: dict, n: int, seed: int, start: str, sweeps: int) -> list[dict]:
    from graph_scale_dynamics.dsl.dsl import fingerprint
    stream = fingerprint(law)
    _envelope, found = K.watched(law, n, seed, **start_of(n, seed, start, stream), target_sweeps=sweeps,
                                 identity_fingerprint=stream, mean_degree_cap=32.0, record_points=RECORD_POINTS)
    return found.edges(law, n)


def ends_of(law: dict, n: int, seed: int, sweeps: int, stream: str) -> tuple[str, ...]:
    from graph_scale_dynamics.domain.campaign import start_names
    from graph_scale_dynamics.scaleflow import engine_door
    simulate = engine_door.simulate_of("rust")
    return tuple(end_of(simulate(law, n, seed, **start_of(n, seed, start, stream), target_sweeps=sweeps, identity_fingerprint=stream,
                                 mean_degree_cap=32.0, record_points=RECORD_POINTS)) for start in start_names(campaign()))


def condensed(laws: list[dict], n: int, seed: int, sweeps: int, moves: dict, workers: int) -> dict:
    asked = [with_moves(law, moves) for law in laws]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        ends = list(pool.map(functools.partial(ends_of, n=n, seed=seed, sweeps=sweeps, stream="condensed"), asked, chunksize=4))
    out = {}
    for name, zero in (("zero temperature", True), ("a finite temperature", False)):
        held = [end for law, end in zip(asked, ends, strict=True) if K.zero_temperature(law) is zero]
        groups = Counter(held)
        out[name] = {"laws": len(held), "different": len(groups), "share_a_run": sum(size for size in groups.values() if size > 1),
                     "largest": sorted(groups.values(), reverse=True)[:5]}
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/known_runs.py")
    parts = parser.add_subparsers(dest="part", required=True)
    whole = parts.add_parser("measure", help="draw blind laws, tell each from the runs before it, run it all the same, compare")
    whole.add_argument("--criterion", default=str(ROOT / CRITERION))
    whole.add_argument("--rows", required=True, help="every start's rows, kept as each is done; a second call goes on from it")
    whole.add_argument("--json", required=True, help="the judged reading")
    whole.add_argument("--workers", type=int, default=2)
    one = parts.add_parser("edges", help="between which values of each coupling a law's run stays the same run")
    one.add_argument("law", help="a file holding the law")
    one.add_argument("--n", type=int, default=64)
    one.add_argument("--seed", type=int, default=21)
    one.add_argument("--start", default="empty")
    one.add_argument("--sweeps", type=int, default=480)
    few = parts.add_parser("condense", help="how many different laws a list holds once all share their moves and random numbers")
    few.add_argument("--laws", required=True, help="a file of laws, {\"laws\": [{\"spec\": ...}]}: the project holds none of its own")
    few.add_argument("--n", type=int, default=256)
    few.add_argument("--seed", type=int, default=21)
    few.add_argument("--sweeps", type=int, default=240)
    few.add_argument("--workers", type=int, default=2)
    args = parser.parse_args(argv)
    if args.part == "condense":
        laws = [law["spec"] for law in json.loads(Path(args.laws).read_text(encoding="utf-8"))["laws"]]
        moves = {"move_mix": {"add": 0.35, "delete": 0.35, "swap": 0.3}}
        print(json.dumps(condensed(laws, args.n, args.seed, args.sweeps, moves, args.workers), indent=1))
        return 0
    if args.part == "edges":
        for row in edges(json.loads(Path(args.law).read_text(encoding="utf-8")), args.n, args.seed, args.start, args.sweeps):
            low, high = ("no edge" if row[end] is None else f"{row[end]:.6g}" for end in ("from", "to"))
            print(f"{row['op']} {row['params'] or ''} {row['coupling']:.6g}: the same run from {low} to {high}")
        return 0
    found = measure(Path(args.criterion), Path(args.rows), args.workers)
    Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(found["holds"], indent=1))
    return 0 if all(found["holds"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
