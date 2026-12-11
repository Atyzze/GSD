from __future__ import annotations

import collections
import math
from graph_scale_dynamics.domain.names import EXPONENTS

DIMENSIONS = {1: "periodic_ring", 2: "periodic_square_lattice", 3: "periodic_cubic_lattice",
              4: "periodic_hypercubic_lattice_4d"}


def references(table: dict | None) -> dict[int, dict[str, dict[int, float]]]:
    found: dict = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for cell in ((table or {}).get("cells") or {}).values():
        for dimension, family in DIMENSIONS.items():
            if cell.get("family") != family:
                continue
            for probe in EXPONENTS:
                channel = (cell.get("channels") or {}).get(probe) or {}
                if channel.get("valid") and channel.get("value") is not None:
                    found[dimension][probe][int(cell["n"])].append(float(channel["value"]))
    return {d: {p: {n: sum(v) / len(v) for n, v in by_n.items()} for p, by_n in probes.items()}
            for d, probes in found.items()}


def reference_at(refs: dict, dimension: int, probe: str, n: int) -> float | None:
    by_n = (refs.get(dimension) or {}).get(probe) or {}
    if not by_n:
        return None
    return by_n[min(by_n, key=lambda size: abs(math.log(size / n)))]


def anchor_of(reading: dict, refs: dict) -> int | None:
    from graph_scale_dynamics.observability import schemes as S
    best = None
    for dimension in sorted(refs):
        held, worst, seen = True, 0.0, 0
        for probe in EXPONENTS:
            value = reading["exponents"].get(probe)
            ref = reference_at(refs, dimension, probe, int(reading["n"]))
            if value is None or ref is None:
                continue
            seen += 1
            gap = abs(float(value[0]) - ref) / S.margin_of(probe, value, [ref, None], int(reading["n"]))
            worst = max(worst, gap)
            held = held and gap <= 1.0
        if held and seen and (best is None or worst < best[1]):
            best = (dimension, worst)
    return None if best is None else best[0]


def distance(a: dict, b: dict) -> float:
    from graph_scale_dynamics.observability import schemes as S
    if a["state"] != b["state"]:
        return math.inf
    worst = 0.0
    for probe in EXPONENTS:
        x, y = a["exponents"].get(probe), b["exponents"].get(probe)
        if (x is None) != (y is None):
            return math.inf
        if x is None:
            continue
        worst = max(worst, abs(float(x[0]) - float(y[0])) / S.margin_of(probe, x, y, max(a["n"], b["n"])))
    return worst


def key_of(reading: dict) -> tuple:
    return reading["law"], reading["start"]


def pattern(reading: dict) -> str:
    return "".join("-" if reading["exponents"].get(probe) is None else "x" for probe in EXPONENTS)


def linked(members: list[dict], prefix: str) -> dict[tuple, str]:
    import numpy as np
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import squareform
    members = sorted(members, key=key_of)
    if len(members) == 1:
        return {key_of(members[0]): f"{prefix} 1"}
    size = len(members)
    matrix = np.zeros((size, size))
    for i in range(size):
        for j in range(i + 1, size):
            matrix[i, j] = matrix[j, i] = min(distance(members[i], members[j]), 1e6)
    labels = fcluster(linkage(squareform(matrix, checks=False), method="complete"), t=1.0, criterion="distance")
    return {key_of(member): f"{prefix} {int(label)}" for member, label in zip(members, labels, strict=True)}


def anchored(readings: list[dict], refs: dict) -> dict[tuple, str]:
    from graph_scale_dynamics.operations import universality as U
    out, rest = {}, collections.defaultdict(list)
    for reading in readings:
        if reading["state"] not in U.READ_STATES:
            out[key_of(reading)] = reading["state"]
            continue
        dimension = anchor_of(reading, refs)
        if dimension is not None:
            out[key_of(reading)] = f"{reading['state']} d{dimension}"
        else:
            rest[(reading["state"], pattern(reading))].append(reading)
    for (state, read), members in sorted(rest.items()):
        out.update(linked(members, f"{state} unanchored {read}"))
    return out
