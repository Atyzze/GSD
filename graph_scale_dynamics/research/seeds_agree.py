from __future__ import annotations

import collections

from graph_scale_dynamics.research import frozen_paper as FP
from graph_scale_dynamics.research import limit_sweep as LS

CONTRACT = "gsd-seeds-agree-1"
SEEDS = 3
SAID = ("each seed of a start said in a word of its own (at the cap, empty, half its lattice kept or more, strings, pieces, a web), from its longest run at that size; a start with three seeds or more "
        "is split where they do not all say the same")


def word(chain: dict) -> str | None:
    if chain.get("final_mean_degree") is None:
        return None
    start, counts = str(chain.get("chain")), chain.get("start_counts") or {}
    left = None if start in (FP.EMPTY, FP.RANDOM) or not counts.get("edges") else float(counts.get("kept") or 0) / float(counts["edges"])
    share = (chain.get("largest_piece") or {}).get("share")
    return LS.ended(float(chain["final_mean_degree"]), 1.0 if share is None else float(share), left, bool(chain.get("ended_at_cap")))


def words(chains) -> dict[tuple, dict[int, str]]:
    longest: dict[tuple, tuple[int, str]] = {}
    for chain in chains:
        found = word(chain) if chain.get("ran") is not False else None
        if found is None:
            continue
        key = (str(chain.get("campaign_id")), str(chain["candidate_id"]), int(chain["n"]), str(chain["chain"]), int(chain["seed"]))
        moves = int(chain.get("moves") or 0)
        if key not in longest or moves > longest[key][0]:
            longest[key] = (moves, found)
    out: dict[tuple, dict[int, str]] = {}
    for (*start, seed), (_moves, found) in longest.items():
        out.setdefault(tuple(start), {})[seed] = found
    return out


def counted(found: dict[tuple, dict[int, str]]) -> list[dict]:
    rows = []
    for campaign, n in sorted({(key[0], key[2]) for key in found}):
        here = {key: by for key, by in found.items() if key[0] == campaign and key[2] == n and len(by) >= SEEDS}
        if not here:
            continue
        split = {key: by for key, by in here.items() if len(set(by.values())) > 1}
        starts: dict[str, list[bool]] = {}
        for key in here:
            starts.setdefault(key[1], []).append(key in split)
        whole = [cells for cells in starts.values() if len(cells) == len(LS.STARTS)]
        rows.append({"campaign": campaign, "n": n, "starts": len(here), "split": len(split), "laws": len(whole), "laws_split": sum(any(cells) for cells in whole),
                     "between": dict(collections.Counter(" or ".join(sorted(set(by.values()))) for by in split.values()).most_common()),
                     "named": sorted([key[1], key[3], dict(sorted(by.items()))] for key, by in split.items())})
    return rows


__all__ = ["CONTRACT", "SAID", "SEEDS", "counted", "word", "words"]
