from __future__ import annotations

from collections import defaultdict

OUTCOME_AT = 65536


def kappa_by_law(measurements: list[dict] | None) -> dict:
    latest: dict = {}
    for row in measurements or []:
        if row.get("n") is None:
            continue
        key = (str(row.get("candidate_id")), int(row["n"]), row.get("seed"))
        if key not in latest or str(row.get("created_utc") or "") >= str(latest[key].get("created_utc") or ""):
            latest[key] = row
    values: dict = defaultdict(lambda: defaultdict(list))
    for (law, n, _seed), row in latest.items():
        reading = (((row.get("metrics") or {}).get("curvature") or {}).get("empty")) or {}
        if reading.get("measured") and isinstance(reading.get("mean"), (int, float)):
            values[law][n].append(float(reading["mean"]))
    return {law: {n: round(sum(v) / len(v), 5) for n, v in sorted(by_n.items())} for law, by_n in values.items()}


def outcome_by_law(measurements: list[dict] | None, *, outcome_at: int = OUTCOME_AT) -> dict:
    from graph_scale_dynamics.research.structure_reading import law_structure
    by_law: dict = defaultdict(list)
    for row in measurements or []:
        if row.get("n") is not None and int(row["n"]) <= outcome_at:
            by_law[str(row.get("candidate_id"))].append(row)
    return {law: law_structure(rows).get("finite_dimension") for law, rows in by_law.items()
            if any(int(r["n"]) == outcome_at for r in rows)}
