#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import certificate_audit as A  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402


def _key(row: dict) -> str:
    return (f"{row.get('window') or A.LAST_CHUNK}|{row.get('structure') or A.ABSOLUTE}|{row.get('drift') or A.LAG_ONE}|"
            f"{row['part']}|{row['law']}|{row['n']}|{row['seed']}|{row['cap']}")


def plan(laws: dict, window: str = A.LAST_CHUNK, structure: str = A.ABSOLUTE, drift: str = A.LAG_ONE) -> list[dict]:
    from graph_scale_dynamics.dsl import dsl
    criterion = json.loads(committed.path(A.CRITERION).read_text(encoding="utf-8"))["parts"]
    grid = criterion["K"]["grid"]
    rows = []
    for n in grid["n"]:
        for k in grid["mean_degree"]:
            law = A.er_law(A.er_c0(n, k))
            for seed in grid["seeds"]:
                rows.append({"part": "K", "law": dsl.fingerprint(law), "spec": law, "n": n, "seed": seed,
                             "cap": grid["cap"], "mean_degree": k, "window": window, "structure": structure,
                             "drift": drift})
    for part, regime in (("B", "equilibrium"), ("C", "zero_temperature")):
        for entry in laws["laws"][regime]:
            for cap in A.CAPS:
                for seed in (0, 1, 2):
                    rows.append({"part": part, "law": entry["law"], "spec": entry["spec"], "n": laws["n"],
                                 "seed": seed, "cap": cap, "code": entry.get("code"), "window": window,
                                 "structure": structure, "drift": drift})
    return rows


def _one(row: dict) -> dict:
    from graph_scale_dynamics.scaleflow import engine_door
    found = A.run_once(row["spec"], row["n"], row["seed"], row["cap"], A.spec_187(), engine_door.simulate_of("rust"),
                       window=row.get("window") or A.LAST_CHUNK, structure=row.get("structure") or A.ABSOLUTE,
                       drift=row.get("drift") or A.LAG_ONE)
    return dict({key: value for key, value in row.items() if key != "spec"}, **found)


def run(out: Path, jobs: int, parts: str, window: str, structure: str, drift: str) -> int:
    laws = json.loads(committed.path(A.LAWS).read_text(encoding="utf-8"))
    held = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {"contract": A.CONTRACT, "runs": []}
    done = {_key(row) for row in held["runs"]}
    todo = [row for row in plan(laws, window, structure, drift) if row["part"] in parts and _key(row) not in done]
    print(f"{len(todo)} runs to make, {len(done)} made", flush=True)
    with ProcessPoolExecutor(max_workers=max(1, int(jobs))) as pool:
        futures = [pool.submit(_one, row) for row in todo]
        for future in as_completed(futures):
            row = future.result()
            held["runs"].append(row)
            held["runs"].sort(key=_key)
            out.write_text(json.dumps(held, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            print(f"{row['window']} {row['structure']} {row['drift']} {row['part']} {row.get('code') or row['law'][:12]} N={row['n']} seed {row['seed']} x{row['cap']}: "
                  f"{row['reason']} at x{row['final_multiplier']}", flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/certificate_audit.py: see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    sample = sub.add_parser("sample", help="draw the 187 laws of parts B and C from a bundle")
    sample.add_argument("bundle")
    sample.add_argument("--n", type=int, default=256)
    sample.add_argument("--count", type=int, default=12)
    sample.add_argument("--write", action="store_true")
    runs = sub.add_parser("run", help="make the runs not yet in the file, two at a time")
    runs.add_argument("--out", required=True)
    runs.add_argument("--jobs", type=int, default=2)
    runs.add_argument("--parts", default="KBC")
    runs.add_argument("--window", default=A.LAST_CHUNK, choices=A.WINDOWS)
    runs.add_argument("--structure", default=A.ABSOLUTE, choices=A.STRUCTURES)
    runs.add_argument("--drift", default=A.LAG_ONE, choices=A.DRIFTS)
    judge = sub.add_parser("judge", help="read the runs against the criterion")
    judge.add_argument("runs")
    judge.add_argument("--json")
    judge.add_argument("--md")
    judge.add_argument("--compact", help="write the runs, each with its last two checks, to this file")
    args = parser.parse_args(argv)
    if args.command == "sample":
        found = A.sample_from_bundle(Path(args.bundle), n=args.n, count=args.count)
        if args.write:
            committed.path(A.LAWS).write_text(json.dumps(found, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({regime: [entry.get("code") or entry["law"][:12] for entry in rows]
                          for regime, rows in found["laws"].items()}))
        return 0
    if args.command == "run":
        return run(Path(args.out), args.jobs, args.parts, args.window, args.structure, args.drift)
    from graph_scale_dynamics.research import certificate_judged as J
    found = json.loads(Path(args.runs).read_text(encoding="utf-8"))
    if args.compact:
        Path(args.compact).write_text(json.dumps(J.compact(found), indent=1, sort_keys=True) + "\n", encoding="utf-8")
    judged = J.judged(found)
    if args.json:
        Path(args.json).write_text(json.dumps(judged, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    if args.md:
        Path(args.md).write_text(J.markdown(judged), encoding="utf-8")
    print(json.dumps(judged["verdicts"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
