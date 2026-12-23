#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.classes import links, pages  # noqa: E402
from graph_scale_dynamics.operations import ends_shadow  # noqa: E402
from graph_scale_dynamics.research import ends_told as ET  # noqa: E402


def share(right: int, told: int) -> str:
    return f"{right} of {told}" + (f" ({100 * right / told:.0f}%)" if told else "")


def of_starts(count: dict, commonest: dict) -> list[str]:
    out = [f"{'start':12}{'right':>20}{'commonest word':>24}{'where certain':>20}{'where sure':>20}"]
    for name, cell in count["starts"].items():
        common = commonest.get(name)
        out.append(f"{name:12}{share(cell['right'], cell['told']):>20}{(common['word'] + ' ' + format(common['share'], '.0%')) if common else '':>24}"
                   f"{share(cell['certain_right'], cell['certain']):>20}{share(cell['sure_right'], cell['sure']):>20}")
    whole = {key: sum(cell[key] for cell in count["starts"].values()) for key in ("right", "told", "certain", "certain_right", "sure", "sure_right")}
    out.append(f"{'all':12}{share(whole['right'], whole['told']):>20}{'':>24}{share(whole['certain_right'], whole['certain']):>20}{share(whole['sure_right'], whole['sure']):>20}")
    return out + [f"all eight starts of a law right: {share(count['all'], count['laws'])}"]


def of_terms(rows: list[dict]) -> list[str]:
    def said(ends: list[dict]) -> str:
        return "; ".join(f"{end['start']} {end['word']} {end['sets']} of {end['of']}, {end['blind']} by chance" for end in ends)
    return [f"{row['term']}: {row['sets']} sets, {row['laws']} laws, {row['classes']} classes" + "".join(
        f"\n    {part}: {said(row[part])}" for part in ("more", "never", "seldom") if row[part]) for row in rows]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/ends_told.py: see docs/TOOLS.md")
    parser.add_argument("dex", help="a dex: its .zip or its folder")
    parser.add_argument("--before", help="an older dex: the laws classed since are told by the ones it holds")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    from graph_scale_dynamics.operations import dex as D
    document = D.read_part(args.dex)
    before = ends_shadow.made(D.read_part(args.before)) if args.before else None
    made = ends_shadow.made(document, before)
    listed, _paged = pages.made(document)
    print("told from the law alone, by the classed laws of other terms than its own\n" + "\n".join(of_starts(made["tested"], made["tested"]["commonest"])) if made["tested"] else "no classed law in this dex")
    if made["since"]["laws"]:
        print("\ntold by the older dex, then classed\n" + "\n".join(of_starts(made["since"], {})))
    print(f"\n{links.SAID}\n" + "\n".join(of_terms(listed["links"])))
    if args.json:
        args.json.write_text(json.dumps({"contract": ET.CONTRACT, "tested": made["tested"], "since": made["since"], "wrong": made["wrong"], "links": listed["links"]}, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
