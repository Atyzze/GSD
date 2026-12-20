from __future__ import annotations

import collections
import math

from graph_scale_dynamics.domain.names import LATTICES, TWINS

CONTRACT = "gsd-richer-words-1"
ON_PIECES, ON_A_GIANT = "on pieces", "on a giant"
PIECES_BELOW = 0.5
APART, MEET = "apart", "meet"
SAID = ("each start's six-word word with what it holds beside it, deciding nothing: a dark start by why (in pieces, a random "
        "graph at its degree by the catalogue's bound, unread otherwise: operations/compressed_classes.dark_of), a line on "
        "pieces or on a giant (its largest piece under half the graph, the rule's own bound), and every start's shape from "
        "its curvature (observability/schemes.shape_by_curvature); the class of six words is not changed by them")


def _first(block) -> float | None:
    value = block[0] if isinstance(block, (list, tuple)) and block else block
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) else None


def side_of_a_line(read: dict) -> str:
    from graph_scale_dynamics.observability import conditions as C
    giant = _first(read.get("giant"))
    return ON_PIECES if read.get("did") == C.IN_PIECES or (giant is not None and giant < PIECES_BELOW) else ON_A_GIANT


def of_start(read: dict | None, numbers: dict | None, n, shape: str | None) -> list[str]:
    from graph_scale_dynamics.operations import compressed_classes as K
    from graph_scale_dynamics.research import behaviours as B
    state = (read or {}).get("state")
    out = []
    if state == B.DARK:
        why = K.dark_of(read or {}, numbers or {}, int(n) if n else None)
        if why:
            out.append(why)
    elif state == B.LINE:
        out.append(side_of_a_line(read or {}))
    if shape and state not in (B.EMPTY, None):
        out.append(shape)
    return out


def of_conditions(found: dict | None) -> dict[str, list[str]]:
    from graph_scale_dynamics.observability import schemes as S
    starts = (found or {}).get("starts") or {}
    numbers = (found or {}).get("numbers") or {}
    shapes = (found or {}).get("shapes") or {}
    out = {}
    for start, read in sorted(starts.items()):
        shape = shapes.get(start) or S.shape_by_curvature(numbers.get(start))
        out[start] = of_start(read, numbers.get(start), (found or {}).get("n"), shape)
    return out


def searchable(tags: dict[str, list[str]]) -> list[str]:
    return sorted(f"{start}: {tag}" for start, held in tags.items() for tag in held)


def by_size(by_n: dict[int, dict], spec: dict | None, scheme: str | None = None) -> dict[int, dict]:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import rung_starts
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.research import behaviours as B
    chains = {"rungs": [dict(rung_starts.sides_of_per_start(by_n[n] if "per_start" not in by_n[n] else by_n[n]["per_start"]),
                             n=int(n)) for n in sorted(by_n)]}
    wanted = C.wanted_degree(spec)
    out = {}
    for n in sorted(by_n):
        found = S.enriched(scheme or B.SCHEME, chains, int(n), wanted=wanted)
        if found:
            out[int(n)] = found
    return out


def between_sizes(found_by_n: dict[int, dict]) -> list[dict]:
    from graph_scale_dynamics.research import behaviours as B
    sizes = sorted(found_by_n)
    out = []
    for low, high in zip(sizes, sizes[1:], strict=False):
        here, there = (found_by_n[low].get("starts") or {}), (found_by_n[high].get("starts") or {})
        for start in sorted(set(here) & set(there)):
            word, after = here[start].get("state"), there[start].get("state")
            side = side_of_a_line(here[start]) if word in (B.LINE, B.DARK) else None
            out.append({"start": start, "from": low, "to": high, "word": word, "side": side, "then": after,
                        "changed": word != after})
    return out


def einstein(probes: dict | None) -> float | None:
    def value(key: str) -> float | None:
        block = (probes or {}).get(key) or {}
        return _first(block.get("value")) if isinstance(block, dict) else None
    d_s, d_v, d_w = value("d_s"), value("d_V"), value("d_w")
    if d_s is None or d_v is None or d_w is None or d_v <= 0:
        return None
    return d_s * d_w / (2.0 * d_v)


def einstein_by_seed(chains) -> dict:
    found: dict[tuple, list] = collections.defaultdict(list)
    frozen: dict[int, list] = collections.defaultdict(list)
    for row in chains:
        ratio = einstein(row.get("probes"))
        if ratio is None:
            continue
        key = (str(row["candidate_id"]), int(row["n"]), str(row.get("chain")))
        found[key].append((str(row.get("seed")), ratio))
        if str(row.get("chain")) in LATTICES and row.get("accepted_moves") == 0:
            frozen[int(row["n"])].append(ratio)
    span = {n: [min(values), max(values), len(values)] for n, values in frozen.items() if values}
    outside = []
    for (law, n, start), seeds in sorted(found.items()):
        low_high = span.get(n)
        if low_high is None:
            continue
        out_of = [seed for seed, ratio in seeds if not low_high[0] <= ratio <= low_high[1]]
        if out_of and len(out_of) == len(seeds):
            outside.append({"law": law, "n": n, "start": start, "seeds": sorted(out_of),
                            "ratios": sorted(round(ratio, 4) for _seed, ratio in seeds)})
    return {"span": {str(n): span[n] for n in sorted(span)}, "starts": len(found), "every_seed_outside": outside}


def twins_by_edges(chains) -> dict:
    held: dict[tuple, dict[str, list[int]]] = collections.defaultdict(lambda: {start: [] for start in TWINS})
    for row in chains:
        if str(row.get("chain")) in TWINS and row.get("ran") and isinstance(row.get("final_edges"), int):
            held[(str(row["candidate_id"]), int(row["n"]))][str(row["chain"])].append(int(row["final_edges"]))
    out = []
    for (law, n), by_start in sorted(held.items()):
        if not all(by_start[start] for start in TWINS):
            continue
        ranges = {start: [min(by_start[start]), max(by_start[start])] for start in TWINS}
        low, high = (ranges[start] for start in TWINS)
        out.append({"law": law, "n": n, "ranges": ranges, "seeds": {start: len(by_start[start]) for start in TWINS},
                    "said": APART if low[1] < high[0] or high[1] < low[0] else MEET})
    return {"pairs": len(out), "apart": sum(1 for one in out if one["said"] == APART), "rows": out}


__all__ = ["APART", "CONTRACT", "MEET", "ON_A_GIANT", "ON_PIECES", "PIECES_BELOW", "SAID", "between_sizes", "by_size",
           "einstein", "einstein_by_seed", "of_conditions", "of_start", "searchable", "side_of_a_line", "twins_by_edges"]
