from __future__ import annotations

import json
from functools import lru_cache

CONTRACT = "gsd-cap-trials-1"
NAME = "cap_trials.json"
AT_N, CAP, SHARE, HUB = 1024, 96, 0.5, 0.4
POLICY_OF = "197"
RULE = ("a law with nothing left to read, a start of which hit the degree cap, goes to the archive only where a trial at N=1,024 with the cap lifted to 96 "
        "ends the same: every start that hit 32 hits 96 too, and none on a node joined to two fifths of the graph. Where some start ends otherwise the cap "
        "hid its ending, and where no trial was made nobody knows: such a law stays in the dex")
OTHERWISE = "not in the archive: with the degree cap lifted to 96 at N=1,024, {starts} ended otherwise than by running away"
UNTRIED = "not in the archive: {starts} hit the degree cap at N={n:,}, and no trial with the cap lifted says yet how it ends"


@lru_cache(maxsize=1)
def trials() -> dict[str, dict]:
    from graph_scale_dynamics.resources import committed
    found = json.loads(committed.path(NAME).read_text(encoding="utf-8"))
    if found.get("contract") != CONTRACT:
        raise ValueError(f"{NAME} is no {CONTRACT}")
    return dict(found["laws"])


def at_the_cap(chains: list[dict], n: int) -> dict[str, list[str]]:
    seeds: dict[tuple[str, str], dict[tuple, bool]] = {}
    for row in chains:
        if int(row.get("n") or 0) == int(n) and row.get("ran", True):
            seen = seeds.setdefault((str(row.get("law")), str(row.get("chain"))), {})
            key = (row.get("seed"), row.get("replicate"))
            seen[key] = seen.get(key, False) or bool(row.get("ended_at_cap"))
    out: dict[str, list[str]] = {}
    for (law, start), found in sorted(seeds.items()):
        if sum(found.values()) / len(found) >= SHARE:
            out.setdefault(law, []).append(start)
    return out


def runs_away(end: dict) -> bool:
    return bool(end["at_96"]) and float(end.get("largest_degree") or 0) < HUB * AT_N


def same(ends: dict[str, dict]) -> bool:
    return all(runs_away(end) for end in ends.values())


def _named(starts: list[str]) -> str:
    return starts[0] if len(starts) == 1 else f"{', '.join(starts[:-1])} and {starts[-1]}"


def keeps(law: str, capped: list[str] | None, n: int) -> str | None:
    if not capped:
        return None
    trial = trials().get(str(law))
    if trial is None:
        return UNTRIED.format(starts=_named(capped), n=int(n))
    return None if trial["same"] else OTHERWISE.format(starts=_named([start for start, end in trial["starts"].items() if not runs_away(end)]))


__all__ = ["AT_N", "CAP", "CONTRACT", "NAME", "OTHERWISE", "RULE", "UNTRIED", "at_the_cap", "keeps", "runs_away", "same", "trials"]
