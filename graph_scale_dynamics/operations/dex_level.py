from __future__ import annotations

import json

from graph_scale_dynamics.db.control_documents import study_mutation
from graph_scale_dynamics.domain.model import RUNNING_CANDIDATE_STATES, utc_now

CONTRACT = "gsd-dex-level-1"
FLAG = "dex_level"
FIRST = 4096
SAID = ("every law of the dex runs again to N={first:,} and is compared with its record; a larger size waits until it is pressed, and then "
        "opens once every law is through the size below")
LET_GO = "the dex is checked to N={n:,}: this size waits until it is pressed on the Dex page"


def kept(repo) -> dict:
    getter = getattr(repo, "get_flag", None)
    try:
        found = json.loads((getter(FLAG, "") if callable(getter) else "") or "{}")
    except (TypeError, ValueError):
        return {}
    return found if isinstance(found, dict) and found.get("contract") == CONTRACT and found.get("n") else {}


def of(repo, campaign_id) -> int | None:
    held = kept(repo)
    return int(held["n"]) if held and campaign_id is not None and str(held.get("campaign")) == str(campaign_id) else None


def spec_of(repo, campaign_id) -> dict | None:
    spec = (repo.campaign(str(campaign_id)) or {}).get("spec") if campaign_id else None
    level = of(repo, campaign_id)
    if not spec or level is None:
        return spec
    return dict(spec, study_design=dict(spec.get("study_design") or {}, verify_to=level))


def sizes_of(spec: dict | None) -> list[int]:
    ladder = sorted(int(n) for n in (spec or {}).get("ladder") or [])
    return [max((n for n in ladder if n <= FIRST), default=ladder[0])] + [n for n in ladder if n > FIRST] if ladder else []


def waits(repo, campaign_id, n) -> bool:
    level = of(repo, campaign_id) if n is not None else None
    return level is not None and int(n) > level


def waits_said(repo, campaign_id, decisions) -> str | None:
    n = (decisions[-1] or {}).get("next_n") if decisions else None
    return f"waits for a press on the Dex page: the dex is checked to N={of(repo, campaign_id):,}" if waits(repo, campaign_id, n) else None


def _marks(values) -> str:
    return ",".join("?" for _ in values)


def waiting(repo, campaign_id, above: int, to: int | None = None) -> list[str]:
    from graph_scale_dynamics.db.decision_store import LAW_IDLE_SQL
    states = sorted(RUNNING_CANDIDATE_STATES)
    return [str(row["candidate_id"]) for row in repo.conn.execute(
        "SELECT c.candidate_id FROM campaign_candidates c JOIN engine_decisions_latest d ON d.campaign_id=c.campaign_id AND "
        f"d.candidate_id=c.candidate_id WHERE c.campaign_id=? AND c.state IN ({_marks(states)}) AND d.action='run_next' AND d.next_n>? "
        f"AND d.next_n<=? AND {LAW_IDLE_SQL} ORDER BY c.candidate_id",
        (str(campaign_id), *states, int(above), 2 ** 62 if to is None else int(to))).fetchall()]


def let_go(repo, campaign_id, level: int) -> int:
    return int(repo.conn.execute(
        "UPDATE jobs SET status='cancelled',updated_utc=?,error=COALESCE(error,?) WHERE campaign_id=? AND kind='simulate' AND n>? "
        "AND status='queued' AND attempts=0 AND requested_by='decider'",
        (utc_now(), LET_GO.format(n=int(level)), str(campaign_id), int(level))).rowcount or 0)


def _by_hand(repo) -> tuple[dict | None, str | None]:
    from graph_scale_dynamics.operations import dex_check, focus, study_seed
    state = focus.load(repo)
    if not state or not focus.by_hand(state) or not dex_check.first(state):
        return state, None
    return state, study_seed.campaign_of(state)


def reopen(state: dict) -> bool:
    from graph_scale_dynamics.operations import dex_check
    zone = state.get(dex_check.ZONE)
    if not zone or zone.get("why") != dex_check.CHECK_ENDED:
        return False
    state.pop(dex_check.ZONE)
    (state.get(dex_check.STATE) or {}).pop("done_utc", None)
    return True


def _to_judge_again(state: dict, laws, at_n: int | None = None) -> int:
    from graph_scale_dynamics.operations import dex_check
    check = state.get(dex_check.STATE) or {}
    judged, so_far, done = check.get("laws") or {}, check.setdefault(dex_check.SO_FAR, {}), 0
    for law in laws:
        entry = judged.pop(law, None)
        if entry is None:
            continue
        done += 1
        if at_n is not None:
            so_far[law] = {"n": int(at_n), "to": max((int(n) for n in entry.get("sizes") or {}), default=None), "differ": entry.get("differ")}
    return done


def _held_by_a_later_dex(state: dict) -> list[str]:
    from graph_scale_dynamics.operations import dex_check
    judged = (state.get(dex_check.STATE) or {}).get("laws") or {}
    out = set()
    for record in dex_check.records(state)[1:]:
        for law in {*(record.get("laws") or {}), *(record.get("laws_only") or {})}:
            if law in judged and judged[law].get("at") and str(record.get("at") or "") > str(judged[law]["at"]):
                out.add(str(law))
    return sorted(out)


@study_mutation
def keep(repo) -> dict | None:
    from graph_scale_dynamics.operations import dex_check, focus
    state, campaign = _by_hand(repo)
    if campaign is None:
        return None
    held, made = kept(repo), False
    if str(held.get("campaign")) != str(campaign):
        sizes = sizes_of((repo.campaign(str(campaign)) or {}).get("spec"))
        if not sizes:
            return None
        held, made = {"contract": CONTRACT, "campaign": str(campaign), "n": sizes[0], "since_utc": utc_now()}, True
        repo.set_flag(FLAG, json.dumps(held, sort_keys=True, separators=(",", ":")))
    shared = _held_by_a_later_dex(state)
    again = _to_judge_again(state, shared)
    opened = bool(dex_check.to_judge(repo, state)) and reopen(state)
    if again or opened:
        state.setdefault("events", []).append({"at": utc_now(), "dex_check_opened": again, "held_by_a_later_dex": len(shared)})
        focus.save(repo, state)
    return {"n": int(held["n"]), "set": made, "let_go": let_go(repo, campaign, int(held["n"])), "again": again, "opened": opened}


@study_mutation
def press(repo, n) -> dict:
    from graph_scale_dynamics.db.decision_store import REDECIDE_MARK
    from graph_scale_dynamics.operations import focus
    state, campaign = _by_hand(repo)
    if campaign is None:
        raise ValueError("no dex is read into this folder yet: put one in the watched folder first")
    sizes = sizes_of((repo.campaign(str(campaign)) or {}).get("spec"))
    if isinstance(n, bool) or not isinstance(n, int) or n not in sizes:
        raise ValueError(f"the dex is checked to one of {', '.join(f'N={size:,}' for size in sizes)}")
    before = of(repo, campaign) or sizes[0]
    go_on = waiting(repo, campaign, before, n) if n > before else []
    now = utc_now()
    repo.set_flag(FLAG, json.dumps({"contract": CONTRACT, "campaign": str(campaign), "n": n, "since_utc": now}, sort_keys=True,
                                   separators=(",", ":")))
    for law in go_on:
        repo.conn.execute("UPDATE engine_decisions_latest SET jobs_seen=? WHERE campaign_id=? AND candidate_id=?",
                          (f"{REDECIDE_MARK}{now}", str(campaign), law))
    if go_on:
        _to_judge_again(state, go_on, before)
        reopen(state)
    state.setdefault("events", []).append({"at": now, "dex_level": n, "before": before, "laws": len(go_on)})
    focus.save(repo, state)
    return {"n": n, "before": before, "laws": len(go_on), "let_go": let_go(repo, campaign, n)}


__all__ = ["CONTRACT", "FIRST", "FLAG", "LET_GO", "SAID", "keep", "kept", "let_go", "of", "press", "reopen", "sizes_of", "spec_of", "waiting", "waits", "waits_said"]
