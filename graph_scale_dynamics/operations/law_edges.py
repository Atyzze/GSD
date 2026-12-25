from __future__ import annotations

import time

from graph_scale_dynamics.db.control_documents import ControlDocument, study_mutation
from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.research import edges_of_a_law as W

CONTRACT = "gsd-law-edges-pass-1"
FLAG = KEY = "law_edges"
BY = "the edges of"
AT_N, LARGER = 64, 256
SEEDS = {AT_N: (W.SEEDS, W.AGAIN), LARGER: (W.SEEDS // 2 or 1, W.AGAIN // 2 or 1)}
LATE = {AT_N: (15.0, 60.0), LARGER: (5.0, 600.0)}
EVERY_SECONDS, ENDED_SHARE = 5.0, 0.9
AS_DRAWN, EDGES, FASTEST, SURE, AT_LARGER, DONE, UNSTEADY = "as drawn", "the edges", "the fastest", "the fastest, on more seeds", "the fastest at a larger size", "done", "its seeds end too unlike"
GIVEN_UP = "not there after many times what the law as drawn takes, and half its seeds are not: the search goes on without it"
NONE_DOES = f"none of its first {W.NONE_OF} seeds does what the law as drawn does: the search goes on without the rest"
TOO_LATE = "not there after many times what the law as drawn takes: it counts as not there in time, and its worker goes on with the next"
SAID = (f"{W.SAID}. It is done at N={AT_N}, for each law put into the import folder, by the fleet's ordinary runs from every start; a run that takes {LATE[AT_N][0]:g} times what the law as drawn takes ({LATE[LARGER][0]:g} times at N={LARGER}) counts as not there, and is ended once its law is decided. "
        f"The fastest law and the law as drawn are then run on {W.SURE_SEEDS} seeds, and at N={LARGER}; and last the edges are looked for again at N={LARGER}, beside where they were at {AT_N}")
FAILED, DID_NOT_RUN = ("failed", "lost"), "did not run"
_SEEN: dict[str, dict] = {}
_LOOKED: dict[str, float] = {}


def named(law: str) -> str:
    return str(law)[:16]


def mother_of(job: dict | None) -> str | None:
    by = str((job or {}).get("requested_by") or "")
    return by[len(BY) + 1:].partition(",")[0] if by.startswith(f"{BY} ") else None


def is_its(job: dict | None) -> bool:
    return mother_of(job) is not None


def waiting(repo, at_most: int = 64, laws=None, to_n: int = LARGER) -> list[str]:
    if getattr(repo, "conn", None) is None:
        return []
    from graph_scale_dynamics.db.lane_yield import not_held
    from graph_scale_dynamics.scheduling import longer_runs
    free, held = not_held(repo)
    whose = [f"{BY} %"] if laws is None else [f"{BY} {named(law)},%" for law in laws]
    return [str(row["job_id"]) for row in repo.conn.execute(
        f"SELECT j.job_id FROM jobs j WHERE j.kind='simulate' AND j.status='queued' AND j.n<={int(to_n)} AND j.requested_by LIKE ANY(?) AND (j.next_attempt_utc IS NULL OR j.next_attempt_utc<=?) AND {free} AND {longer_runs.not_longer_sql(repo)} "
        f"ORDER BY j.n, j.created_utc, j.candidate_id, j.job_id LIMIT {int(at_most)}", (whose, utc_now(), *held)).fetchall()]


def problems(limits: dict) -> list[str]:
    return [] if limits.get(KEY) in (None, W.CONTRACT) else [f"limits.{KEY} is {W.CONTRACT} in this build"]


def asked(repo) -> bool:
    lister = getattr(repo, "active_campaigns", None)
    return callable(lister) and any((((row.get("spec") or {}).get("limits") or {}).get(KEY)) == W.CONTRACT for row in lister())


def document(repo) -> dict:
    found = ControlDocument(repo, FLAG, default={}).read()
    return found if isinstance(found, dict) and found.get("contract") == CONTRACT else {"contract": CONTRACT, "laws": {}}


def asked_by(mother: str, law: str) -> str:
    return f"{BY} {named(mother)}, law {named(law)}"


def mapped(repo, state: dict | None) -> list[tuple[str, dict]]:
    from graph_scale_dynamics.operations import study_seed
    home = study_seed.campaign_of(state)
    gone = study_seed.let_go(state) if home else set()
    return [] if not home else [(str(row["candidate_id"]), row["spec"]) for row in repo.candidates(str(home)) if str(row["candidate_id"]) not in gone and row.get("spec")]


JOBS_SQL = ("SELECT j.job_id, j.candidate_id, j.n, j.start, j.seed, j.status, r.compact_artifact AS compact, (SELECT COALESCE(SUM(a.wall_seconds),0) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NOT NULL) AS before, "
            "(SELECT MAX(a.started_utc) FROM attempts a WHERE a.job_id=j.job_id AND a.finished_utc IS NULL) AS since "
            "FROM jobs j LEFT JOIN artifact_retention r ON r.artifact_hash=j.result_artifact WHERE j.kind='simulate' AND j.requested_by LIKE ?")


def _read(blobs, row: dict) -> dict:
    from graph_scale_dynamics.reporting import study_tables as T
    n = int(row["n"])
    found = next(one for one in T.evidence_rows(blobs.get_json(str(row["compact"]), verify=True), n, None) if str(one["chain"]) == str(row["start"]))
    said = found.get(T.RUN_REPORT) or {}
    return {"word": W.word_of({T.RUN_REPORT: said, "edges": found.get("final_edges"), "largest_piece": (found.get("largest_piece") or {}).get("share"), "at_cap": found.get("ended_at_cap")}, n), "sweep": said.get("there_from_sweep"),
            "seconds": (said.get("effort") or {}).get("cpu_seconds"), "words": said.get("words")}


def runs_of(repo, blobs, mother: str, *, folder: str = "") -> list[dict]:
    from datetime import datetime, timezone

    from graph_scale_dynamics.operations.zone_live import seconds_since
    held, now, out = _SEEN.setdefault(folder, {}), datetime.now(timezone.utc), []
    for row in map(dict, repo.conn.execute(JOBS_SQL, (f"{BY} {mother[:16]}, law %",)).fetchall()):
        one = {"job": str(row["job_id"]), "law": str(row["candidate_id"]), "n": int(row["n"]), "start": str(row["start"]), "seed": int(row["seed"]), "status": str(row["status"])}
        if one["status"] == "done" and row["compact"]:
            if one["job"] not in held:
                held[one["job"]] = _read(blobs, row)
            one.update(held[one["job"]])
        else:
            one["ran"] = float(row["before"] or 0.0) + (seconds_since(row["since"], now) or 0.0)
        out.append(one)
    return out


def tallies(runs: list[dict], n: int, left_out, word: str | None, late_from: float | None, came_late=()) -> dict[str, W.Tally]:
    out: dict[str, W.Tally] = {}
    for run in runs:
        ended_late = run["job"] in came_late
        if run["n"] != n or run["start"] in left_out or run["status"] == "cancelled" and not ended_late:
            continue
        tally = out.setdefault(run["law"], W.Tally())
        tally.asked += 1
        if ended_late:
            tally.words[W.LATE] += 1
        elif run["status"] in FAILED:
            tally.words[DID_NOT_RUN] += 1
        elif run.get("word") is not None:
            tally.words[run["word"]] += 1
            if run["word"] == word:
                tally.sweeps.append(float(run["sweep"] if run.get("sweep") is not None else 0.0))
            if run.get("seconds") is not None:
                tally.seconds.append(float(run["seconds"]))
        elif late_from is not None and run.get("ran", 0.0) > late_from:
            tally.words[W.LATE] += 1
    return out


def begin_there(runs: list[dict], law: str, word: str | None, n: int = AT_N) -> list[str]:
    held: dict[str, list[bool]] = {}
    for run in runs:
        if run["law"] == law and run["n"] == n and run.get("word") is not None:
            held.setdefault(run["start"], []).append(run["word"] == word and run.get("sweep") == 0)
    return sorted(start for start, found in held.items() if all(found))


class Fleet:
    def __init__(self, repo, state: dict, mother: str, runs: list[dict], came_late=()):
        from graph_scale_dynamics.operations import push_ladder
        from graph_scale_dynamics.scheduling import fleet_engine
        from graph_scale_dynamics.scheduling.job_creation import starts_asked
        from graph_scale_dynamics.services.worker import random_sources
        self.repo, self.mother, self.queued = repo, mother, 0
        self.campaign = str(push_ladder.campaign(repo, state))
        self.store = push_ladder._store(repo, self.campaign)
        self.starts = list(starts_asked((repo.campaign(self.campaign) or {}).get("spec") or {}, None))
        self.first = random_sources.first_seed(fleet_engine.source_asked(repo))
        self.taken: dict[tuple, set[int]] = {}
        self.stands: dict[tuple, int] = {}
        for run in runs:
            key = (run["law"], run["n"], run["start"])
            self.taken.setdefault(key, set()).add(run["seed"])
            self.stands[key] = self.stands.get(key, 0) + (run["status"] != "cancelled" or run["job"] in came_late)

    def ask(self, law: str, spec: dict, n: int, seeds: int) -> None:
        from graph_scale_dynamics.operations import hand_crafted, push_ladder, to_the_end
        push_ladder._held(self.repo, self.campaign, law, spec)
        for start in self.starts:
            key = (law, n, start)
            taken, owed = self.taken.setdefault(key, set()), seeds - self.stands.get(key, 0)
            free = [seed for seed in range(self.first, self.first + len(taken) + max(0, owed)) if seed not in taken][:max(0, owed)]
            if free:
                self.queued += int(self.store.enqueue_seeds(self.campaign, law, n, seeds=len(free), queue_order=0, named=free, starts=[start], by=asked_by(self.mother, law),
                                                            budget_scale=hand_crafted.budget_scale(self.store.spec, n), execution={"one_shot": to_the_end.one_shot(self.store.spec, n, law, spec)}) or 0)
                taken.update(free)
                self.stands[key] = seeds


def _ended(tally: W.Tally | None, starts: int, seeds: int, share: float = 1.0) -> bool:
    return tally is not None and tally.asked >= starts * seeds and tally.ended() >= share * tally.asked


def late_after(tally: W.Tally | None, n: int) -> float | None:
    held, (times, least) = sorted(tally.seconds) if tally is not None else [], LATE[n]
    return max(least, times * held[(len(held) - 1) // 2]) if held else None


def key_of(law: str, n: int) -> str:
    return law if n == AT_N else f"{law} at N={n}"


def _step(repo, fleet, entry: dict, spec: dict, runs: list[dict], known: dict | None = None) -> None:
    mother, tried, at, (few, again) = entry["law"], entry["asked"], int(entry["n"]), SEEDS[int(entry["n"])]

    def ask(values: dict, seeds: int, why: str, n: int = at) -> str | None:
        try:
            made = W.with_values(spec, values)
        except (ValueError, KeyError):
            return None
        law = W.fingerprint(made)
        held = tried.setdefault(law, {"values": values, "why": why, "seeds": 0})
        held["seeds"] = max(held["seeds"], seeds)
        fleet.ask(law, made, n, seeds)
        return law

    if entry["phase"] == AS_DRAWN:
        ask({}, again, AS_DRAWN)
        rough = tallies(runs, at, (), None, None).get(mother)
        late = late_after(rough, at)
        rough = tallies(runs, at, (), None, late).get(mother)
        if not _ended(rough, len(fleet.starts), again, ENDED_SHARE):
            return
        word, _share = W.observed(rough)
        left_out = begin_there(runs, mother, word, at)
        counted = tallies(runs, at, left_out, word, late).get(mother) or W.Tally()
        word, share = W.observed(counted)
        entry.update(word=word, share=round(share, 4), left_out=left_out, late_seconds=round(late_after(counted, at) or LATE[at][1], 1), phase=EDGES if share >= W.STEADY and word != W.LATE else UNSTEADY)
        if entry["phase"] == UNSTEADY:
            return
    starts = len(fleet.starts) - len(entry["left_out"])
    held = tallies(runs, at, entry["left_out"], entry["word"], entry["late_seconds"], entry["came_late"])
    walk = W.Walk(spec, entry["word"], held, starts, entry["given_up"], seeds=(few, again), known=known)
    if entry["phase"] == EDGES:
        entry["edges"] = walk.edges()
        for one in walk.asks.values():
            ask(one["values"], one["seeds"], EDGES)
        if walk.asks or not W.all_closed(entry["edges"]):
            return
        if at != AT_N:
            entry.update(phase=DONE, done_utc=utc_now())
            return
        entry.update(phase=FASTEST, round=0, before=W.slow_sweeps(held[mother], entry["word"]),
                     tries=[law for values in W.first_tries(walk, entry["edges"], tried) or W.next_tries({}, entry["edges"]) if (law := ask(values, W.SEEDS, FASTEST)) is not None])
        return
    if entry["phase"] == FASTEST:
        for law in entry["tries"]:
            if law not in entry["given_up"]:
                ask(tried[law]["values"], few, tried[law]["why"])
        if not all(law in entry["given_up"] or _ended(held.get(law), starts, W.SEEDS) for law in entry["tries"]):
            return
        ranked = W.fastest(held, entry["word"], tried, starts * W.SEEDS)
        best, slow = ranked[0] if ranked else (mother, entry["before"])
        better = entry["before"] is None or slow is not None and slow * W.GAIN <= entry["before"]
        entry.update(best=best, round=entry["round"] + 1)
        if better and entry["round"] <= W.ROUNDS:
            entry.update(before=slow, tries=[law for values in W.next_tries(tried[best]["values"], entry["edges"]) if (law := ask(values, W.SEEDS, FASTEST)) is not None])
            return
        entry.update(phase=SURE, tries=list(dict.fromkeys([*(law for law, _slow in ranked[:3]), mother])))
    if entry["phase"] == SURE:
        for law in entry["tries"]:
            ask(tried[law]["values"], W.SURE_SEEDS, SURE)
        if not all(_ended(held.get(law), starts, W.SURE_SEEDS) for law in entry["tries"]):
            return
        ranked = W.fastest(held, entry["word"], entry["tries"], starts * W.SURE_SEEDS)
        entry.update(best=ranked[0][0] if ranked else mother, phase=AT_LARGER)
    if entry["phase"] == AT_LARGER:
        pair = list(dict.fromkeys([entry["best"], mother]))
        for law in pair:
            ask(tried[law]["values"], SEEDS[LARGER][1], AT_LARGER, LARGER)
        rough = tallies(runs, LARGER, entry["left_out"], entry["word"], None)
        later = tallies(runs, LARGER, entry["left_out"], entry["word"], late_after(rough.get(mother), LARGER), entry["came_late"])
        entry["larger"] = {law: W.told(later[law], entry["word"]) for law in pair if law in later}
        if all(_ended(later.get(law), starts, SEEDS[LARGER][1]) for law in pair):
            entry.update(phase=DONE, done_utc=utc_now())


def _give_up(repo, entry: dict, starts: int, runs: list[dict]) -> int:
    at = int(entry["n"])
    held, ended = tallies(runs, at, entry["left_out"], entry["word"], entry["late_seconds"], entry["came_late"]), 0
    going = {run["law"] for run in runs if run["n"] == at and run["status"] in ("queued", "leased")}
    for law in sorted(going - {entry["law"]} - set(entry["given_up"])):
        going_on = [run for run in runs if run["law"] == law and run["n"] == at and run["status"] in ("queued", "leased")]
        late = [run["job"] for run in going_on if run.get("ran", 0.0) > entry["late_seconds"]]
        tally = held.get(law) or W.Tally()
        none, lost = W.none_does(tally, entry["word"]), W.standing(tally, entry["word"], starts, 1) == W.LOST and bool(late)
        if not (late or none):
            continue
        entry["given_up" if lost or none else "cut"][law] = {"yes": tally.words[entry["word"]], "of": tally.asked, "late": tally.words[W.LATE], "utc": utc_now()}
        entry["came_late"] += late
        if lost or none:
            repo.end_runs_asked_by(asked_by(entry["law"], law), reason=NONE_DOES if none else GIVEN_UP)
        else:
            repo.end_runs(late, reason=TOO_LATE)
        ended += 1
    return ended


def told(entry: dict, held: dict[str, W.Tally]) -> dict:
    return {law: dict(W.told(held[law], entry["word"]), values=one["values"], why=one["why"]) for law, one in entry["asked"].items() if law in held}


@study_mutation
def tick(repo, blobs, *, now=time.monotonic, folder: str = "") -> dict | None:
    from graph_scale_dynamics.operations import focus, push_ladder
    if getattr(repo, "conn", None) is None or blobs is None or not asked(repo) or now() - _LOOKED.get(folder, -1e9) < EVERY_SECONDS:
        return None
    _LOOKED[folder] = now()
    state = focus.load(repo)
    laws = mapped(repo, state)
    held = document(repo)
    owed = next(((law, spec, n) for n in (AT_N, LARGER) for law, spec in laws if (held["laws"].get(key_of(law, n)) or {}).get("phase") not in (DONE, UNSTEADY)
                 and (n == AT_N or held["laws"][law]["phase"] == DONE)), None)
    if owed is None:
        return None
    law, spec, n = owed
    known = push_ladder.PUSH in state["campaigns"]
    entry = held["laws"].setdefault(key_of(law, n), {"law": law, "n": n, "phase": AS_DRAWN, "began_utc": utc_now(), "asked": {}, "given_up": {}, "cut": {}, "came_late": [], "left_out": [], "word": None, "edges": {}, "best": None})
    was, runs = entry["phase"], runs_of(repo, blobs, law, folder=folder)
    fleet = Fleet(repo, state, law, runs, entry["came_late"])
    if not known:
        focus.save(repo, state)
    _step(repo, fleet, entry, spec, runs, None if n == AT_N else held["laws"][law]["edges"])
    ended = 0 if entry["word"] is None else _give_up(repo, entry, len(fleet.starts) - len(entry["left_out"]), runs)
    if entry["word"] is not None:
        entry["told"] = told(entry, tallies(runs, n, entry["left_out"], entry["word"], entry["late_seconds"], entry["came_late"]))
    here = [run for run in runs if run["n"] == n]
    entry.update(runs=len(here), done=sum(1 for run in here if run["status"] == "done"), looked_utc=utc_now())
    ControlDocument(repo, FLAG).write(held, sort_keys=True)
    return {"law": law[:16], "n": n, "phase": entry["phase"], "queued": fleet.queued, "laws": len(entry["asked"]), "given_up": ended, "turned": entry["phase"] != was}


def shown(repo) -> dict:
    out = []
    for entry in document(repo)["laws"].values():
        held, tried = entry.get("told") or {}, entry["asked"]
        named = lambda law: None if law is None or law not in held else dict(held[law], law=law, values=tried[law]["values"])
        out.append({**{key: entry.get(key) for key in ("law", "phase", "word", "share", "n", "began_utc", "done_utc", "round", "runs", "done", "left_out", "late_seconds", "edges", "larger")}, "laws": len(tried),
                    "given_up": len(entry["given_up"]), "drawn": named(entry["law"]), "best": named(entry.get("best"))})
    return {"contract": CONTRACT, "said": SAID, "asked": asked(repo), "laws": out}


__all__ = ["AT_N", "is_its", "mother_of", "named", "CONTRACT", "DONE", "FLAG", "KEY", "SAID", "asked", "asked_by", "begin_there", "document", "mapped", "problems", "runs_of", "shown", "tallies", "tick", "told", "waiting"]
