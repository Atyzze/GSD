#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import certified_census as C  # noqa: E402

CONTRACT = "gsd-study-188-reading-1"
STUDY = "188"
CRITERION = "graph_scale_dynamics/resources/readings/study_188_criterion.json"
BASE = "graph_scale_dynamics/resources/readings/study_187_certified_census.json"
PREDICTED = ("P1", "P2", "P3", "P4", "P5", "P6")
BLIND = "blind"
ZERO_T, EQUILIBRIUM = "zero_temperature", "equilibrium"
ZERO_T_SHARE = (0.47, 0.54)
ZERO_T_SIZES, ZERO_T_BELOW = (64, 256, 1024, 4096), 0.02
EQUILIBRIUM_SIZES, EQUILIBRIUM_ABOVE = (64, 256, 1024), 0.05
ALONG_SIZES, ALONG_AT_LEAST = (1024, 4096, 16384), 0.30
ANOTHER_AT_MOST = 0.01
VERDICT_FIELDS = ("recorded_utc", "seed_ended", "certified", "certified_under")
MEMBERS = C.MEMBERS + ("tables/chains.ndjson.gz", "tables/classes.ndjson.gz", "tables/zones.ndjson.gz")


def _rows(raw: bytes | None):
    if not raw:
        return
    for line in gzip.decompress(raw).decode("utf-8").splitlines():
        if line.strip():
            yield json.loads(line)


def _judge(holds, read: str) -> dict:
    return {"holds": holds, "read": read}


def _pct(share: float) -> str:
    return f"{100 * share:.1f}%"


def blind_campaigns(study: dict) -> list[str]:
    return [str(c.get("campaign_id")) for c in study.get("campaigns") or []
            if (c.get("study_design") or {}).get("kind") == BLIND]


def draw(laws_rows, blind: list[str]) -> dict:
    count = collections.Counter(str(row.get("regime")) for row in laws_rows if str(row.get("campaign_id")) in blind)
    total = sum(count.values())
    return {"laws": total, "by_regime": dict(sorted(count.items())),
            "zero_temperature_share": round(count.get(ZERO_T, 0) / total, 4) if total else None}


def p1(drawn: dict) -> dict:
    share = drawn["zero_temperature_share"]
    if share is None:
        return _judge(None, "no blind law drawn yet")
    low, high = ZERO_T_SHARE
    return _judge(low <= share <= high, f"{drawn['by_regime'].get(ZERO_T, 0):,} of {drawn['laws']:,} blind laws drawn "
                  f"at zero temperature, {_pct(share)}: the band is {_pct(low)} to {_pct(high)}")


def _shares(census: dict, regime: str) -> dict[int, dict]:
    return {int(row["n"]): row for row in census.get("by_regime_and_n") or [] if row.get("regime") == regime}


def certified_against(census: dict, base: dict, regime: str, sizes, *, below: float = 0.0, above: float = 0.0) -> dict:
    here, then = _shares(census, regime), _shares(base, regime)
    said, verdicts = [], []
    for n in sizes:
        if n not in here:
            said.append(f"N={n:,}: not read yet (187: {_pct(then[n]['certified'])})" if n in then else f"N={n:,}: not read")
            verdicts.append(None)
            continue
        bar = then[n]["certified"] - below + above
        verdicts.append(here[n]["certified"] >= bar)
        said.append(f"N={n:,}: {_pct(here[n]['certified'])} of {here[n]['sizes']:,} sizes certified, 187 "
                    f"{_pct(then[n]['certified'])}, the bar {_pct(bar)}")
    holds = False if any(v is False for v in verdicts) else (True if verdicts and all(verdicts) else None)
    return _judge(holds, "; ".join(said))


def records(chains_rows) -> dict:
    rows = with_all = 0
    for row in chains_rows:
        rows += 1
        with_all += all(row.get(field) is not None for field in VERDICT_FIELDS)
    return {"rows": rows, "with_verdict_and_time": with_all}


def p4(found: dict) -> dict:
    if not found["rows"]:
        return _judge(None, "no chain has run yet")
    return _judge(found["with_verdict_and_time"] == found["rows"],
                  f"{found['with_verdict_and_time']:,} of {found['rows']:,} chain rows carry their seed's end, verdict, "
                  "rule and UTC time")


def along(chains_rows) -> dict[int, dict]:
    runs: dict[int, dict[str, bool]] = collections.defaultdict(dict)
    for row in chains_rows:
        if row.get("job_id") is None or row.get("n") is None:
            continue
        held = runs[int(row["n"])]
        held[str(row["job_id"])] = held.get(str(row["job_id"]), False) or bool(row.get("along"))
    return {n: {"runs": len(held), "read_along": sum(held.values())} for n, held in sorted(runs.items())}


def p5(found: dict[int, dict]) -> dict:
    said, verdicts = [], []
    for n in ALONG_SIZES:
        if not found.get(n, {}).get("runs"):
            said.append(f"N={n:,}: no run yet")
            verdicts.append(None)
            continue
        share = found[n]["read_along"] / found[n]["runs"]
        verdicts.append(share >= ALONG_AT_LEAST)
        said.append(f"N={n:,}: {found[n]['read_along']:,} of {found[n]['runs']:,} runs read along their course ({_pct(share)})")
    holds = False if any(v is False for v in verdicts) else (True if all(v is True for v in verdicts) else None)
    return _judge(holds, "; ".join(said) + f": the bar {_pct(ALONG_AT_LEAST)} at each")


def classes(class_rows) -> dict:
    rows = list(class_rows)
    laws = sum(int(row.get("laws") or 0) for row in rows)
    projected: collections.Counter = collections.Counter()
    another = 0
    for row in rows:
        for name, count in (row.get("projection_916") or {}).items():
            projected[str(name)] += int(count)
        words = row.get("words") or []
        if "another" in words[:2]:
            another += int(row.get("laws") or 0)
    top = projected.most_common(1)
    return {"classes": len(rows), "laws": laws, "top_916": top[0] if top else None, "another_from_empty_or_random": another,
            "by_916": dict(projected.most_common(10))}


def p6(found: dict) -> dict:
    if not found["laws"] or found["top_916"] is None:
        return _judge(None, "no law classed yet")
    name, count = found["top_916"]
    keeps = name.startswith("keeps ") and ";" not in name
    share = found["another_from_empty_or_random"] / found["laws"]
    return _judge(keeps and share <= ANOTHER_AT_MOST,
                  f"the most common class under 916 is \"{name}\" ({count:,} of {found['laws']:,} classed laws): "
                  f"{'a lattice kept' if keeps else 'not a lattice kept alone'}; of the classed laws "
                  f"{found['another_from_empty_or_random']:,} read another dimension from empty or random "
                  f"({_pct(share)}, the bar {_pct(ANOTHER_AT_MOST)})")


def fetch(path: Path, more=()) -> dict[str, bytes]:
    from graph_scale_dynamics.operations import dex as D
    found = D.files(Path(path), MEMBERS + tuple(more))
    missing = [name for name in C.MEMBERS if name not in found]
    if missing:
        raise ValueError(f"{path} is no study bundle with tables: {', '.join(missing)} missing")
    return found


def read(path: Path, base: dict, found: dict | None = None) -> dict:
    found = fetch(path) if found is None else found
    study = json.loads(found["study.json"])
    census = C.census(found, name=Path(path).name)
    drawn = draw(_rows(found["tables/laws.ndjson.gz"]), blind_campaigns(study))
    kept = records(_rows(found.get("tables/chains.ndjson.gz")))
    read_along = along(_rows(found.get("tables/chains.ndjson.gz")))
    classed = classes(_rows(found.get("tables/classes.ndjson.gz")))
    zones = sum(1 for _ in _rows(found.get("tables/zones.ndjson.gz")))
    judged = {"P1": p1(drawn),
              "P2": certified_against(census, base, ZERO_T, ZERO_T_SIZES, below=ZERO_T_BELOW),
              "P3": certified_against(census, base, EQUILIBRIUM, EQUILIBRIUM_SIZES, above=EQUILIBRIUM_ABOVE),
              "P4": p4(kept), "P5": p5(read_along), "P6": p6(classed)}
    ours = str(study.get("study_id")) == STUDY
    return {"contract": CONTRACT, "bundle": Path(path).name, "study": str(study.get("study_id")),
            "build_number": study.get("build_number"), "built_utc": study.get("built_utc"), "judged": ours,
            "said": None if ours else f"this bundle is study {study.get('study_id')}'s, not 188's: its numbers are "
                                      "read and set beside 187's, and nothing is judged",
            "predictions": judged,
            "reported": {"blind_draw": drawn, "census": census["by_regime_and_n"], "classed": census["classed"],
                         "chain_rows": kept, "read_along": {str(n): v for n, v in read_along.items()},
                         "classes": classed, "zones": zones}}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_188_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle, its .tar.zst or its folder")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    base = json.loads((ROOT / BASE).read_text(encoding="utf-8"))
    found = read(Path(args.bundle), base)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(f"{found['bundle']}: study {found['study']}, build {found['build_number']}, built {found['built_utc']}")
    if found["said"]:
        print(found["said"])
    for name in PREDICTED:
        verdict = found["predictions"][name]
        word = {True: "holds", False: "fails", None: "not yet"}[verdict["holds"]] if found["judged"] else "read"
        print(f"{name} {word}: {verdict['read']}")
    reported = found["reported"]
    print(f"reported: {reported['zones']} zones, {reported['classes']['classes']} classes of "
          f"{reported['classes']['laws']} laws; read along by size {reported['read_along']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
