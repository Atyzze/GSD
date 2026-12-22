from __future__ import annotations

import json
import random
from pathlib import Path

BASE = (64, 256, 1024, 4096)
OPS = ("degree_anchor", "square_count", "triangle_count", "wedge_count", "edge_count", "degree_square_sum")


def _law_numbers(rng: random.Random, whole: bool) -> dict:
    k = float(rng.choice((3, 4, 5, 6))) if whole else round(rng.uniform(2.6, 6.4), 3)
    return {"k": k, "d_s": rng.uniform(1.0, 4.0)}


def _phenotype(rng: random.Random, numbers: dict, extension: bool) -> dict:
    probes = {p: [] for p in ("d_s", "d_V", "d_B", "d_w")}
    errors = {p: [] for p in probes}
    per_n = {}
    for i, n in enumerate(BASE):
        d_s = numbers["d_s"] + 0.1 * i + rng.uniform(-0.2, 0.2)
        values = {"d_s": d_s, "d_V": d_s + rng.uniform(-0.4, 0.4), "d_B": d_s + rng.uniform(-0.6, 0.3),
                  "d_w": rng.choice((2.0, 2.5)) + rng.uniform(-0.1, 0.1)}
        if i == 0:
            values["d_B"] = None
        for p, v in values.items():
            probes[p].append(v)
            errors[p].append(None if v is None else rng.uniform(0.01, 0.2))
        per_n[str(n)] = {"mean_degree": numbers["k"] + (0.0 if float(numbers["k"]).is_integer() else rng.uniform(-0.01, 0.01)),
                         "max_degree": int(numbers["k"]) + 3,
                         "census": {"squares": {"mean": rng.uniform(0, 2) * n}, "triangles": {"mean": rng.uniform(0, 0.5) * n},
                                    "spectral_gap": {"mean": rng.uniform(0.0001, 0.05)},
                                    "assortativity": {"mean": rng.uniform(-0.3, 0.3)},
                                    "largest_component_diameter": {"mean": float(rng.randint(5, 40))}}}
    ph = {"base_sizes": list(BASE), "probe_vectors": probes, "probe_se_vectors": errors, "per_n": per_n,
          "clustering_vector": [rng.uniform(0, 0.3) for _ in BASE],
          "half_volume_radius_vector": [2.0 + i for i, _ in enumerate(BASE)],
          "connected_fraction_vector": [1.0 for _ in BASE], "two_core_fraction_vector": [0.9 for _ in BASE]}
    if extension:
        d_s = numbers["d_s"] + 0.5
        ph.update({"extension_sizes": [16384], "extension_probe_vectors": {"d_s": [d_s], "d_V": [d_s], "d_B": [None],
                                                                          "d_w": [None]},
                   "extension_probe_se_vectors": {"d_s": [0.1], "d_V": [0.1], "d_B": [None], "d_w": [None]},
                   "extension_mean_degree_vector": [numbers["k"]], "extension_clustering_vector": [0.01],
                   "extension_half_volume_radius_vector": [9.0], "extension_connected_fraction_vector": [1.0]})
    return ph


def calibration_table() -> dict:
    cells = {}
    for family, (d_s, k) in {"periodic_square_lattice": (1.9, 4.0), "periodic_cubic_lattice": (2.8, 6.0)}.items():
        for n in (64, 256, 1024):
            for seed in range(3):
                value = d_s + 0.02 * seed + (0.05 if n == 1024 else 0.0)
                cells[f"{family}|{n}|{seed}"] = {
                    "family": family, "n": n, "status": "ok", "structure": {"mean_degree": k},
                    "channels": {p: {"valid": True, "value": value + (0.1 if p == "d_w" else 0.0)}
                                 for p in ("d_s", "d_V", "d_B", "d_w")}}
    return {"contract": "a made-up table", "cells": cells}
