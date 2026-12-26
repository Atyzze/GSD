from __future__ import annotations

from graph_scale_dynamics.db.control_documents import study_mutation

import math
import time
from copy import deepcopy
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-push-ladder-2"
CEILING_RULE = "ceiling"
PUSHED_SLACK = 1.1
PUSH = "P"
SEEDS = 3
EVERY_SECONDS = 5.0
NOW = "depth_now"
WAITS = "push_waits"
_LAST: dict[str, float] = {}


def campaign(repo, state: dict, *, tree=None) -> str:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import focus
    if state["campaigns"].get(PUSH):
        return str(state["campaigns"][PUSH])
    tree = Path(tree) if tree is not None else Path(PROJECT_ROOT)
    study = str(state["study"])
    anchor = next(iter(focus.own_campaigns(repo, study)), None)
    spec = deepcopy(focus.campaign_specs(repo, study, anchor, state["plan"], tree)[focus.DEPTH])
    spec["study_design"] = dict(spec["study_design"], focus=dict(spec["study_design"]["focus"], part=PUSH))
    spec["name"] = f"study {study}: the laws pushed to the N limit, each its ladder again from 64 on every worker"
    spec["description"] = spec["name"]
    made = control.create_campaign(repo, spec, search_seed=focus._seed(study, PUSH),
                                   reason=f"study {study}'s push list: a law's ladder run on every worker")
    state["campaigns"][PUSH] = str(made["campaign_id"])
    return str(made["campaign_id"])


def is_push(spec: dict | None) -> bool:
    return (((spec or {}).get("study_design") or {}).get("focus") or {}).get("part") == PUSH


def workers(repo) -> int:
    from graph_scale_dynamics.scheduling import worker_count
    getter = getattr(repo, "get_flag", None)
    if not callable(getter):
        return 1
    most = worker_count.most_of(getter(worker_count.MOST_FLAG, ""), 1)
    wanted = worker_count.wanted(getter(worker_count.FLAG, ""), most)
    if wanted:
        return int(wanted)
    raw = str(getter("compute_total_slots", "") or "")
    return max(1, int(raw)) if raw.isdigit() else 1


def reach(repo, kept: str | None = None) -> int:
    from graph_scale_dynamics.operations import push_reach
    return int(push_reach.now(repo, kept)["reach_bytes"])


def room_of(repo, state: dict | None, law: str, lead: bool = True) -> int:
    from graph_scale_dynamics.operations import push_reach
    kept = push_reach.level_of(state, law) if lead else push_reach.BOTH
    return reach(repo) if kept == push_reach.BOTH else reach(repo, kept)


def claim_ceiling(repo, job: dict, ask_bytes: int, quarter_bytes: int | None) -> int | None:
    from graph_scale_dynamics.operations import modes, push_reach
    if not job.get("pushed") or not quarter_bytes:
        return quarter_bytes
    mode = modes.here(repo) or {}
    lead = str((mode.get("laws") or [None])[0]) == str(job.get("candidate_id"))
    kept = push_reach.level_now(repo) if lead else push_reach.BOTH
    held = reach(repo) if kept == push_reach.BOTH else reach(repo, kept)
    return push_reach.seed_ceiling(held, int(quarter_bytes), int(ask_bytes))


def plan(priced: dict | None, reach_bytes: int, workers_now: int, seeds: int = SEEDS) -> dict:
    if priced is not None and not priced["fits"]:
        return {"fits": False, "at_once": 0, "seeds": 0, "passes": 0}
    fit = int(workers_now) if priced is None else min(int(workers_now), int(priced["at_once"]))
    at_once = max(1, min(int(seeds), fit))
    return {"fits": True, "at_once": at_once, "seeds": int(seeds), "passes": math.ceil(int(seeds) / at_once)}


SIX = "six"


def central_laws(state: dict | None) -> set[str]:
    from graph_scale_dynamics.operations import central_work, class_pushes
    return {str(entry.get("law")) for entry in (((state or {}).get(class_pushes.KEY) or {}).get("classes") or {})
            .values() if entry.get("law")} | {str(law) for law in ((state or {}).get(central_work.PUSHED) or {})}


def seeds_at(state: dict | None, law: str, n: int | None) -> int:
    from graph_scale_dynamics.operations import zone_search
    six = zone_search.planned(state, SIX, None) or {}
    if not six or n is None:
        return SEEDS
    start = six.get("central_from") if str(law) in central_laws(state) else six.get("pushed_from")
    return int(six.get("seeds") or SEEDS) if start is not None and int(n) >= int(start) else SEEDS


def runs_a_rung(repo, campaign_id: str, seeds: int = SEEDS) -> int:
    from graph_scale_dynamics.domain.campaign import runs_a_size
    return runs_a_size((repo.campaign(str(campaign_id)) or {}).get("spec"), seeds)


def rungs(repo, campaign_id: str, law: str, *, kept: dict[int, list[dict]] | None = None) -> dict[int, dict]:
    from statistics import median
    out: dict[int, dict] = {}
    for row in repo.conn.execute(
            "SELECT n, status, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' "
            "AND status<>'cancelled' GROUP BY n, status", (str(campaign_id), str(law))).fetchall():
        held = out.setdefault(int(row["n"]), {"queued": 0, "leased": 0, "done": 0, "failed": 0, "seeds": 0})
        key = str(row["status"]) if str(row["status"]) in held else "failed"
        held[key] += int(row["c"])
        held["seeds"] += int(row["c"])
    runs = _runs(repo, campaign_id, law)
    for n, seeds in (kept or {}).items():
        if not seeds:
            continue
        held = out.setdefault(int(n), {"queued": 0, "leased": 0, "done": 0, "failed": 0, "seeds": 0})
        for seed in seeds:
            status = str(seed.get("status") or "done")
            held[status if status in ("queued", "leased") else "done"] += 1
        held["seeds"] += len(seeds)
        held["kept"] = len(seeds)
        runs.update(_runs_of(repo, [str(seed["job_id"]) for seed in seeds]))
    for n, held in out.items():
        mine = [r for r in runs.values() if r["n"] == n]
        whole = [p for r in mine for p in r["whole"]]
        cut = [p for r in mine for p in r["cut"]]
        walls = [r["wall"] for r in mine if r["done"] and r["wall"] > 0]
        spans = [span for r in mine for span in r["spans"]]
        held.update(peak_bytes=max(whole) if whole else None, typical_bytes=int(median(whole)) if whole else None,
                    cut_bytes=max(cut) if cut else None,
                    seconds=round(sum(walls) / len(walls), 1) if walls else None, **_ran(spans))
    for n, live in running(repo, campaign_id, law).items():
        if n in out:
            out[n].update(live)
    return out


RUNS_SQL = ("SELECT j.job_id AS job, j.n AS n, a.exit_code AS code, a.peak_rss_bytes AS peak, a.wall_seconds AS wall, "
            "a.started_utc AS began, a.finished_utc AS ended FROM jobs j JOIN attempts a ON a.job_id=j.job_id ")


def _runs_of(repo, job_ids: list[str]) -> dict[str, dict]:
    if not job_ids:
        return {}
    marks = ",".join("?" for _ in job_ids)
    return _runs_from(repo.conn.execute(RUNS_SQL + f"WHERE j.job_id IN ({marks})", tuple(job_ids)).fetchall())


def _runs(repo, campaign_id: str, law: str) -> dict[str, dict]:
    return _runs_from(repo.conn.execute(RUNS_SQL + "WHERE j.campaign_id=? AND j.candidate_id=? AND j.kind='simulate'",
                                        (str(campaign_id), str(law))).fetchall())


def _runs_from(rows) -> dict[str, dict]:
    runs: dict[str, dict] = {}
    for row in rows:
        run = runs.setdefault(str(row["job"]), {"n": int(row["n"]), "whole": [], "cut": [], "wall": 0.0, "done": False,
                                                "spans": []})
        if row["began"] and row["ended"]:
            run["spans"].append((str(row["began"]), str(row["ended"])))
        whole = row["code"] is not None and int(row["code"]) == 0
        if row["peak"]:
            run["whole" if whole else "cut"].append(int(row["peak"]))
        run["wall"] += float(row["wall"] or 0.0)
        run["done"] = run["done"] or whole
    return runs


def _ran(spans: list[tuple[str, str]]) -> dict:
    if not spans:
        return {"began_utc": None, "ended_utc": None, "most_at_once": None}
    events = sorted([(began, 1) for began, _ in spans] + [(ended, -1) for _, ended in spans],
                    key=lambda e: (e[0], e[1]))
    now = most = 0
    for _at, step in events:
        now += step
        most = max(most, now)
    return {"began_utc": min(b for b, _ in spans), "ended_utc": max(e for _, e in spans), "most_at_once": most}


def _seconds_between(began: str | None, ended: str | None) -> float | None:
    from datetime import datetime
    if not began or not ended:
        return None
    def read(stamp: str):
        return datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    return max(0.0, (read(ended) - read(began)).total_seconds())


PRESSED = "on the operator's press"


def trim(repo, campaign_id: str, law: str, kept: dict[int, list[dict]] | None = None, *,
         state: dict | None = None) -> int:
    from graph_scale_dynamics.domain.model import utc_now
    from graph_scale_dynamics.scheduling.job_labels import LONGER_STAGE
    cut = 0
    for n, start in {(int(r["n"]), str(r["start"])) for r in repo.conn.execute(
            "SELECT n, start FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' AND status='queued'",
            (str(campaign_id), str(law))).fetchall()}:
        jobs = repo.conn.execute(
            "SELECT job_id, status, seed, requested_by FROM jobs WHERE campaign_id=? AND candidate_id=? "
            "AND kind='simulate' AND n=? AND start=? AND status IN ('queued','leased','done') AND stage NOT LIKE ? "
            "ORDER BY CASE status WHEN 'done' THEN 0 WHEN 'leased' THEN 1 ELSE 2 END, seed",
            (str(campaign_id), str(law), n, start, f"{LONGER_STAGE}%")).fetchall()
        held = {int(seed["seed"]) for seed in (kept or {}).get(n) or [] if str(seed["start"]) == start}
        mine = [row for row in jobs if PRESSED not in str(row["requested_by"] or "")]
        again = [row for row in mine if str(row["status"]) == "queued" and row["seed"] is not None
                 and int(row["seed"]) in held]
        rest = [row for row in mine if row not in again]
        extra = [str(row["job_id"]) for row in again + rest[max(0, seeds_at(state, law, int(n)) - len(held)):]
                 if str(row["status"]) == "queued"]
        for job_id in extra:
            cut += repo.conn.execute("UPDATE jobs SET status='cancelled', updated_utc=? WHERE job_id=? AND "
                                     "status='queued'", (utc_now(), job_id)).rowcount or 0
    return cut


def running(repo, campaign_id: str, law: str) -> dict[int, dict]:
    from graph_scale_dynamics.operations import push
    out: dict[int, dict] = {}
    for row in repo.conn.execute(
            "SELECT j.job_id AS job_id, j.n AS n, j.lease_owner AS lease_owner, "
            "j.memory_reservation_bytes AS memory_reservation_bytes, (SELECT MAX(a.started_utc) FROM attempts a "
            "WHERE a.job_id=j.job_id AND a.finished_utc IS NULL) AS started FROM jobs j WHERE j.campaign_id=? AND "
            "j.candidate_id=? AND j.kind='simulate' AND j.status='leased'", (str(campaign_id), str(law))).fetchall():
        held = out.setdefault(int(row["n"]), {"running": 0, "held_bytes": 0, "live_bytes": None, "started": []})
        held["running"] += 1
        held["held_bytes"] += int(row["memory_reservation_bytes"] or 0)
        if row["started"]:
            held["started"].append(str(row["started"]))
        seen = push._memory_of(repo, row["lease_owner"], str(row["job_id"])).get("memory_peak")
        if seen:
            held["live_bytes"] = max(int(seen), int(held["live_bytes"] or 0))
    return out


def _ladder(repo, campaign_id: str) -> list[int]:
    spec = (repo.campaign(str(campaign_id)) or {}).get("spec") or {}
    return sorted(int(n) for n in spec.get("ladder") or [])


def asked(repo, campaign_id: str, law: str, n: int) -> int | None:
    import json
    from graph_scale_dynamics.scheduling import memory
    own = pushed_ask(repo, campaign_id, law, n)
    if own is not None:
        return own
    row = repo.conn.execute(
        "SELECT spec_json FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' ORDER BY n DESC "
        "LIMIT 1", (str(campaign_id), str(law))).fetchone()
    spec = (json.loads(row["spec_json"]) if row is not None and row["spec_json"]
            else (repo.campaign(str(campaign_id)) or {}).get("spec") or {})
    return int(memory.predicted_claim_peak_bytes(repo.conn, kind="simulation", campaign_id=str(campaign_id),
                                                 candidate_id=str(law), n=int(n), spec=spec))


def pushed_ask(repo, campaign_id: str, law: str, n: int, *, job_id: str | None = None) -> int | None:
    from statistics import median

    from graph_scale_dynamics.operations import push
    from graph_scale_dynamics.scheduling import memory
    runs = _runs(repo, campaign_id, law)
    whole: dict[int, list[int]] = {}
    for run in runs.values():
        whole.setdefault(run["n"], []).extend(run["whole"])
    typical = {m: int(median(v)) for m, v in whole.items() if v}
    grown = push.seed_memory({m: v for m, v in whole.items() if v and int(m) < int(n)}, int(n))
    expected = typical.get(int(n)) or (int(grown["typical"]) if grown else 0)
    mine = (runs.get(str(job_id)) or {}) if job_id else {}
    expected = max(int(expected or 0), *(int(p) for p in (mine.get("whole") or []) + (mine.get("cut") or [])), 0)
    if not expected:
        return None
    seen = memory.runaway_seen_bytes(repo.conn, "simulation", str(campaign_id), str(law), int(n))
    return max(int(math.ceil(float(expected) * PUSHED_SLACK)),
               int(math.ceil(float(seen) * memory.RUNAWAY_SEEN_SLACK)) if seen else 0)


def claim_bytes(repo, job: dict) -> int | None:
    job["pushed"] = pushed(repo, job["campaign_id"])
    if not job["pushed"]:
        return None
    return pushed_ask(repo, str(job["campaign_id"]), str(job["candidate_id"]), int(job["n"]),
                      job_id=str(job["job_id"]))


def pushed(repo, campaign_id: str) -> bool:
    found = getattr(repo, "campaign", None)
    return callable(found) and is_push((found(str(campaign_id)) or {}).get("spec") or {})


def price(repo, campaign_id: str, law: str, found: dict[int, dict], n: int, reach_bytes: int, *,
          peaks: dict[int, list[int]] | None = None) -> dict:
    from graph_scale_dynamics.operations import push
    peaks = push.seed_peaks(repo, str(law), str(campaign_id)) if peaks is None else peaks
    here = found.get(int(n)) or {}
    grown = push.seed_memory({m: seen for m, seen in peaks.items() if int(m) < int(n)}, int(n))
    grown_bytes = None if grown is None else int(grown["asks"])
    own = here.get("typical_bytes")
    expected = int(own) if own else max(int(grown["typical"]) if grown else 0,
                                        int(here.get("live_bytes") or 0), int(here.get("cut_bytes") or 0)) or None
    asks = asked(repo, campaign_id, law, int(n))
    first = max(int(asks or 0), int(grown_bytes or 0)) or expected
    hold = int(math.ceil(float(expected) * PUSHED_SLACK)) if expected else first
    fits = grown_bytes is None or grown_bytes <= int(reach_bytes)
    if not first:
        at_once = None
    elif first > int(reach_bytes):
        at_once = 1
    else:
        at_once = 1 + (int(reach_bytes) - int(first)) // max(1, int(hold or first))
    return {"n": int(n), "fits": bool(fits), "at_once": at_once, "needs_bytes": first, "asked_bytes": asks,
            "grown_bytes": grown_bytes, "expected_bytes": expected, "hold_bytes": hold,
            "waits": bool(first and first > int(reach_bytes))}


def _plan_of(priced: dict | None, reach_bytes: int, workers_now: int, seeds: int = SEEDS) -> dict:
    if priced is not None and priced["at_once"] is None:
        priced = None
    return plan(priced, reach_bytes, workers_now, seeds)


class _Said:
    def __init__(self):
        self.lines: list[tuple[str, dict]] = []

    def write(self, what: str, **detail) -> None:
        self.lines.append((what, detail))


def _store(repo, campaign_id: str, *, law: str | None = None, kept: dict[int, list[dict]] | None = None):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    store = DecisionStore(repo, _Said(), repo.campaign(str(campaign_id)) or {"campaign_id": str(campaign_id)})
    if law is not None and kept:
        store.borrow(str(law), holders(kept))
    return store


def holders(kept: dict[int, list[dict]] | None) -> dict[int, str]:
    out: dict[int, str] = {}
    for n, seeds in (kept or {}).items():
        counts: dict[str, int] = {}
        for seed in seeds or []:
            if str(seed.get("status") or "done") == "done":
                counts[str(seed["campaign"])] = counts.get(str(seed["campaign"]), 0) + 1
        if counts:
            out[int(n)] = max(sorted(counts), key=lambda campaign: counts[campaign])
    return out


def _queue(repo, campaign_id: str, law: str, n: int, seeds: int, *, named: dict[str, list[int]] | None = None) -> int:
    store = _store(repo, campaign_id)
    asked = [{"seeds": int(seeds)}] if not named else [
        {"seeds": len(which), "named": which, "starts": [start]} for start, which in named.items()]
    return sum(int(store.enqueue_seeds(str(campaign_id), str(law), int(n), queue_order=0, **each) or 0) for each in asked)


def owed(repo, state: dict | None, campaign_id: str, law: str, found: dict[int, dict], n: int,
         kept: dict[int, list[dict]] | None = None) -> dict[str, list[int]]:
    from graph_scale_dynamics.domain.campaign import starts_of
    from graph_scale_dynamics.scheduling.job_creation import seeds_of
    row, wanted = found.get(int(n)), seeds_at(state, law, n)
    if row is None or not (row.get("kept") or wanted > SEEDS):
        return {}
    held = [dict(run) for run in repo.conn.execute(
        "SELECT start, seed, status FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=? AND kind='simulate' "
        "AND status<>'cancelled' AND seed IS NOT NULL", (str(campaign_id), str(law), int(n))).fetchall()]
    held += [run for run in (kept or {}).get(int(n)) or []]
    spec, out = _store(repo, campaign_id).spec, {}
    planned = seeds_of(spec, wanted)
    for start in starts_of(spec):
        mine = [run for run in held if str(run["start"]) == start]
        have = {int(run["seed"]) for run in mine}
        missing = wanted - sum(1 for run in mine if str(run["status"]) in ("done", "queued", "leased"))
        which = [seed for seed in planned if seed not in have][:max(0, missing)]
        if which:
            out[start] = which
    return out


ENDED_BY_THE_PUSH = "decision engine: the push: "
REOPENED = "the push: pushed again, its ladder reopened"


def ended_by_the_push(found: dict | None, *, operator: bool = False) -> bool:
    from graph_scale_dynamics.domain.model import CandidateState
    reopened = (CandidateState.DONE.value, CandidateState.STOPPED.value) if operator else (CandidateState.DONE.value,)
    return (str((found or {}).get("state")) in reopened
            and str((found or {}).get("state_reason") or "").startswith(ENDED_BY_THE_PUSH))


def _held(repo, campaign_id: str, law: str, spec: dict, *, operator: bool = False) -> None:
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.operations import campaign_laws
    found = repo.candidate(str(law), str(campaign_id))
    if found is None:
        campaign_laws.put(repo, campaign_id, spec, CandidateState.EXTENDING.value)
    elif ended_by_the_push(found, operator=operator):
        _store(repo, campaign_id).set_law_state(str(campaign_id), str(law), CandidateState.EXTENDING.value,
                                                rule=REOPENED, next_n=None, done_ok=True, stopped_ok=True)


SIDE = "push_side"
PUSH_SHARE, SIDE_TO = 0.5, 65_536


def side_to(state: dict | None) -> int:
    from graph_scale_dynamics.operations import zone_search
    return int(zone_search.planned(state, "push_side_to", SIDE_TO))


def others_have_work(repo, state: dict) -> bool:
    from graph_scale_dynamics.operations import modes
    if modes.zone_work(state) is not None:
        return True
    lister = getattr(repo, "all_campaigns", None)
    return callable(lister) and any(str(c.get("status") or "active") == "active"
                                    and modes.kind_of(c.get("spec")) == modes.BLIND for c in lister())


def at_once(repo, state: dict) -> int:
    from graph_scale_dynamics.operations import zone_search
    share = float(zone_search.planned(state, "push_share", PUSH_SHARE)) if others_have_work(repo, state) else 1.0
    return max(1, int(workers(repo) * share) // SEEDS)


def beside(repo, state: dict) -> list[str]:
    from graph_scale_dynamics.operations import push
    lead = push.ahead(state, {})
    if lead is None:
        return []
    rest = [law for law in push.listed(state, {}) if law != lead and law in push.laws(state)]
    return [lead] + rest[:max(0, at_once(repo, state) - 1)]


def step(repo, state: dict) -> dict | None:
    from graph_scale_dynamics.operations import push
    laws = beside(repo, state)
    if not laws:
        state[NOW] = None
        state[SIDE] = []
        return None
    state[SIDE] = laws[1:]
    state["push_most"] = max(int(state.get("push_most") or 0), len(laws))
    found = _stepped(repo, state, laws[0], True)
    for law in laws[1:]:
        if law in push.laws(state):
            _stepped(repo, state, law, False)
    return found


PART = "the push of"
NOT_QUEUED = "its seeds {seeds} owed at N={n:,} could not be queued in campaign {campaign}"
ENDED_BY_HAND = "its runs at N={n:,} were ended by hand: + or + all takes them up again"
LET_GO = "its step {said}; let go after {tries} tries, and only the operator's own push asks for it again"


def part_of(state: dict | None, law: str) -> str:
    entry = ((state or {}).get("contenders") or {}).get(str(law)) or {}
    return f"{PART} {entry.get('label') or str(law)[:12]}"


def _stepped(repo, state: dict, law: str, lead: bool) -> dict | None:
    from graph_scale_dynamics.operations import step_parts
    part = part_of(state, law)
    found = step_parts.guarded(repo, state, part, lambda: _step_law(repo, state, law, lead))
    entry = step_parts.failing(state).get(part)
    if entry is None or int(entry.get("times") or 0) < step_parts.GIVEN_UP_AFTER:
        return found
    return step_parts.guarded(repo, state, f"the letting go of {part}", lambda: _let_go(repo, state, law, part, entry))


def _let_go(repo, state: dict, law: str, part: str, entry: dict) -> dict:
    from graph_scale_dynamics.operations import step_parts
    why = LET_GO.format(said=step_parts.said(entry), tries=step_parts.GIVEN_UP_AFTER)
    held = (state.get("contenders") or {}).get(str(law)) or {}
    done = _end(state, law, held, "failed", None, why, repo=repo, campaign_id=campaign(repo, state))
    step_parts.clear(state, part)
    return done


def waits_of(state: dict | None, law: str) -> str | None:
    return (((state or {}).get(WAITS) or {}).get(str(law)) or {}).get("why")


def waits_since(state: dict | None, law: str) -> str | None:
    return (((state or {}).get(WAITS) or {}).get(str(law)) or {}).get("since")


def _waits(state: dict, law: str, words: str) -> None:
    held = state.setdefault(WAITS, {})
    if (held.get(str(law)) or {}).get("why") != words:
        held[str(law)] = {"why": words, "since": utc_now()}
    return None


MEMORY_WAIT = "{said}: one waits for memory, asking {gib:.1f} GiB, the smaller runs admitted after it"


def memory_wait(repo, law: str, said: str) -> str:
    from graph_scale_dynamics.scheduling import memory_hold
    hold = memory_hold.active(getattr(repo, "conn", None))
    if not hold:
        return said
    row = repo.conn.execute("SELECT candidate_id FROM jobs WHERE job_id=?", (str(hold["job_id"]),)).fetchone()
    if row is None or str(row["candidate_id"]) != str(law):
        return said
    return MEMORY_WAIT.format(said=said, gib=int(hold.get("requested_bytes") or 0) / 1024 ** 3)


def seeds_said(found: dict[int, dict], sizes: list[int], kept: dict[int, list[dict]] | None, where: str) -> str:
    queued = sum(int(found[n]["queued"]) for n in sizes)
    leased = sum(int(found[n]["leased"]) for n in sizes)
    if leased:
        return f"its seeds {where} are under way: {leased} running" + (f", {queued} queued" if queued else "")
    held = sorted({str(seed["campaign"]) for n in sizes for seed in (kept or {}).get(n) or []
                   if str(seed.get("status") or "done") == "queued"}, key=lambda c: (len(c), c))
    return (f"its {queued} seed{'' if queued == 1 else 's'} {where} {'is' if queued == 1 else 'are'} queued"
            f"{' in campaign ' + ', '.join(held) if held else ''}, none running yet")


def _going(state: dict, law: str, found: dict) -> dict:
    (state.get(WAITS) or {}).pop(str(law), None)
    now = state.get(NOW) or {}
    if str(now.get("law")) == str(law) and found.get("queued"):
        many = int(found.get("seeds") or SEEDS)
        now["at_once"] = max(1, min(many, int(found.get("at_once") or many)))
    return found


def _step_law(repo, state: dict, first: str, lead: bool) -> dict | None:
    from graph_scale_dynamics.db.lane_yield import ended_by_hand
    from graph_scale_dynamics.operations import focus, push
    camp = campaign(repo, state)
    entry = state["contenders"][first]
    listed = next((e for e in push.entries(state) if str(e["law"]) == str(first)), {})
    operator = listed.get("by") == push.BY_THE_OPERATOR
    _held(repo, camp, first, focus._spec_of(repo, entry["of"], first), operator=operator)
    if not operator and ended_by_the_push(repo.candidate(str(first), str(camp)), operator=True):
        return _let_stand(state, first, entry, repo.candidate(str(first), str(camp)))
    now = state.get(NOW) or {}
    if lead and now.get("law") != first:
        state[NOW] = now = {"law": first, "label": entry.get("label"), "campaign": camp, "since": utc_now()}
    from graph_scale_dynamics.operations import kept_runs
    kept = kept_runs.elsewhere(repo, camp, first, in_flight=True)
    if lead:
        now["twins"] = sorted(str(seed["job_id"]) for seeds in kept.values() for seed in seeds
                              if str(seed.get("status") or "") == "queued")
    trimmed = trim(repo, camp, first, kept, state=state)
    if trimmed:
        state.setdefault("events", []).append({"at": utc_now(), "law": entry.get("label"), "trimmed": trimmed,
                                               "why": f"{SEEDS} seeds a rung, or as many as the design asks "
                                                      "there, those it already ran counted: "
                                                      f"{trimmed} queued seed(s) let go"})
    found = rungs(repo, camp, first, kept=kept)
    whole = _ladder(repo, camp)
    ceiling = push.ceiling_of(state, first)
    ladder = [n for n in whole if n <= ceiling]
    top = max(found) if found else None
    short = next((n for n in ladder if top is not None and n <= top
                  and owed(repo, state, camp, first, found, n, kept)), None)
    if short is not None:
        below = sorted(size for size, r in found.items() if size < short and (r["queued"] or r["leased"]))
        if below:
            return _waits(state, first, seeds_said(found, below, kept, f"below N={short:,}"))
        named = owed(repo, state, camp, first, found, short, kept)
        if not _queue(repo, camp, first, short, 0, named=named):
            if ended_by_hand(repo, camp, first, short):
                return _waits(state, first, ENDED_BY_HAND.format(n=short))
            raise ValueError(NOT_QUEUED.format(n=short, campaign=camp, seeds="; ".join(
                f"{start} {', '.join(str(seed) for seed in which)}" for start, which in named.items())))
        return _going(state, first, {"law": first, "queued": short, "seeds": sum(len(which) for which in named.values()),
                                     "kept": int(found[short].get("kept") or 0)})
    if top is None:
        seeds = seeds_at(state, first, ladder[0])
        chosen = plan(None, room_of(repo, state, first, lead), workers(repo), runs_a_rung(repo, camp, seeds))
        if not _queue(repo, camp, first, ladder[0], seeds) and ended_by_hand(repo, camp, first, ladder[0]):
            return _waits(state, first, ENDED_BY_HAND.format(n=ladder[0]))
        return _going(state, first, {"law": first, "queued": ladder[0], **chosen})
    from graph_scale_dynamics.operations import first_chunks
    past = first_chunks.past_sizes(repo, camp, first)
    if past:
        if any(r["queued"] or r["leased"] for r in found.values()):
            return _waits(state, first, "its seeds under way end before it stops")
        n = min(past)
        return _end(state, first, entry, first_chunks.RULE,
                    max((size for size, r in found.items() if r["done"] and size < n), default=None),
                    first_chunks.past_words(n, past[n]), repo=repo, campaign_id=camp)
    if found[top]["done"] < 1:
        if found[top]["queued"] or found[top]["leased"]:
            return _waits(state, first, seeds_said(found, [top], kept, f"at N={top:,}"))
        return _end(state, first, entry, "failed", max((n for n, r in found.items() if r["done"]), default=None),
                    f"every seed of N={top:,} failed", repo=repo, campaign_id=camp)
    if found[top]["queued"] or found[top]["leased"]:
        return _waits(state, first, memory_wait(repo, first, seeds_said(found, [top], kept, f"at N={top:,}")))
    reading = read_at(repo, camp, first, top, kept)
    if reading["state"] == UNREAD:
        return _waits(state, first, f"N={top:,} is not read yet where its seeds ran (campaign {reading['campaign']})")
    if reading["state"] == REFUSED:
        return _held_at(repo, state, camp, first, entry, found, top, reading, kept)
    following = next((n for n in ladder if n > top), None)
    if not lead and following is not None and following > side_to(state):
        return _waits(state, first, f"beside the first law it climbs to N={side_to(state):,}; N={following:,} waits")
    held = room_of(repo, state, first, lead)
    priced = None if following is None else price(repo, camp, first, found, following, held)
    seeds = seeds_at(state, first, following)
    chosen = (_plan_of(priced, held, workers(repo), runs_a_rung(repo, camp, seeds)) if following is not None
              else {"fits": False})
    if chosen["fits"]:
        refused = first_chunks.checked(repo, camp, first, following, by="the push's ladder")
        if refused is not None:
            if any(r["queued"] or r["leased"] for r in found.values()):
                return None
            deepest = max((n for n, r in found.items() if r["done"]), default=top)
            return _end(state, first, entry, first_chunks.RULE, deepest, first_chunks.words(refused), repo=repo,
                        campaign_id=camp)
        if not _queue(repo, camp, first, following, seeds) and ended_by_hand(repo, camp, first, following):
            return _waits(state, first, ENDED_BY_HAND.format(n=following))
        return _going(state, first, {"law": first, "queued": following,
                                     "needs_bytes": (priced or {}).get("needs_bytes"),
                                     "asked_bytes": (priced or {}).get("asked_bytes"), **chosen})
    if any(r["queued"] or r["leased"] for r in found.values()):
        return _waits(state, first, "its seeds under way end before it stops")
    deepest = max((n for n, r in found.items() if r["done"]), default=top)
    need = int((priced or {}).get("grown_bytes") or 0)
    capped = following is None and any(n > ceiling for n in whole)
    why = (f"its ceiling, N={deepest:,}: a law goes higher only when pushed past it" if capped else
           f"the top of its ladder, N={deepest:,}" if following is None else
           f"not one seed of N={following:,} fits: it needs {need / 1024 ** 3:.1f} GiB, the push may use "
           f"{held / 1024 ** 3:.1f} GiB with {_kept_words(state, first, lead)}")
    rule = "memory" if following is not None else CEILING_RULE if capped else "ladder"
    listed = next((dict(e) for e in push.entries(state) if str(e["law"]) == str(first)), {})
    ended = _end(state, first, entry, rule, deepest, why, repo=repo, campaign_id=camp)
    if rule == CEILING_RULE and listed.get("until") and not listed.get("to"):
        ended["surprise"] = deeper_where_surprised(repo, state, camp, first, listed, deepest, whole)
    return ended


def surprise(repo, campaign_id: str, law: str, top: int) -> dict | None:
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import dex_groups
    chains = dex_groups.chains_of(repo, str(campaign_id), str(law))
    sizes = sorted(int(r.get("n") or 0) for r in (chains or {}).get("rungs") or [] if int(r.get("n") or 0) <= int(top))
    if len(sizes) < 2 or sizes[-1] != int(top):
        return None
    name, wanted = S.here(repo), dex_groups.wanted_of(repo, str(campaign_id), str(law))
    below, above = (S.enriched(name, chains, size, wanted=wanted) for size in sizes[-2:])
    if not below or not above:
        return None
    verdict, why = S.of("judge", "margin")(S.reading_of(below), S.reading_of(above))
    return {"from_n": sizes[-2], "at_n": sizes[-1], "as_told": verdict != S.OTHER, "why": why}


def deeper_where_surprised(repo, state: dict, campaign_id: str, law: str, listed: dict, deepest: int | None,
                           ladder: list[int]) -> dict | None:
    from graph_scale_dynamics.operations import push, zone_search
    if deepest is None:
        return None
    found = surprise(repo, campaign_id, law, int(deepest))
    done = next((e for e in reversed(state.get("pushed_done") or []) if str(e.get("law")) == str(law)), None)
    if done is not None:
        done["forecast"] = found
    if found is None or found["as_told"]:
        return found
    following = next((n for n in sorted(ladder) if n > int(deepest)), None)
    if following is None or following > zone_search.surprise_to(state):
        return found
    label = listed.get("label")
    push.add(state, str(law), str(listed.get("of")), label,
             by=f"N={int(deepest):,} was not what N={found['from_n']:,} told: one size deeper", until=int(following))
    state.setdefault("events", []).append({"at": utc_now(), "pushed_deeper": label, "to": int(following),
                                           "why": found["why"][:300]})
    return dict(found, pushed_to=int(following))


UNREAD, REFUSED, READ = "unread", "refused", "read"
ENDS_STOPPED = ("failed", REFUSED)


def read_at(repo, campaign_id: str, law: str, n: int, kept: dict | None = None) -> dict:
    from graph_scale_dynamics.decisions.engine import every_seed_at_the_cap
    mine = repo.conn.execute("SELECT COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=? "
                             "AND kind='simulate' AND n=? AND status='done'",
                             (str(campaign_id), str(law), int(n))).fetchone()["c"]
    others = sorted({str(seed["campaign"]) for seed in (kept or {}).get(int(n)) or []})
    for where in ([str(campaign_id)] if int(mine or 0) else []) + [c for c in others if c != str(campaign_id)]:
        own = where == str(campaign_id)
        rung = _store(repo, where, law=str(law), kept=kept if own else None).rung_of(where, str(law), int(n))
        if rung is None:
            return {"state": UNREAD, "campaign": where}
        if rung.refused and not every_seed_at_the_cap(rung):
            return {"state": REFUSED, "campaign": where, "own": where == str(campaign_id),
                    "words": str(rung.refused.get("words") or "refused")}
    return {"state": READ}


def _held_at(repo, state: dict, campaign_id: str, law: str, entry: dict, found: dict, n: int, reading: dict,
             kept: dict[int, list[dict]] | None = None) -> dict:
    from graph_scale_dynamics.decisions.decider import _apply_and_record
    from graph_scale_dynamics.decisions.engine import RUN_NEXT, Policy, at_a_refused_rung
    deepest = max((size for size, r in found.items() if r["done"] and size < int(n)), default=None)
    if not reading.get("own"):
        return _end(state, law, entry, REFUSED, deepest,
                    f"N={int(n):,} {reading['words']} where its seeds ran, in campaign {reading['campaign']}: no size "
                    "above it is bought, and its longer chain belongs to that campaign", repo=repo,
                    campaign_id=campaign_id)
    store = _store(repo, campaign_id, law=str(law), kept=kept)
    policy = Policy.from_spec(store.spec)
    decision = at_a_refused_rung(str(law), store.rungs_of(str(campaign_id), str(law)), policy)
    if decision is None or decision.action != RUN_NEXT:
        why = decision.reason if decision is not None else f"N={int(n):,} {reading['words']}"
        return _end(state, law, entry, REFUSED, deepest, why, repo=repo, campaign_id=campaign_id)
    effect = _apply_and_record(store, str(campaign_id), decision, policy,
                               {"released_hold": False, "inputs": None, "context": {"by": "the push"}})
    state.setdefault("events", []).append({"at": utc_now(), "law": entry.get("label"), "longer_chain": int(n),
                                           "why": decision.reason})
    return {"law": law, "longer": int(n), "seeds": int(effect.get("jobs_created") or 0)}


def _end(state: dict, law: str, entry: dict, rule: str, deepest: int | None = None, why: str = "", *, repo=None,
         campaign_id: str | None = None) -> dict:
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.operations import push
    if repo is not None and campaign_id is not None and repo.candidate(str(law), str(campaign_id)) is not None:
        after = CandidateState.STOPPED.value if rule in ENDS_STOPPED else CandidateState.DONE.value
        _store(repo, campaign_id).set_law_state(str(campaign_id), str(law), after, rule=f"the push: {rule}",
                                                 next_n=None)
    push.ended(state, law, {"action": "settled", "rule": rule, "at_n": deepest, "ended_utc": utc_now()})
    (state.get(WAITS) or {}).pop(str(law), None)
    state.setdefault("events", []).append({"at": utc_now(), "push_ended": entry.get("label"), "at_n": deepest,
                                           "why": why})
    state[NOW] = None
    return {"law": law, "ended": why}


STOPPED_BEFORE = "stopped before"
LET_STAND = ("the push stopped it before ({why}); a push the folder makes leaves that standing, and only the "
             "operator's own push asks for it again")


def _let_stand(state: dict, law: str, entry: dict, found: dict | None) -> dict:
    from graph_scale_dynamics.operations import push
    why = LET_STAND.format(why=str((found or {}).get("state_reason") or "")[len(ENDED_BY_THE_PUSH):] or "refused")
    push.ended(state, law, {"action": "settled", "rule": STOPPED_BEFORE, "at_n": None, "ended_utc": utc_now()})
    (state.get(WAITS) or {}).pop(str(law), None)
    state.setdefault("events", []).append({"at": utc_now(), "push_ended": entry.get("label"), "at_n": None,
                                           "why": why})
    if str((state.get(NOW) or {}).get("law")) == str(law):
        state[NOW] = None
    return {"law": law, "ended": why}


def _kept_words(state: dict | None, law: str, lead: bool) -> str:
    from graph_scale_dynamics.operations import push_reach
    return push_reach.KEEPS[push_reach.level_of(state, law) if lead else push_reach.BOTH]


def forecast(repo, campaign_id: str, law: str, *, workers_now: int | None = None, reach_bytes: int | None = None,
             now: float | None = None, ceiling: int | None = None, kept: str | None = None) -> dict:
    from graph_scale_dynamics.operations import push, push_reach
    cores = int(workers_now if workers_now is not None else workers(repo))
    kept = push_reach.level(kept)
    room = int(reach_bytes if reach_bytes is not None else
               reach(repo) if kept == push_reach.BOTH else reach(repo, kept))
    from graph_scale_dynamics.operations import kept_runs
    held = kept_runs.elsewhere(repo, campaign_id, law)
    found = rungs(repo, campaign_id, law, kept=held)
    times = [{"n": n, "seconds": r["seconds"]} for n, r in sorted(found.items()) if r.get("seconds")]
    seeds_counted = push.counted(push.run_rows(repo, law), prefer=str(campaign_id), kept=held)
    peaks = push.peaks_of_rows(seeds_counted)
    windows = push.seed_windows(seeds_counted, push.probe_prices(repo, law))
    clock = time.time() if now is None else float(now)
    at, rows, limit, under_way, last_end = clock, [], None, None, clock
    whole, a_rung = _ladder(repo, campaign_id), runs_a_rung(repo, campaign_id)
    for n in whole:
        if ceiling is not None and n > int(ceiling):
            break
        r = found.get(n)
        if r and r["done"] and not (r["queued"] or r["leased"]):
            took = _seconds_between(r.get("began_utc"), r.get("ended_utc"))
            most = r.get("most_at_once")
            rows.append({"n": n, "state": "done", "seeds": r["seeds"], "done": r["done"], "failed": r["failed"],
                         "peak_bytes": r.get("peak_bytes"), "typical_bytes": r.get("typical_bytes"),
                         "seconds": r.get("seconds"), "seed": windows.get(n), "at_once": most,
                         "passes": math.ceil(r["seeds"] / most) if most else None,
                         "hours": None if took is None else round(took / 3600, 3),
                         "starts_utc": r.get("began_utc"), "ends_utc": r.get("ended_utc")})
            continue
        priced = price(repo, campaign_id, law, found, n, room, peaks=peaks)
        chosen = _plan_of(priced, room, cores, a_rung)
        if not chosen["fits"]:
            limit = {"n": n, "needs_bytes": priced["grown_bytes"], "asked_bytes": priced["asked_bytes"],
                     "reach_bytes": room}
            break
        seeds = r["seeds"] if r else chosen["seeds"]
        left = (r["queued"] + r["leased"]) if r else seeds
        steady = max(1, min(chosen["at_once"], seeds))
        runs_now = int((r or {}).get("running") or 0)
        if runs_now:
            free = int(_headroom(repo) or 0)
            more = free // max(1, int(priced["needs_bytes"] or 1))
            at_once = max(1, min(left, runs_now + more))
            passes_left = 1 + math.ceil(max(0, left - at_once) / steady)
            under_way = {"n": n, "running": runs_now, "held_bytes": int(r.get("held_bytes") or 0),
                         "live_bytes": r.get("live_bytes"), "asked_bytes": priced["needs_bytes"],
                         "headroom_bytes": free, "more": int(min(more, max(0, left - runs_now)))}
        else:
            at_once = steady
            passes_left = math.ceil(left / at_once)
        window = windows.get(n)
        took = (r.get("seconds") if r and r.get("seconds") else window["evolve"] if window and window["evolve"]
                else (push.run_seconds(times, n) or {}).get("seconds"))
        elapsed = [clock - when for when in (_epoch(s) for s in (r or {}).get("started") or []) if when is not None]
        begun = at - max(elapsed) if runs_now and elapsed else at
        timed = _rung_times(at, took, passes_left, min(elapsed) if runs_now and elapsed else None,
                            float((window or {}).get("probe") or 0.0))
        row = {"n": n, "state": "running" if r else "ahead", "seeds": seeds, "left": left,
               "at_once": at_once, "passes": passes_left,
               "needs_bytes": priced["needs_bytes"], "asked_bytes": priced["asked_bytes"],
               "grown_bytes": priced["grown_bytes"], "expected_bytes": priced["expected_bytes"],
               "hold_bytes": priced["hold_bytes"], "waits": priced["waits"], "seed": window,
               "seconds": took, "hours": None if timed is None else round((timed[1] - begun) / 3600, 3),
               "starts_utc": _stamp(begun)}
        if r is not None:
            row.update(running=runs_now, held_bytes=int(r.get("held_bytes") or 0), live_bytes=r.get("live_bytes"),
                       cut_bytes=r.get("cut_bytes"))
        if timed is not None:
            at, last_end = timed
            row["evolved_utc"], row["ends_utc"] = _stamp(at), _stamp(last_end)
            if r is None:
                times.append({"n": n, "seconds": took})
        rows.append(row)
    ahead = [row for row in rows if row["state"] != "done"]

    timed = all(row.get("hours") is not None for row in ahead)
    end = None if not ahead or not timed else {"n": ahead[-1]["n"], "ends_utc": ahead[-1].get("ends_utc"),
                                               "hours": round((last_end - clock) / 3600, 2)}
    return {"contract": CONTRACT, "law": law, "campaign": str(campaign_id), "workers": cores, "reach_bytes": room,
            "kept": kept, "keeps": push_reach.KEEPS[kept],
            "rungs": rows, "limit": limit, "end": end, "under_way": under_way,
            "ceiling": _past(repo, campaign_id, law, found, whole, ceiling, room, peaks, times, windows),
            "window_words": push.WINDOW_WORDS,
            "now_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(clock))}


def _past(repo, campaign_id: str, law: str, found: dict, whole: list[int], ceiling: int | None, room: int,
          peaks: dict[int, list[int]], times: list[dict], windows: dict[int, dict] | None = None) -> dict | None:
    from graph_scale_dynamics.operations import push
    if ceiling is None:
        return None
    following = next((n for n in whole if n > int(ceiling)), None)
    out = {"n": int(ceiling), "next": following}
    if following is not None and not (found.get(following) or {}).get("seeds"):
        priced = price(repo, campaign_id, law, found, following, room, peaks=peaks)
        window = (windows or {}).get(following)
        out.update(next_bytes=priced["needs_bytes"], next_fits=priced["fits"], next_at_once=priced["at_once"],
                   next_seconds=(window["evolve"] if window else (push.run_seconds(times, following) or {})
                                 .get("seconds")), next_seed=window)
    return out


def _epoch(stamp) -> float | None:
    from datetime import datetime
    try:
        return datetime.fromisoformat(str(stamp).replace("Z", "+00:00")).timestamp()
    except (TypeError, ValueError):
        return None


def _stamp(at: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(at))


def _rung_times(at: float, took, passes: int, youngest: float | None, probe: float) -> tuple[float, float] | None:
    if took is None:
        return None
    first = float(took) if youngest is None else max(0.0, float(took) - float(youngest))
    evolved = at + first + max(0, int(passes) - 1) * float(took)
    return evolved, evolved + max(0.0, float(probe))


def _headroom(repo) -> int | None:
    from graph_scale_dynamics.scheduling import memory
    return int(memory.admission_headroom(repo.conn, no_floor=memory.floor_given(repo.conn)).get("headroom_bytes") or 0)


SCORED = "push_scored"
SCORE_EVERY_SECONDS = 60.0
_SCORED_AT: dict[str, float] = {}


def _pushed_tops(repo, campaign_id: str) -> dict[str, list[int]]:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    rows = repo.conn.execute(
        "SELECT candidate_id, COUNT(*) AS seeds, MAX(n) AS top FROM measurements WHERE campaign_id=? "
        "AND analysis_version=? GROUP BY candidate_id", (str(campaign_id), ANALYSIS_VERSION)).fetchall()
    return {str(row["candidate_id"]): [int(row["seeds"]), int(row["top"])] for row in rows}


def _board_top(repo, campaign_id: str, law: str) -> int | None:
    from graph_scale_dynamics.observability import score_board
    found = score_board.board(repo, campaign_id)["scores"].get(str(law)) or {}
    return int(found["top_n"]) if found.get("top_n") is not None else None


def score_pushed(repo, state: dict, *, now: float | None = None) -> int:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    from graph_scale_dynamics.observability import score_board
    from graph_scale_dynamics.operations import push
    held = (state.get("campaigns") or {}).get(PUSH)
    clock = time.monotonic() if now is None else float(now)
    if not held or clock - _SCORED_AT.get(str(state.get("study")), -1e18) < SCORE_EVERY_SECONDS:
        return 0
    _SCORED_AT[str(state.get("study"))] = clock
    tops = _pushed_tops(repo, str(held))
    scored = state.setdefault(SCORED, {})
    done = 0
    for law in dict.fromkeys(push.laws(state) + [str(e["law"]) for e in state.get("pushed_done") or [] if e.get("law")]):
        home = (push.home_of(state, law) or {}).get("campaign")
        mark = tops.get(law)
        if not home or str(home) == str(held) or mark is None:
            continue
        board_top = _board_top(repo, str(home), law)
        if scored.get(law) == mark and (board_top is None or board_top >= mark[1]):
            continue
        own = repo.measurements(law, ANALYSIS_VERSION, str(home))
        sizes = {int(row["n"]) for row in own}
        rows = own + [row for row in repo.measurements(law, ANALYSIS_VERSION, str(held)) if int(row["n"]) not in sizes]
        score_board.keep(repo, str(home), {law: _store(repo, str(home)).law_score(str(home), law, rows=rows)})
        scored[law] = mark
        done += 1
    return done


FIRST, DESIGNED, BY_DESIGN = "push_first", "design_pushed", "the study's design"


def design_pushes(repo, state: dict) -> int:
    from graph_scale_dynamics.operations import push, study_seed, zone_search
    asked = zone_search.planned(state, FIRST, None) or []
    camp = study_seed.campaign_of(state)
    if not asked or camp is None:
        return 0
    done, added = state.setdefault(DESIGNED, []), 0
    for one in asked:
        prefix = str(one.get("law") or "")
        if not prefix or prefix in done:
            continue
        row = repo.conn.execute("SELECT candidate_id FROM campaign_candidates WHERE campaign_id=? AND candidate_id "
                                "LIKE ? ORDER BY candidate_id LIMIT 1", (str(camp), prefix + "%")).fetchone()
        if row is None:
            continue
        law = str(row["candidate_id"])
        label = (study_seed.standing(state).get(law) or {}).get("code") or law[:12]
        push.add(state, law, str(camp), label, by=BY_DESIGN, until=int(one["to"]))
        done.append(prefix)
        state.setdefault("events", []).append({"at": utc_now(), "pushed_by_the_design": label, "to": int(one["to"])})
        added += 1
    return added


@study_mutation
def tick(repo, *, now: float | None = None, force: bool = False) -> dict | None:
    from graph_scale_dynamics.operations import focus, modes
    state = focus.load(repo)
    if state is None or state.get("stopped"):
        return None
    clock = time.monotonic() if now is None else float(now)
    if not force and clock - _LAST.get(str(state["study"]), -1e18) < EVERY_SECONDS:
        return None
    _LAST[str(state["study"])] = clock
    designed = design_pushes(repo, state)
    before = (deepcopy(state.get(NOW)), list(state["campaigns"].values()), len(state.get("pushed") or []),
              deepcopy(state.get(WAITS)), deepcopy(state.get(SCORED)))
    done = step(repo, state)
    score_pushed(repo, state, now=clock)
    if (deepcopy(state.get(NOW)), list(state["campaigns"].values()), len(state.get("pushed") or []),
            deepcopy(state.get(WAITS)), deepcopy(state.get(SCORED))) != before or designed:
        focus.save(repo, state)
    modes.keep(repo, state)
    return done


__all__ = ["BY_DESIGN", "CEILING_RULE", "CONTRACT", "DESIGNED", "ENDED_BY_THE_PUSH", "FIRST", "design_pushes", "EVERY_SECONDS", "LET_STAND", "MEMORY_WAIT", "NOW", "REOPENED", "STOPPED_BEFORE", "ended_by_the_push", "memory_wait", "PUSH", "PUSHED_SLACK", "SEEDS", "asked", "campaign",
           "at_once", "beside", "central_laws", "claim_bytes", "claim_ceiling", "deeper_where_surprised", "forecast", "holders", "is_push", "plan", "price", "pushed", "pushed_ask",
           "LET_GO", "NOT_QUEUED", "PART", "owed", "part_of", "reach", "room_of", "rungs", "running", "SCORED", "SIX", "seeds_at", "score_pushed", "side_to", "step", "surprise", "tick", "trim",
           "waits_of", "WAITS", "workers"]
