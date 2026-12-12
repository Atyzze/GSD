#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _overview(args) -> dict:
    from graph_scale_dynamics.artifact_store import central_store as CS
    from graph_scale_dynamics.observability import central_held as CH
    from graph_scale_dynamics.research import own_space_screen as S
    _, document = S.classed(args.dex)
    store = CS.CentralStore(Path(args.store)) if args.store else None
    return CH.of_dex(document, store=store, carried=CH.carried_by(document),
                     carried_rows=(document.get("central") or {}).get("readings"))


def shown(args) -> int:
    found = _overview(args)
    for need in found["requirements"]:
        counts = found["counts"][need["name"]]
        print(f"{need['name']} ({need['version']}; N {', '.join(f'{n:,}' for n in need['sizes'])}; "
              f"{need['seeds']} seeds): " + ", ".join(f"{counts[word]} {word}" for word in counts))
        for row in found["laws"]:
            cell = row["held"][need["name"]]
            print(f"  {str(row.get('class')):>6} {row['law'][:12]}: {cell['status']:<8} "
                  + " ".join(f"{int(n):,} {size['status']}" for n, size in cell["sizes"].items()))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    return 0


def listed(args) -> int:
    from graph_scale_dynamics.observability import central_held as CH
    found = CH.owed(_overview(args))
    for one in found:
        print(f"{one['requirement']}: {one['law'][:12]} ({one['class']}) N={one['n']:,}, {one['seeds']} seeds"
              + (f", outdated {one['outdated']}" if one["outdated"] else ""))
    print(f"{len(found)} owed")
    return 0


def kept(args) -> int:
    from graph_scale_dynamics.artifact_store import central_store as CS
    from graph_scale_dynamics.artifact_store import graph_archive as A
    from graph_scale_dynamics.observability import central_held as CH
    from graph_scale_dynamics.research import own_space_healing as H
    need = next((one for one in CH.required() if one["name"] == args.requirement), None)
    if need is None:
        raise ValueError(f"the register asks nothing of the central laws named {args.requirement!r}")
    records = [json.loads(line) for path in args.records for line in Path(path).read_text(encoding="utf-8").splitlines()
               if line.strip()]
    chains = {(e["law"], int(e["n"]), int(e["seed"])): len(e.get("chains") or [])
              for e in A.GraphArchive(Path(args.root)).entries()}
    groups: dict[tuple, list[dict]] = {}
    for record in records:
        if not record.get("left") and (record.get("contract") != H.CONTRACT or record.get("probes_at") != H.LONG):
            raise ValueError(f"{record['law'][:12]} seed {record['seed']} {record['start']} was not read by the "
                             f"version in force, {need['version']}")
        groups.setdefault((record["law"], int(record["n"]), int(record["seed"])), []).append(record)
    store = CS.CentralStore(Path(args.store))
    new = whole = 0
    for (law, n, seed), held in sorted(groups.items()):
        if len({r["start"] for r in held}) != chains.get((law, n, seed)):
            continue
        whole += 1
        new += int(store.put(need["name"], need["version"], law, n, seed, sorted(held, key=lambda r: r["start"]),
                             source=args.source, engine=next((r.get("engine") for r in held if r.get("engine")), None)))
    print(f"{whole} seeds whole of {len(groups)}, {new} new in {args.store}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/central_laws.py", description="see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, said in (("show", "what each class's central law holds of what the register asks"),
                       ("owed", "what is missing or outdated, smallest size first")):
        made = sub.add_parser(name, help=said)
        made.add_argument("dex")
        made.add_argument("--store", help="a folder's store of central readings (beside its blobs: central/)")
        if name == "show":
            made.add_argument("--json")
    made = sub.add_parser("keep", help="put the own-space screen's records into a store, a seed when it is whole")
    made.add_argument("records", nargs="+")
    made.add_argument("--store", required=True)
    made.add_argument("--root", required=True, help="the graph archive the screen read")
    made.add_argument("--requirement", default="healing of the law's own space")
    made.add_argument("--source", default="tools/own_space_screen.py run")
    args = parser.parse_args(argv)
    try:
        return {"show": shown, "owed": listed, "keep": kept}[args.command](args)
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
