#!/usr/bin/env python3
from __future__ import annotations

import argparse
import glob
import gzip
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CONTRACT = "gsd-dex-patterns-1"
SPACE_PROBES = ("d_s", "d_V", "d_B")
PROBES = SPACE_PROBES + ("d_w",)
STARTS = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
LATTICE_DEGREE = {"square": 4, "triangular": 6, "cubic": 6, "bcc": 8, "fcc": 12, "tesseract": 8}
LATTICE_DIMENSION = {"square": 2, "triangular": 2, "cubic": 3, "bcc": 3, "fcc": 3, "tesseract": 4}
QUARTER = 0.25
RING_BELOW = 1.5
EMPTY_BELOW = 0.05
MOVED_BINS = (0.0, 1e-9, 0.05, 0.2, 0.5, 1.0, 2.0, 5.0, 20.0, float("inf"))


def _rows(root: Path, name: str):
    path = Path(root) / "tables" / name
    if not path.is_file():
        return
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def _json(value):
    if isinstance(value, str) and value[:1] in "{[":
        return json.loads(value)
    return value if isinstance(value, (dict, list)) else {}


def dex_campaign(root: Path) -> str | None:
    path = Path(root) / "focus.json"
    if not path.is_file():
        return None
    found = (json.loads(path.read_text(encoding="utf-8")).get("dex_check") or {}).get("campaign")
    return None if found is None else str(found)


def load(root: Path, campaign: str | None = None) -> dict:
    root = Path(root)
    campaign = str(campaign) if campaign is not None else dex_campaign(root)
    if campaign is None:
        raise ValueError(f"{root} names no dex campaign in its focus.json: give --campaign")
    focus = json.loads((root / "focus.json").read_text(encoding="utf-8")) if (root / "focus.json").is_file() else {}
    judged = (focus.get("dex_check") or {}).get("laws") or {}
    laws: dict[str, dict] = {}
    for row in _rows(root, "laws.ndjson.gz"):
        if str(row.get("campaign_id")) != campaign:
            continue
        spec = _json(row.get("spec"))
        law = str(row["candidate_id"])
        laws[law] = {"code": row.get("code"), "spec": spec, "recorded": int((judged.get(law) or {}).get("score") or 0),
                     "zero": bool((spec.get("dynamics") or {}).get("zero_temperature")), "starts": {}}
    seconds: dict[tuple, float] = defaultdict(float)
    capped: Counter = Counter()
    seen: Counter = Counter()
    for row in _rows(root, "chains.ndjson.gz"):
        if str(row.get("campaign_id")) != campaign or not row.get("ran"):
            continue
        key = (str(row["candidate_id"]), str(row["chain"]), int(row["n"]))
        seconds[key] += float(row.get("seconds") or 0.0)
        seen[key] += 1
        capped[key] += bool(row.get("ended_at_cap"))
    reports = sorted(glob.glob(str(root / f"campaign_{campaign}_reports_*" / "28-decision-engine.json")))
    if not reports:
        raise ValueError(f"{root} holds no report 28 for campaign {campaign}")
    every = json.loads(Path(reports[-1]).read_text(encoding="utf-8"))["body"]["every_chain"]
    columns = every["value_columns"]
    for law, entry in (every.get("laws") or {}).items():
        if law not in laws:
            continue
        for start, table in (entry.get("values") or {}).items():
            by_n = {}
            for row in table:
                cell = dict(zip(columns, row, strict=True))
                n = int(cell.pop("n"))
                key = (law, start, n)
                cell["seconds"] = round(seconds.get(key, 0.0), 3)
                cell["capped"] = seen[key] > 0 and 2 * capped[key] > seen[key]
                by_n[n] = cell
            laws[law]["starts"][start] = by_n
    kept = {law: entry for law, entry in laws.items() if entry["starts"]}
    sizes = sorted({n for entry in kept.values() for by_n in entry["starts"].values() for n in by_n})
    return {"contract": CONTRACT, "campaign": campaign, "laws": kept, "sizes": sizes, "top": sizes[-1] if sizes else None,
            "without_readings": len(laws) - len(kept)}


def wanted_degree(spec: dict) -> int | None:
    from graph_scale_dynamics.research import degree_screen
    try:
        return degree_screen.screen(spec).get("degree")
    except Exception:  # noqa: BLE001
        return None


def dimension(cell: dict | None) -> float | None:
    read = [float(cell[p]) for p in SPACE_PROBES if (cell or {}).get(p) is not None]
    return statistics.median(read) if read else None


def quarter(value: float | None) -> str | None:
    if value is None:
        return None
    whole = round(value)
    return str(int(whole)) if abs(value - whole) <= QUARTER else f"{int(value // 1)}-{int(value // 1) + 1}"


def end_of(start: str, cell: dict | None) -> str:
    cell = cell or {}
    degree = cell.get("mean_degree")
    if cell.get("capped"):
        return "cap"
    if degree is None:
        return "unread"
    if float(degree) < EMPTY_BELOW:
        return "empty"
    if start in LATTICE_DEGREE and cell.get("moved") == 0:
        return "unmoved"
    return "moved"


def stands(start: str, cell: dict | None) -> bool:
    found = dimension(cell)
    return start in LATTICE_DIMENSION and found is not None and abs(found - LATTICE_DIMENSION[start]) <= QUARTER


def _cell(entry: dict, start: str, n: int) -> dict:
    return (entry["starts"].get(start) or {}).get(n) or {}


def tiers(found: dict) -> list[dict]:
    top = found["top"]
    by: dict[int, list[dict]] = defaultdict(list)
    for entry in found["laws"].values():
        by[entry["recorded"]].append(entry)
    out = []
    for score in sorted(by, reverse=True):
        laws = by[score]
        lit: Counter = Counter()
        states: Counter = Counter()
        for entry in laws:
            for start in STARTS:
                read = dimension(_cell(entry, start, top))
                if read is not None:
                    lit[f"{start} {quarter(read)}"] += 1
                    if start in LATTICE_DEGREE:
                        states[end_of(start, _cell(entry, start, top))] += 1
        out.append({"score": score, "laws": len(laws), "zero_temperature": sum(1 for e in laws if e["zero"]),
                    "term_sets": len({tuple(sorted(t["op"] for t in e["spec"].get("terms") or [])) for e in laws}),
                    "wants_degree": dict(Counter(str(wanted_degree(e["spec"])) for e in laws).most_common(3)),
                    "lit": dict(lit.most_common(6)), "lit_lattices_end": dict(states)})
    return out


def grown(found: dict) -> dict:
    top = found["top"]
    rows = []
    for law, entry in found["laws"].items():
        read = {start: dimension(_cell(entry, start, top)) for start in ("empty", "given")}
        if any(value is not None for value in read.values()):
            rows.append({"law": law, "code": entry["code"], "recorded": entry["recorded"],
                         "empty": None if read["empty"] is None else round(read["empty"], 2),
                         "random": None if read["given"] is None else round(read["given"], 2),
                         "wants_degree": wanted_degree(entry["spec"])})
    rows.sort(key=lambda r: (-r["recorded"], str(r["code"])))
    highest = max((v for r in rows for v in (r["empty"], r["random"]) if v is not None), default=None)
    return {"laws": len(rows), "of": len(found["laws"]), "highest": highest,
            "at_two_or_more": sum(1 for r in rows if max(v for v in (r["empty"], r["random"]) if v is not None) >= 1.75),
            "rows": rows}


def lattices(found: dict) -> dict:
    top = found["top"]
    rows = []
    for law, entry in found["laws"].items():
        want = wanted_degree(entry["spec"])
        for start, degree in LATTICE_DEGREE.items():
            cell = _cell(entry, start, top)
            if cell.get("mean_degree") is None or cell.get("moved") is None:
                continue
            read = dimension(cell)
            rows.append({"law": law, "start": start, "moved": float(cell["moved"]), "stands": stands(start, cell),
                         "other": read is not None and not stands(start, cell), "read": read,
                         "wants": "its degree" if want == degree else "one less" if want == degree - 1 else "another"})
    bins = []
    for low, high in zip(MOVED_BINS, MOVED_BINS[1:], strict=False):
        inside = [r for r in rows if low <= r["moved"] < high]
        if inside:
            bins.append({"from": low, "below": None if high == float("inf") else high, "starts": len(inside),
                         "stands": sum(r["stands"] for r in inside), "other": sum(r["other"] for r in inside),
                         "dark": sum(1 for r in inside if not r["stands"] and not r["other"])})
    best = (0, None)
    for at in sorted({r["moved"] for r in rows}):
        right = sum((r["moved"] <= at) == r["stands"] for r in rows)
        if right > best[0]:
            best = (right, at)
    by_want: dict[str, Counter] = defaultdict(Counter)
    for r in rows:
        by_want[r["wants"]]["stands" if r["stands"] else "other" if r["other"] else "dark"] += 1
    changed = [r for r in rows if r["other"]]
    rings = [r for r in changed if r["read"] <= RING_BELOW]
    rest = [r for r in changed if r["read"] > RING_BELOW]
    standing = Counter(sum(1 for r in rows if r["law"] == law and r["stands"]) for law in found["laws"])
    return {"starts": len(rows), "stand": sum(r["stands"] for r in rows), "by_moved": bins,
            "one_threshold": {"moved_at_most": best[1], "right": best[0], "of": len(rows)},
            "by_what_the_law_wants": {key: dict(value) for key, value in by_want.items()},
            "read_another_dimension": {"starts": len(changed), "near_one": len(rings),
                                       "near_one_laws": len({r["law"] for r in rings}),
                                       "above_their_own": sum(1 for r in rest if r["read"] > LATTICE_DIMENSION[r["start"]]),
                                       "below_their_own": sum(1 for r in rest if r["read"] < LATTICE_DIMENSION[r["start"]]),
                                       "by_step": dict(Counter(quarter(r["read"]) for r in rest).most_common())},
            "laws_by_lattices_standing": dict(sorted(standing.items()))}


def instrument(found: dict) -> dict:
    out: dict[str, dict] = {}
    for start in LATTICE_DEGREE:
        by_n = {}
        for n in found["sizes"]:
            cells = [_cell(entry, start, n) for entry in found["laws"].values()]
            untouched = [c for c in cells if c.get("mean_degree") is not None and c.get("moved") == 0]
            if untouched:
                by_n[str(n)] = {"untouched": len(untouched),
                                "read_by": {p: sum(1 for c in untouched if c.get(p) is not None) for p in PROBES}}
        out[start] = by_n
    return out


def pattern_of(entry: dict, top: int) -> tuple:
    standing = tuple(start for start in LATTICE_DEGREE if stands(start, _cell(entry, start, top)))
    ring = any((dimension(_cell(entry, start, top)) or 9.0) <= RING_BELOW for start in ("empty", "given"))
    return standing, ring, end_of("empty", _cell(entry, "empty", top))


def patterns(found: dict) -> dict:
    top = found["top"]
    counted = Counter(pattern_of(entry, top) for entry in found["laws"].values())
    families = {(tuple(sorted(t["op"] + json.dumps(t.get("params") or {}, sort_keys=True)
                              for t in entry["spec"].get("terms") or [])), pattern_of(entry, top))
                for entry in found["laws"].values()}
    return {"patterns": len(counted), "standing_sets": len({p[0] for p in counted}), "within_term_sets": len(families),
            "largest": [{"laws": count, "stand": list(p[0]), "rings": p[1], "from_empty": p[2]}
                        for p, count in counted.most_common(12)]}


def cost(found: dict) -> dict:
    top = found["top"]
    by_n: Counter = Counter()
    by_start: Counter = Counter()
    dark = total = 0.0
    for entry in found["laws"].values():
        for start, sizes in entry["starts"].items():
            for n, cell in sizes.items():
                spent = float(cell.get("seconds") or 0.0)
                by_n[n] += spent
                by_start[start] += spent
                total += spent
                if n == top and dimension(cell) is None and all(cell.get(p) is None for p in PROBES):
                    dark += spent
    share = (lambda value: round(value / total, 3)) if total else (lambda _value: None)
    return {"core_hours": round(total / 3600.0, 2), "by_size": {str(n): share(v) for n, v in sorted(by_n.items())},
            "by_start": {s: share(v) for s, v in by_start.most_common()}, "top_size_reading_nothing": share(dark)}


def dark(found: dict) -> dict:
    top = found["top"]
    ends: Counter = Counter()
    for entry in found["laws"].values():
        want = wanted_degree(entry["spec"])
        for start in STARTS:
            cell = _cell(entry, start, top)
            if cell.get("mean_degree") is None or any(cell.get(p) is not None for p in PROBES):
                continue
            end = end_of(start, cell)
            ends["empty" if end == "empty" else "at the cap" if end == "cap"
                 else "at the degree its terms want" if want is not None and abs(float(cell["mean_degree"]) - want) <= 0.5
                 else "elsewhere"] += 1
    return dict(ends)


def read(root: Path, campaign: str | None = None) -> dict:
    found = load(root, campaign)
    return {"contract": CONTRACT, "campaign": found["campaign"], "laws": len(found["laws"]), "sizes": found["sizes"],
            "without_readings": found["without_readings"], "tiers": tiers(found), "grown": grown(found),
            "lattices": lattices(found), "instrument": instrument(found), "patterns": patterns(found),
            "cost": cost(found), "dark": dark(found)}


def render(found: dict) -> str:
    top = found["sizes"][-1] if found["sizes"] else 0
    lines = [f"The dex's laws as campaign {found['campaign']} read them: {found['laws']} laws to N={top:,}"
             + (f" ({found['without_readings']} with no reading)" if found["without_readings"] else ""), "",
             "1. What each recorded score is", "", "| score | laws | lit starts (start and quarter step: laws) | "
             "the lit lattices ended | the degree its terms want |", "| --- | --- | --- | --- | --- |"]
    for tier in found["tiers"]:
        lit = ", ".join(f"{k}: {v}" for k, v in tier["lit"].items()) or "none"
        ends = ", ".join(f"{k} {v}" for k, v in tier["lit_lattices_end"].items()) or "-"
        want = ", ".join(f"{k}: {v}" for k, v in tier["wants_degree"].items())
        lines.append(f"| {tier['score']} | {tier['laws']} | {lit} | {ends} | {want} |")
    grown_ = found["grown"]
    lines += ["", f"2. From empty or random: {grown_['laws']} of {grown_['of']} laws read anything there, the highest "
              f"{grown_['highest']}; {grown_['at_two_or_more']} read 1.75 or more"]
    lines += [f"   {r['code']}: recorded {r['recorded']}, empty {r['empty']}, random {r['random']}, wants degree "
              f"{r['wants_degree']}" for r in grown_["rows"][:12]]
    lat = found["lattices"]
    one = lat["one_threshold"]
    lines += ["", f"3. Lattice starts: {lat['stand']} of {lat['starts']} still read their own dimension", "",
              "| accepted moves a node | starts | read their own d | another d | nothing |", "| --- | --- | --- | --- | --- |"]
    for b in lat["by_moved"]:
        upto = "and more" if b["below"] is None else f"to {b['below']:g}"
        lines.append(f"| {b['from']:g} {upto} | {b['starts']} | {b['stands']} | {b['other']} | {b['dark']} |")
    lines += ["", f"   one threshold, moved at most {one['moved_at_most']}, says which stand for {one['right']} of "
              f"{one['of']}", f"   by what the law's terms want: {json.dumps(lat['by_what_the_law_wants'], sort_keys=True)}",
              f"   reading another dimension: {json.dumps(lat['read_another_dimension'], sort_keys=True)}",
              f"   laws by how many lattices they leave standing: {lat['laws_by_lattices_standing']}", "",
              "4. What the probes read on a lattice no law moved (the instrument alone)"]
    for start, by_n in found["instrument"].items():
        if by_n:
            lines.append(f"   {start}: " + "; ".join(
                f"N={int(n):,}: " + (", ".join(p for p, c in cell["read_by"].items() if c == cell["untouched"]) or "none")
                + f" ({cell['untouched']})" for n, cell in by_n.items()))
    pat = found["patterns"]
    lines += ["", f"5. The plainest pattern (which lattices stand, a ring-maker or not, what the chain from empty does): "
              f"{pat['patterns']} patterns, {pat['standing_sets']} sets of standing lattices, {pat['within_term_sets']} "
              f"within term sets"]
    lines += [f"   {p['laws']} laws: stand {', '.join(p['stand']) or 'none'}; rings {p['rings']}; from empty {p['from_empty']}"
              for p in pat["largest"]]
    cost_ = found["cost"]
    lines += ["", f"6. The evolving time: {cost_['core_hours']} core-hours; by size {cost_['by_size']}; by start "
              f"{cost_['by_start']}; at the top size on starts that read nothing {cost_['top_size_reading_nothing']}",
              "", f"7. The starts that read nothing end: {found['dark']}"]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/dex_patterns.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a study bundle, unpacked or its .tar.zst")
    parser.add_argument("--campaign", help="the campaign to read; the bundle's dex campaign when not given")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--md", type=Path)
    args = parser.parse_args(argv)
    from tools.replay_bundle import study_root
    root = args.bundle if args.bundle.is_dir() else study_root(args.bundle)
    found = read(root, args.campaign)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    text = render(found)
    if args.md:
        args.md.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
