from __future__ import annotations

from graph_scale_dynamics.db.control_documents import study_mutation
from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-chosen-starts-1"
KEY = "chosen_starts"
SPEC_KEY = "chosen_starts"
MARK = "chosen starts"
EMPTY = "empty"
SAID = ("a seed of chosen starts runs the chain from empty, the twin it is compared with and the starts ticked, and no "
        "other, in its law's own campaign, the job carrying its start list: each start is read from the seeds that "
        "ran it, and the push's prices, windows and counts read whole seeds only; the law page shows it apart, as "
        "partial")
CAMPAIGNS_SQL = "SELECT campaign_id FROM campaigns WHERE spec_json LIKE '%\"chosen_starts\":%'"
PARTIAL_JOB = "spec_json LIKE '%\"of_starts\":%'"


def whole_job(alias: str = "") -> str:
    at = f"{alias}." if alias else ""
    return f"{at}campaign_id NOT IN ({CAMPAIGNS_SQL}) AND NOT ({at}{PARTIAL_JOB})"


def whole_produced(campaign_column: str, job_column: str) -> str:
    return (f"{campaign_column} NOT IN ({CAMPAIGNS_SQL}) AND NOT EXISTS (SELECT 1 FROM jobs pj WHERE "
            f"pj.job_id={job_column} AND pj.{PARTIAL_JOB})")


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
    chosen = [name for index, name in enumerate(full) if index == 0 or name in wanted]
    return None if chosen == list(full) else chosen


def _ran(repo, law: str) -> dict[int, set[int]]:
    found: dict[int, set[int]] = {}
    for row in repo.conn.execute(
            "SELECT DISTINCT n, seed FROM jobs WHERE candidate_id=? AND kind='simulate' AND seed IS NOT NULL "
            "AND status<>'cancelled'", (str(law),)).fetchall():
        found.setdefault(int(row["n"]), set()).add(int(row["seed"]))
    return found


def whole_below(repo, law: str, n: int) -> int | None:
    from graph_scale_dynamics.operations import push
    below = [size for size in push.RUNGS if size < int(n)]
    if not below:
        return None
    done = {int(row["n"]) for row in repo.conn.execute(
        "SELECT DISTINCT n FROM jobs WHERE candidate_id=? AND kind='simulate' AND status='done' "
        f"AND {whole_job()}", (str(law),)).fetchall()}
    return None if max(below) in done else max(below)


def not_run_below(repo, law: str, n: int, chosen: list[str]) -> int | None:
    import json
    from graph_scale_dynamics.operations import push
    from graph_scale_dynamics.scheduling.job_creation import OF_STARTS
    missing = whole_below(repo, law, n)
    if missing is None:
        return None
    for row in repo.conn.execute(
            f"SELECT spec_json FROM jobs WHERE candidate_id=? AND n=? AND kind='simulate' AND status='done' AND {PARTIAL_JOB}",
            (str(law), int(missing))).fetchall():
        ran = ((json.loads(row["spec_json"] or "{}").get("execution") or {}).get(OF_STARTS)) or []
        if set(chosen) <= set(ran):
            return None
    return max(size for size in push.RUNGS if size < int(n))


@study_mutation
def press(repo, law: str, n: int, starts: list[str], *, campaign: str | None = None,
          count: int | None = None) -> dict:
    from graph_scale_dynamics.operations import focus, push, push_ladder
    from graph_scale_dynamics.scheduling import pressed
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
    missing = not_run_below(repo, law, int(n), chosen)
    if missing is not None:
        raise ValueError(f"N={missing:,} has no seed of {', '.join(chosen)} of this law yet: a seed of chosen starts goes "
                         f"one size past the deepest those starts ran, never further")
    if count is None:
        count = push.MORE_SEEDS
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= push.MORE_SEEDS:
        raise ValueError(f"seeds of chosen starts are asked one to {push.MORE_SEEDS} at a time, not {count}")
    camp = push_ladder.campaign(repo, state)
    push_ladder._held(repo, camp, str(law), focus._spec_of(repo, str(home), str(law)), operator=True)
    ran = _ran(repo, law).get(int(n), set())
    first = max(ran) + 1 if ran else 0
    seeds = list(range(first, first + int(count)))
    store = push_ladder._store(repo, str(camp))
    made = int(store.enqueue_seeds(str(camp), str(law), int(n), seeds=len(seeds), queue_order=0, named=seeds,
                                   by=f"{pressed.BY}; {MARK}: {', '.join(chosen)}", starts=list(chosen)) or 0)
    state.setdefault("events", []).append({"at": utc_now(), "chosen_starts": focus.label(repo, home, law),
                                           "n": int(n), "seeds": seeds, "starts": chosen, "in": str(camp)})
    focus.save(repo, state)
    return {"law": law, "campaign": str(camp), "home": str(home), "n": int(n), "seeds": seeds, "queued": made,
            "starts": [EMPTY, *chosen],
            "said": (f"{made} seed{'' if made == 1 else 's'} of empty and {', '.join(chosen)} queued at N={int(n):,} "
                     f"(seeds {seeds[0]} to {seeds[-1]}), first in the queue, read apart from the law's whole seeds")}


def lists_of(repo, law: str) -> dict[tuple, set[str]]:
    from graph_scale_dynamics.scheduling.job_creation import OF_STARTS
    import json
    found: dict[tuple, set[str]] = {}
    for row in repo.conn.execute(
            f"SELECT job_id, campaign_id, spec_json FROM jobs WHERE candidate_id=? AND kind='simulate' AND {PARTIAL_JOB}",
            (str(law),)).fetchall():
        listed = ((json.loads(row["spec_json"] or "{}").get("execution") or {}).get(OF_STARTS)) or []
        found.setdefault((str(row["campaign_id"]), "+".join(listed)), set()).add(str(row["job_id"]))
    return found


def partial(repo, state: dict | None, law: str) -> list[dict]:
    from graph_scale_dynamics.operations import push
    out = []
    groups = [(camp, key, None) for key, camp in sorted(held(state).items())]
    groups += [(camp, key, jobs) for (camp, key), jobs in sorted(lists_of(repo, law).items())]
    for camp, key, jobs in groups:
        rows = [row for row in push.run_rows(repo, str(law), campaigns=[camp])
                if jobs is None or str(row["job_id"]) in jobs]
        if not rows:
            continue
        found = push.runs(rows, prefer=None)
        out.append({"campaign": camp, "starts": [EMPTY, *key.split("+")],
                    "sizes": [{"n": size["n"], "seeds": size["seeds"], "counts": size["counts"],
                               **({"again": size["again"]} if size.get("again") else {})}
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


__all__ = ["CAMPAIGNS_SQL", "CONTRACT", "EMPTY", "KEY", "MARK", "PARTIAL_JOB", "SAID", "SPEC_KEY", "campaigns",
           "choosable", "chosen_of", "curves", "held", "is_chosen", "keys_of", "lists_of", "names_of", "not_run_below", "partial",
           "press", "whole_below", "whole_job", "whole_produced"]
