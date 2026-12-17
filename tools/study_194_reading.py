#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import healing_scaling as HS  # noqa: E402
from graph_scale_dynamics.research import low_n as L  # noqa: E402
from graph_scale_dynamics.research import study_record as SR  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402

STUDY = "194"
BARS = ("C1", "C2", "C3", "C4", "C5")


def _verdict(holds, read: str) -> dict:
    return {"holds": holds, "read": read}


def c1(record: dict, dex: dict) -> dict:
    found = SR.differences(record, dex)
    moved = {key: len(value) if isinstance(value, list) else value for key, value in found.items()}
    count = sum(v for v in moved.values() if isinstance(v, int))
    return _verdict(count == 0, f"{count} differences from 193's record, word by word: {moved}")


def c2(dex_path: Path) -> dict:
    from tools import low_n_reading as T
    part, _ = T.opened(dex_path)
    frozen = json.loads(committed.path("low_n_criterion_1.json").read_text(encoding="utf-8"))
    own = L.source_of(part.get("study"))
    found = L.judged(dict(frozen, own=own), part.get("rungs") or [], T.seconds_of(part, own))
    failing = [r["key"] for r in found["rules"] if r["verdict"] == "fails"]
    return dict(_verdict(None, f"scored, not judged: {found['holds']} rules hold and {found['fails']} fail on "
                               f"{own}'s own readings" + (f" ({', '.join(failing[:6])})" if failing else "")),
                rules=found["rules"])


def c3(dex_path: Path) -> dict:
    from tools import healing_scaling as T
    document, laws = T.opened(dex_path)
    starts, classes = T.words_of(laws)
    found = HS.reading((document.get("central") or {}).get("readings") or [], starts, classes)
    open_ = [c["class"] for c in found["by_class"] if c["word"].startswith("open")]
    return dict(_verdict(not open_ and bool(found["by_class"]),
                         f"{len(found['by_class'])} classes read; {len(open_)} open (not read ten times longer)"),
                classes=found["by_class"])


def c4(bundle: Path) -> dict:
    from tools import study_193_reading as R
    found = R.read(bundle)["predictions"]["R1"]
    split = found.get("split") or {}
    missed = sum(int(count) for why, count in split.items() if why in R.SPLIT[2:])
    return dict(_verdict(missed == 0 if split else found.get("holds"), str(found.get("read"))), split=split)


def c5(bundle: Path) -> dict:
    from graph_scale_dynamics.research import range_edges as E
    from tools import study_192_reading as R192
    parts = E.reading(R192.bundle_folder(bundle))["split"]["parts"]
    edges = float((parts.get("edges") or {}).get("all") or 0.0)
    blind = float((parts.get("blind draw") or {}).get("all") or 0.0)
    return _verdict(edges == 0.0 and blind == 0.0, f"the edges {100 * edges:.1f}% and the blind draw "
                                                   f"{100 * blind:.1f}% of the hours")


def reading(bundle: Path | None, dex_path: Path | None) -> dict:
    out = {"study": STUDY, "bundle": None if bundle is None else bundle.name, "dex": None if dex_path is None else dex_path.name}
    record = json.loads(committed.path("study_193_record.json").read_text(encoding="utf-8"))
    if dex_path is not None:
        raw, _name = SR.raw_dex(dex_path)
        out["C1"] = c1(record, json.loads(raw))
        out["C2"] = c2(dex_path)
        out["C3"] = c3(dex_path)
    if bundle is not None:
        out["C4"] = c4(bundle)
        out["C5"] = c5(bundle)
    return out


def word(verdict: dict) -> str:
    return {True: "holds", False: "fails", None: "scored"}[verdict.get("holds")]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_194_reading.py: see docs/TOOLS.md")
    parser.add_argument("--bundle", help="a study bundle's folder or its .tar.zst")
    parser.add_argument("--dex", help="the study's dex: its folder or its .tar.zst")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = reading(Path(args.bundle) if args.bundle else None, Path(args.dex) if args.dex else None)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    for bar in BARS:
        if bar in found:
            print(f"{bar} {word(found[bar])}: {found[bar]['read']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
