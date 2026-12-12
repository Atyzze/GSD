#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def planned(args) -> int:
    from graph_scale_dynamics.research import own_space_screen as S
    part, document = S.classed(args.dex)
    chosen = S.centres(document)
    if args.law:
        chosen = [centre for centre in chosen if any(centre["law"].startswith(law) for law in args.law)]
    found = S.plan(part, chosen, n=args.n, seeds=args.seeds)
    Path(args.out).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(f"{len(chosen)} central laws, {len(found['jobs'])} runs at N={args.n:,}: {args.out}")
    return 0


def _done(path: Path) -> set[tuple]:
    if not path.is_file():
        return set()
    out = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            out.add((row["law"], int(row["n"]), int(row["seed"]), row["start"]))
    return out


def ran(args) -> int:
    from graph_scale_dynamics.artifact_store import graph_archive as A
    from graph_scale_dynamics.research import own_space_screen as S
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    part, _ = S.classed(args.dex)
    archive = A.GraphArchive(Path(args.root))
    laws = set(plan["own_space_screen"]["laws"])
    n = int(plan["own_space_screen"]["n"])
    wanted = {(job["law"], int(job["seed"])) for job in plan["jobs"]}
    entries = sorted((entry for entry in archive.entries()
                      if entry["law"] in laws and int(entry["n"]) == n and (entry["law"], int(entry["seed"])) in wanted),
                     key=lambda entry: (plan["own_space_screen"]["laws"].index(entry["law"]), int(entry["seed"])))
    if args.from_law:
        later = set(plan["own_space_screen"]["laws"][int(args.from_law):])
        entries = [entry for entry in entries if entry["law"] in later]
    out = Path(args.out)
    done = _done(out).union(*(_done(Path(path)) for path in args.also_done or []))
    count = 0
    with out.open("a", encoding="utf-8") as handle:
        for record in S.run(archive, entries, S.moved(part, laws), args.engine, done=done):
            handle.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")
            handle.flush()
            count += 1
            if not record.get("left"):
                print(f"{record['law'][:12]} seed {record['seed']} {record['start']}: {record['wall']:.0f} s", flush=True)
    print(f"{count} starts recorded, {len(done)} were already: {out}")
    return 0


def read(args) -> int:
    from graph_scale_dynamics.research import own_space_screen as S
    _, document = S.classed(args.dex)
    records = [json.loads(line) for path in args.records for line in Path(path).read_text(encoding="utf-8").splitlines()
               if line.strip()]
    words = S.words_of(records)
    not_kept = []
    if args.plan:
        from graph_scale_dynamics.artifact_store import graph_archive as A
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
        n = int(plan["own_space_screen"]["n"])
        kept = {(entry["law"], int(entry["seed"])) for entry in A.GraphArchive(Path(args.root)).entries()
                if int(entry["n"]) == n}
        not_kept = sorted({(job["law"], int(job["seed"])) for job in plan["jobs"]} - kept)
    found = {"contract": S.CONTRACT, "said": S.SAID, "records": len(records),
             "not_kept": [{"law": law, "seed": seed, "why": S.NOT_KEPT} for law, seed in not_kept],
             "left": sorted({(r["law"][:12], r["seed"], r["start"], r["left"]) for r in records if r.get("left")}),
             "words": words, "classes": S.shares(words, S.centres(document))}
    for row in found["classes"]:
        if row["cells"]:
            print(f"{row['class']:>8} {row['law'][:12]}: {row['cells']} cells, "
                  + ", ".join(f"{word} {share:.0%}" for word, share in sorted(row["shares"].items())))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/own_space_screen.py", description="see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    made = sub.add_parser("plan", help="each class's central law and its first seeds at one size, as a zone "
                                       "benchmark's spec that tools/graph_archive.py fill keeps")
    made.add_argument("dex")
    made.add_argument("--n", type=int, default=1024)
    made.add_argument("--seeds", type=int, default=3)
    made.add_argument("--law", action="append")
    made.add_argument("--out", required=True)
    made = sub.add_parser("run", help="heal every start the archive keeps of the plan's runs; appends, so it resumes")
    made.add_argument("dex")
    made.add_argument("--plan", required=True)
    made.add_argument("--root", default="var/graphs")
    made.add_argument("--engine", default="rust")
    made.add_argument("--out", required=True)
    made.add_argument("--from-law", type=int, help="begin at this law of the plan's list, so a second process shares the work")
    made.add_argument("--also-done", action="append", help="another record file whose starts are done")
    made = sub.add_parser("read", help="the words per law, start and damage, and per class as shares")
    made.add_argument("dex")
    made.add_argument("records", nargs="+")
    made.add_argument("--json")
    made.add_argument("--plan", help="the plan, to name its runs the archive does not keep")
    made.add_argument("--root", default="var/graphs")
    args = parser.parse_args(argv)
    try:
        return {"plan": planned, "run": ran, "read": read}[args.command](args)
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
