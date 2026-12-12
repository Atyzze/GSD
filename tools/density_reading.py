#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
CRITERION = "study_192_density_criterion.json"
CONTRACT = "gsd-density-criterion-1"
LOW, HIGH = 0.05, 31.5
LEAST_SIZES = 3
RISES = 0.01
FINITE, ZERO = "equilibrium", "zero_temperature"


def table(root: Path, name: str):
    with gzip.open(Path(root) / "tables" / f"{name}.ndjson.gz", "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def blind_campaigns(study: dict) -> set[str]:
    return {str(c["campaign_id"]) for c in study.get("campaigns") or []
            if ((c.get("study_design") or {}).get("kind")) == "blind"}


def drift(points: list[tuple[int, float]]) -> float | None:
    held = sorted((int(n), float(d)) for n, d in points if d is not None and LOW < float(d) < HIGH)
    if len({n for n, _ in held}) < LEAST_SIZES:
        return None
    xs, ys = [math.log(n) for n, _ in held], [d for _, d in held]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    spread = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / spread
    return slope / my


def laws_of(root: Path) -> list[dict]:
    root = Path(root)
    study = json.loads((root / "study.json").read_text(encoding="utf-8"))
    blind = blind_campaigns(study)
    regime = {(str(r["campaign_id"]), r["candidate_id"]): r.get("regime") for r in table(root, "laws")
              if str(r["campaign_id"]) in blind}
    first: dict[tuple[str, str], str] = {}
    for r in table(root, "runs"):
        key = (str(r["campaign_id"]), r["candidate_id"])
        if key in regime and r.get("created_utc"):
            first[key] = min(first.get(key, r["created_utc"]), r["created_utc"])
    points: dict[tuple[str, str], list[tuple[int, float]]] = {}
    for r in table(root, "rung_readings"):
        key = (str(r["campaign_id"]), r["candidate_id"])
        if r.get("start") == "empty" and key in regime:
            points.setdefault(key, []).append((int(r["n"]), r.get("mean_degree")))
    out = []
    for key, found in sorted(points.items()):
        rise = drift(found)
        if rise is not None and regime[key] in (FINITE, ZERO):
            out.append({"campaign": key[0], "law": key[1], "regime": regime[key], "first_run_utc": first.get(key),
                        "rise_per_e_fold": round(rise, 6), "rises": rise > RISES})
    return out


def counted(laws: list[dict]) -> dict:
    out = {}
    for name in (FINITE, ZERO):
        mine = [law for law in laws if law["regime"] == name]
        rising = sum(1 for law in mine if law["rises"])
        out[name] = {"laws": len(mine), "rising": rising, "share": round(rising / len(mine), 4) if mine else None}
    return out


def verdicts(after: dict, criterion: dict) -> dict:
    least = criterion["least"]
    finite, zero = after[FINITE], after[ZERO]
    if finite["laws"] < least[FINITE] or zero["laws"] < least[ZERO]:
        said = (f"{finite['laws']} finite-temperature and {zero['laws']} zero-temperature laws read after the cut: "
                f"judged from {least[FINITE]} and {least[ZERO]}")
        return {"D1": {"verdict": "not yet", "said": said}, "D2": {"verdict": "not yet", "said": said}}
    return {"D1": {"verdict": "holds" if finite["share"] >= criterion["finite_at_least"] else "fails",
                   "said": f"{finite['rising']} of {finite['laws']} rise ({finite['share']:.0%}; the bar "
                           f"{criterion['finite_at_least']:.0%})"},
            "D2": {"verdict": "holds" if zero["share"] <= criterion["zero_at_most"] else "fails",
                   "said": f"{zero['rising']} of {zero['laws']} rise ({zero['share']:.0%}; the bar "
                           f"{criterion['zero_at_most']:.0%})"}}


def read(bundle: Path, criterion: dict) -> dict:
    from tools.read_bundle import _unpack
    laws = laws_of(_unpack(Path(bundle)))
    cut = criterion["cut_utc"]
    before = counted([law for law in laws if (law["first_run_utc"] or "") <= cut])
    after = counted([law for law in laws if (law["first_run_utc"] or "") > cut])
    return {"contract": CONTRACT, "cut_utc": cut, "before": before, "after": after,
            "verdicts": verdicts(after, criterion)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="study 192's density prediction (D1, D2) read on a bundle")
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    criterion = json.loads((READINGS / CRITERION).read_text(encoding="utf-8"))
    found = read(args.bundle, criterion)
    for name, verdict in found["verdicts"].items():
        print(f"{name}: {verdict['verdict']}: {verdict['said']}")
    for when in ("before", "after"):
        for regime, row in found[when].items():
            share = "" if row["share"] is None else f" ({row['share']:.0%})"
            print(f"{when} the cut, {regime}: {row['rising']} of {row['laws']} rise{share}")
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
