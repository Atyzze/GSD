from __future__ import annotations

import collections
import gzip
import json
from pathlib import Path

CONTRACT = "gsd-certified-census-1"
CERTIFIED = frozenset({"completed", "frozen"})
CLASS_SIZES = (4096, 16384)
COUNTING = ("each law's latest decision record of each size, read from the bundle's decisions table: a size counts "
            "as certified when every seed of it ended completed or frozen, as the rule of 989 says; beside it the "
            "share where every seed ended completed, which is how the handover that asked for the rule counted")
NOT_HERE = ("the campaigns the decision engine does not decide (the zone search, the dex's verify, the push) write no "
            "decision, so their seeds' ends are not in these records")


MEMBERS = ("study.json", "tables/laws.ndjson.gz", "tables/law_class.ndjson.gz", "tables/decisions.ndjson.gz")


def _rows(raw: bytes):
    for line in gzip.decompress(raw).decode("utf-8").splitlines():
        if line.strip():
            yield json.loads(line)


def latest_sizes(decisions) -> dict[tuple[str, int], dict]:
    found: dict[tuple[str, int], dict] = {}
    for row in decisions:
        raw = row.get("inputs_json")
        if not isinstance(raw, str):
            continue
        try:
            inputs = json.loads(raw) or {}
        except ValueError:
            continue
        when = (str(row.get("created_utc") or ""), str(row.get("decision_id") or ""))
        for rung in inputs.get("rungs") or []:
            seeds = [seed.get("termination") for seed in rung.get("seeds") or [] if isinstance(seed, dict)]
            if not seeds or rung.get("n") is None:
                continue
            key = (str(row.get("candidate_id")), int(rung["n"]))
            if key not in found or when > found[key]["when"]:
                found[key] = {"when": when, "ends": seeds}
    return found


def by_regime_and_size(sizes: dict, regime_of: dict) -> list[dict]:
    held: dict[tuple[str, int], list] = collections.defaultdict(list)
    for (law, n), size in sizes.items():
        held[(str(regime_of.get(law) or "not known"), n)].append(size["ends"])
    out = []
    for (regime, n), rows in sorted(held.items()):
        ends = collections.Counter(end or "not recorded" for row in rows for end in row)
        out.append({"regime": regime, "n": n, "sizes": len(rows),
                    "certified": round(sum(all(e in CERTIFIED for e in row) for row in rows) / len(rows), 4),
                    "completed_only": round(sum(all(e == "completed" for e in row) for row in rows) / len(rows), 4),
                    "ends": dict(sorted(ends.items()))})
    return out


def classed(sizes: dict, regime_of: dict, laws) -> dict:
    here = [law for law in laws if all((law, n) in sizes for n in CLASS_SIZES)]

    def certified_at(law: str, n: int) -> bool:
        return all(end in CERTIFIED for end in sizes[(law, n)]["ends"])
    both = [law for law in here if all(certified_at(law, n) for n in CLASS_SIZES)]
    hot = [law for law in here if regime_of.get(law) == "equilibrium"]
    return {"laws": len(laws), "both_class_sizes_in_these_records": len(here), "both_certified": len(both),
            "equilibrium_with_both_sizes_here": len(hot),
            "equilibrium_with_a_certified_class_size": sum(any(certified_at(law, n) for n in CLASS_SIZES) for law in hot)}


def of_bundle(path: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    found = D.files(Path(path), MEMBERS)
    missing = [name for name in MEMBERS if name not in found]
    if missing:
        raise ValueError(f"{path} is no study bundle with tables: {', '.join(missing)} missing")
    return census(found, name=Path(path).name)


def census(found: dict[str, bytes], *, name: str) -> dict:
    study = json.loads(found["study.json"])
    laws_rows = list(_rows(found["tables/laws.ndjson.gz"]))
    regime_of = {str(row["candidate_id"]): row.get("regime") for row in laws_rows}
    codes = {str(row.get("code")): str(row["candidate_id"]) for row in laws_rows if row.get("code")}
    laws = sorted({codes.get(str(row["law"]), str(row["law"])) for row in _rows(found["tables/law_class.ndjson.gz"])})
    sizes = latest_sizes(_rows(found["tables/decisions.ndjson.gz"]))
    from graph_scale_dynamics.scaleflow import certified
    return {"contract": CONTRACT, "bundle": name, "study": str(study.get("study_id")),
            "build_number": study.get("build_number"), "built_utc": study.get("built_utc"),
            "rule": certified.RULE, "certified_under": certified.CONTRACT, "counting": COUNTING, "not_here": NOT_HERE,
            "laws": len({law for law, _ in sizes}), "sizes": len(sizes),
            "by_regime_and_n": by_regime_and_size(sizes, regime_of), "classed": classed(sizes, regime_of, laws)}


__all__ = ["CERTIFIED", "CLASS_SIZES", "CONTRACT", "MEMBERS", "by_regime_and_size", "census", "classed",
           "latest_sizes", "of_bundle"]
