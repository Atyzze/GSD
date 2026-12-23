#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import functools
import hashlib
import json
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from graph_scale_dynamics.dsl.dsl import fingerprint, normalize  # noqa: E402
from graph_scale_dynamics.research import degree_prediction as P  # noqa: E402
from graph_scale_dynamics.research.run_range import zero_temperature  # noqa: E402
from tools import known_runs as T  # noqa: E402

CONTRACT = "gsd-rule-check-1"
CRITERION = "graph_scale_dynamics/resources/readings/rule_check_criterion.json"
CAP = 32.0
EMPTY, AT_CAP, BETWEEN = "empty", "at the cap", "between"
KEPT, SIGN = "kept", "forced_sign"
DENSER_THAN = 16.0
NEARLY = 0.05
AT_REST = ("completed", "frozen")
MOVED_ON = 0.25


def drawn(search_seed: int, rule: str, zero: bool, count: int, *, terms_of=None) -> list[dict]:
    from graph_scale_dynamics.services.proposer import blind as B
    spec, rng, out = T.campaign(), random.Random(search_seed), []
    whitelist = [op for op in spec["operator_whitelist"] if terms_of is None or op in terms_of]
    grid = dict(B.DEFAULT_GRID, **spec["search_policy"]["grid"])
    while len(out) < count:
        terms = [B._draw_term(rng, rng.choice(whitelist), grid) for _ in range(rng.choice(grid["term_counts"]))]
        flipped = False
        for term in terms:
            if term["op"] in B._POSITIVE_ONLY_OPS and rng.random() < 0.5 and rule in (SIGN, "any"):
                term["coeff"]["c0"], flipped = -term["coeff"]["c0"], True
        law = {"dsl_version": 1, "init": "empty", "terms": terms,
               "dynamics": {"kind": "equilibrium", "beta": float(B.draw_value(rng, grid["betas"])),
                            "move_mix": dict(grid["move_mix"]), "sweeps": int(grid["base_sweeps"])}}
        law["dynamics"].update(B.draw_dynamics(rng, grid))
        problem = B.validity_problem(law, complexity_budget=int(spec["complexity_budget"]), sampler=B.SAMPLER_631)
        named = SIGN if flipped and problem is None else problem or KEPT
        if zero_temperature(law) is not zero or named in ("duplicate_term", "coefficient_bound") or rule not in ("any", named):
            continue
        law["dynamics"]["sweeps"] = B._sweeps(law)
        out.append(dict(normalize(law), refused_by=named))
    return out


def bare(law: dict) -> dict:
    return {key: value for key, value in law.items() if key != "refused_by"}


def run(law: dict, n: int, start: str, sweeps: int, *, seed: int = 21, cap: float = CAP) -> dict:
    from graph_scale_dynamics.scaleflow import engine_door
    law = bare(law)
    stream = fingerprint(law)
    given = {"given_start": None, "more_given": [], "only": "empty"} if start == "empty" else T.start_of(n, seed, start, stream)
    envelope = engine_door.simulate_of("rust")(law, n, seed, **given, target_sweeps=sweeps, identity_fingerprint=stream,
                                               mean_degree_cap=cap, record_points=T.RECORD_POINTS)
    chain = envelope["sampling_checkpoint"]["chains"][0]
    edges = len(chain["edge_list"])
    end = EMPTY if 2.0 * edges / n < NEARLY else AT_CAP if envelope["termination"]["reason"] != "completed" else BETWEEN
    return {"end": end, "degree": round(2.0 * edges / n, 4), "moves": int(sum(chain["accepted"].values())),
            "graph": T.end_of(envelope, counts=False)}


def alike(one: dict, two: dict) -> bool:
    return one["end"] == two["end"] and (one["end"] != BETWEEN or
                                         abs(one["degree"] - two["degree"]) <= 0.1 * max(one["degree"], two["degree"]))


def one_hill(law: dict, n: int) -> bool:
    energy = P.node_energy(bare(law), np.arange(0, int(CAP) + 2), n)
    bends_up = bool(np.all(np.diff(energy, 2) >= -1e-9 * np.abs(energy).max()))
    if zero_temperature(law) or not bends_up:
        return bends_up
    from scipy.special import gammaln, logsumexp
    degrees, means = np.arange(0, int(CAP) + 2, dtype=float), np.linspace(0.02, CAP, 400)
    weights = -float(law["dynamics"]["beta"]) * energy - gammaln(degrees + 1.0)
    free = logsumexp(weights[None, :] + 0.5 * np.log(n * means)[:, None] * degrees[None, :], axis=1) - means / 2.0
    slope = np.sign(np.diff(free))
    return int(np.count_nonzero(np.diff(slope[slope != 0]))) <= 1


def of_known(law: dict, cell: dict) -> dict:
    n, found = int(cell["n"]), P.predicted_mean_degree(bare(law), int(cell["n"]), CAP)
    told = {"degree": found["mean_degree"], "cap": bool(found["too_dense"]), "one_hill": one_hill(law, n)}
    sparse = told["cap"] or told["degree"] <= DENSER_THAN
    if not (told["one_hill"] and sparse):
        return {"told": told, "judged": False}
    ends = {start: run(law, n, start, int(cell["sweeps"])) for start in cell["starts"]}
    room = max(0.15, 0.03 * told["degree"])
    right = {start: end["degree"] >= CAP - 1.0 if told["cap"] else abs(end["degree"] - told["degree"]) <= room
             for start, end in ends.items()}
    return {"told": told, "judged": True, "ends": ends, "right": right}


def of_refused(law: dict, cell: dict) -> dict:
    small, large = cell["sizes"]
    out = {}
    for start in cell["starts"]:
        runs = [run(law, small, start, cell["sweeps"]), run(law, small, start, cell["longer"]), run(law, large, start, cell["sweeps"])]
        out[start] = {"ends": [one["end"] for one in runs], "degrees": [one["degree"] for one in runs],
                      "holds": runs[0]["end"] == BETWEEN and alike(runs[0], runs[1]) and alike(runs[1], runs[2])}
    return {"starts": out, "holds": any(one["holds"] for one in out.values())}


def of_paper(law: dict, cell: dict) -> dict:
    out = {}
    for n in cell["sizes"]:
        found = P.predicted_mean_degree(bare(law), int(n), CAP)
        out[str(n)] = AT_CAP if found["too_dense"] else EMPTY if found["mean_degree"] < NEARLY else BETWEEN
    return {"told": out}


def of_rest(law: dict, cell: dict) -> dict:
    n, out = int(cell["n"]), {}
    for start in cell["starts"]:
        stream = fingerprint(bare(law))
        ended = T.ended_as_the_fleet_ends(bare(law), n, 21, start, stream)
        if ended["reason"] not in AT_REST:
            out[start] = {"reason": ended["reason"]}
            continue
        then, later = (run(law, n, start, int(ended["sweeps"]) * times) for times in (1, int(cell["times"])))
        out[start] = {"reason": ended["reason"], "sweeps": ended["sweeps"], "alike": abs(then["degree"] - later["degree"]) <= max(MOVED_ON, 0.1 * then["degree"]),
                      "same_run": then["graph"] == ended["graph"], "degrees": [then["degree"], later["degree"]]}
    return {"starts": out}


def of_cap(law: dict, cell: dict) -> dict:
    n, out = int(cell["n"]), {}
    for start in cell["starts"]:
        if run(law, n, start, int(cell["sweeps"]))["end"] != AT_CAP:
            continue
        runs = [run(law, n, start, int(sweeps), cap=float(cell["cap"])) for sweeps in (cell["sweeps"], cell["longer"])]
        out[start] = {"degrees": [one["degree"] for one in runs], "ends": [one["end"] for one in runs],
                      "rests_below": runs[0]["end"] == BETWEEN and alike(*runs), "comes_back": runs[1]["degree"] < CAP - 1.0}
    return {"starts": out}


def of_proof(law: dict, cell: dict) -> dict:
    from graph_scale_dynamics.research import frozen_paper
    out = {}
    for start in cell["starts"]:
        told = frozen_paper.untouched(bare(law), start, int(cell["n"]))
        if told or (told is not None and int(fingerprint(bare(law))[:8], 16) % int(cell["one_in"]) == 0):
            out[start] = {"told": bool(told), "moves": run(law, int(cell["n"]), start, int(cell["sweeps"]))["moves"]}
    return {"starts": out}


def of_facts(law: dict, cell: dict) -> dict:
    out = {}
    for start in cell["starts"]:
        ends = [run(law, int(n), start, int(cell["sweeps"])) for n in cell["sizes"]]
        out[start] = {"ends": [one["end"] for one in ends], "degrees": [one["degree"] for one in ends]}
    return {"starts": out}


KINDS = {"known": of_known, "refused": of_refused, "paper": of_paper, "rest": of_rest, "cap": of_cap, "proof": of_proof,
         "facts": of_facts}


def share(part: int, whole: int) -> dict:
    from scipy.stats import beta
    if not whole:
        return {"of": 0}
    low = 0.0 if part == 0 else float(beta.ppf(0.025, part, whole - part + 1))
    high = 1.0 if part == whole else float(beta.ppf(0.975, part + 1, whole - part))
    return {"count": part, "of": whole, "share": round(part / whole, 4), "low": round(low, 4), "high": round(high, 4)}


def read_known(rows: list[dict]) -> dict:
    judged = [row for row in rows if row["judged"]]
    runs = [right for row in judged for right in row["right"].values()]
    lost = [row for row in judged if row["refused_by"] != KEPT and not row["told"]["cap"] and row["told"]["degree"] >= NEARLY]
    return {"laws": len(rows), "judged": len(judged), "runs_wrong": share(len(runs) - sum(runs), len(runs)),
            "wrong": [row["law"] for row in judged if not all(row["right"].values())],
            "end_between_and_refused": dict(Counter(row["refused_by"] for row in lost)),
            "end_between_and_kept": sum(row["refused_by"] == KEPT and not row["told"]["cap"] and row["told"]["degree"] >= NEARLY
                                        for row in judged)}


def read_refused(rows: list[dict]) -> dict:
    return {"holds": share(sum(row["holds"] for row in rows), len(rows))}


def read_paper(rows: list[dict]) -> dict:
    return {n: share(sum(row["told"][n] == BETWEEN for row in rows), len(rows)) for n in rows[0]["told"]}


def read_starts(rows: list[dict], asked, wrong) -> dict:
    found = [(row, start, one) for row in rows for start, one in row["starts"].items() if asked(one)]
    bad = [(row, start) for row, start, one in found if wrong(one)]
    return dict(share(len(bad), len(found)), which=[{"start": start, "law": row["law"]} for row, start in bad][:12])


READ = {"known": read_known, "refused": read_refused, "paper": read_paper,
        "rest": lambda rows: {"moved_on": read_starts(rows, lambda one: "alike" in one, lambda one: not one["alike"]),
                              "reasons": dict(Counter(one["reason"] for row in rows for one in row["starts"].values()))},
        "cap": lambda rows: {"rests_below_the_higher_cap": read_starts(rows, lambda one: True, lambda one: one["rests_below"]),
                             "comes_back_under_the_cap": read_starts(rows, lambda one: True, lambda one: one["comes_back"])},
        "proof": lambda rows: {"said_untouched_and_moved": read_starts(rows, lambda one: one["told"], lambda one: one["moves"] > 0),
                               "said_it_can_move_and_never_did": read_starts(rows, lambda one: not one["told"],
                                                                             lambda one: one["moves"] == 0)},
        "facts": lambda rows: {word: read_starts(rows, lambda one, word=word: one["ends"][:3] == [word] * 3,
                                                 lambda one, word=word: one["ends"][3] != word) for word in (EMPTY, AT_CAP)}}


def laws_of(cell: dict) -> list[dict]:
    degree_only = P.DEGREE_OPS if cell["kind"] in ("known", "paper") else None
    return drawn(int(cell["search_seed"]), cell["rule"], bool(cell["zero_temperature"]), int(cell["laws"]), terms_of=degree_only)


def of_law(cell: dict, law: dict) -> dict:
    return dict(KINDS[cell["kind"]](copy.deepcopy(law), cell), refused_by=law["refused_by"], law={
        "terms": [[term["op"], term["params"].get("k"), term["coeff"]["c0"]] for term in law["terms"]],
        "beta": None if zero_temperature(law) else law["dynamics"]["beta"], "dynamics": {
            key: law["dynamics"].get(key) for key in ("locality", "move_mix")}})


def without_laws(cell: dict) -> dict:
    return {key: {k: v for k, v in one.items() if k != "which"} if isinstance(one, dict) else one
            for key, one in cell.items() if key != "wrong"}


def judged(criterion: dict, cells: dict[str, dict]) -> dict:
    bars, out = criterion["bars"], {}
    for cell in criterion["cells"]:
        if cell["name"] not in cells:
            continue
        found, name, kind = cells[cell["name"]], cell["name"], cell["kind"]
        if kind == "known":
            out[name] = "holds" if found["runs_wrong"]["share"] <= bars["known_wrong"] else "fails"
        elif kind in ("refused", "paper") and cell["rule"] != KEPT:
            held = found["holds"] if kind == "refused" else found[str(cell["sizes"][-1])]
            out[name] = ("the rule loses laws here" if held["low"] > bars["rule_loses"] else
                         "the rule holds here" if held["high"] < bars["rule_loses"] else "not settled")
        elif kind != "refused" and kind != "paper":
            for what, one in found.items():
                if isinstance(one, dict) and "of" in one and one["of"]:
                    out[f"{name}: {what}"] = ("wrong too often" if one["low"] > bars["assumed_wrong"] else
                                              "holds" if one["high"] < bars["assumed_wrong"] else "not settled")
    return out


def measure(path: Path, kept: Path, workers: int, *, done_only: bool = False) -> dict:
    raw = path.read_bytes()
    criterion = json.loads(raw)
    kept.mkdir(parents=True, exist_ok=True)
    cells = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for at, cell in enumerate(criterion["cells"]):
            held = kept / f"{at:02d}.json"
            if not held.is_file() and done_only:
                continue
            if not held.is_file():
                rows = list(pool.map(functools.partial(of_law, cell), laws_of(cell), chunksize=2))
                held.write_text(json.dumps(rows), encoding="utf-8")
            cells[cell["name"]] = READ[cell["kind"]](json.loads(held.read_text(encoding="utf-8")))
            cells[cell["name"]] = without_laws(cells[cell["name"]])
            print(cell["name"], json.dumps(cells[cell["name"]]), flush=True)
    return {"contract": CONTRACT, "criterion": path.name, "criterion_sha256": hashlib.sha256(raw).hexdigest(), "cells": cells,
            "not_run": [cell["name"] for cell in criterion["cells"] if cell["name"] not in cells], "judged": judged(criterion, cells)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/rule_check.py")
    parser.add_argument("--criterion", default=str(ROOT / CRITERION))
    parser.add_argument("--rows", required=True, help="a folder: every cell's rows with their laws, kept as each is done; a second call goes on from it")
    parser.add_argument("--json", required=True, help="the judged reading")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--done-only", action="store_true", help="judge the cells already in the folder and run no other")
    args = parser.parse_args(argv)
    found = measure(Path(args.criterion), Path(args.rows), args.workers, done_only=args.done_only)
    Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(found["judged"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
