#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import study_compare as SC  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402


def _root(path: Path) -> Path:
    from tools.read_bundle import scratch_dir, unpacked
    path = Path(path)
    return unpacked(path, scratch_dir("gsd-compare-")) if path.is_file() else unpacked(path, path)


def lines(found: dict) -> list[str]:
    said = {True: "holds", False: "fails", None: "not read"}
    out = []
    p1 = found["P1"]
    out.append(f"P1 {said[found['holds']['P1']]}: {p1['same']:,} of {p1['compared']:,} chains under the same "
               f"execution the same to the bit; {p1['same_under_another_execution']:,} more the same to the bit under "
               f"an execution recorded otherwise, {p1['apart_under_another_execution']:,} apart under one; "
               f"{p1['alone']:,} run here alone")
    numbers, rungs = found["P2"]["numbers"], found["P2"]["rungs"]
    first = (f"{numbers['same']:,} of {numbers['compared']:,} starts' numbers at 4,096" if numbers.get("read", True)
             else f"each start's numbers not read ({numbers['why']})")
    causes = numbers.get("causes") or {}
    why = ("; the starts apart: " + ", ".join(f"{held['starts']:,} {name} ({held['laws']:,} laws)"
                                             for name, held in causes.items())) if causes else ""
    out.append(f"P2 {said[found['holds']['P2']]}: {first}; {rungs['same']:,} of {rungs['compared']:,} rung readings "
               f"on the very same chains the same ({rungs['on_other_chains']:,} read on other chains){why}")
    readings = numbers.get("readings") or {}
    if readings.get("readings"):
        out.append("    each start apart by the reading behind it: " + "; ".join(
            f"{held['starts']:,} starts of {held['laws']:,} laws, {name}"
            for name, held in readings["readings"].items()))
    p3 = found["P3"]
    out.append(f"P3 {said[found['holds']['P3']]}: {p3['same']:,} of {p3['compared']:,} laws the same; words at 4,096 "
               f"{p3['words_same']:,} of {p3['compared']:,}, at 16,384 {p3['above_same']:,} of "
               f"{p3['above_compared']:,} read on both, the class {p3['classes_916_same']:,} of "
               f"{p3['classes_compared']:,} read at the same sizes; {p3['apart_on_shorter_chains']:,} of the "
               f"{p3['apart_count']:,} apart read here on shorter chains than the record "
               f"({p3['read_here_on_shorter_chains']:,} laws so read)")
    if p3.get("apart_by_reading"):
        out.append("    each law apart by the reading behind its starts' numbers: " + "; ".join(
            f"{len(laws)} {name}" for name, laws in p3["apart_by_reading"].items()))
    for name in ("P4", "P5"):
        part = found[name]
        if not part.get("read", True):
            out.append(f"{name} not read: {part['why']}")
        elif name == "P4":
            out.append(f"P4 {said[found['holds']['P4']]}: {part['same']:,} of {part['compared']:,} the same, "
                       f"{part['under_942s_price_count']:,} decided by 185 under 942's price (the criterion lets them "
                       f"differ), {part.get('still_deciding_count', 0):,} still deciding (186's decisions so far "
                       f"185's first ones, its next not made yet), {part['apart_count']:,} apart; "
                       f"{part['was_without_inputs']:,} of 185's kept nothing to replay and are read as recorded")
        else:
            counts = part.get("edges") or {}
            alone = part.get("mapped_here_alone_count")
            second = part.get("second_zones_count")
            out.append(f"P5 {said[found['holds']['P5']]}: {part['centres_same']} of {part['compared']} zones' "
                       f"centres the same, {sum(int(v) for v in counts.values())} edges read, "
                       f"{part['edges_further_count']} further than a step"
                       + (f"; {second} a second zone of a class and term set 185 mapped once" if second else "")
                       + (f"; {alone} mapped here of a class and term set 185 holds no zone of" if alone else "")
                       + (f"; {part['matched_by_pool'][1]} matched only in dex 185, against the edges it records"
                          if len(part.get("matched_by_pool") or []) > 1 and part["matched_by_pool"][1] else "")
                       + (f" (read from {part['read_from']})" if part.get("read_from") else ""))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_compare.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="186's bundle, unpacked or its .tar.zst")
    parser.add_argument("--dex", required=True, help="the dex 186's folder wrote, its folder or .tar.zst")
    parser.add_argument("--was", type=Path, help="185's bundle, unpacked or its .tar.zst (P4)")
    parser.add_argument("--was-dex", help="dex 185, its folder or .tar.zst (none: the runs the new dex holds from "
                                          "every other study; each start's numbers and P5 are then not read)")
    parser.add_argument("--study", default="186", help="the runs of the new dex compared: this study's own")
    parser.add_argument("--was-study", default="",
                        help="the runs of the old dex compared: this study's own (none: all of them)")
    parser.add_argument("--digits", type=int, default=SC.DIGITS, help="a rung's floats the same to this many digits")
    parser.add_argument("--json", help="write the whole comparison here")
    args = parser.parse_args(argv)
    record = json.loads(committed.path(SC.RECORD).read_text(encoding="utf-8"))
    found = SC.judged(SC.compared(_root(args.bundle), args.dex, _root(args.was) if args.was else None, args.was_dex,
                                  ROOT, record, new_study=args.study or None, was_study=args.was_study or None,
                                  digits=args.digits))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    for line in lines(found):
        print(line)
    return 0 if found["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
