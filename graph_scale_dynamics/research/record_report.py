from __future__ import annotations

from collections import defaultdict




CHAIN_EXTRAS = ("half_volume_radius", "kappa")


def _chain_extras(metrics: dict, chain: str) -> dict:
    from graph_scale_dynamics.domain.chain_list import of_chain, probes_of
    curvature = of_chain(metrics.get("curvature"), "given" if chain == "given" else "empty") or {}
    radius = ((probes_of(metrics, "given") or {}) if chain == "given" else metrics).get("half_volume_radius")
    return {"half_volume_radius": radius if isinstance(radius, (int, float)) else None,
            "kappa": curvature.get("mean") if curvature.get("measured") else None}


def _probe_table(per_n: dict, seeds: dict) -> dict:
    return {str(n): {probe: ({"mean": round(sum(v) / len(v), 4), "valid": len(v), "seeds": seeds[n]}
                             if (v := per_n[n].get(probe)) else {"mean": None, "valid": 0, "seeds": seeds[n]})
                     for probe in ("d_s", "d_V", "d_B", "d_w", *CHAIN_EXTRAS)}
            for n in sorted(seeds)}


def _given_probes_by_law(by_law: dict) -> dict:
    from graph_scale_dynamics.measurements.analysis import select_best_runs
    out: dict = {}
    for law, rows in by_law.items():
        per_n: dict = defaultdict(lambda: defaultdict(list))
        seeds: dict = defaultdict(int)
        kept = [r for r in rows if not ((((r.get("metrics") or {}).get("health") or {}).get("sampler") or {})
                                        .get("sampler_audit"))]
        for row in select_best_runs(kept):
            from graph_scale_dynamics.domain.chain_list import probes_of
            probes = probes_of(row.get("metrics"), "given")
            if not isinstance(probes, dict):
                continue
            n = int(row["n"])
            seeds[n] += 1
            for probe in ("d_s", "d_V", "d_B", "d_w"):
                block = probes.get(probe) or {}
                if block.get("valid") and isinstance(block.get("value"), (int, float)):
                    per_n[n][probe].append(float(block["value"]))
            for name, value in _chain_extras(row.get("metrics") or {}, "given").items():
                if value is not None:
                    per_n[n][name].append(float(value))
        if seeds:
            out[law] = _probe_table(per_n, seeds)
    return out


def _from_empty_probes_by_law(by_law: dict) -> dict:
    from graph_scale_dynamics.measurements.analysis import select_best_runs
    from graph_scale_dynamics.scaleflow.one_shot import PROBE_VALUE
    out: dict = {}
    for law, rows in by_law.items():
        per_n: dict = defaultdict(lambda: defaultdict(list))
        seeds: dict = defaultdict(int)
        kept = [r for r in rows if not ((((r.get("metrics") or {}).get("health") or {}).get("sampler") or {})
                                        .get("sampler_audit"))]
        for row in select_best_runs(kept):
            metrics = row.get("metrics") or {}
            n = int(row["n"])
            seeds[n] += 1
            for probe, key in PROBE_VALUE.items():
                block = metrics.get(probe) or {}
                if block.get("valid") and isinstance(block.get(key), (int, float)):
                    per_n[n][probe].append(float(block[key]))
            for name, value in _chain_extras(metrics, "empty").items():
                if value is not None:
                    per_n[n][name].append(float(value))
        if seeds:
            out[law] = _probe_table(per_n, seeds)
    return out

