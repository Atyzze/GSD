from __future__ import annotations

from graph_scale_dynamics.db.control_documents import study_mutation

import math

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.operations import run_times
from graph_scale_dynamics.scheduling import fleet_engine
from graph_scale_dynamics.services.worker import random_sources

CONTRACT = "gsd-push-1"
KEY = "pushed"
TOP = 10


CEILING = 1_048_576


def ceiling_of(state: dict | None, law: str) -> int:
    entry = next((e for e in entries(state) if str(e["law"]) == str(law)), None) or {}
    if entry.get("until") and not entry.get("to"):
        return int(entry["until"])
    return max(CEILING, int(entry.get("to") or CEILING))


def entries(state: dict | None) -> list[dict]:
    return [dict(e) for e in (state or {}).get(KEY) or [] if e.get("law")]


def home_of(state: dict | None, law: str) -> dict | None:
    for entry in entries(state) + [dict(e) for e in (state or {}).get("pushed_done") or [] if e.get("law")]:
        if str(entry["law"]) == str(law) and entry.get("of"):
            return {"campaign": str(entry["of"]), "label": entry.get("label") or str(law)[:12]}
    held = ((state or {}).get("contenders") or {}).get(str(law)) or {}
    return {"campaign": str(held["of"]), "label": held.get("label") or str(law)[:12]} if held.get("of") else None


def laws(state: dict | None) -> list[str]:
    return [str(e["law"]) for e in entries(state)]


def central(state: dict | None) -> list[str]:
    return [str(e["law"]) for e in (state or {}).get("central") or [] if e.get("law")]


OWN_LINE = "the law pushed when the push list began"
BY_THE_OPERATOR = "the operator"
PRESSED = "pressed_utc"
LET_GO = "let_go"
ADOPTED = "push_list_adopted"


def add(state: dict, law: str, of: str, label: str | None, *, by: str | None = None, first: bool = False,
        until: int | None = None) -> bool:
    held = state.setdefault(KEY, [])
    if any(e.get("law") == law for e in held):
        return False
    entry = {"law": law, "of": of, "label": label, "since": utc_now(), **({"by": by} if by else {}),
             **({"until": int(until)} if until else {})}
    held.insert(0, entry) if first else held.append(entry)
    if law in (state.get(LET_GO) or []):
        state[LET_GO].remove(law)
    state.setdefault("contenders", {}).setdefault(law, {"of": of, "label": label, "joined_utc": utc_now(),
                                                        "pushed": True})
    return True


def since_of(entry: dict | None) -> str | None:
    return (entry or {}).get(PRESSED) or (entry or {}).get("since")


def adopt_central(state: dict) -> int:
    taken = 0
    for entry in state.pop("central", None) or []:
        if entry.get("law"):
            taken += add(state, str(entry["law"]), str(entry.get("of")), entry.get("label"),
                         by=f"zone {entry.get('zone') or ''}".strip())
    return taken


def adopt_now(state: dict) -> bool:
    now = state.get("depth_now") or {}
    law = now.get("law")
    if not law or law in laws(state) or law in (state.get(LET_GO) or []):
        return False
    entry = (state.get("contenders") or {}).get(law) or {}
    return add(state, str(law), str(entry.get("of") or now.get("campaign")), now.get("label"), by=OWN_LINE, first=True)


def listed(state: dict | None, done=()) -> list[str]:
    from graph_scale_dynamics.operations import class_pushes
    held = (state or {}).get("contenders") or {}
    waits = class_pushes.waiting(state)
    return [law for law in laws(state) + central(state) if law not in done and law in held and law not in waits]


def ahead(state: dict, done) -> str | None:
    return next(iter(listed(state, done)), None)


def ended(state: dict, law: str, end: dict) -> dict | None:
    held = state.get(KEY) or []
    entry = next((e for e in held if e.get("law") == law), None)
    if entry is None:
        return None
    held.remove(entry)
    gone = dict(entry, **{k: end.get(k) for k in ("action", "rule", "at_n", "ended_utc")})
    state.setdefault("pushed_done", []).append(gone)
    state["events"].append({"at": utc_now(), "pushed_ended": entry.get("label"), "rule": end.get("rule"),
                            "at_n": end.get("at_n")})
    return gone


@study_mutation
def move(repo, law: str, to: int) -> dict:
    from graph_scale_dynamics.operations import focus, modes
    state = focus._loaded(repo)
    held = state.get(KEY) or []
    entry = next((e for e in held if str(e.get("law") or "").startswith(str(law or "").strip() or "-")), None)
    if entry is None:
        raise ValueError(f"{law!r} is not in the push list")
    held.remove(entry)
    held.insert(max(0, min(int(to), len(held))), entry)
    state["events"].append({"at": utc_now(), "push_moved": entry.get("label"), "to": held.index(entry) + 1})
    modes.keep(repo, state)
    focus.save(repo, state)
    return {"pushed": laws(state)}


def _found(repo, state: dict, law: str, campaign: str | None) -> tuple[str, str]:
    from graph_scale_dynamics.operations import focus
    if campaign:
        row = repo.conn.execute("SELECT candidate_id FROM campaign_candidates WHERE campaign_id=? AND candidate_id LIKE ?",
                                (str(campaign), f"{law}%")).fetchall()
        if len(row) == 1:
            return str(row[0]["candidate_id"]), str(campaign)
        raise ValueError(f"campaign {campaign} holds {len(row)} laws starting {law!r}: give the whole id")
    found = focus._chosen(repo, state, law)
    return str(found["candidate_id"]), str(found["campaign"])


@study_mutation
def toggle(repo, law: str, *, campaign: str | None = None, on: bool = True) -> dict:
    from graph_scale_dynamics.operations import focus, modes
    state = focus._loaded(repo)
    if not str(law or "").strip():
        raise ValueError("name the law to push")
    law, campaign = _found(repo, state, str(law).strip(), campaign)
    held = state.setdefault(KEY, [])
    there = next((e for e in held if e.get("law") == law), None)
    if on and there is None:
        name = focus.label(repo, campaign, law)
        add(state, law, campaign, name, by=BY_THE_OPERATOR, first=True)
        held[0][PRESSED] = utc_now()
        if (state.get("depth_done") or {}).get(law, {}).get("left"):
            state["depth_done"].pop(law)
        state["events"].append({"at": utc_now(), "pushed": name})
    elif not on and there is not None:
        held.remove(there)
        if law not in state.setdefault(LET_GO, []):
            state[LET_GO].append(law)
        state["events"].append({"at": utc_now(), "unpushed": there.get("label")})
    modes.keep(repo, state)
    focus.save(repo, state)
    return {"pushed": laws(state)}


@study_mutation
def past(repo, law: str, *, campaign: str | None = None) -> dict:
    from graph_scale_dynamics.operations import focus, modes, push_ladder
    state = focus._loaded(repo)
    if not str(law or "").strip():
        raise ValueError("name the law to push past its ceiling")
    law, campaign = _found(repo, state, str(law).strip(), campaign)
    held = state.setdefault(KEY, [])
    there = next((e for e in held if e.get("law") == law), None)
    if there is None:
        name = focus.label(repo, campaign, law)
        add(state, law, campaign, name)
        there = next(e for e in held if e.get("law") == law)
    camp = (state.get("campaigns") or {}).get(push_ladder.PUSH)
    ladder = sorted(int(n) for n in ((repo.campaign(str(camp)) or {}).get("spec") or {}).get("ladder") or []) if camp else []
    now = max(CEILING, int(there.get("to") or CEILING))
    there["to"] = next((n for n in ladder if n > now), now * 4)
    there[PRESSED] = utc_now()
    state["events"].append({"at": utc_now(), "pushed_past": there.get("label"), "to": there["to"]})
    modes.keep(repo, state)
    focus.save(repo, state)
    return {"pushed": laws(state), "to": there["to"]}


BASE = (64, 256, 1_024, 4_096)
LADDER = (16_384, 65_536, 262_144, 1_048_576, 4_194_304)
RUNGS = BASE + LADDER
MEMORY_LEAST, MEMORY_MOST = 1.0, 2.0


def pauses(repo, state: dict, law: str) -> dict | None:
    from graph_scale_dynamics.operations import focus, modes, push_ladder
    first = ahead(state, {})
    camp = ((state or {}).get("campaigns") or {}).get(push_ladder.PUSH)
    if first is None or str(first) == str(law) or not camp:
        return None
    above = modes.side_to(modes.here(repo))
    rows = repo.conn.execute(
        "SELECT n, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' "
        "AND status='leased' AND n>? GROUP BY n", (str(camp), str(first), int(above))).fetchall()
    if not rows:
        return None
    return {"law": str(first), "campaign": str(camp), "label": focus.label(repo, str(camp), str(first)),
            "running": sum(int(row["c"]) for row in rows), "n": max(int(row["n"]) for row in rows),
            "said": "pushing this law first pauses the seeds of the law first on the push list now, each saved"}


@study_mutation
def to(repo, law: str, n: int, *, campaign: str | None = None, room: str | None = None,
       warned: bool = False, confirmed: bool = False) -> dict:
    from graph_scale_dynamics.operations import focus, modes, push_reach
    state = focus._loaded(repo)
    if not str(law or "").strip():
        raise ValueError("name the law to push")
    if int(n) not in LADDER:
        raise ValueError(f"a law is pushed to one of {', '.join(f'{size:,}' for size in LADDER)}")
    kept = push_reach.level(room)
    if kept == push_reach.OVERRIDE and not warned:
        raise ValueError(f"a push with no reserve kept is started only when its warning is confirmed: "
                         f"{push_reach.WARNING}")
    law, campaign = _found(repo, state, str(law).strip(), campaign)
    refused = push_reach.judge(push_reach.reading(repo, law, seed_sizes(repo, law, state), LADDER), int(n), kept)
    if refused is not None:
        raise ValueError(push_reach.words(refused))
    paused = pauses(repo, state, law)
    if paused is not None and not confirmed:
        return {"asks": paused, "pushed": laws(state), "to": int(n), "room": kept}
    held = state.setdefault(KEY, [])
    there = next((e for e in held if e.get("law") == law), None)
    if there is None:
        name = focus.label(repo, campaign, law)
        add(state, law, campaign, name, by=BY_THE_OPERATOR, first=True)
        there = next(e for e in held if e.get("law") == law)
        state["pushed_done"] = [e for e in state.get("pushed_done") or [] if e.get("law") != law]
    elif held[0] is not there:
        held.remove(there)
        held.insert(0, there)
        there["by"] = BY_THE_OPERATOR
    there.pop("to", None)
    there.pop("until", None)
    there.pop("room", None)
    there[PRESSED] = utc_now()
    there["until" if int(n) < CEILING else "to"] = int(n)
    if kept != push_reach.BOTH:
        there["room"] = kept
    state["events"].append({"at": utc_now(), "pushed_to": there.get("label"), "to": int(n),
                            **({} if kept == push_reach.BOTH else {"room": kept, "keeps": push_reach.KEEPS[kept]})})
    modes.keep(repo, state)
    focus.save(repo, state)
    return {"pushed": laws(state), "to": int(n), "room": kept}


def bytes_at(found: list[dict], n: int) -> int | None:
    import math
    peaks = sorted((int(r["n"]), int(r["peak_bytes"])) for r in found if r.get("peak_bytes") and int(r["n"]) < int(n))
    if not peaks:
        return None
    top, at_top = peaks[-1]
    growth = MEMORY_LEAST
    if len(peaks) >= 2 and peaks[-2][1] > 0:
        below, at_below = peaks[-2]
        growth = min(MEMORY_MOST, max(MEMORY_LEAST, math.log(at_top / at_below) / math.log(top / below)))
    return int(at_top * (int(n) / top) ** growth)


def growth_between(lower: tuple[int, float] | None, upper: tuple[int, float]) -> float | None:
    import math
    if lower is None or lower[1] <= 0 or upper[1] <= 0 or upper[0] <= lower[0]:
        return None
    return round(math.log(upper[1] / lower[1]) / math.log(upper[0] / lower[0]), 2)


def _rows_of_windows(windows: dict[int, dict], seeds: int) -> list[dict]:
    rows = []
    for n in RUNGS:
        window = windows.get(int(n))
        if window is None:
            if n in BASE:
                rows.append({"n": n, "run": False, "automatic": True, "seconds": None, "peak_bytes": None,
                             "seed": None})
            continue
        memory = window.get("memory") or {}
        row = {"n": n, "run": not window["priced"], "automatic": n in BASE, "seconds": window["typical"],
               "peak_bytes": memory.get("high"), "typical_bytes": memory.get("typical"), "seed": window}
        if window["priced"]:
            row.update(growth=window["growth"], hours=round(float(window["typical"]) / 3600.0, 2),
                       core_hours=round(int(seeds) * float(window["typical"]) / 3600.0, 2))
        else:
            row.update(runs=int(window["seeds"]), core_hours_spent=round(float(window.get("total") or 0.0) / 3600.0, 2))
        rows.append(row)
    return rows


def cost(repo, law: str, *, starts: int = 1, found: list[dict] | None = None, climbed=(),
         windows: dict[int, dict] | None = None) -> dict:
    seeds = MORE_SEEDS * int(starts)
    if windows is not None:
        return _priced_climb(law, _rows_of_windows(windows, seeds), seeds, climbed, windows)
    known = [dict(r) for r in (sizes(repo, law) if found is None else found)]
    read = max((int(r["n"]) for r in known), default=None)
    rows = []
    for n in RUNGS:
        if read is not None and n <= read:
            here = next((r for r in known if int(r["n"]) == n), None)
            if here is not None:
                spent = (None if not here.get("seconds") else
                         round(int(here.get("runs") or 0) * float(here["seconds"]) / 3600.0, 2))
                rows.append({"n": n, "run": True, "automatic": n in BASE, "seconds": here.get("seconds"),
                             "peak_bytes": here.get("peak_bytes"), "runs": int(here.get("runs") or 0),
                             "core_hours_spent": spent})
            continue
        time = run_seconds(known, n)
        if time is None:
            if n in BASE:
                rows.append({"n": n, "run": False, "automatic": True, "seconds": None, "peak_bytes": None})
                continue
            break
        peak = bytes_at(known, n)
        rows.append({"n": n, "run": False, "automatic": n in BASE, "seconds": time["seconds"],
                     "growth": time["growth"], "peak_bytes": peak,
                     "core_hours": round(int(seeds) * float(time["seconds"]) / 3600.0, 2),
                     "hours": round(float(time["seconds"]) / 3600.0, 2)})
        known.append({"n": n, "seconds": time["seconds"], "peak_bytes": peak})
    return _priced_climb(law, rows, seeds, climbed, None, read)


def _priced_climb(law: str, rows: list[dict], seeds: int, climbed, windows: dict[int, dict] | None,
                  read: int | None = None) -> dict:
    total = 0.0
    for row in rows:
        if not row["run"] and row.get("core_hours") is not None:
            total += float(row["core_hours"])
            row["core_hours_from_here"] = round(total, 2)
    whole = {int(n) for n in climbed}
    climb, timed, weighed = 0.0, None, None
    for row in rows:
        if row.get("seconds"):
            if int(row["n"]) not in whole:
                climb += int(seeds) * float(row["seconds"]) / 3600.0
            row["push_core_hours"] = round(climb, 2)
            row["time_growth"] = growth_between(timed, (int(row["n"]), float(row["seconds"])))
            timed = (int(row["n"]), float(row["seconds"]))
        weight = row.get("typical_bytes") or row.get("peak_bytes")
        if weight:
            row["memory_growth"] = growth_between(weighed, (int(row["n"]), float(weight)))
            weighed = (int(row["n"]), float(weight))
    if windows is not None:
        read = max((int(row["n"]) for row in rows if row["run"]), default=None)
    said = ("each size read from the seeds every column counts there; above the sizes it ran, priced from every "
            "size it ran below" if windows is not None else
            "each size priced from this law's own runs at the two sizes below it")
    return {"law": str(law), "read_to": read, "seeds": int(seeds), "sizes": rows, "base": list(BASE),
            "window_contract": WINDOW_CONTRACT, "window_words": WINDOW_WORDS, "memory_words": MEMORY_WORDS,
            "counted_words": COUNTED_WORDS, "ladder": list(LADDER), "climbed": sorted(whole),
            "words": f"{said}: time grows between linearly and with the cube of N, memory between linearly and with "
                     f"its square; {seeds} seeds a rung, three of each start, so the hours are one seed's and the "
                     "core-hours those of all",
            "climb": "a push runs the law's ladder again from N=64 in a campaign of its own, three seeds of every start "
                     "a rung, each rung whole before the next is bought: a push to any size climbs every rung below it "
                     "first, and never skips one"}


def deepest(repo, campaigns: list[str]) -> list[dict]:
    if not campaigns:
        return []
    marks = ",".join("?" for _ in campaigns)
    out: dict[str, dict] = {}
    for row in repo.conn.execute(
            "SELECT candidate_id, campaign_id, MAX(n) AS deepest, COUNT(*) AS runs FROM jobs WHERE kind='simulate' "
            f"AND status='done' AND campaign_id IN ({marks}) GROUP BY candidate_id, campaign_id",
            tuple(str(c) for c in campaigns)).fetchall():
        law, n = str(row["candidate_id"]), int(row["deepest"])
        held = out.setdefault(law, {"law": law, "deepest": n, "campaign": str(row["campaign_id"]), "runs": 0})
        held["runs"] += int(row["runs"])
        if n > held["deepest"]:
            held.update(deepest=n, campaign=str(row["campaign_id"]))
    return sorted(out.values(), key=lambda r: (-r["deepest"], -r["runs"], r["law"]))


def sizes(repo, law: str) -> list[dict]:
    rows = repo.conn.execute(
        "SELECT j.n AS n, COUNT(*) AS runs, MAX(a.peak_rss_bytes) AS peak, AVG(a.wall_seconds) AS seconds, "
        "MAX(a.peak_edge_count) AS edges FROM jobs j JOIN attempts a ON a.job_id=j.job_id WHERE j.candidate_id=? "
        "AND j.kind='simulate' AND a.exit_code=0 GROUP BY j.n ORDER BY j.n",
        (str(law),)).fetchall()
    return [{"n": int(r["n"]), "runs": int(r["runs"]), "peak_bytes": int(r["peak"]) if r["peak"] else None,
             "seconds": round(float(r["seconds"]), 1) if r["seconds"] is not None else None,
             "edges": int(r["edges"]) if r["edges"] else None} for r in rows]


WHOLE, RUNNING, UNFREEZING, STORED, WAITING, FAILED = "whole", "running", "unfreezing", "stored", "waiting", "failed"
PROBING, TO_PROBE = "probing", "to probe"
RUN_STATES = (WHOLE, PROBING, TO_PROBE, RUNNING, UNFREEZING, STORED, FAILED, WAITING)
RUN_WORDS = {WHOLE: "its run has ended and its probes have read it", RUNNING: "evolving now",
             UNFREEZING: "taking up its saved state: it ran before and goes on from there",
             STORED: "stored: it ran before, was stopped with its state saved, and waits for a worker",
             WAITING: "waiting for a worker: not begun", FAILED: "its run failed",
             PROBING: "its chains have ended and the probes are reading its graphs now",
             TO_PROBE: "its chains have ended; its graphs wait for a probe"}
MORE_SEEDS = 3
UNFREEZING_SECONDS = 15.0
RUNS_CONTRACT = "gsd-push-runs-1"


def state_of(status: str, tried: int, since_start: float | None) -> str:
    if status == "done":
        return WHOLE
    if status == "leased":
        return UNFREEZING if tried and since_start is not None and since_start < UNFREEZING_SECONDS else RUNNING
    if status in ("failed", "lost"):
        return FAILED
    return STORED if tried else WAITING


def run_rows(repo, law: str) -> list[dict]:
    return [dict(row) for row in repo.conn.execute(
        "SELECT j.job_id AS job_id, j.campaign_id AS campaign_id, j.n AS n, j.start AS start, j.seed AS seed, j.status AS status, "
        "j.error AS error, "
        "(SELECT COUNT(*) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NOT NULL) AS tried, "
        "(SELECT COALESCE(SUM(a.wall_seconds),0) FROM attempts a WHERE a.job_id=j.job_id "
        "AND a.finished_utc IS NOT NULL) AS spent, "
        "(SELECT MAX(a.peak_rss_bytes) FROM attempts a WHERE a.job_id=j.job_id "
        "AND a.finished_utc IS NOT NULL) AS peak, "
        "(SELECT MAX(a.started_utc) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NULL) AS started, "
        "(SELECT q.status FROM analysis_queue q WHERE q.producer_job=j.job_id ORDER BY q.updated_utc DESC LIMIT 1) "
        "AS probe_status, "
        "(SELECT q.wall_seconds FROM analysis_queue q WHERE q.producer_job=j.job_id AND q.status='done' "
        "ORDER BY q.updated_utc DESC LIMIT 1) AS probe_wall, "
        "(SELECT MAX(q.updated_utc) FROM analysis_queue q WHERE q.producer_job=j.job_id AND q.status='leased') "
        "AS probe_since "
        "FROM jobs j WHERE j.candidate_id=? AND j.kind='simulate' AND j.status<>'cancelled' "
        "ORDER BY j.n, j.start, j.seed, j.campaign_id", (str(law),)).fetchall()]


def probe_prices(repo, law: str) -> dict[int, float]:
    own: dict[int, list[float]] = {}
    for row in repo.conn.execute(
            "SELECT n, wall_seconds FROM analysis_queue WHERE candidate_id=? AND status='done' "
            "AND wall_seconds IS NOT NULL",
            (str(law),)).fetchall():
        own.setdefault(int(row["n"]), []).append(float(row["wall_seconds"]))
    found = {n: sorted(v)[len(v) // 2] for n, v in own.items() if v}
    missing = [n for n in RUNGS if n not in found]
    for row in repo.conn.execute(
            "SELECT n, AVG(wall_seconds) AS s FROM analysis_queue WHERE status='done' AND wall_seconds IS NOT NULL "
            f"AND n IN ({','.join('?' for _ in missing) or 'NULL'}) GROUP BY n", tuple(missing)).fetchall():
        if row["s"] is not None:
            found[int(row["n"])] = float(row["s"])
    known = [{"n": n, "seconds": seconds} for n, seconds in sorted(found.items())]
    for n in RUNGS:
        if n not in found:
            priced = run_seconds(known, n)
            if priced is not None:
                found[n] = float(priced["seconds"])
                known.append({"n": n, "seconds": found[n]})
    return {int(n): round(float(v), 1) for n, v in sorted(found.items())}


def side_by_side(reach: dict, n: int) -> int | None:
    from graph_scale_dynamics.operations import push_reach
    row = next((row for row in reach.get("sizes") or [] if int(row["n"]) == int(n)), None)
    if row is None or row.get("needs_bytes") is None:
        return None
    return int((row.get("at_once") or {}).get(push_reach.BOTH) or 0)


def same_chains(repo, camp: str, home: str, law: str, n: int) -> bool:
    from graph_scale_dynamics.operations import focus, kept_runs
    spec = focus._spec_of(repo, str(home), str(law))
    return (kept_runs.wanted_key((repo.campaign(str(camp)) or {}).get("spec") or {}, law, spec, int(n))
            == kept_runs.wanted_key((repo.campaign(str(home)) or {}).get("spec") or {}, law, spec, int(n)))


def ended_elsewhere(repo, home: str, law: str) -> str | None:
    from graph_scale_dynamics.domain.model import TERMINAL_CANDIDATE_STATES
    row = repo.conn.execute("SELECT state FROM campaign_candidates WHERE campaign_id=? AND candidate_id=?",
                            (str(home), str(law))).fetchone()
    if row is None or str(row["state"]) not in TERMINAL_CANDIDATE_STATES:
        return None
    return (f"campaign {home}, where this law ran this size, has ended it ({str(row['state']).lower()}) and ran its "
            f"chains at another length than the push runs them: push the law to this size, and more seeds run in "
            f"the push's campaign")


def ran_in(repo, campaign: str, law: str, n: int) -> bool:
    row = repo.conn.execute("SELECT 1 FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=? AND kind='simulate' "
                            "AND status<>'cancelled' LIMIT 1", (str(campaign), str(law), int(n))).fetchone()
    return row is not None


def press_refusal(repo, state: dict | None, law: str, home: str, n: int) -> str | None:
    from graph_scale_dynamics.operations import push_ladder
    camp = ((state or {}).get("campaigns") or {}).get(push_ladder.PUSH)
    if not camp or str(camp) == str(home) or ran_in(repo, str(camp), str(law), int(n)) \
            or same_chains(repo, str(camp), str(home), str(law), int(n)):
        return None
    return ended_elsewhere(repo, str(home), str(law))


def presses_refused(repo, state: dict | None, law: str, home: str | None, sizes) -> dict[str, str]:
    if state is None or not home or not hasattr(repo, "conn"):
        return {}
    found = {}
    for n in sorted({int(n) for n in sizes}):
        try:
            said = press_refusal(repo, state, str(law), str(home), n)
        except (ArithmeticError, KeyError, OSError, TypeError, ValueError):
            continue
        if said:
            found[str(n)] = said
    return found


def press_campaign(repo, state: dict, law: str, home: str, n: int) -> str:
    from graph_scale_dynamics.operations import focus, push_ladder
    camp = str(push_ladder.campaign(repo, state))
    if camp == str(home):
        return camp
    if ran_in(repo, camp, str(law), int(n)) or same_chains(repo, camp, str(home), str(law), int(n)):
        push_ladder._held(repo, camp, str(law), focus._spec_of(repo, str(home), str(law)), operator=True)
        return camp
    refused = ended_elsewhere(repo, str(home), str(law))
    if refused:
        raise ValueError(refused)
    return str(home)


def opened_at(repo, state: dict, law: str, home: str) -> str:
    from graph_scale_dynamics.operations import focus, push_ladder
    camp = str(push_ladder.campaign(repo, state))
    push_ladder._held(repo, camp, str(law), focus._spec_of(repo, str(home), str(law)), operator=True)
    return camp


def rung_below(n: int) -> int | None:
    return max((size for size in RUNGS if size < int(n)), default=None)


def seeds_ran(repo, law: str) -> dict[tuple[str, int], dict[str, set[int]]]:
    found: dict[tuple[str, int], dict[str, set[int]]] = {}
    for row in repo.conn.execute(
            "SELECT DISTINCT start, n, seed, status FROM jobs WHERE candidate_id=? AND kind='simulate' "
            "AND seed IS NOT NULL AND status<>'cancelled'", (str(law),)).fetchall():
        held = found.setdefault((str(row["start"]), int(row["n"])), {"asked": set(), "done": set()})
        held["asked"].add(int(row["seed"]))
        if str(row["status"]) == "done":
            held["done"].add(int(row["seed"]))
    return found


def next_seeds(ran: dict, start: str, n: int, count: int, source: str = random_sources.TWISTER) -> list[int]:
    asked = (ran.get((start, int(n))) or {}).get("asked") or set()
    below = rung_below(n)
    carried = [] if asked or below is None else sorted((ran.get((start, below)) or {}).get("done") or ())
    chosen = carried[:int(count)]
    first = random_sources.next_seed(source, [*asked, *chosen])
    return chosen + list(range(first, first + int(count) - len(chosen)))


def waiting_seeds(repo, law: str, start: str, n: int, count: int) -> list[dict]:
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    from graph_scale_dynamics.scheduling.pressed import NOT_PRESSED_SQL
    return [dict(row) for row in repo.conn.execute(
        "SELECT j.job_id, j.campaign_id, j.seed FROM jobs j JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc ON "
        "cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.candidate_id=? AND j.start=? AND j.n=? AND j.kind='simulate' "
        f"AND j.status='queued' AND j.attempts=0 AND c.status='active' AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')} "
        f"AND {NOT_PRESSED_SQL.replace('requested_by', 'j.requested_by')} ORDER BY j.seed, j.created_utc, j.job_id LIMIT ?",
        (str(law), str(start), int(n), *TERMINAL_STATES, int(count))).fetchall()]


def ended_seeds(repo, law: str, start: str, n: int) -> list[dict]:
    from graph_scale_dynamics.db.lane_yield import ENDED_REASON
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    return [dict(row) for row in repo.conn.execute(
        "SELECT DISTINCT ON (j.seed) j.job_id, j.campaign_id, j.seed FROM jobs j JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc ON "
        "cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id WHERE j.candidate_id=? AND j.start=? AND j.n=? AND j.kind='simulate' AND j.seed IS NOT NULL "
        f"AND j.status='cancelled' AND j.error=? AND c.status='active' AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')} "
        "AND NOT EXISTS (SELECT 1 FROM jobs k WHERE k.candidate_id=j.candidate_id AND k.start=j.start AND k.n=j.n AND k.seed=j.seed AND k.kind='simulate' "
        "AND k.status<>'cancelled') ORDER BY j.seed, j.created_utc, j.job_id",
        (str(law), str(start), int(n), ENDED_REASON, *TERMINAL_STATES)).fetchall()]


def take_up(repo, rows: list[dict], n: int, by: str) -> int:
    from graph_scale_dynamics.db.decision_store import queue_priority
    from graph_scale_dynamics.scheduling import pressed
    taken = [row["job_id"] for row in rows if repo.requeue_cancelled_job(row["job_id"], queue_priority(0, int(n)), by=by)]
    if taken:
        pressed.note_put_first(repo, taken)
    return len(taken)


def put_first(repo, rows: list[dict], n: int, by: str) -> int:
    from graph_scale_dynamics.db.decision_store import queue_priority
    from graph_scale_dynamics.scheduling import pressed
    put = sum(int(repo.conn.execute(
        "UPDATE jobs SET requested_by=?,priority=?,next_attempt_utc=NULL,updated_utc=? WHERE job_id=? AND status='queued'",
        (by, queue_priority(0, int(n)), utc_now(), row["job_id"])).rowcount or 0) for row in rows)
    if put:
        pressed.note_put_first(repo, [row["job_id"] for row in rows])
    return put


def short_of(ran: dict, starts: dict[str, str], n: int) -> dict[str, str]:
    if int(n) not in RUNGS:
        raise ValueError(f"N={int(n):,} is no rung of the ladder")
    below = rung_below(n)
    return {start: name for start, name in starts.items() if below is not None and not (ran.get((start, int(n))) or {}).get("asked")
            and not (ran.get((start, below)) or {}).get("done")}


def one_past(ran: dict, starts: dict[str, str], n: int) -> None:
    short = short_of(ran, starts, n)
    if short:
        raise ValueError(f"N={rung_below(n):,} has no run of {', '.join(short.values())} of this law yet: a start goes one size past the "
                         f"deepest it ran, never further")


def every_start_at(ran: dict, starts: dict[str, str], n: int) -> tuple[dict[str, str], dict[str, str]]:
    short = {} if int(n) <= BASE[-1] and int(n) in RUNGS else short_of(ran, starts, n)
    if len(short) == len(starts):
        one_past(ran, starts, n)
    return {start: name for start, name in starts.items() if start not in short}, short


@study_mutation
def more_seeds(repo, law: str, n: int, *, campaign: str | None = None, count: int | None = None,
               may_pause: bool = False, starts: list[str] | None = None) -> dict:
    from graph_scale_dynamics.operations import focus, push_ladder, push_reach
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.domain.campaign import start_names
    from graph_scale_dynamics.scheduling.job_creation import starts_asked
    state = focus._loaded(repo)
    if not str(law or "").strip():
        raise ValueError("name the law to give more seeds")
    law, home = _found(repo, state, str(law).strip(), campaign)
    ran = seeds_ran(repo, law)
    spec = (repo.campaign(str(home)) or {}).get("spec") or {}
    names = start_names(spec)
    asked, short = {start: names[start] for start in starts_asked(spec, starts)}, {}
    if starts is None:
        asked, short = every_start_at(ran, asked, int(n))
    else:
        one_past(ran, asked, int(n))
    ended = {start: ended_seeds(repo, law, start, int(n)) for start in asked}
    began = any(at == int(n) for _start, at in ran) or any(ended.values())
    campaign = press_campaign(repo, state, str(law), str(home), int(n)) if began else opened_at(repo, state, law, home)
    reach = push_reach.reading(repo, law, seed_sizes(repo, law, state), [int(n)])
    refused = push_reach.judge(reach, int(n), push_reach.BOTH)
    if refused is not None:
        raise ValueError(push_reach.words(refused))
    fits = side_by_side(reach, int(n))
    if fits == 0:
        raise ValueError(f"not one seed of N={int(n):,} fits beside the host's two reserves: its seeds ran past them")
    if count is None:
        count = MORE_SEEDS if fits is None else min(MORE_SEEDS, fits)
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= MORE_SEEDS:
        raise ValueError(f"more seeds are asked one to {MORE_SEEDS} at a time, not {count}")
    store = push_ladder._store(repo, str(campaign))
    if repo.candidate(str(law), str(campaign)) is None:
        raise ValueError(f"campaign {campaign} does not hold this law")
    by = pressed.BY + (f"; {pressed.MAY_PAUSE}" if may_pause else "")
    waited = {start: waiting_seeds(repo, law, start, int(n), count) for start in asked}
    ahead = sum(put_first(repo, rows, int(n), by) for rows in waited.values())
    again = {start: ended[start][:count - len(waited[start])] for start in asked}
    back = take_up(repo, [row for rows in again.values() for row in rows], int(n), by)
    held = {start: waited[start] + again[start] for start in asked}
    ran = seeds_ran(repo, law) if back else ran
    fresh = {start: next_seeds(ran, start, int(n), count - len(held[start]), fleet_engine.source_asked(repo)) if count > len(held[start]) else [] for start in asked}
    seeds = {start: [int(row["seed"]) for row in held[start]] + fresh[start] for start in asked}
    made = ahead + back + sum(int(store.enqueue_seeds(str(campaign), str(law), int(n), seeds=len(which), queue_order=0, named=which, starts=[start], by=by) or 0)
                       for start, which in fresh.items() if which)
    blocked = None if may_pause else pressed.blocked_by_the_push(repo)
    if blocked is not None:
        blocked["label"] = focus.label(repo, blocked["campaign"], blocked["law"])
    state.setdefault("events", []).append({"at": utc_now(), "more_seeds": focus.label(repo, home, law),
                                           "n": int(n), "seeds": seeds, "in": str(campaign)})
    focus.save(repo, state)
    return {"law": law, "campaign": str(campaign), "home": str(home), "n": int(n), "seeds": seeds, "queued": made, "put_first": ahead, "taken_up": back,
            "runs_now": blocked is None, "side_by_side": fits, "blocked": blocked,
            "said": (f"{made} seed{'' if made == 1 else 's'} {'put first' if ahead == made and made else 'taken up again' if back == made and made else 'queued'} at N={int(n):,} ("
                     + "; ".join(f"{asked[start]} {', '.join(str(seed) for seed in which)}" for start, which in seeds.items()) + "), "
                     + (f"to start once a worker is free: every worker runs {blocked['label']}, first on the push list"
                        if blocked else "first in the queue: the next free worker takes them, within seconds")
                     + (f"; not {', '.join(short.values())}, which {'has' if len(short) == 1 else 'have'} not run N={rung_below(n):,} yet" if short else ""))}


def let_pause(repo, law: str, n: int) -> dict:
    from graph_scale_dynamics.scheduling import pressed
    if not str(law or "").strip() or int(n) <= 0:
        raise ValueError("name the law and the size its pressed seeds wait at")
    moved = repo.conn.execute(
        "UPDATE jobs SET requested_by=?, updated_utc=? WHERE candidate_id LIKE ? AND n=? AND kind='simulate' "
        "AND status='queued' AND requested_by=?", (f"{pressed.BY}; {pressed.MAY_PAUSE}", utc_now(),
                                                   f"{str(law).strip()}%", int(n), pressed.BY)).rowcount or 0
    return {"law": str(law), "n": int(n), "may_pause": int(moved),
            "said": f"{moved} pressed seed{'' if moved == 1 else 's'} at N={int(n):,} may pause the push's first law"}


def probe_state(state: str, probe_status) -> str:
    if state != WHOLE or not probe_status:
        return state
    return {"leased": PROBING, "queued": TO_PROBE}.get(str(probe_status), WHOLE)


def _after(clock, seconds: float) -> str:
    from datetime import timedelta
    return (clock + timedelta(seconds=float(seconds))).strftime("%Y-%m-%dT%H:%M:%SZ")


def window_left(window: dict | None, seed: dict) -> list[float] | None:
    if not window:
        return None
    spent = float(seed.get("seconds") or 0.0) + float(seed.get("probe_seconds") or 0.0)
    return [round(max(0.0, float(window["low"]) - spent), 1), round(max(0.0, float(window["high"]) - spent), 1)]


COUNTED_WORDS = ("a seed is one run of one start; every column of a size reads the same seeds: where the push climbs, "
                 "the seeds its own campaign ran and those another campaign ran under the same execution, which it "
                 "keeps and does not run again; elsewhere every seed of the law, one run a seed, the furthest on")


def run_key(row: dict) -> tuple[int, str, int]:
    return int(row["n"]), str(row.get("start") or "empty"), int(row["seed"])


def _state_now(row: dict, clock) -> tuple[str, float | None]:
    from graph_scale_dynamics.operations import zone_live
    started = zone_live.when(row.get("started"))
    since = None if started is None else max(0.0, (clock - started).total_seconds())
    return probe_state(state_of(str(row["status"]), int(row.get("tried") or 0), since), row.get("probe_status")), since


def counted(rows: list[dict], *, prefer: str | None = None, kept: dict | None = None, now=None) -> list[dict]:
    from datetime import datetime, timezone
    clock = now or datetime.now(timezone.utc)
    taken = {str(run.get("job_id")) for runs_at in (kept or {}).values() for run in runs_at or []}
    climbing = {int(row["n"]) for row in rows if prefer is not None and str(row["campaign_id"]) == str(prefer)}
    climbing |= {int(n) for n, runs_at in (kept or {}).items() if runs_at}
    best: dict[tuple[int, str, int], tuple[int, dict]] = {}
    for row in rows:
        n = int(row["n"])
        held = str(row.get("job_id")) in taken
        if n in climbing and str(row["campaign_id"]) != str(prefer) and not held:
            continue
        place = RUN_STATES.index(_state_now(row, clock)[0])
        key = run_key(row)
        if key not in best or place < best[key][0]:
            best[key] = (place, dict(row, kept=held))
    return [best[key][1] for key in sorted(best)]


GOING = (RUNNING, UNFREEZING, STORED, WAITING, PROBING, TO_PROBE)


def running_on(rows: list[dict], chosen: list[dict], clock) -> dict[int, list[dict]]:
    ended = {run_key(row): row for row in chosen if _state_now(row, clock)[0] == WHOLE}
    found: dict[int, list[dict]] = {}
    for row in sorted(rows, key=run_key):
        key = run_key(row)
        state, since = _state_now(row, clock)
        whole = ended.get(key)
        if whole is None or state not in GOING or str(row["campaign_id"]) != str(whole["campaign_id"]) \
                or row.get("job_id") == whole.get("job_id"):
            continue
        spent = float(row.get("spent") or 0.0)
        found.setdefault(key[0], []).append({
            "start": key[1], "seed": key[2], "state": state, "campaign": str(row["campaign_id"]), "again": True,
            "seconds": round(spent + (since if state in (RUNNING, UNFREEZING) and since is not None else 0.0), 1),
            "before": round(spent, 1) if state in (RUNNING, UNFREEZING, STORED) and spent else None})
    return found


def runs(rows: list[dict], priced: dict[int, float] | None = None, *, now=None, prefer: str | None = None,
         kept: dict | None = None, probes: dict[int, float] | None = None,
         windows: dict[int, dict] | None = None, told: dict[tuple[int, str], float] | None = None) -> dict:
    from datetime import datetime, timedelta, timezone

    from graph_scale_dynamics.operations import zone_live
    clock = now or datetime.now(timezone.utc)
    chosen = counted(rows, prefer=prefer, kept=kept, now=clock)
    climbing = {int(row["n"]) for row in chosen
                if prefer is not None and (str(row["campaign_id"]) == str(prefer) or row.get("kept"))}
    best: dict[tuple[int, str, int], dict] = {}
    for row in chosen:
        state, since = _state_now(row, clock)
        spent = float(row.get("spent") or 0.0)
        probed = zone_live.when(row.get("probe_since"))
        probing = None if probed is None else max(0.0, (clock - probed).total_seconds())
        best[run_key(row)] = {
            "start": run_key(row)[1], "seed": int(row["seed"]), "state": state, "campaign": str(row["campaign_id"]), "kept": bool(row.get("kept")),
            "seconds": round(spent + (since if state in (RUNNING, UNFREEZING) and since is not None else 0.0), 1),
            "before": round(spent, 1) if state in (RUNNING, UNFREEZING, STORED) and spent else None,
            "probe_seconds": (round(float(row["probe_wall"]), 1) if row.get("probe_wall") is not None else
                              round(probing, 1) if state == PROBING and probing is not None else None),
            "error": (str(row.get("error") or "")[:200] or None) if state == FAILED else None}
    out = []
    on = running_on(rows, chosen, clock)
    ended = (WHOLE, PROBING, TO_PROBE)
    for n in sorted({key[0] for key in best}):
        seeds = [best[key] for key in sorted(best) if key[0] == n]
        window = (windows or {}).get(n)
        whole = sorted(seed["seconds"] for seed in seeds if seed["state"] in ended and seed["seconds"] > 0)
        goes = [seed for seed in seeds if seed["state"] in (RUNNING, UNFREEZING)]
        typical = run_times.mean(whole, [seed["seconds"] for seed in goes]) if whole else (window["evolve"] if window else (priced or {}).get(n))
        by_start = {start: run_times.mean(took, [seed["seconds"] for seed in goes if seed["start"] == start]) for start in {seed["start"] for seed in seeds} if (took := [
            seed["seconds"] for seed in seeds if seed["start"] == start and seed["state"] in ended and seed["seconds"] > 0])}
        read = sorted(seed["probe_seconds"] for seed in seeds if seed["state"] == WHOLE and seed.get("probe_seconds"))
        probe = read[len(read) // 2] if read else (window["probe"] if window else (probes or {}).get(n))
        left, spread = None, None
        for seed in seeds:
            if seed["state"] in (WHOLE, FAILED):
                continue
            own = by_start.get(seed["start"], (told or {}).get((n, seed["start"]), typical))
            seed["typical_seconds"] = None if own is None else round(float(own), 1)
            evolving = (None if own is None else 0.0 if seed["state"] in (PROBING, TO_PROBE)
                        else run_times.left_of(seed["seconds"], own))
            reading = (None if probe is None else max(0.0, float(probe) - float(seed.get("probe_seconds") or 0.0)))
            seed["left_seconds"] = None if evolving is None else round(evolving, 1)
            seed["probe_left_seconds"] = None if reading is None else round(reading, 1)
            whole_left = None if evolving is None else evolving + (reading or 0.0)
            seed["all_left_seconds"] = None if whole_left is None else round(whole_left, 1)
            if whole_left is not None:
                left = max(left or 0.0, whole_left)
            seed["window_left"] = window_left(window, seed)
            if seed["window_left"] is not None:
                spread = [max(a, b) for a, b in zip(spread or [0.0, 0.0], seed["window_left"], strict=True)]
        counts = {state: sum(1 for seed in seeds if seed["state"] == state) for state in RUN_STATES}
        out.append({"n": n, "seeds": seeds, "counts": {k: v for k, v in counts.items() if v},
                    "window": window, "left_window": spread,
                    "ends_window_utc": None if spread is None else [_after(clock, spread[0]), _after(clock, spread[1])],
                    "typical_seconds": None if typical is None else round(float(typical), 1),
                    "typical_from": "its own seeds at this size" if whole else ("priced from the sizes below"
                                                                              if typical is not None else None),
                    "probe_seconds": None if probe is None else round(float(probe), 1),
                    "probe_from": "its own seeds at this size" if read else ("every law's probes at this size, or "
                                                                             "priced from the sizes below"
                                                                             if probe is not None else None),
                    "low_seconds": whole[0] if whole else None, "high_seconds": whole[-1] if whole else None,
                    "left_seconds": left,
                    "ends_utc": None if left is None else (clock + timedelta(seconds=left)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "whole": bool(seeds) and all(seed["state"] == WHOLE for seed in seeds),
                    "unfinished": sum(1 for row in rows if int(row["n"]) == n and str(row["status"]) in ("queued", "leased")),
                    **({"again": on[n]} if n in on else {})})
    live = bool(on) or any(seed["state"] in GOING for size in out for seed in size["seeds"])
    return {"contract": RUNS_CONTRACT, "sizes": out, "live": live, "words": dict(RUN_WORDS),
            "climbing": sorted(climbing), "push_campaign": None if prefer is None else str(prefer)}


TIME_LEAST, TIME_MOST = 1.0, 3.0


def run_seconds(found: list[dict], n: int) -> dict | None:
    import math
    times = sorted((int(r["n"]), float(r["seconds"])) for r in found if r.get("seconds") and int(r["n"]) < int(n))
    if not times:
        return None
    top, at_top = times[-1]
    growth = TIME_LEAST
    if len(times) >= 2 and times[-2][1] > 0:
        below, at_below = times[-2]
        growth = min(TIME_MOST, max(TIME_LEAST, math.log(at_top / at_below) / math.log(top / below)))
    return {"seconds": round(at_top * (int(n) / top) ** growth, 1), "growth": round(growth, 3)}


WINDOW_CONTRACT = "gsd-seed-window-1"
WINDOW_WORDS = ("a seed's time is its chains' run and its probes' read together. At a size it ran: from its fastest "
                "seed there to its slowest. Above: the size it ran last, grown by the least and by the most its time "
                "grew between any two sizes it ran (each held between N and N cubed), a typical seed by its last step")


def _upper_median(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[len(ordered) // 2]


def _exponent(lower: tuple[int, float], upper: tuple[int, float]) -> float | None:
    import math
    if lower[1] <= 0 or upper[1] <= 0 or upper[0] <= lower[0]:
        return None
    return math.log(upper[1] / lower[1]) / math.log(upper[0] / lower[0])


MEMORY_WORDS = ("a seed's memory is the largest the operating system saw it hold, its chains' run and every attempt it "
                "took. At a size it ran: from its smallest seed there to its largest, the same seeds as its time. "
                "Above: the size it ran last, the smallest grown by the least and the largest by the most its memory "
                "grew between any two sizes it ran (each held between N and N squared), a typical seed by its last step")


def _priced_steps(typical: dict[int, float], below: list[int], least: float, most: float) -> tuple[float, float, float]:
    steps = [_exponent((a, typical[a]), (b, typical[b])) for a, b in zip(below, below[1:], strict=False)]
    held = [min(most, max(least, g)) for g in steps if g is not None] or [least]
    return min(held), max(held), held[-1]


def memory_windows(peaks: dict[int, list[int]], ran: set[int] | list[int], sizes=RUNGS) -> dict[int, dict]:
    seen = sorted(n for n, found in peaks.items() if found)
    typical = {n: float(_upper_median(peaks[n])) for n in seen}
    out: dict[int, dict] = {}
    for place, n in enumerate(seen):
        grew = None if place == 0 else _exponent((seen[place - 1], typical[seen[place - 1]]), (n, typical[n]))
        out[n] = {"n": n, "low": int(min(peaks[n])), "high": int(max(peaks[n])), "typical": int(typical[n]),
                  "seeds": len(peaks[n]), "priced": False, "from": None,
                  "growth": None if grew is None else [round(grew, 2), round(grew, 2)]}
    for n in sorted({int(m) for m in sizes} - set(out) - {int(m) for m in ran}):
        below = [m for m in seen if m < n]
        if not below:
            continue
        top = below[-1]
        least, most, last = _priced_steps(typical, below, MEMORY_LEAST, MEMORY_MOST)
        scale = n / top
        out[n] = {"n": n, "low": int(min(peaks[top]) * scale ** least), "high": int(max(peaks[top]) * scale ** most),
                  "typical": int(typical[top] * scale ** last), "seeds": 0, "priced": True, "from": [below[0], top],
                  "growth": [round(least, 2), round(most, 2)]}
    return dict(sorted(out.items()))


MEMORY_SAFETY = 1.1


def peaks_of_rows(rows: list[dict]) -> dict[int, list[int]]:
    peaks: dict[int, list[int]] = {}
    for row in rows:
        if str(row.get("status")) == "done" and float(row.get("spent") or 0.0) > 0 and row.get("peak"):
            peaks.setdefault(int(row["n"]), []).append(int(row["peak"]))
    return peaks


def seed_peaks(repo, law: str, campaign: str | None = None, *, kept: dict | None = None,
               rows: list[dict] | None = None) -> dict[int, list[int]]:
    from graph_scale_dynamics.operations import kept_runs
    if kept is None:
        kept = kept_runs.elsewhere(repo, str(campaign), str(law)) if campaign else {}
    found = run_rows(repo, str(law)) if rows is None else rows
    return peaks_of_rows(counted(found, prefer=None if not campaign else str(campaign), kept=kept))


def seed_memory(peaks: dict[int, list[int]], n: int) -> dict | None:
    held = {int(m): [int(p) for p in ([found] if isinstance(found, (int, float)) else found or []) if p]
            for m, found in (peaks or {}).items()}
    window = memory_windows({m: found for m, found in held.items() if found}, (), [int(n)]).get(int(n))
    if window is None:
        return None
    asks = int(math.ceil(window["high"] * MEMORY_SAFETY)) if window["priced"] else int(window["high"])
    return dict(window, asks=asks)


def seed_sizes(repo, law: str, state: dict | None = None) -> list[dict]:
    from graph_scale_dynamics.operations import push_ladder
    camp = ((state or {}).get("campaigns") or {}).get(push_ladder.PUSH)
    return [{"n": n, "peaks": sorted(found), "peak_bytes": max(found)}
            for n, found in sorted(seed_peaks(repo, law, None if not camp else str(camp)).items())]


def seed_windows(rows: list[dict], probes: dict[int, float] | None = None, *, sizes=RUNGS) -> dict[int, dict]:
    priced_probe = {int(n): float(s) for n, s in (probes or {}).items() if s is not None}
    whole: dict[int, list[float]] = {}
    evolved: dict[int, list[float]] = {}
    peaks = peaks_of_rows(rows)
    for row in rows:
        spent = float(row.get("spent") or 0.0)
        if str(row.get("status")) != "done" or spent <= 0:
            continue
        n = int(row["n"])
        read = row.get("probe_wall")
        whole.setdefault(n, []).append(spent + (float(read) if read is not None else priced_probe.get(n, 0.0)))
        evolved.setdefault(n, []).append(spent)
    ran = sorted(whole)
    typical = {n: _upper_median(whole[n]) for n in ran}
    memory = memory_windows(peaks, ran, sizes)
    out: dict[int, dict] = {}
    for place, n in enumerate(ran):
        evolve = min(typical[n], _upper_median(evolved[n]))
        grew = None if place == 0 else _exponent((ran[place - 1], typical[ran[place - 1]]), (n, typical[n]))
        out[n] = {"n": n, "low": round(min(whole[n]), 1), "high": round(max(whole[n]), 1),
                  "typical": round(typical[n], 1), "evolve": round(evolve, 1), "probe": round(typical[n] - evolve, 1),
                  "seeds": len(whole[n]), "total": round(sum(whole[n]), 1), "priced": False, "from": None,
                  "growth": None if grew is None else [round(grew, 2), round(grew, 2)], "memory": memory.get(n)}
    for n in sorted({int(m) for m in sizes} - set(out)):
        below = [m for m in ran if m < n]
        if not below:
            continue
        top = below[-1]
        least, most, last = _priced_steps(typical, below, TIME_LEAST, TIME_MOST)
        scale = n / top
        guess = typical[top] * scale ** last
        share = min(1.0, _upper_median(evolved[top]) / typical[top]) if typical[top] > 0 else 1.0
        out[n] = {"n": n, "low": round(min(whole[top]) * scale ** least, 1),
                  "high": round(max(whole[top]) * scale ** most, 1), "typical": round(guess, 1),
                  "evolve": round(guess * share, 1), "probe": round(guess * (1.0 - share), 1), "seeds": 0,
                  "priced": True, "from": [below[0], top], "growth": [round(least, 2), round(most, 2)],
                  "memory": memory.get(n)}
    return dict(sorted(out.items()))


LIST_CONTRACT = "gsd-push-list-1"
ENDED_SHOWN = 20


def listing(state: dict | None) -> dict:
    if not state:
        return {"contract": LIST_CONTRACT, "pushed": [], "now": None, "done": []}
    pushed = entries(state)
    now = state.get("depth_now") or None
    held = home_of(state, now["law"]) if now and now.get("law") else None
    if held:
        now = dict(now, campaign=held["campaign"], label=held["label"], pushed_in=now.get("campaign"))
    from graph_scale_dynamics.operations import class_pushes, push_ladder
    waits = class_pushes.waiting(state)
    for entry in pushed:
        entry["ceiling"] = ceiling_of(state, entry["law"])
        entry["since"] = since_of(entry)
        if entry["law"] in waits:
            entry["waits"], entry["waits_said"] = class_pushes.WAITS, "a dex read in is checked first"
        elif push_ladder.waits_of(state, entry["law"]):
            entry["waits"] = entry["waits_said"] = push_ladder.waits_of(state, entry["law"])
            entry["waits_since"] = push_ladder.waits_since(state, entry["law"])
    return {"contract": LIST_CONTRACT, "pushed": pushed, "now": now,
            "done": list(state.get("pushed_done") or [])[-ENDED_SHOWN:]}


def reading(repo, state: dict | None, *, limit: int = TOP) -> dict:
    from graph_scale_dynamics.operations import dex, focus, modes, push_reach
    if not state:
        return {"contract": CONTRACT, "pushed": [], "now": None, "top": [], "law": None}
    study = str(state.get("study") or "")
    campaigns = dex.study_campaigns(repo, study)
    ranked = deepest(repo, campaigns)
    listed = listing(state)
    pushed, now = listed["pushed"], listed["now"]
    by = {r["law"]: r for r in ranked}
    for entry in pushed:
        entry["deepest"] = (by.get(entry["law"]) or {}).get("deepest")
    marked, running = set(laws(state)), (now or {}).get("law")
    top = []
    for row in ranked[:int(limit)]:
        home = home_of(state, row["law"]) if row["law"] in marked or row["law"] == running else None
        top.append(dict(row, campaign=home["campaign"] if home else row["campaign"],
                        label=home["label"] if home else focus.label(repo, row["campaign"], row["law"]),
                        pushed=row["law"] in marked, running=row["law"] == running))
    law = running or (pushed[0]["law"] if pushed else None)
    detail = None
    if law:
        from graph_scale_dynamics.operations import push_ladder
        found = sizes(repo, law)
        home = home_of(state, law)
        of = (home or {}).get("campaign") or (by.get(law) or {}).get("campaign")
        camp = (state.get("campaigns") or {}).get(push_ladder.PUSH)
        label = (home or {}).get("label") or (focus.label(repo, of, law) if of else law[:12])
        detail = {"law": law, "campaign": of, "label": label, "sizes": found,
                  "pushed": law in marked, "running": law == running, "deepest": (by.get(law) or {}).get("deepest"),
                  "ceiling": ceiling_of(state, law),
                  "ladder": push_ladder.forecast(repo, str(camp), law, ceiling=ceiling_of(state, law),
                                                 kept=push_reach.level_of(state, law)) if camp else None}
    return {"contract": CONTRACT, "pushed": pushed, "now": now, "top": top, "law": detail,
            "laws_read": len(ranked), "slot": slot(repo, state), "done": listed["done"],
            "mode": modes.here(repo)}


def for_the_bundle(repo, state: dict | None) -> dict | None:
    if not state:
        return None
    try:
        found = reading(repo, state)
    except Exception as exc:  # noqa: BLE001
        rollback = getattr(getattr(repo, "conn", None), "rollback_if_open", None)
        if callable(rollback):
            rollback()
        return {"contract": CONTRACT, "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    return {key: value for key, value in found.items() if key != "top"}


def _memory_of(repo, owner: str | None, job_id: str) -> dict:
    import json
    row = repo.conn.execute("SELECT detail_json FROM service_heartbeats WHERE service=?", (str(owner or ""),)).fetchone()
    try:
        detail = json.loads(row["detail_json"] or "{}") if row is not None else {}
    except (TypeError, ValueError):
        detail = {}
    if str(detail.get("job") or "") != job_id:
        return {}
    return {"memory_now": detail.get("pss_now"), "memory_peak": detail.get("pss") or detail.get("rss"),
            "elapsed": detail.get("elapsed")}


def slot(repo, state: dict) -> dict:
    from graph_scale_dynamics.operations import push_ladder
    campaign = str((state.get("campaigns") or {}).get(push_ladder.PUSH) or "")
    names = {law: e.get("label") for law, e in (state.get("contenders") or {}).items()} | {
        str(e["law"]): e.get("label") for e in entries(state)}
    homes = {law: (home_of(state, law) or {}).get("campaign") for law in set(names) | set(listed(state))}
    running = [{"law": str(r["candidate_id"]), "label": names.get(str(r["candidate_id"])),
                "of": homes.get(str(r["candidate_id"])), "n": int(r["n"]),
                "seed": int(r["seed"]), "since": r["updated_utc"], "owner": r["lease_owner"],
                **_memory_of(repo, r["lease_owner"], str(r["job_id"]))}
               for r in repo.conn.execute(
                   "SELECT job_id, candidate_id, n, seed, updated_utc, lease_owner FROM jobs WHERE campaign_id=? AND "
                   "kind='simulate' AND status='leased' ORDER BY n, seed", (campaign,)).fetchall()]
    queued = {str(r["candidate_id"]): int(r["c"]) for r in repo.conn.execute(
        "SELECT candidate_id, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND kind='simulate' AND status='queued' "
        "GROUP BY candidate_id", (campaign,)).fetchall()}
    begun = {str(r["candidate_id"]) for r in repo.conn.execute(
        "SELECT DISTINCT candidate_id FROM jobs WHERE campaign_id=? AND kind='simulate'", (campaign,)).fetchall()}
    on = listed(state)
    return {"campaign": campaign or None, "running": running,
            "order": [{"law": law, "label": names.get(law), "queued": queued.get(law, 0)} for law in on[:1]],
            "waiting": [{"law": law, "label": names.get(law), "of": homes.get(law)} for law in on[1:] if law in begun]}


__all__ = ["PRESSED", "since_of", "ADOPTED", "BASE", "BY_THE_OPERATOR", "CEILING", "CONTRACT", "KEY", "LADDER",
           "RUNGS", "growth_between", "LET_GO", "OWN_LINE", "TOP", "add", "adopt_central", "adopt_now", "ahead",
           "bytes_at", "ceiling_of", "central", "cost", "deepest", "ended", "entries", "for_the_bundle", "laws",
           "listed", "more_seeds", "MORE_SEEDS", "move", "past", "probe_prices", "probe_state", "PROBING", "TO_PROBE",
           "reading", "run_rows", "run_seconds", "runs", "seed_windows", "side_by_side", "sizes", "slot", "state_of",
           "to", "toggle", "WINDOW_CONTRACT", "WINDOW_WORDS", "window_left", "COUNTED_WORDS", "MEMORY_WORDS",
           "counted", "memory_windows", "MEMORY_SAFETY", "ENDED_SHOWN", "LIST_CONTRACT", "listing", "peaks_of_rows",
           "seed_memory", "seed_peaks", "seed_sizes", "home_of", "FAILED", "RUNNING", "RUN_STATES", "RUNS_CONTRACT",
           "STORED", "UNFREEZING", "WAITING", "WHOLE"]
