#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import class_limits as CL  # noqa: E402
from graph_scale_dynamics.research import frozen_paper as FP  # noqa: E402
from graph_scale_dynamics.research import knots  # noqa: E402

CONTRACT = "gsd-knots-test-1"
CRITERION = ROOT / "graph_scale_dynamics/resources/readings/knots_criterion.json"


def drawn(criterion: dict) -> list[dict]:
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.services.proposer import blind
    from tools.known_runs import campaign
    spec, rng, left, out, seen = campaign(), random.Random(int(criterion["search_seed"])), dict(criterion["laws"]), [], 0
    while any(left.values()):
        law = blind.blind_law(rng, spec["operator_whitelist"], spec["search_policy"]["grid"], complexity_budget=int(spec["complexity_budget"]))
        seen += 1
        if not FP.zero_temperature(law) or CL.end_told(law) != CL.EMPTIES:
            continue
        found = knots.smallest(law)
        sort = knots.NONE if found is None else str(found["size"])
        if left[sort]:
            left[sort] -= 1
            out.append({"law": fingerprint(law), "spec": law, "sort": sort, "knot": None if found is None else found["knot"], "drawn": seen})
    return out


def ran(asked: tuple[dict, dict]) -> dict:
    from graph_scale_dynamics.research import limit_sweep as LS
    from graph_scale_dynamics.services.worker.engine_registry import resolve_engine
    one, criterion = asked
    word = LS.OnEngine(one["law"], resolve_engine(None)[1], int(criterion["n"]), int(criterion["sweeps"]))
    table = {name: CL.rows_of(one["spec"], name) for name in CL.starts()}
    lock = CL.locked(CL.weights(one["spec"]), table)
    ends = {start: word(one["spec"], start, int(criterion["seed"])) for start in criterion["starts"] if start not in lock}
    return {**{key: one[key] for key in ("law", "sort", "knot", "drawn")}, "terms": sorted(term["op"] for term in one["spec"]["terms"]), "locality": float(one["spec"]["dynamics"].get("locality") or 0.0), "ends": ends}


def judged(rows: list[dict], criterion: dict) -> dict:
    count = {sort: collections.Counter(word for row in rows if row["sort"] == sort for word in row["ends"].values()) for sort in (knots.NONE, knots.SMALL, knots.LARGER)}
    of = {sort: sum(words.values()) for sort, words in count.items()}
    holds = {sort: of[sort] - count[sort][CL.EMPTIES] for sort in count}
    share = {sort: holds[sort] / of[sort] if of[sort] else None for sort in count}
    bars = criterion["bars"]
    by_knot: dict[str, list[int]] = {}
    for row in rows:
        cell = by_knot.setdefault(str(row["knot"]), [0, 0])
        cell[0] += sum(word != CL.EMPTIES for word in row["ends"].values())
        cell[1] += len(row["ends"])
    verdicts = {"none_empties": 1.0 - share[knots.NONE] >= bars["none_empties"], "small_holds": share[knots.SMALL] >= bars["small_holds"], "larger_holds_at_most": share[knots.LARGER] <= bars["larger_holds_at_most"]}
    return {"contract": CONTRACT, "criterion": CRITERION.name, "laws": {sort: sum(row["sort"] == sort for row in rows) for sort in count}, "starts": of, "holds": holds, "words": {sort: dict(words) for sort, words in count.items()},
            "verdicts": verdicts, "holds_all": all(verdicts.values()), "by_knot": dict(sorted(by_knot.items(), key=lambda one: -one[1][1])),
            "not_emptied": [{key: row[key] for key in ("law", "terms", "locality", "ends")} for row in rows if row["sort"] == knots.NONE and any(word != CL.EMPTIES for word in row["ends"].values())]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/knots_test.py: see docs/TOOLS.md")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    criterion = json.loads(CRITERION.read_text(encoding="utf-8"))
    laws = drawn(criterion)
    with ProcessPoolExecutor(args.workers) as pool:
        rows = list(pool.map(ran, [(one, criterion) for one in laws]))
    found = judged(rows, criterion)
    print(json.dumps(found, indent=1))
    if args.json:
        args.json.write_text(json.dumps(dict(found, rows=rows), indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
