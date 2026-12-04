from __future__ import annotations

import collections
import gzip
import hashlib
import json
from pathlib import Path

CONTRACT = "gsd-data-audit-1"
SCIENCE = ("d_s", "d_V", "d_B", "d_w", "mean_degree", "half_volume_radius", "connected_fraction", "clustering",
           "two_core_fraction", "small_world_fraction", "effective_samples")
CHAIN_BITS = ("law", "n", "seed", "chain", "moves", "accepted_moves", "final_edges", "max_degree", "work_units")
FROM_N = 4096


def rows(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def duplicates(root: Path) -> dict:
    by_digest: dict[str, list[Path]] = collections.defaultdict(list)
    total = 0
    for path in sorted(Path(root).rglob("*")):
        if path.is_file():
            total += path.stat().st_size
            by_digest[hashlib.sha256(path.read_bytes()).hexdigest()].append(path)
    repeated = [(paths, paths[0].stat().st_size) for paths in by_digest.values() if len(paths) > 1]
    wasted = sum(size * (len(paths) - 1) for paths, size in repeated)
    largest = sorted(repeated, key=lambda item: -item[1] * (len(item[0]) - 1))[:5]
    return {"bytes": total, "files": sum(len(paths) for paths in by_digest.values()),
            "bytes_in_copies": wasted,
            "most_copied": [{"name": paths[0].name, "copies": len(paths), "bytes_each": size} for paths, size in largest]}


def seeds(root: Path) -> dict:
    found: dict[tuple, list[dict]] = collections.defaultdict(list)
    ran, not_ran = collections.Counter(), collections.Counter()
    for row in rows(Path(root) / "tables" / "chains.ndjson.gz"):
        if row.get("evidence") not in (None, "compact"):
            continue
        key = (row["campaign_id"], row["candidate_id"], row["n"], row["seed"], row.get("replicate", 0))
        found[key].append(row)
        (ran if row.get("ran") else not_ran)[row["chain"]] += 1
    skipped = capped = mixed = 0
    shares: dict = collections.defaultdict(lambda: collections.defaultdict(list))
    for (_campaign, _law, n, _seed, _replicate), chains in found.items():
        missing = any(not chain.get("ran") for chain in chains)
        skipped += missing
        empty = next((chain for chain in chains if chain["chain"] == "empty"), None)
        capped += bool(missing and empty is not None and empty.get("ended_at_cap"))
        mixed += len({chain.get("sweeps_multiplier") for chain in chains if chain.get("ran")}) > 1
        peaks = {chain["chain"]: max(chain.get("peak_edges") or 0, chain.get("final_edges") or 0)
                 for chain in chains if chain.get("ran")}
        whole = sum(peaks.values())
        if whole > 0 and int(n) >= FROM_N:
            for start, edges in peaks.items():
                shares[int(n)][start].append(edges / whole)
    largest = {str(n): round(max(max(v) for v in by.values()), 3) for n, by in shares.items()}
    return {"seeds": len(found), "chains_run": dict(ran), "chains_not_run": dict(not_ran),
            "seeds_a_chain_not_run": skipped, "of_them_empty_at_the_cap": capped, "seeds_at_two_multipliers": mixed,
            "edge_share_by_start": {str(n): {s: round(sum(v) / len(v), 3) for s, v in sorted(by.items())}
                                    for n, by in sorted(shares.items())},
            "largest_one_chain_share": largest}


def endings(root: Path) -> dict:
    ended, budget, total = collections.Counter(), 0, 0
    for path in sorted(Path(root).glob("campaign_*_reports_*/28-decision-engine.json")):
        body = json.loads(path.read_text(encoding="utf-8")).get("body") or {}
        table = body.get("seeds") or {}
        columns = table.get("columns") or []
        if "ended" not in columns:
            continue
        at_end, at_budget = columns.index("ended"), columns.index("budget_ended")
        for row in table.get("rows") or []:
            total += 1
            ended[str(row[at_end])] += 1
            budget += bool(row[at_budget])
    return {"seeds": total, "ended": dict(ended.most_common()), "ended_on_the_budget": budget}


def dex_rows(folder: Path) -> dict:
    folder = Path(folder)
    out: dict = {}
    if (folder / "readings.ndjson.gz").is_file():
        readings = list(rows(folder / "readings.ndjson.gz"))
        keys = {(r["law"], r["n"], tuple(r.get("seed_list") or []),
                 tuple(round(r[q], 9) if isinstance(r.get(q), float) else r.get(q) for q in SCIENCE)) for r in readings}
        out["readings"] = {"rows": len(readings), "distinct": len(keys)}
    if (folder / "chains.ndjson.gz").is_file():
        chains = list(rows(folder / "chains.ndjson.gz"))
        records: dict = collections.defaultdict(set)
        for chain in chains:
            records[tuple(chain.get(f) for f in CHAIN_BITS[:4])].add(tuple(chain.get(f) for f in CHAIN_BITS[4:]))
        out["chains"] = {"rows": len(chains), "distinct": len({tuple(c.get(f) for f in CHAIN_BITS) for c in chains}),
                         "chain_runs": len(records), "with_two_records": sum(1 for v in records.values() if len(v) > 1)}
    dex = folder / "dex.json"
    if dex.is_file():
        document = json.loads(dex.read_text(encoding="utf-8"))
        out["dex"] = {"bytes": dex.stat().st_size, "zones": len(document.get("zones") or []),
                      "laws": sum(len(z.get("laws") or {}) for z in document.get("zones") or []),
                      "science": sorted((document.get("science") or {}).keys())}
    return out


def focus(root: Path) -> dict:
    path = Path(root) / "focus.json"
    if not path.is_file():
        return {}
    document = json.loads(path.read_text(encoding="utf-8"))
    sizes = {key: len(json.dumps(value)) for key, value in document.items()} if isinstance(document, dict) else {}
    return {"bytes": path.stat().st_size, "keys": len(sizes),
            "largest": sorted(sizes.items(), key=lambda item: -item[1])[:8]}


def audit(bundle: Path | None = None, dex_folder: Path | None = None) -> dict:
    out: dict = {"contract": CONTRACT}
    if bundle is not None:
        out["bundle"] = {"files": duplicates(bundle), "seeds": seeds(bundle), "endings": endings(bundle),
                         "focus": focus(bundle)}
    if dex_folder is not None:
        out["dex"] = dex_rows(dex_folder)
    return out
