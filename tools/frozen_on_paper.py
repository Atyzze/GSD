#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.observability import conditions as C  # noqa: E402
from graph_scale_dynamics.research import frozen_paper as FP  # noqa: E402
from tools import conditions_reading as R  # noqa: E402

CONTRACT = "gsd-frozen-on-paper-reading-1"
LATTICES = ("square", "triangular", "cubic", "bcc", "fcc", "tesseract")
SEEN_AT = (1024, 4096)
BOTH, PAPER_ONLY, SEEN_ONLY, NEITHER = "untouched on paper and in the run", "on paper only", "in the run only", "moved on both"


def _one(job: tuple) -> tuple:
    key, spec, name, n = job
    found = FP.reading(spec, name, n, whole=False)
    return key, name, found["untouched"], found["least"], found["by"]


def on_paper(laws: dict[str, dict], n: int, workers: int = 2) -> dict[tuple, dict]:
    jobs = [(law, entry["spec"], name, n) for law, entry in sorted(laws.items()) for name in LATTICES]
    out: dict[tuple, dict] = {}
    if workers > 1 and len(jobs) > 8:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_one, jobs, chunksize=4))
    else:
        results = [_one(job) for job in jobs]
    for key, name, said, least, by in results:
        out[(key, name)] = {"untouched": said, "least": least, "by": by}
    return out


def seen(entry: dict, name: str, n: int) -> bool | None:
    side = next((C.sides_of(r).get(name) for r in entry["chains"]["rungs"] if int(r["n"]) == int(n)), None)
    if not side:
        return None
    if not C.moves(side):
        return False if C.wear_of(name, side) in (C.EMPTIED, C.FULL) else None
    return C.untouched(side)


def compared(laws: dict[str, dict], paper: dict[tuple, dict], at: int) -> dict:
    tally: Counter = Counter()
    apart = []
    by_lattice: dict[str, Counter] = {name: Counter() for name in LATTICES}
    for law, entry in sorted(laws.items()):
        for name in LATTICES:
            said, observed = paper[(law, name)]["untouched"], seen(entry, name, at)
            if said is None or observed is None:
                tally["not compared"] += 1
                continue
            which = BOTH if said and observed else PAPER_ONLY if said else SEEN_ONLY if observed else NEITHER
            tally[which] += 1
            by_lattice[name][which] += 1
            if which in (PAPER_ONLY, SEEN_ONLY):
                apart.append({"code": entry.get("code"), "law": law, "start": name, "which": which,
                              "least": paper[(law, name)]["least"], "by": paper[(law, name)]["by"]})
    right = tally[BOTH] + tally[NEITHER]
    judged = right + tally[PAPER_ONLY] + tally[SEEN_ONLY]
    return {"at_n": int(at), "compared": judged, "agree": right, "tally": dict(tally), "apart": apart,
            "by_lattice": {name: dict(found) for name, found in by_lattice.items() if found}}


def lines_reading(root: Path, focus: dict, loaded: dict, n: int, workers: int) -> dict:
    known = {campaign: {law: {"spec": entry["spec"]} for law, entry in laws.items()} for campaign, laws in loaded.items()}
    points = loaded.get(str((focus.get("campaigns") or {}).get("E"))) or {}
    wanted: dict[str, dict] = {}
    rows = []
    for search in R.searches_of(root, focus, known):
        centre = points.get(search["law"])
        if not centre or not FP.zero_temperature(centre["spec"]):
            continue
        wanted[search["law"]] = centre
        per_line: dict[str, list] = {}
        for step in search["steps"]:
            if step["law"] in points and not R.kinetic(step["param"]):
                per_line.setdefault(step["line"], []).append(step)
                wanted[step["law"]] = points[step["law"]]
        rows.append((search, per_line))
    paper = on_paper(wanted, n, workers)
    lines = []
    tally: Counter = Counter()
    for search, per_line in rows:
        centre = points[search["law"]]
        for key, steps in sorted(per_line.items()):
            for name in LATTICES:
                if not seen(centre, name, SEEN_AT[-1]) or not paper[(search["law"], name)]["untouched"]:
                    continue
                order = sorted(steps, key=lambda step: step["at"])
                observed = [seen(points[step["law"]], name, SEEN_AT[-1]) for step in order]
                said = [paper[(step["law"], name)]["untouched"] for step in order]
                same = sum(1 for a, b in zip(observed, said, strict=True) if a is not None and a == b)
                read = sum(1 for a in observed if a is not None)
                first_seen = next((step["at"] for step, a in zip(order, observed, strict=True) if a is False), None)
                first_said = next((step["at"] for step, b in zip(order, said, strict=True) if b is False), None)
                which = ("no step moves it, on paper or in the run" if first_seen is None and first_said is None
                         else "the same step first moves it" if first_seen == first_said
                         else "the run moves it at a step the paper does not" if first_said is None or (
                             first_seen is not None and first_seen < first_said)
                         else "the paper moves it at a step the run does not")
                tally[which] += 1
                lines.append({"zone": search["label"], "line": key, "start": name, "steps": read, "agree": same,
                              "first_moved_in_the_run": first_seen, "first_moved_on_paper": first_said, "which": which})
    return {"zones_at_zero_temperature": len(rows), "points": len(wanted), "lines": lines, "tally": dict(tally),
            "steps": sum(line["steps"] for line in lines), "steps_agree": sum(line["agree"] for line in lines)}


def read(root: Path, n: int = FP.DEFAULT_N, workers: int = 2, lines: bool = True) -> dict:
    root = Path(root)
    focus = R.focus_of(root)
    camps = focus.get("campaigns") or {}
    dex_id = (focus.get("dex_check") or {}).get("campaign")
    loaded = R.load(root, [c for c in (dex_id, camps.get("E")) if c is not None])
    dex = loaded.get(str(dex_id)) or {}
    cold = {law: entry for law, entry in dex.items() if entry.get("spec") and FP.zero_temperature(entry["spec"])}
    paper = on_paper(cold, n, workers)
    return {"contract": CONTRACT, "paper": FP.CONTRACT, "study": str(focus.get("study")), "paper_n": int(n),
            "laws": len(dex), "zero_temperature": len(cold),
            "dex": [compared(cold, paper, at) for at in SEEN_AT],
            "lines": lines_reading(root, focus, loaded, n, workers) if lines else None}


def render(found: dict) -> str:
    out = [f"# Study {found['study']}: the frozen zone on paper ({found['paper']}), each single move's energy change on a "
           f"lattice of N={found['paper_n']:,}", "",
           f"{found['zero_temperature']} of the dex's {found['laws']} laws are at zero temperature; six lattice starts each"]
    for part in found["dex"]:
        out.append(f"against the runs at N={part['at_n']:,}: the paper and the run agree on {part['agree']} of "
                   f"{part['compared']} lattice starts; {part['tally']}")
        out.append(f"   by lattice: {part['by_lattice']}")
        for row in part["apart"][:12]:
            out.append(f"   {row['code']} {row['start']}: {row['which']}; the least change on paper {row['least']:.4g} (a {row['by']})")
    lines = found.get("lines")
    if lines:
        out += ["", f"along the coupling lines of the {lines['zones_at_zero_temperature']} zones searched at zero temperature "
                    f"({lines['points']} points on paper): {len(lines['lines'])} lines of a lattice the centre leaves "
                    f"untouched, on paper and in the run; the paper and the run agree on {lines['steps_agree']} of "
                    f"{lines['steps']} steps; {lines['tally']}"]
        for row in [r for r in lines["lines"] if "not" in r["which"] and "no step" not in r["which"]][:12]:
            out.append(f"   {row['zone']} {row['line']} {row['start']}: first moved in the run at "
                       f"{row['first_moved_in_the_run']}, on paper at {row['first_moved_on_paper']}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/frozen_on_paper.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a study bundle, unpacked or its .tar.zst")
    parser.add_argument("--n", type=int, default=FP.DEFAULT_N, help="the size of the lattice the moves are read on")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--no-lines", action="store_true", help="the dex's laws only, not the searches' lines")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    from tools.replay_bundle import study_root
    root = args.bundle if args.bundle.is_dir() else study_root(args.bundle)
    found = read(root, args.n, args.workers, not args.no_lines)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(render(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
