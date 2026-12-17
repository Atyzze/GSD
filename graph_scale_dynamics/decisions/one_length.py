from __future__ import annotations

import math
from dataclasses import replace

from graph_scale_dynamics.decisions.engine import DONE, LONGER_CHAIN, REFUSED, RUN_NEXT, STOP, Decision

ONE_LENGTH = "one_length"
COMPLETED = "completed"
SHORTER = 0.75


def lengths(chains: dict, start: int) -> dict[int, list[int]]:
    out: dict[int, dict[int, int]] = {}
    for rungs in chains.values():
        for rung in rungs or []:
            if rung.refused or int(rung.n) < int(start) or int(rung.n) in out:
                continue
            ran = [int(seed.final_multiplier) for seed in rung.seeds
                   if seed.termination == COMPLETED and isinstance(seed.final_multiplier, int) and seed.final_multiplier > 0]
            if ran:
                out[int(rung.n)] = ran
    return out


def price(rung, length: int) -> int | None:
    rates = [seed.work_units / seed.final_multiplier for seed in rung.seeds
             if isinstance(seed.work_units, int) and isinstance(seed.final_multiplier, int) and seed.final_multiplier > 0]
    return int(math.ceil(max(rates) * length)) if rates else None


def owed(chains: dict, policy) -> dict | None:
    start = int(getattr(policy, "one_length_from", 0) or 0)
    if not start:
        return None
    ran = lengths(chains, start)
    if not ran:
        return None
    longest = max(ran, key=lambda n: (max(ran[n]), -n))
    length = max(ran[longest])
    rungs = {int(rung.n): rung for found in chains.values() for rung in found or [] if int(rung.n) in ran}
    passed = {}
    for n in sorted(ran):
        if min(ran[n]) >= SHORTER * length:
            continue
        needs, budget = price(rungs[n], length), int(policy.work_budget(n)) if policy.work_budgets else None
        if budget is not None and needs is not None and needs > budget:
            passed[str(n)] = {"needs": needs, "budget": budget}
            continue
        return {"n": n, "length": length, "needed_at": longest, "ran": sorted(ran[n]), "needs": needs, "budget": budget,
                **({"over_budget": passed} if passed else {})}
    return {"n": None, "length": length, "needed_at": longest, "over_budget": passed} if passed else None


def short_of(terminal: dict | None, length: int) -> bool:
    ran = (terminal or {}).get("final_multiplier")
    return (terminal or {}).get("reason") == COMPLETED and isinstance(ran, int) and ran < SHORTER * int(length)


def asks(decision: Decision) -> bool:
    if decision.rule in (REFUSED, LONGER_CHAIN):
        return False
    if decision.action == RUN_NEXT:
        return decision.next_n is not None and decision.at_n is not None and int(decision.next_n) > int(decision.at_n)
    return decision.action in (DONE, STOP)


def gate(law: str, decision: Decision, chains: dict, policy) -> Decision:
    found = owed(chains, policy) if asks(decision) else None
    if found is None:
        return decision
    if found["n"] is None:
        return replace(decision, facts=dict(decision.facts or {}, one_length=found))
    n, length = int(found["n"]), int(found["length"])
    return Decision(
        law=law, action=RUN_NEXT, rule=ONE_LENGTH, at_n=n, next_n=n, priority=2,
        reason=(f"N={int(found['needed_at']):,} came to rest only at x{length} and N={n:,} was called at rest at x{min(found['ran'])}: the "
                f"seeds short of it go on at N={n:,} to x{length}, so every size of the law is read at one length before its sizes are read together"),
        facts=dict(one_length=found, then={"action": decision.action, "rule": decision.rule, "next_n": decision.next_n},
                   **({"chains": decision.facts["chains"]} if (decision.facts or {}).get("chains") else {})),
        observations=decision.observations)


__all__ = ["ONE_LENGTH", "SHORTER", "asks", "gate", "lengths", "owed", "price", "short_of"]
