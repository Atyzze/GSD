from __future__ import annotations

from dataclasses import replace

from graph_scale_dynamics.decisions.engine import DEGREE_CAP, REFUSED, RUN_NEXT, STOP, Decision

EVERY_START = "every_start"
WORDS = ("every start gets its sizes to the one a design names (every_start_to), whatever a seed of it did at a smaller one: a start not at rest "
         "there goes on beside the others, one that hit the degree cap does not")


def to_n(policy) -> int:
    return int(getattr(policy, "every_start_to", 0) or 0) if getattr(policy, "blind_draw", False) else 0


def at_the_cap(rungs, policy) -> bool:
    if not rungs:
        return False
    last = max(rungs, key=lambda rung: rung.n)
    if last.refused:
        return bool((last.refused.get("ends") or {}).get(DEGREE_CAP))
    return last.mean_degree is not None and float(last.mean_degree) >= float(policy.dense_cap)


def _next(policy, top: int, to: int) -> int | None:
    return next((int(n) for n in sorted(policy.base_sizes) if top < int(n) <= to), None)


def decide(law: str, chains: dict, policy, rest) -> Decision:
    to = to_n(policy)
    ran = [int(rung.n) for rungs in chains.values() for rung in rungs or []]
    if not to or not ran:
        return rest(chains)
    top = max(ran)
    read = {name: [rung for rung in rungs or [] if not rung.refused] for name, rungs in chains.items()}
    here = [name for name in chains if read[name] and int(read[name][-1].n) == top]
    lost = {name: max(int(rung.n) for rung in rungs if rung.refused) for name, rungs in chains.items() if any(rung.refused for rung in rungs or [])}
    onward = [name for name in chains if not at_the_cap(chains[name], policy)]
    following = _next(policy, top, to)
    lead = next((name for name in here if not at_the_cap(chains[name], policy)), None)
    if lead is None:
        if following is None or not onward:
            words = ", ".join(f"{name} at N={n:,}" for name, n in lost.items()) or "none was lost"
            return Decision(law=law, action=STOP, rule=REFUSED, at_n=top, next_n=None, facts={"starts_lost": lost},
                            reason=f"N={top:,}: no start is at rest short of the degree cap (not at rest: {words}): parked with everything it measured kept")
        return Decision(law=law, action=RUN_NEXT, rule=EVERY_START, at_n=top, next_n=following, priority=2,
                        facts={"starts_lost": lost, **({"starts": onward} if onward != list(chains) else {})},
                        reason=f"N={top:,}: no start is at rest there, and every start gets its sizes to N={to:,}: the next is N={following:,}")
    found = rest({name: read[name] for name in [lead] + [name for name in here if name != lead]})
    facts = {key: value for key, value in dict(found.facts or {}).items() if key != "starts"}
    if lost:
        facts["starts_lost"] = lost
    if found.action == RUN_NEXT and found.next_n is not None and int(found.next_n) > top:
        going = onward if int(found.next_n) <= to else here
        if going != list(chains):
            facts["starts"] = going
    if lead != next(iter(chains)):
        facts.setdefault("earned_by", lead)
    return replace(found, facts=facts, reason=found.reason if lead == next(iter(chains)) or found.reason.startswith("the chain from ")
                   else f"the chain from {lead}: {found.reason}")


__all__ = ["EVERY_START", "WORDS", "at_the_cap", "decide", "to_n"]
