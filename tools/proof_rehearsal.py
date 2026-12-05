#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import proof_rehearsal as P  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/proof_rehearsal.py: see docs/TOOLS.md")
    parser.add_argument("dex", help="dex 185, its folder or its .tar.zst")
    parser.add_argument("--laws", type=int, default=20)
    parser.add_argument("--law", action="append", default=[],
                        help="run these laws (a code's id or its first characters), in place of the rule's choice")
    parser.add_argument("--engine", default="rust")
    parser.add_argument("--study", help="only the laws whose runs this study made itself")
    parser.add_argument("--digits", type=int, help="a rung's floats the same to this many digits (none: every digit)")
    parser.add_argument("--criterion", default=P.CRITERION, help="the criterion in the tree's readings it is judged by")
    parser.add_argument("--name", default="proof_rehearsal_1_judged.json", help="the judged reading's name")
    parser.add_argument("--again", help="a rehearsal's whole reading (--json): run again only its seeds run twice, "
                                        "each against its own record")
    parser.add_argument("--longer", action="store_true",
                        help="at 4,096 the record's longest chain on every seed it ran, its starts' numbers read and "
                             "held against the dex's and its words against the record's")
    parser.add_argument("--json", help="write the whole reading, every run, here")
    parser.add_argument("--write", action="store_true", help="write the judged reading into the tree")
    args = parser.parse_args(argv)
    from graph_scale_dynamics.operations import dex
    part = dex.read_part(args.dex)
    record = json.loads(committed.path("study_185_record.json").read_text(encoding="utf-8"))
    def log(line):
        print(line, file=sys.stderr, flush=True)
    if args.again:
        earlier = json.loads(Path(args.again).read_text(encoding="utf-8"))
        found = P.again(earlier, part, ROOT, engine=args.engine, log=log)
    else:
        found = P.measured(part, ROOT, record, count=args.laws, engine=args.engine, study=args.study,
                           digits=args.digits, log=log, named=args.law or None, longer=args.longer)
        if found.get("named_not_runnable"):
            log("not runnable from this dex (no reading at 1,024 on three seeds of a designed study): "
                + ", ".join(found["named_not_runnable"]))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    judged = P.judged(found, json.loads(committed.path(args.criterion).read_text(encoding="utf-8")))
    if args.write:
        committed.path(args.name).write_text(json.dumps(judged, indent=1, default=str) + "\n", encoding="utf-8")
    print(f"{len(judged['laws'])} laws: {judged['jobs_to_the_bit']} of {judged['jobs']} runs "
          f"({judged['chains']} chains) to the bit, {judged['rungs_to_the_last_digit']} of {judged['rungs']} rungs to "
          f"the last digit; "
          f"R1 {'holds' if judged['holds']['R1'] else 'fails'}, R2 {'holds' if judged['holds']['R2'] else 'fails'}")
    for line in judged.get("top") or []:
        words = line.get("words") or {}
        chains = "to the bit" if line["chains_to_the_bit"] else "apart"
        numbers = "the dex's" if line["numbers_the_dex_s"] else f"{len(line['numbers_apart'])} starts apart from the dex's"
        said = (f"{words['read']}, the record's" if words.get("the_record_s")
                else f"{words.get('read')} against the record's {words.get('record')}")
        print(f"  {line['law'][:12]} at 4,096, run {line['run'][:10]} on seeds {line['seeds']}: chains {chains}; "
              f"the starts' numbers {numbers}; words {said}")
    return 0 if judged["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
