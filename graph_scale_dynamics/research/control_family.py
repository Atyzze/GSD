from __future__ import annotations

from graph_scale_dynamics.research import giant_degree as GD
from graph_scale_dynamics.research.numeric import finite as _finite
from graph_scale_dynamics.research.refused_rungs import masked
from graph_scale_dynamics.scaleflow.probes import PROBES, bucket_for_rung

CONTROL_MATCH_MIN_RUNGS = 3
CONTROL_MATCH_TOLERANCE_MULTIPLIER = 3.0
CONTROL_MATCH_ABSOLUTE_FLOOR = 0.12
CONTROL_MATCH_DEGREE_RELATIVE = 0.10
CONTROL_MATCH_AMBIGUITY_MARGIN = 0.33

CONTROL_FAMILY_MEAN_DEGREE = {
    "periodic_ring": 2.0,
    "periodic_square_lattice": 4.0,
    "periodic_triangular_lattice": 6.0,
    "periodic_honeycomb_lattice": 3.0,
    "periodic_cubic_lattice": 6.0,
    "periodic_hypercubic_lattice_4d": 8.0,
    "sierpinski_gasket": 4.0,
    "sierpinski_carpet": 4.0,
    "uniform_random_tree": 2.0,
    "balanced_binary_tree": 2.0,
    "random_3_regular": 3.0,
    "random_4_regular": 4.0,
    "erdos_renyi_sparse": 2.77,
    "erdos_renyi_mid": 3.18,
    "erdos_renyi_dense": 4.08,
    "erdos_renyi_degree_2": 2.40,
    "erdos_renyi_degree_6": 6.01,
}


def control_family_reference(calibration_table: dict | None) -> dict:
    from graph_scale_dynamics.calibration import cell_is_current
    cells = (calibration_table or {}).get("cells") or {}
    acc: dict[str, dict[int, dict[str, list]]] = {}
    for cell in (cells.values() if isinstance(cells, dict) else cells):
        if str(cell.get("status") or "ok") != "ok" or not cell_is_current(cell):
            continue
        family = str(cell.get("family") or "")
        n = int(cell.get("n") or 0)
        if family not in CONTROL_FAMILY_MEAN_DEGREE or n <= 0:
            continue
        for probe, channel in (cell.get("channels") or {}).items():
            if not isinstance(channel, dict) or not channel.get("valid"):
                continue
            value = _finite(channel.get("value"))
            if value is None:
                continue
            acc.setdefault(family, {}).setdefault(n, {}).setdefault(probe, []).append(
                (value, _finite(channel.get("se")) or 0.0))
    reference: dict[str, dict[int, dict[str, dict]]] = {}
    for family, by_n in acc.items():
        for n, probes in by_n.items():
            for probe, values in probes.items():
                mean = sum(v for v, _ in values) / len(values)
                se = max((s for _, s in values), default=0.0)
                reference.setdefault(family, {}).setdefault(n, {})[probe] = {"mean": mean, "se": se}
    return reference


def control_family_match(probe_vectors: dict, mean_degree_vector: list | None,
                         sizes: list[int] | None, reference: dict | None,
                         *, probe_se_vectors: dict | None = None) -> dict:
    result: dict = {"family": None, "rungs_matched": 0, "candidates": {}}
    if not reference or not sizes:
        return result
    degrees = list(mean_degree_vector or [])
    for family, by_n in reference.items():
        target_degree = CONTROL_FAMILY_MEAN_DEGREE.get(family)
        matched = 0
        disagreed = False
        worst = 0.0
        compared_indices: set[int] = set()
        for i, n in enumerate(sizes):
            cell = by_n.get(int(n))
            if not cell:
                continue
            degree = _finite(degrees[i]) if i < len(degrees) else None
            if target_degree is not None and degree is not None \
                    and abs(degree - target_degree) > CONTROL_MATCH_DEGREE_RELATIVE * target_degree:
                disagreed = True
                break
            compared = 0
            for probe, ref in cell.items():
                values = list((probe_vectors or {}).get(probe) or [])
                value = _finite(values[i]) if i < len(values) else None
                if value is None:
                    continue
                ses = list((probe_se_vectors or {}).get(probe) or [])
                se = (_finite(ses[i]) if i < len(ses) else None) or 0.0
                tolerance = max(CONTROL_MATCH_ABSOLUTE_FLOOR,
                                CONTROL_MATCH_TOLERANCE_MULTIPLIER * (se + float(ref["se"])))
                deviation = abs(value - float(ref["mean"]))
                worst = max(worst, deviation / tolerance)
                compared += 1
                if deviation > tolerance:
                    disagreed = True
                    break
            if disagreed:
                break
            if compared:
                matched += 1
                compared_indices.add(i)
        top_index = max((i for probe in (probe_vectors or {})
                         for i, v in enumerate((probe_vectors or {}).get(probe) or [])
                         if _finite(v) is not None), default=None)
        top_compared = (top_index is not None and top_index < len(sizes)
                        and bool(by_n.get(int(sizes[top_index]))) and top_index in compared_indices)
        result["candidates"][family] = {"rungs_matched": matched, "disagreed": disagreed,
                                        "top_rung_compared": top_compared,
                                        "worst_deviation_over_tolerance": round(worst, 3)}
    survivors = [(name, c) for name, c in result["candidates"].items()
                 if not c["disagreed"] and c["top_rung_compared"]
                 and c["rungs_matched"] >= CONTROL_MATCH_MIN_RUNGS]
    survivors.sort(key=lambda item: (item[1]["worst_deviation_over_tolerance"],
                                     -item[1]["rungs_matched"]))
    result["survivors"] = [{"family": n, "deviation": c["worst_deviation_over_tolerance"],
                            "rungs_matched": c["rungs_matched"]} for n, c in survivors]
    if survivors:
        best_name, best = survivors[0]
        rivals = [n for n, c in survivors[1:]
                  if c["worst_deviation_over_tolerance"] - best["worst_deviation_over_tolerance"]
                  <= CONTROL_MATCH_AMBIGUITY_MARGIN]
        result["ambiguous_with"] = rivals
        if rivals:
            result["family"] = None
            result["rungs_matched"] = 0
            result["reading"] = (
                f"this law fits {best_name} at deviation "
                f"{best['worst_deviation_over_tolerance']} and also fits "
                f"{', '.join(rivals)} within {CONTROL_MATCH_AMBIGUITY_MARGIN} of that. "
                "The instrument cannot separate them here, so no family is named; "
                "a deeper rung is what would separate them, not a tie-break")
        else:
            result["family"] = best_name
            result["rungs_matched"] = best["rungs_matched"]
            result["deviation"] = best["worst_deviation_over_tolerance"]
            result["reading"] = (
                f"best fit among {len(survivors)} surviving candidate(s), at deviation "
                f"{best['worst_deviation_over_tolerance']} over the next at "
                f"{survivors[1][1]['worst_deviation_over_tolerance'] if len(survivors) > 1 else '-'}")
    return result


def vectors_of_phenotype(phenotype: dict) -> dict:
    base = [int(n) for n in phenotype.get("base_sizes") or []]
    beyond = [int(n) for n in phenotype.get("extension_sizes") or [] if not base or int(n) > base[-1]]
    halves = ((base, "", phenotype.get("per_n") or {}), (beyond, "extension_", phenotype.get("extension_per_n") or {}))

    def of_probe(probe: str, vector: str, field: str) -> list:
        out = []
        for rungs, prefix, cells in halves:
            stored = list((phenotype.get(prefix + vector) or {}).get(probe) or [])
            out += stored if len(stored) == len(rungs) else [
                ((cells.get(str(n)) or {}).get("probes") or {}).get(probe, {}).get(field) for n in rungs]
        return out

    def of_law(vector: str, field: str) -> list:
        out = []
        for rungs, prefix, cells in halves:
            stored = list(phenotype.get(prefix + vector) or [])
            out += stored if len(stored) == len(rungs) else [_finite((cells.get(str(n)) or {}).get(field)) for n in rungs]
        return out
    probes = sorted(set(PROBES) | set(phenotype.get("probe_vectors") or {}) | set(phenotype.get("extension_probe_vectors") or {}))
    return {"sizes": base + beyond, "values": {probe: of_probe(probe, "probe_vectors", "value") for probe in probes},
            "errors": {probe: of_probe(probe, "probe_se_vectors", "se") for probe in probes},
            "d_s_buckets": of_probe("d_s", "probe_bucket_vectors", "bucket"),
            "degrees": of_law("mean_degree_vector", "mean_degree"), "giant_degrees": GD.phenotype_giant_degrees(phenotype)}


def vectors_of_rungs(rows: list[dict], connectivity_floor: float | None = None) -> dict:
    out = {"sizes": [int(row["n"]) for row in rows], "values": {probe: [] for probe in PROBES}, "errors": {probe: [] for probe in PROBES},
           "d_s_buckets": [], "degrees": [], "giant_degrees": []}
    for row in rows:
        summary = row.get("summary") or {}
        node = lambda key: summary.get(key) if isinstance(summary.get(key), dict) else {}  # noqa: E731
        for probe in PROBES:
            out["values"][probe].append(_finite(node(probe).get("mean")))
            out["errors"][probe].append(_finite(node(probe).get("se")))
        out["degrees"].append(_finite(node("mean_degree").get("mean")))
        out["giant_degrees"].append(_finite(node("giant_mean_degree").get("mean")))
        value, codes = out["values"]["d_s"][-1], dict((summary.get("probe_refusals") or {}).get("d_s") or {})
        read = {"valid": value is not None}
        if value is None and codes:
            read["refusal"] = max(sorted(codes), key=lambda code: codes[code])
        connected = _finite(node("connected_fraction").get("mean"))
        bucket = bucket_for_rung(read if value is not None or codes else None, terminal_classification=row.get("terminal_classification"),
                                 connectivity_floor_failed=connectivity_floor is not None and connected is not None
                                 and connected < float(connectivity_floor))
        out["d_s_buckets"].append(bucket.value if bucket else None)
    return out


def family_of(vectors: dict, reference: dict | None) -> str | None:
    degrees, _used = GD.line_degrees(vectors["degrees"], vectors["giant_degrees"])
    found = control_family_match(vectors["values"], degrees, vectors["sizes"], reference, probe_se_vectors=vectors["errors"])
    return found.get("family")


def broken_plateau(vectors: dict) -> dict | None:
    from graph_scale_dynamics.research import plateau_break
    found = plateau_break.breaks(vectors["sizes"], masked(vectors["values"]["d_s"], vectors["d_s_buckets"]), vectors["errors"]["d_s"],
                                 vectors["degrees"])
    return found[-1] if found else None
