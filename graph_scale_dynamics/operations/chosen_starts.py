from __future__ import annotations

from copy import deepcopy

from graph_scale_dynamics.db.control_documents import study_mutation
from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-chosen-starts-1"
KEY = "chosen_starts"
SPEC_KEY = "chosen_starts"
MARK = "chosen starts"
EMPTY = "empty"
SAID = ("a seed of chosen starts runs the chain from empty and the starts ticked, and no other, in a campaign of its "
        "own whose spec lists only those starts: no reading of a whole seed takes it in (a campaign reads its own "
        "seeds and those of campaigns of the same starts), its chains are keyed apart, and the push's prices, "
        "windows and counts read whole seeds only; the law page shows it apart, as partial")
CAMPAIGNS_SQL = "SELECT campaign_id FROM campaigns WHERE spec_json LIKE '%\"chosen_starts\":%'"


def names_of(spec: dict | None) -> list[str]:
    from graph_scale_dynamics.domain.campaign import given_start_names
    return list(given_start_names(spec))


def keys_of(names: list[str]) -> dict[str, str]:
    return {name: ("given" if index == 0 else name) for index, name in enumerate(names)}


def is_chosen(spec: dict | None) -> bool:
    return bool((spec or {}).get(SPEC_KEY))


def held(state: dict | None) -> dict[str, str]:
    return {str(k): str(v) for k, v in ((state or {}).get(KEY) or {}).items()}


def campaigns(state: dict | None) -> set[str]:
    return set(held(state).values())


def choosable(repo, state: dict | None, home: str | None) -> list[dict]:
    from graph_scale_dynamics.operations import push_ladder
    if state is None or not hasattr(repo, "campaign"):
        return []
    camp = ((state or {}).get("campaigns") or {}).get(push_ladder.PUSH) or home
    names = names_of(((repo.campaign(str(camp)) if camp else None) or {}).get("spec"))
    keys = keys_of(names)
    return [{"name": EMPTY, "key": EMPTY, "always": True}] + [{"name": name, "key": keys[name]} for name in names]


def chosen_of(full: list[str], asked) -> list[str] | None:
    if asked is None:
        return None
    if not isinstance(asked, list) or not all(isinstance(each, str) for each in asked):
        raise ValueError("starts are a list of the starts' names")
    wanted = [each for each in asked if each != EMPTY]
    unknown = sorted(set(wanted) - set(full))
    if unknown:
        raise ValueError(f"no start of this study is named {', '.join(unknown)}: its starts are {', '.join(full)}")
    if not wanted:
        raise ValueError("tick one start beside empty: a run from empty alone has no certificate")
    chosen = [name for name in full if name in wanted]
    return None if chosen == list(full) else chosen


def campaign_of(repo, state: dict, chosen: list[str]) -> str:
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import focus, push_ladder
    key = "+".join(chosen)
    found = held(state).get(key)
    if found:
        return found
    base = push_ladder.campaign(repo, state)
    spec = deepcopy((repo.campaign(str(base)) or {}).get("spec") or {})
    sampling = spec.setdefault("sampling_contract", {})
    sampling["given_starts"] = [dict(start) for start in sampling.get("given_starts") or []
                                if isinstance(start, dict) and start.get("name") in chosen]
    study = str(state["study"])
    spec[SPEC_KEY] = list(chosen)
    spec["name"] = f"study {study}: seeds of chosen starts, the chain from empty and {', '.join(chosen)}"
    spec["description"] = f"{spec['name']}: {SAID}"
    made = control.create_campaign(repo, spec, search_seed=focus._seed(study, push_ladder.PUSH, key),
                                   reason=f"study {study}: seeds the operator pressed for of {', '.join(chosen)} alone")
    state.setdefault(KEY, {})[key] = str(made["campaign_id"])
    return str(made["campaign_id"])


def _ran(repo, law: str) -> dict[int, set[int]]:
    found: dict[int, set[int]] = {}
    for row in repo.conn.execute(
            "SELECT DISTINCT n, seed FROM jobs WHERE candidate_id=? AND kind='simulate' AND seed IS NOT NULL "
            "AND status<>'cancelled'", (str(law),)).fetchall():
        found.setdefault(int(row["n"]), set()).add(int(row["seed"]))
    return found


def _whole_below(repo, law: str, n: int) -> int | None:
    from graph_scale_dynamics.operations import push
    below = [size for size in push.RUNGS if size < int(n)]
    if not below:
        return None
    done = {int(row["n"]) for row in repo.conn.execute(
        "SELECT DISTINCT n FROM jobs WHERE candidate_id=? AND kind='simulate' AND status='done' "
        f"AND campaign_id NOT IN ({CAMPAIGNS_SQL})", (str(law),)).fetchall()}
    return None if max(below) in done else max(below)


@study_mutation
def press(repo, law: str, n: int, starts: list[str], *, campaign: str | None = None,
          count: int | None = None) -> dict:
    from graph_scale_dynamics.operations import focus, push, push_ladder
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.scheduling.limits import work_budget
    state = focus._loaded(repo)
    if not str(law or "").strip():
        raise ValueError("name the law to give seeds of chosen starts")
    if int(n) not in push.RUNGS:
        raise ValueError(f"N={int(n):,} is no rung of the ladder")
    law, home = push._found(repo, state, str(law).strip(), campaign)
    full = names_of((repo.campaign(str(((state.get("campaigns") or {}).get(push_ladder.PUSH)) or home)) or {}).get("spec"))
    if not full:
        raise ValueError("this study names no starts beside empty, so there are none to choose")
    chosen = chosen_of(full, list(starts or []))
    if chosen is None:
        raise ValueError("every start is ticked: press for whole seeds")
    missing = _whole_below(repo, law, int(n))
    if missing is not None:
        raise ValueError(f"N={missing:,} has no whole seed of this law yet: a seed of chosen starts goes one size past "
                         f"the deepest the law ran whole, never further")
    if count is None:
        count = push.MORE_SEEDS
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= push.MORE_SEEDS:
        raise ValueError(f"seeds of chosen starts are asked one to {push.MORE_SEEDS} at a time, not {count}")
    camp = campaign_of(repo, state, chosen)
    push_ladder._held(repo, camp, str(law), focus._spec_of(repo, str(home), str(law)))
    ran = _ran(repo, law).get(int(n), set())
    first = max(ran) + 1 if ran else 0
    seeds = list(range(first, first + int(count)))
    store = push_ladder._store(repo, str(camp))
    made = int(store.enqueue_seeds(str(camp), str(law), int(n), seeds=len(seeds),
                                   work_budget=int(work_budget(store.spec, int(n))), queue_order=0, named=seeds,
                                   by=f"{pressed.BY}; {MARK}: {', '.join(chosen)}") or 0)
    state.setdefault("events", []).append({"at": utc_now(), "chosen_starts": focus.label(repo, home, law),
                                           "n": int(n), "seeds": seeds, "starts": chosen, "in": str(camp)})
    focus.save(repo, state)
    return {"law": law, "campaign": str(camp), "home": str(home), "n": int(n), "seeds": seeds, "queued": made,
            "starts": [EMPTY, *chosen],
            "said": (f"{made} seed{'' if made == 1 else 's'} of empty and {', '.join(chosen)} queued at N={int(n):,} "
                     f"(seeds {seeds[0]} to {seeds[-1]}), first in the queue, read apart from the law's whole seeds")}


def partial(repo, state: dict | None, law: str) -> list[dict]:
    from graph_scale_dynamics.operations import push
    out = []
    for key, camp in sorted(held(state).items()):
        rows = push.run_rows(repo, str(law), campaigns=[camp])
        if not rows:
            continue
        found = push.runs(rows, prefer=None)
        out.append({"campaign": camp, "starts": [EMPTY, *key.split("+")],
                    "sizes": [{"n": size["n"], "seeds": size["seeds"], "counts": size["counts"]}
                              for size in found["sizes"]]})
    return out


def curves(repo, state: dict | None, law: str) -> list[dict]:
    from graph_scale_dynamics.operations import law_place
    out = []
    for key, camp in sorted(held(state).items()):
        found = law_place.curves_of(repo, str(law), camp)
        if found:
            out.append({"campaign": camp, "starts": [EMPTY, *key.split("+")], "curves": found})
    return out


__all__ = ["CAMPAIGNS_SQL", "CONTRACT", "EMPTY", "KEY", "MARK", "SAID", "SPEC_KEY", "campaign_of", "campaigns",
           "choosable", "chosen_of", "curves", "held", "is_chosen", "keys_of", "names_of", "partial", "press"]
