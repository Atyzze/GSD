from __future__ import annotations

import collections

from graph_scale_dynamics.classes.reader import whole
from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import frozen_paper as FP

CONTRACT = "gsd-class-regions-1"
NAMED = 8
SAID = ("a region is the laws at zero temperature of which two things are the same on paper: which starts no single move can leave, each a set of inequalities of the weights, and what the degree at "
        "which a node's energy is least comes to. Nothing is run and nothing is fitted. Only laws whose eight starts were all read are counted")


def region_of(spec: dict | None) -> tuple[tuple[str, ...], str] | None:
    if not (spec or {}).get("terms") or not FP.zero_temperature(spec):
        return None
    table = {name: CL.rows_of(spec, name) for name in CL.starts()}
    return None if any(isinstance(rows, str) for rows in table.values()) else (tuple(CL.locked(CL.weights(spec), table)), CL.end_told(spec))


def shown(region: tuple[tuple[str, ...], str]) -> dict:
    return {"locked": list(region[0]), "ends": region[1]}


def table(laws: list[tuple[int, dict, dict]]) -> tuple[list[dict], dict[int, dict]]:
    found: dict[tuple, collections.Counter] = collections.defaultdict(collections.Counter)
    of_class: dict[int, collections.Counter] = collections.defaultdict(collections.Counter)
    for number, words, spec in laws:
        region = region_of(spec) if whole(words.values()) else None
        if region is not None:
            found[region][number] += 1
            of_class[number][region] += 1
    order = sorted(found, key=lambda region: (-sum(found[region].values()), region))
    rows = [{**shown(region), "laws": sum(found[region].values()), "classes": [[number, count] for number, count in _most(found[region])[:NAMED]], "classes_in_all": len(found[region])}
            for region in order]
    pages = {}
    for number, held in of_class.items():
        region, inside = _most(held)[0]
        others = [[other, count] for other, count in _most(found[region]) if other != number]
        pages[number] = {**shown(region), "inside": inside, "laws": sum(held.values()), "regions": len(held), "others": others[:NAMED], "others_in_all": sum(count for _other, count in others)}
    return rows, pages


def _most(counts: collections.Counter) -> list[tuple]:
    return sorted(counts.items(), key=lambda one: (-one[1], one[0]))


__all__ = ["CONTRACT", "SAID", "region_of", "shown", "table"]
