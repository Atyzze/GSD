from __future__ import annotations

from graph_scale_dynamics.db.control_documents import study_mutation

import json
import time

CONTRACT = "gsd-paper-shadow-1"
FLAG = "dex_paper"
KEY = "paper"
BUDGET_SECONDS = 1.0
EVERY_SECONDS = 5.0
_LAST: dict[str, float] = {}
AT_N = 1024
LISTED = 20
ERRORS = (ArithmeticError, IndexError, KeyError, TypeError, ValueError)


def lattices() -> tuple[str, ...]:
    from graph_scale_dynamics.observability import conditions as C
    return tuple(name for name in C.ORDER if name not in C.TWINS)


def kept(repo) -> dict[str, dict]:
    getter = getattr(repo, "get_flag", None)
    try:
        found = json.loads(getter(FLAG, "") or "{}") if callable(getter) else {}
    except (TypeError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def owed(laws: list[str], held: dict[str, dict]) -> list[tuple[str, str]]:
    return [(law, name) for law in laws for name in lattices() if name not in (held.get(law) or {})]


def read(spec: dict, name: str, n: int = AT_N) -> bool | None:
    from graph_scale_dynamics.research import frozen_paper
    if not frozen_paper.zero_temperature(spec):
        return None
    return frozen_paper.reading(spec, name, int(n), whole=False)["untouched"]


def step(repo, laws: dict[str, dict], *, budget: float = BUDGET_SECONDS, n: int = AT_N, clock=time.monotonic) -> int:
    held = kept(repo)
    began, done = clock(), 0
    for law, name in owed(sorted(laws), held):
        if done and clock() - began >= float(budget):
            break
        try:
            found = read(laws[law], name, n)
        except ERRORS as exc:
            found = f"not read: {type(exc).__name__}"
        held.setdefault(law, {})[name] = found
        done += 1
    if done:
        repo.set_flag(FLAG, json.dumps(held, sort_keys=True, separators=(",", ":")))
    return done


def compared(conditions: dict[str, dict], held: dict[str, dict], codes: dict[str, str] | None = None) -> dict:
    from graph_scale_dynamics.observability import conditions as C
    laws = starts = agree = at_rest = 0
    paper_only, run_only = [], []
    for law, words in sorted(held.items()):
        mine = (conditions.get(law) or {}).get("starts") or {}
        if not mine:
            continue
        said = {name: value for name, value in words.items() if isinstance(value, bool) and name in mine}
        if not said:
            at_rest += all(value is None for value in words.values())
            continue
        laws += 1
        for name, untouched in said.items():
            ran = mine[name]["did"] == C.UNTOUCHED
            starts += 1
            agree += untouched == ran
            if untouched != ran:
                (paper_only if untouched else run_only).append([(codes or {}).get(law) or law[:12], name])
    return {"contract": CONTRACT, "at_n": AT_N, "laws": laws, "starts": starts, "agree": agree,
            "paper_only": paper_only[:LISTED], "run_only": run_only[:LISTED],
            "differ": len(paper_only) + len(run_only), "not_at_zero_temperature": at_rest,
            "said": said_of(laws, starts, agree, at_rest)}


def said_of(laws: int, starts: int, agree: int, at_rest: int) -> str:
    if not starts:
        return "paper beside the runs: no lattice start read on paper yet"
    rest = f"; {at_rest} laws at a finite temperature are not read on paper" if at_rest else ""
    return (f"paper beside the runs, in shadow: on {agree:,} of {starts:,} lattice starts of {laws:,} laws at zero "
            f"temperature the paper and the run agree on untouched or moved{rest}; nothing acts on it")


def keep(repo, state: dict, *, budget: float = BUDGET_SECONDS) -> dict | None:
    from graph_scale_dynamics.operations import dex_check, dex_groups, focus, study_seed
    if not dex_check.first(state) or not (state.get(dex_groups.STATE) or {}).get("zones"):
        return None
    campaign = study_seed.campaign_of(state)
    conds = dex_groups.conditions(repo)
    held = kept(repo)
    wanted = [law for law in sorted(conds) if any(name not in (held.get(law) or {}) for name in lattices())]
    specs = {}
    for law in wanted[:4]:
        spec = focus._spec_of(repo, campaign, law) if campaign is not None else None
        if spec:
            specs[law] = spec
    read_now = step(repo, specs, budget=budget) if specs else 0
    codes = {str(law): entry.get("code") for law, entry in ((state.get(dex_check.STATE) or {}).get("laws") or {}).items()}
    found = compared(conds, kept(repo) if read_now else held, codes)
    found["owed"] = max(0, len(wanted) - (1 if read_now and not owed(sorted(specs), kept(repo)) else 0))
    state[KEY] = found
    return found


@study_mutation
def tick(repo, *, now: float | None = None, force: bool = False) -> dict | None:
    from graph_scale_dynamics.operations import focus
    state = focus.load(repo)
    if state is None or state.get("stopped"):
        return None
    clock = time.monotonic() if now is None else float(now)
    if not force and clock - _LAST.get(str(state["study"]), -1e18) < EVERY_SECONDS:
        return None
    _LAST[str(state["study"])] = clock
    was = dict(state.get(KEY) or {})
    found = keep(repo, state)
    if found is None or {k: v for k, v in found.items()} == was:
        return None
    focus.save(repo, state)
    return found


__all__ = ["AT_N", "BUDGET_SECONDS", "CONTRACT", "EVERY_SECONDS", "FLAG", "KEY", "compared", "keep", "kept", "lattices",
           "owed", "read", "said_of", "step", "tick"]
