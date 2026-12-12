#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _archive(args):
    from graph_scale_dynamics.artifact_store import graph_archive as A
    root = Path(args.root)
    if not root.is_dir():
        raise ValueError(f"no graph archive at {root}")
    return A.GraphArchive(root)


def _chosen(args, archive):
    from graph_scale_dynamics.operations import graph_keep as G
    certified = True if args.certified else None
    return G.chosen(archive, laws=args.law, sizes=args.n, starts=args.start, certified=certified, why=args.why)


def held(args) -> int:
    print(json.dumps(_archive(args).held(), sort_keys=True))
    return 0


def listed(args) -> int:
    archive = _archive(args)
    seen = set()
    for entry, _ in _chosen(args, archive):
        if entry["name"] in seen:
            continue
        seen.add(entry["name"])
        starts = ",".join(chain["start"] for chain in entry.get("chains") or [])
        print(f"{entry['name'][:16]}  law {entry['law'][:12]}  N={int(entry['n']):,}  seed {entry['seed']}  "
              f"{'certified' if entry.get('certified') else 'not certified'}  {entry.get('why')}  "
              f"{entry.get('source')}  {entry.get('kept_utc')}  [{starts}]")
    print(f"{len(seen)} entries")
    return 0


def checked(args) -> int:
    problems = _archive(args).check()
    for problem in problems:
        print(problem)
    print("every graph reads back to its name and every entry is whole" if not problems
          else f"{len(problems)} problems")
    return 0 if not problems else 1


def replayed(args) -> int:
    from graph_scale_dynamics.operations import graph_keep as G
    archive = _archive(args)
    entries = {entry["name"]: entry for entry, _ in _chosen(args, archive)}
    if args.name:
        entries = {name: entry for name, entry in entries.items() if name.startswith(args.name)}
    failed = 0
    for entry in entries.values():
        for engine in args.engine or ["python", "rust"]:
            found = G.replay(archive, entry, engine)
            if found.get("outside") or found.get("refused"):
                said = f"not run: {found.get('outside') or found.get('refused')}"
            else:
                said = (f"the same bytes, {found['chains']} starts" if found["same"]
                        else f"apart at {', '.join(found['apart'])}")
                failed += int(not found["same"])
            print(f"{entry['name'][:16]}  law {entry['law'][:12]}  N={int(entry['n']):,}  seed {entry['seed']}  "
                  f"{engine}: {said}" + (f" ({found['seconds']:.1f} s)" if found.get("seconds") is not None else ""))
    return 0 if not failed else 1


def read(args) -> int:
    from graph_scale_dynamics.observability import measurement_register as R
    from graph_scale_dynamics.operations import graph_keep as G
    register = {entry["name"]: entry for entry in R.load()["entries"]}
    if args.entry not in register:
        raise ValueError(f"no register entry named {args.entry!r}; those read on one graph: "
                         f"{', '.join(sorted(R.readers(R.load())))}")
    archive = _archive(args)
    rows = G.read(archive, register[args.entry], _chosen(args, archive))
    text = "".join(json.dumps(row, sort_keys=True, default=str) + "\n" for row in rows)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"{len(rows)} graphs read by {args.entry!r}: {args.out}")
    else:
        sys.stdout.write(text)
    return 0


def filled(args) -> int:
    from graph_scale_dynamics.artifact_store import graph_archive as A
    from graph_scale_dynamics.operations import graph_keep as G
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    archive = A.GraphArchive(Path(args.root))
    found = G.fill(archive, spec, args.engine, sizes=args.n or None)
    for result in found["results"]:
        if result.get("apart"):
            print(f"  law {result['law'][:12]} N={result['n']:,} seed {result['seed']}: not to the bit, not kept: "
                  f"{result['apart'][:3]}")
    print(f"{found['runs']} runs on {args.engine}: {found['kept']} kept, {found['apart']} not to the bit, "
          f"{found['outside']} outside the engine")
    return 0 if not found["apart"] else 1


def exported(args) -> int:
    from graph_scale_dynamics.operations import graph_keep as G
    archive = _archive(args)
    found = G.export(archive, _chosen(args, archive), Path(args.out))
    print(f"{found['entries']} entries, {found['graphs']} graphs, {found['bytes']:,} bytes: {found['path']}")
    return 0 if found["entries"] else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/graph_archive.py", description="see docs/TOOLS.md")
    parser.add_argument("--root", default="var/graphs", help="the archive's folder (default var/graphs)")
    sub = parser.add_subparsers(dest="command", required=True)

    def chooses(made):
        made.add_argument("--law", action="append", help="a law by its fingerprint or its start; repeat for more")
        made.add_argument("--n", type=int, action="append", help="only this size; repeat for more")
        made.add_argument("--start", action="append", help="only this start (empty, given, square, ...)")
        made.add_argument("--why", help="only entries kept for this reason")
        made.add_argument("--certified", action="store_true", help="only the seeds certified")
        return made

    sub.add_parser("held", help="how many entries and graphs the archive holds, and their bytes")
    chooses(sub.add_parser("list", help="one line an entry: its law, size, seed, verdict and starts"))
    sub.add_parser("check", help="read every graph back to its name and every entry's parts")
    made = chooses(sub.add_parser("replay", help="run each entry again on each engine named and compare every "
                                                 "start's final graph with the archived one, byte for byte"))
    made.add_argument("--name", help="only the entry whose name starts so")
    made.add_argument("--engine", action="append", help="python, rust, c or asm; repeat (default python and rust)")
    made = chooses(sub.add_parser("read", help="run a register entry's reader of one graph over the archived graphs"))
    made.add_argument("entry", help="the register entry's name, as docs/MEASUREMENT_REGISTER.md gives it")
    made.add_argument("--out", help="write the rows here (ndjson) rather than to the screen")
    made = sub.add_parser("fill", help="run again the runs of a zone benchmark's spec (tools/zone_benchmark.py "
                                       "spec), and keep the final graphs of those that reproduce the dex to the bit")
    made.add_argument("spec")
    made.add_argument("--engine", default="rust")
    made.add_argument("--n", type=int, action="append")
    made = chooses(sub.add_parser("export", help="the chosen entries whole, as a tar that unpacks to an archive"))
    made.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        return {"held": held, "list": listed, "check": checked, "replay": replayed, "read": read, "fill": filled,
                "export": exported}[args.command](args)
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
