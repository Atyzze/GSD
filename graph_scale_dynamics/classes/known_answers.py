from __future__ import annotations

import collections

CONTRACT = "gsd-class-anchors-1"
CRITERION = "class_anchors_criterion_1.json"


def reading_of(cell: dict) -> dict:
    from graph_scale_dynamics.classes.outcomes import EXPONENTS
    channels = cell.get("channels") or {}
    exponents = {}
    for probe in EXPONENTS:
        channel = channels.get(probe) or {}
        exponents[probe] = ([float(channel["value"]), channel.get("se")]
                            if channel.get("valid") and channel.get("value") is not None else None)
    return {"law": str(cell.get("family")), "start": str(cell.get("seed")), "state": "kept", "n": int(cell["n"]),
            "exponents": exponents}


def anchors(table: dict, from_n: int) -> dict[str, list[dict]]:
    from graph_scale_dynamics.classes.outcomes import anchor_of, references
    refs = references(table)
    out: dict[str, list[dict]] = collections.defaultdict(list)
    for key, cell in sorted((table.get("cells") or {}).items()):
        if int(cell.get("n") or 0) < int(from_n) or cell.get("status") not in (None, "ok"):
            continue
        reading = reading_of(cell)
        read = sum(1 for value in reading["exponents"].values() if value is not None)
        out[str(cell.get("family"))].append({"cell": key, "n": reading["n"], "probes": read,
                                             "anchor": anchor_of(reading, refs) if read else None})
    return out


def judged(table: dict, criterion: dict) -> dict:
    found = anchors(table, criterion["from_n"])
    broken: dict[str, list] = {"A1": [], "A2": [], "A3": []}
    for family, dimension in criterion["dimensions"].items():
        for cell in found.get(family) or []:
            if cell["probes"] >= 2 and cell["anchor"] != dimension:
                broken["A1"].append({"family": family, **cell})
    for name in ("A2", "A3"):
        for family in criterion["without"][name]:
            broken[name] += [{"family": family, **cell} for cell in found.get(family) or [] if cell["anchor"] is not None]
    by_family = {family: {"cells": len(cells), "read": sum(1 for c in cells if c["probes"] >= 2),
                          "anchors": dict(collections.Counter(str(c["anchor"]) for c in cells))}
                 for family, cells in sorted(found.items())}
    holds = {name: not cells for name, cells in broken.items()}
    return {"contract": CONTRACT, "criterion": criterion["contract"], "holds": holds, "passes": all(holds.values()),
            "failing": [name for name, value in holds.items() if not value],
            "broken": {name: cells[:40] for name, cells in broken.items() if cells},
            "broken_counts": {name: len(cells) for name, cells in broken.items()}, "by_family": by_family}
