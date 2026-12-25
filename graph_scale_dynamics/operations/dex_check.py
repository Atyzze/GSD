from __future__ import annotations

from graph_scale_dynamics.db.control_documents import study_mutation

from graph_scale_dynamics.db.control_documents import ControlDocument

import json
import time
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.operations import dex_level
from graph_scale_dynamics.operations import zone_choice as Z
from graph_scale_dynamics.scheduling import fleet_engine

CONTRACT = "gsd-dex-check-1"
STATE, ZONE = "dex_check", "zone_chosen"
CANNOT = "cannot_run"
AFTER_ZONES, BY_SCORE = "after_zones", "score"
NOT_BEGUN = "could not be begun"
EVERY_SECONDS = 60.0
IN_TURN_SECONDS = 15.0
KEPT = ("law", "n", "seed", "replicate", "chain", "init", "moves", "ran", "science", "source", "seconds",
        "sweeps_multiplier", "certified", "certified_under", "engine", "quiet_from_sweep")
SECONDS_FLAG = "dex_seconds"
SECONDS_CONTRACT = "gsd-dex-seconds-2"
LONGER, LONGER_RULE = "longer", "longer_chain"
_RECORDED: dict[str, tuple[list, dict[str, list[dict]]]] = {}
_LAST: dict[str, float] = {}


def first(state: dict | None) -> bool:
    return bool((state or {}).get("dex_first"))


def records(state: dict | None) -> list[dict]:
    from graph_scale_dynamics.operations import study_seed
    return [r for r in study_seed.records(state) if study_seed.selected(r) and r.get("laws") is not None]


def zones_only(state: dict | None) -> bool:
    from graph_scale_dynamics.operations import zone_search
    return first(state) and bool(records(state)) and zone_search.planned(state, AFTER_ZONES, None) != BY_SCORE


def cannot(state: dict | None) -> dict[str, str]:
    return dict((((state or {}).get(CANNOT) or {}).get("laws")) or {})


def problems_here(campaign_spec: dict | None, made: dict | None, *, hand_fed: bool = False) -> list[str]:
    from graph_scale_dynamics.dsl import dsl
    spec = campaign_spec or {}
    if not made:
        return []
    from graph_scale_dynamics.scheduling.campaign import law_limits
    budget, whitelist = law_limits(spec, made, hand_fed=hand_fed)
    return [str(problem) for problem in dsl.validate(made, complexity_budget=budget, operator_whitelist=whitelist)]


def cannot_run(repo, state: dict | None) -> dict[str, str]:
    from graph_scale_dynamics.operations import focus, study_seed
    laws = ((state or {}).get(STATE) or {}).get("laws") or {}
    campaign_id = study_seed.campaign_of(state)
    if state is None or not laws or campaign_id is None:
        return {}
    held = state.get(CANNOT) or {}
    if held.get("of") == len(laws) and held.get("campaign") == str(campaign_id):
        return cannot(state)
    spec = (repo.campaign(str(campaign_id)) or {}).get("spec") or {}
    fed = study_seed.hand_fed(state)
    out = {}
    for law in sorted(laws):
        problems = problems_here(spec, focus._spec_of(repo, campaign_id, law), hand_fed=str(law) in fed)
        if problems:
            out[str(law)] = "; ".join(problems)[:300]
    state[CANNOT] = {"of": len(laws), "campaign": str(campaign_id), "laws": out, "at": utc_now()}
    for law, why in sorted(out.items()):
        state.setdefault("events", []).append({"at": utc_now(), "cannot_run": law[:12], "why": why[:200]})
    return out


def laws_held(repo, campaign_id: str | None) -> list[str]:
    if campaign_id is None:
        return []
    return sorted(str(row["candidate_id"]) for row in repo.conn.execute(
        "SELECT candidate_id FROM campaign_candidates WHERE campaign_id=?", (str(campaign_id),)).fetchall())


def to_judge(repo, state: dict | None) -> list[str]:
    from graph_scale_dynamics.operations import register, study_seed
    if not first(state):
        return []
    gone = study_seed.let_go(state)
    judged = ((state or {}).get(STATE) or {}).get("laws") or {}
    again = register.verifying(state)
    return [law for law in laws_held(repo, study_seed.campaign_of(state))
            if law not in gone and ((judged.get(law) or {}).get("verdict") is None or law in again)]


def read_again(repo, state: dict, root: Path | None, blobs: Path | None, science: str | None) -> int:
    from graph_scale_dynamics.observability import fingerprint as F
    from graph_scale_dynamics.operations import dex_groups, imports, register, zone_search
    again = register.verifying(state)
    if not again:
        return 0
    check = state[STATE]
    folder = None if root is None else Path(root) / imports.FOLDER
    level = int(check.get("verify_to") or F.AT_N)
    theirs = None
    done = 0
    for law, asked in sorted(again.items()):
        campaign = str(asked.get("campaign") or "")
        if not campaign or zone_search.run_whole(repo, campaign, law, level) is None:
            continue
        rows: list[dict] = []
        for record in records(state):
            path = path_of(folder, str(record["bundle"]))
            if path is not None:
                rows += recorded(path).get(law) or []
        own = chains_here(repo, campaign, blobs, {law}, study=str(state["study"]), science=science)
        entry = judged(rows, own, [law], by=by_of(str(state["study"])), science=science)[law]
        if theirs is None:
            theirs = dex_groups.recorded(folder, records(state))
        ours = dex_groups.print_of(repo, campaign, law, F.AT_N)
        register.note(state, law, check=entry, recorded=theirs.get(law), ours=ours, campaign=campaign, n=level,
                      whole=True)
        if entry["verdict"] == Z.CONFIRMED:
            was = check["laws"].get(law) or {}
            check["laws"][law] = dict(entry, code=was.get("code"), score=was.get("score"), bundle=was.get("bundle"),
                                      read_in=campaign)
        done += 1
    return done


def sample_first(repo, state: dict, root: Path | None) -> int:
    from graph_scale_dynamics.operations import dex_groups, register
    if not register.sample_owed(state):
        return 0
    if not (state.get(dex_groups.STATE) or {}).get("zones"):
        dex_groups.group(repo, state, root)
    if not (state.get(dex_groups.STATE) or {}).get("zones"):
        return 0
    return int(register.verify_again(repo, state, why=register.sample_why(state))["released"])


def read_behind(repo, state: dict, root: Path | None, blobs: Path | None, science: str | None) -> int:
    from graph_scale_dynamics.operations import imports, register
    noted = register.held(state).get("verified") or {}
    behind = {law: entry for law, entry in noted.items()
              if entry.get("how") != register.TO_THE_BIT and entry.get("campaign") and not entry.get("chains_read")}
    if not behind:
        return 0
    folder = None if root is None else Path(root) / imports.FOLDER
    changed = 0
    for law, entry in sorted(behind.items()):
        rows: list[dict] = []
        for record in records(state):
            path = path_of(folder, str(record["bundle"]))
            if path is not None:
                rows += recorded(path).get(law) or []
        own = chains_here(repo, str(entry["campaign"]), blobs, {law}, study=str(state["study"]), science=science)
        if not own:
            continue
        check = judged(rows, own, [law], by=by_of(str(state["study"])), science=science)[law]
        entry["chains_read"] = utc_now()
        entry["counter_coverage"], entry["conflicts"] = check.get("complete"), check.get("conflicts", 0)
        entry["agree"], entry["differ"] = int(check.get("agree") or 0), int(check.get("differ") or 0)
        if register.counter_agreement(check):
            entry["how"], entry["here"] = register.TO_THE_BIT, True
            entry["basis"] = check.get("basis")
        elif entry["differ"]:
            entry["how"], entry["here"] = register.OTHERWISE, False
            entry["where"] = list(entry.get("where") or []) + [
                {"start": "its chains", "what": "the chains run again", "recorded": "the record",
                 "read": f"{entry['differ']} of {entry['differ'] + entry['agree']} differ"}]
        changed += 1
    if changed:
        state.setdefault("events", []).append({"at": utc_now(), "verified_by_chains": changed})
    return changed


def owed(repo, state: dict | None) -> list[str]:
    if not first(state) or (state or {}).get(ZONE):
        return []
    return to_judge(repo, state)


NEXT_DEX = "a dex put in meanwhile is read in at once and its laws go first; this one goes on after it"


def unjudged(state: dict | None) -> dict[str, int]:
    from graph_scale_dynamics.operations import study_seed
    if not first(state):
        return {}
    gone, stuck = study_seed.let_go(state), set(cannot(state))
    judged = ((state or {}).get(STATE) or {}).get("laws") or {}
    out = {}
    for record in records(state):
        laws = {str(law) for law in [*(record.get("laws") or {}), *(record.get("laws_only") or {})]}
        left = sum(1 for law in laws if law not in gone and law not in stuck
                   and (judged.get(law) or {}).get("verdict") is None)
        if left:
            out[str(record.get("bundle"))] = left
    return out


def in_hand(repo, state: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import by_hand, register
    if not first(state) or not records(state) or by_hand.kept(state):
        return None
    left = to_judge(repo, state)
    if (state or {}).get(ZONE) and not left and not register.verifying(state) and not register.sample_owed(state):
        return None
    unread = unjudged(state)
    bundle = next((str(read.get("bundle")) for read in reversed(register.reads(state)) if str(read.get("bundle")) in unread),
                  str(register.latest(state).get("bundle") or records(state)[-1].get("bundle")))
    done = register.progress_of(state, bundle)
    doing = "verified" if left else "classed and its first zone chosen" if not (state or {}).get(ZONE) else "sampled"
    return {"bundle": bundle, "judged": int(done["judged"]), "laws": int(done["laws"]), "left": len(left),
            "why": f"{bundle} is being {doing}: {int(done['judged']):,} of {int(done['laws']):,} of its laws judged; "
                   f"{NEXT_DEX}"}


def waiting(state: dict | None) -> bool:
    return first(state) and not (state or {}).get(ZONE) and bool(records(state))


def _stamp(path: Path) -> list:
    if path.is_file():
        found = path.stat()
        return [found.st_size, found.st_mtime_ns]
    inner = sorted(path.rglob("chains.ndjson.gz"))
    return [[p.stat().st_size, p.stat().st_mtime_ns] for p in inner]


def path_of(folder: Path | None, name: str) -> Path | None:
    from graph_scale_dynamics.operations import dex, imports
    if folder is None or not Path(folder).is_dir():
        return None
    return next((p for p in sorted(Path(folder).iterdir(), key=lambda p: p.name)
                 if imports.is_bundle(p) and dex.name_of(p) == name), None)


def recorded(path: Path) -> dict[str, list[dict]]:
    from graph_scale_dynamics.operations import dex
    stamp = _stamp(path)
    kept = _RECORDED.get(str(path))
    if kept is not None and kept[0] == stamp:
        return kept[1]
    by_law: dict[str, list[dict]] = {}
    for row in dex.read_part(path).get("chains") or []:
        by_law.setdefault(str(row.get("law")), []).append({k: row.get(k) for k in KEPT + dex.RUN_AGAIN})
    _RECORDED[str(path)] = (stamp, by_law)
    return by_law


def seconds_of(rows_by_law: dict[str, list[dict]], engine: str = fleet_engine.FIRST_ENGINE) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for law, rows in rows_by_law.items():
        seeds: dict[tuple, dict[tuple, float]] = {}
        for row in rows:
            if not row.get("ran") or row.get("seconds") is None or fleet_engine.of_chain(row) != engine:
                continue
            cell = seeds.setdefault((int(row["n"]), str(row.get("source"))), {})
            key = (row.get("seed"), row.get("replicate"), row.get("chain"), row.get("init"))
            cell[key] = cell.get(key, 0.0) + float(row["seconds"])
        sizes: dict[int, list[float]] = {}
        for (n, _source), cell in seeds.items():
            sizes.setdefault(n, []).append(sum(cell.values()) / len(cell))
        if sizes:
            out[str(law)] = {str(n): round(sum(means) / len(means), 4) for n, means in sorted(sizes.items())}
    return out


def seconds_expected(rows_by_law: dict[str, list[dict]], engine: str) -> dict[str, dict[str, float]]:
    out = seconds_of(rows_by_law, engine)
    if engine != fleet_engine.FIRST_ENGINE:
        from graph_scale_dynamics.operations.engine_bench import times_before_any
        for law, sizes in seconds_of(rows_by_law).items():
            own = out.setdefault(law, {})
            for n, seconds in sizes.items():
                own.setdefault(n, round(seconds * times_before_any(engine, int(n)), 4))
    return out


def note_seconds(repo, state: dict, folder: Path | None) -> bool:
    names, engine = [str(record["bundle"]) for record in records(state)], fleet_engine.in_use(getattr(repo, "conn", None))
    try:
        held = json.loads(repo.get_flag(SECONDS_FLAG, "") or "{}")
    except (TypeError, ValueError):
        held = {}
    if held.get("contract") == SECONDS_CONTRACT and held.get("bundles") == names \
            and held.get("engine", fleet_engine.FIRST_ENGINE) == engine:
        return False
    rows: dict[str, list[dict]] = {}
    for name in names:
        path = path_of(folder, name)
        if path is None:
            continue
        for law, found in recorded(path).items():
            rows.setdefault(law, []).extend(found)
    repo.set_flag(SECONDS_FLAG, json.dumps({"contract": SECONDS_CONTRACT, "bundles": names, "engine": engine, "laws": seconds_expected(rows, engine)},
                                           sort_keys=True, separators=(",", ":")))
    return True


def seconds_recorded(repo) -> dict[str, dict[str, float]]:
    try:
        held = json.loads(repo.get_flag(SECONDS_FLAG, "") or "{}")
    except (TypeError, ValueError):
        return {}
    return (held.get("laws") or {}) if held.get("contract") == SECONDS_CONTRACT else {}


def chains_here(repo, campaign_id: str, blobs: Path | None, laws: set[str], *, study: str, science: str | None
                ) -> list[dict]:
    from graph_scale_dynamics.operations import dex, dex_groups
    from graph_scale_dynamics.reporting import study_tables as T
    if blobs is None or not Path(blobs).is_dir() or not laws:
        return []
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    name = by_of(study)
    found = [row for row in T.chain_rows(repo, dex_groups.alike(repo, str(campaign_id)), BlobStore(Path(blobs)),
                                         laws=set(laws)) if row.get("candidate_id") is not None]
    return [dex._chain(row, str(row["candidate_id"]), name, science, study)
            for row in dex_groups.at_own_pairs(found, str(campaign_id))]


def by_of(study: str) -> str:
    return f"study {study}'s folder"


def decided(repo, campaign_id: str, law: str) -> bool:
    from graph_scale_dynamics.operations import study_map
    return study_map.decided(repo, str(campaign_id), str(law))


def level_of(spec: dict | None) -> tuple[list[int], int, int]:
    spec = spec or {}
    policy = ((spec.get("engine") or {}).get("policy") or {})
    ladder = [int(n) for n in spec.get("ladder") or []]
    base = [int(n) for n in policy.get("base_sizes") or []] or ladder[:4]
    level = int((spec.get("study_design") or {}).get("verify_to") or (max(base) if base else max(ladder or [0])))
    seeds = int(spec.get("default_seeds") or policy.get("seeds") or 3)
    return [n for n in ladder if n <= level], level, seeds


def counted_of(spec: dict | None) -> tuple[list[int], int, int]:
    from graph_scale_dynamics.domain.campaign import runs_a_size
    sizes, level, seeds = level_of(spec)
    return sizes, level, runs_a_size(spec, seeds)


def read_to_level(repo, campaign_id: str | None, laws: list[str] | None = None) -> set[str]:
    if campaign_id is None:
        return set()
    sizes, level, seeds = counted_of(dex_level.spec_of(repo, campaign_id))
    if not sizes:
        return set()
    cells: dict[str, dict[int, dict[str, int]]] = {}
    for row in repo.conn.execute(
            "SELECT candidate_id, n, status, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND kind='simulate' "
            "AND n<=? GROUP BY candidate_id, n, status", (str(campaign_id), int(level))).fetchall():
        cells.setdefault(str(row["candidate_id"]), {}).setdefault(int(row["n"]), {})[str(row["status"])] = int(row["c"])
    wanted = set(laws) if laws is not None else set(cells)
    return {law for law, by_n in cells.items() if law in wanted and all(
        (by_n.get(n) or {}).get("done", 0) >= seeds and not (by_n.get(n) or {}).get("queued")
        and not (by_n.get(n) or {}).get("leased") for n in sizes)}


def _sweeps(row: dict) -> int:
    return int(row.get("sweeps_multiplier") or 0)


def _longest(rows: list[dict], level: int) -> dict[tuple[int, str], dict]:
    out: dict[tuple[int, str], dict] = {}
    for row in rows:
        if not row.get("ran", True) or int(row["n"]) > int(level):
            continue
        held = out.setdefault((int(row["n"]), str(row["chain"])), {"ran": set(), "sweeps": 0, "seeds": set()})
        held["ran"].add(int(row["seed"]))
        if _sweeps(row) > held["sweeps"]:
            held.update(sweeps=_sweeps(row), seeds=set())
        if _sweeps(row) == held["sweeps"]:
            held["seeds"].add(int(row["seed"]))
    return out


def longer_owed(recorded_rows: list[dict], own: list[dict], laws: list[str], level: int,
                bought: dict | None = None) -> dict[str, dict[int, dict[str, dict]]]:
    out: dict[str, dict[int, dict[str, dict]]] = {}
    for law in laws:
        here, there = (_longest([row for row in rows if str(row["law"]) == str(law)], level) for rows in (own, recorded_rows))
        for (n, start), ours in sorted(here.items()):
            theirs = there.get((n, start))
            if theirs is None or theirs["sweeps"] <= ours["sweeps"] or str(n) in ((bought or {}).get(str(law)) or {}):
                continue
            seeds = sorted(theirs["seeds"] & ours["ran"])
            if seeds:
                out.setdefault(str(law), {}).setdefault(n, {})[start] = {"sweeps": theirs["sweeps"], "seeds": seeds, "here": ours["sweeps"]}
    return out


def buy_longer(repo, campaign_id: str, law: str, n: int, owed: dict[str, dict], *, by: str = "the dex check") -> int | None:
    from graph_scale_dynamics.decisions.engine import Policy, longer_chain_scale
    from graph_scale_dynamics.domain.model import RUNNING_CANDIDATE_STATES, CandidateState
    from graph_scale_dynamics.operations import push_ladder
    store = push_ladder._store(repo, str(campaign_id))
    state = store._law_state(str(campaign_id), str(law))
    if state != CandidateState.DONE.value and state not in RUNNING_CANDIDATE_STATES:
        return None
    scale = longer_chain_scale(store.rung_of(str(campaign_id), str(law), int(n)), Policy.from_spec(store.spec))
    with store.one_transaction():
        store.set_law_state(str(campaign_id), str(law), CandidateState.EXTENDING.value, rule=LONGER_RULE,
                            next_n=int(n), done_ok=True)
        return sum(int(store.enqueue_seeds(str(campaign_id), str(law), int(n), seeds=len(one["seeds"]), queue_order=0,
                                           longer=True, longer_to=int(one["sweeps"]), budget_scale=scale,
                                           named=list(one["seeds"]), starts=[start], by=by) or 0)
                   for start, one in owed.items())


SO_FAR = "so_far"
SO_FAR_AT_ONCE = 20
SO_FAR_SECONDS = 6.0


def whole_to(cells: dict[int, dict[str, int]], sizes: list[int], seeds: int) -> int | None:
    reached = None
    for n in sizes:
        cell = cells.get(int(n)) or {}
        if cell.get("done", 0) < int(seeds) or cell.get("queued") or cell.get("leased"):
            break
        reached = int(n)
    return reached


def reached_of(repo, campaign_id: str | None) -> dict[str, int]:
    if campaign_id is None:
        return {}
    sizes, _level, seeds = counted_of(dex_level.spec_of(repo, campaign_id))
    by_law: dict[str, dict[int, dict[str, int]]] = {}
    for row in repo.conn.execute("SELECT candidate_id, n, status, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND "
                                 "kind='simulate' GROUP BY candidate_id, n, status", (str(campaign_id),)).fetchall():
        by_law.setdefault(str(row["candidate_id"]), {}).setdefault(int(row["n"]), {})[str(row["status"])] = int(row["c"])
    found = {law: whole_to(cells, sizes, seeds) for law, cells in by_law.items()}
    return {law: n for law, n in found.items() if n is not None}


def compare_so_far(repo, state: dict, check: dict, left: list[str], root: Path | None, blobs: Path | None, science: str | None
                   ) -> int:
    from graph_scale_dynamics.operations import dex_groups, imports
    campaign_id = check.get("campaign")
    held = check.setdefault(SO_FAR, {})
    for law in [law for law in held if law not in set(left)]:
        del held[law]
    reached = reached_of(repo, campaign_id)
    due = [law for law in left if reached.get(law) is not None and (held.get(law) or {}).get("n") != reached[law]]
    if not due:
        return 0
    busy = dex_groups.busy(repo, campaign_id, due)
    due = sorted((law for law in due if law not in busy), key=lambda law: (reached[law], law))
    if not due:
        return 0
    folder = None if root is None else Path(root) / imports.FOLDER
    paths = [path_of(folder, str(record["bundle"])) for record in records(state)]
    began, done = time.monotonic(), 0
    while due and (not done or time.monotonic() - began < SO_FAR_SECONDS):
        part, due = due[:SO_FAR_AT_ONCE], due[SO_FAR_AT_ONCE:]
        rows = [row for path in paths if path is not None for law in part for row in recorded(path).get(law) or []]
        own = chains_here(repo, str(campaign_id), blobs, set(part), study=str(state["study"]), science=science)
        for law, entry in judged(rows, own, part, by=by_of(str(state["study"])), science=science).items():
            held[law] = {"n": reached[law], "to": max((int(n) for n in entry["sizes"]), default=None), "differ": entry["differ"]}
        done += len(part)
    return done


def run_so_far(check: dict | None) -> dict:
    held = (check or {}).get(SO_FAR) or {}
    sizes = sorted({int(entry["n"]) for entry in held.values()})
    return {"laws": len(held), "matching": sum(1 for entry in held.values() if entry.get("to") and not entry.get("differ")),
            "differ": sorted(law for law, entry in held.items() if entry.get("differ")),
            "to": {str(n): sum(1 for entry in held.values() if int(entry["n"]) >= n) for n in sizes}}


CHECK_ENDED = ("every law of the dex has run again here as far as its starts go and is compared with its record; this study "
               "takes no zone from it by itself")


def matched_to(judged: dict[str, dict]) -> dict[str, int]:
    found: dict[str, int] = {}
    for entry in judged.values():
        sizes = [int(n) for n in entry.get("sizes") or []]
        if entry.get("verdict") == Z.CONFIRMED and sizes:
            found[str(max(sizes))] = found.get(str(max(sizes)), 0) + 1
    return dict(sorted(found.items(), key=lambda item: int(item[0])))


def verdict_of(check: dict | None) -> str:
    from graph_scale_dynamics.operations import register
    if check and int(check.get("differ") or 0):
        return Z.DENIED
    if register.counter_agreement(check):
        return Z.CONFIRMED
    return Z.UNMATCHED


def judged(recorded_rows: list[dict], own: list[dict], laws: list[str], *, by: str, science: str | None
           ) -> dict[str, dict]:
    from graph_scale_dynamics.operations import dex
    checks = dex.verify(recorded_rows, own, by=by, science=science)
    kept = [row for row in recorded_rows if row.get("science") == science and row.get("source") != by and row.get("ran")]
    likes, starts = {dex.like(row) for row in kept}, {dex.like(row)[:6] for row in kept}
    ran: dict[str, int] = {}
    other: dict[str, int] = {}
    for row in own:
        if row.get("ran"):
            ran[str(row["law"])] = ran.get(str(row["law"]), 0) + 1
            if dex.like(row) not in likes and dex.like(row)[:6] in starts:
                other[str(row["law"])] = other.get(str(row["law"]), 0) + 1
    out = {}
    for law in laws:
        check = checks.get(law) or {"agree": 0, "differ": 0, "other_length": 0, "sizes": [], "against": []}
        out[law] = {"verdict": verdict_of(check), "agree": int(check.get("agree") or 0),
                    "differ": int(check.get("differ") or 0), "other_length": other.get(law, 0),
                    "sizes": list(check.get("sizes") or []), "against": list(check.get("against") or []),
                    "chains": ran.get(law, 0), "at": utc_now(), "complete": bool(check.get("complete")),
                    "conflicts": int(check.get("conflicts") or 0), "basis": check.get("basis"),
                    **({"first_differ": check["first_differ"]} if check.get("first_differ") else {})}
    return out


def _codes(state: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for record in records(state):
        for law, entry in (record.get("laws") or {}).items():
            out.setdefault(str(law), {"code": entry.get("code"), "score": entry.get("score"),
                                      "bundle": record.get("bundle")})
        for law, code in (record.get("laws_only") or {}).items():
            out.setdefault(str(law), {"code": code, "score": None, "bundle": record.get("bundle")})
    return out


def controls() -> set[str]:
    from graph_scale_dynamics.operations import standing_controls as S
    found = S.load_criterion()
    return {law["candidate_id"] for law in S.laws(found)} if found else set()


SCORES_FLAG = "dex_scores"


def scores_of(state: dict | None) -> dict[str, dict]:
    judged = ((state or {}).get(STATE) or {}).get("laws") or {}
    out: dict[str, dict] = {}
    for record in records(state):
        for law, entry in (record.get("laws") or {}).items():
            score = int((entry or {}).get("score") or 0)
            if score > int((out.get(str(law)) or {}).get("score") or 0):
                here = judged.get(str(law)) or {}
                out[str(law)] = {"score": score, "from": record.get("bundle"), "code": (entry or {}).get("code"),
                                 "verdict": here.get("verdict"), "to_n": max(here.get("sizes") or [0]) or None}
    return out


def note_scores(repo, state: dict | None) -> bool:
    import json
    found = json.dumps(scores_of(state), sort_keys=True)
    if found == (repo.get_flag(SCORES_FLAG, "") or "{}"):
        return False
    repo.set_flag(SCORES_FLAG, found)
    return True


def scores_recorded(repo) -> dict[str, dict]:
    return ControlDocument(repo, SCORES_FLAG, default={}).read()


def choose(repo, state: dict, without: set[str] | None = None) -> dict:
    from graph_scale_dynamics.operations import dex_groups, focus, study_seed, zone_search
    campaign_id = study_seed.campaign_of(state)
    radius = float(state["plan"]["neighbourhood"]["confirm_radius"])
    known, held, off = _codes(state), controls(), study_seed.let_go(state)
    resting = dex_groups.parked(state)
    from graph_scale_dynamics.operations import register, retired
    without = (set(without or ()) | set(resting) | register.central_laws(state) | set(cannot_run(repo, state))
               | set(retired.here(state)))
    laws = {}
    for law, check in ((state.get(STATE) or {}).get("laws") or {}).items():
        if law in off or law in (without or ()):
            continue
        laws[law] = {"spec": focus._spec_of(repo, campaign_id, law), "verdict": check.get("verdict"),
                     "code": (known.get(law) or {}).get("code") or check.get("code"),
                     "score": (known.get(law) or {}).get("score"), "control": law in held}
    found = Z.first(laws, radius=radius, zone_of=dex_groups.zone_of(state) or None,
                    order=dex_groups.order_of(state) or None)
    found["parked"] = len(resting)
    if resting:
        found["why"] += (f"; {len(resting)} law{'' if len(resting) == 1 else 's'} parked by class, no zone drawn "
                         f"for them")
    known = known_first(repo, state, set(without or ()))
    if known is not None:
        seeds = known.pop("campaign")
        recorded = _recorded(state, known["centre"])
        if recorded is not None:
            known["prior"] = zone_search.prior_of(recorded)
        why = (f"{known['code']}, the lattice law of known answer, before any other law read in: its answer is "
               f"known, and a zone around it says how wide the region is where a lattice start keeps its shape and where the empty "
               f"start's trap begins and ends; on paper {known['paper']['words']}; then {found['why']}")
        return dict(found, chosen=known, why=why, at=utc_now(), campaign=seeds, centre=known["centre"],
                    code=known["code"])
    again = imported_first(state, set(without or ()), laws)
    if again is not None:
        return dict(found, chosen=again, why=again["why"], at=utc_now(), campaign=campaign_id,
                    centre=again["centre"], code=again["code"])
    chosen = found["chosen"]
    return dict(found, at=utc_now(), campaign=campaign_id,
                **({"centre": chosen["centre"], "code": chosen["code"]} if chosen else {}))


def _done_centres(state: dict, without: set[str]) -> set[str]:
    from graph_scale_dynamics.operations import zone_search
    done = set(without) | {str(z.get("centre")) for z in state.get("zones_chosen") or [] if z.get("centre")}
    return done | {str(z.get("centre")) for z in zone_search.zones(state) if z.get("centre")}


def _recorded(state: dict, centre: str) -> dict | None:
    from graph_scale_dynamics.operations import zone_search
    return next((z for z in zone_search.imported(state) if str(z.get("centre")) == str(centre)), None)


def imported_first(state: dict, without: set[str], laws: dict[str, dict]) -> dict | None:
    from graph_scale_dynamics.operations import zone_search
    from graph_scale_dynamics.research import degree_screen as D
    done = _done_centres(state, without)
    for zone in zone_search.imported(state):
        centre = str(zone["centre"])
        entry = laws.get(centre)
        if centre in done or entry is None or entry.get("verdict") == "denied" or not entry.get("spec"):
            continue
        prior = zone_search.prior_of(zone)
        origin = zone.get("imported_from") or {}
        name = f"study {origin.get('study') or '?'}'s {zone.get('region') or zone.get('label')}"
        code = entry.get("code") or zone.get("label") or centre[:12]
        edges = sum(1 for p in prior.values() if p.get("hi") is not None)
        why = (f"{code}, the centre of {name}, searched again from what the dex recorded: its {edges} recorded "
               f"edges read first, inside and outside, every other line from its recorded extent; a line that reads "
               f"as the dex has it is done in two reads, one that does not is stepped and halved from there")
        from graph_scale_dynamics.operations import dex_groups
        numbers = dex_groups.zone_of(state)
        mates = sorted(law for law, number in numbers.items() if number == numbers.get(centre) and law in laws)
        return {"centre": centre, "code": code, "members": mates or [centre], "near_laws": [centre],
                "laws": len(mates) or 1, "near": 1,
                "prior": prior, "imported": {"study": origin.get("study"), "region": zone.get("region"),
                                             "label": zone.get("label"), "edges": edges},
                **({"candidate": int(numbers[centre])} if numbers.get(centre) else {}),
                "paper": D.screen(entry["spec"]), "why": why}
    return None


def leading(state: dict | None) -> tuple[str, ...]:
    from graph_scale_dynamics.operations import zone_search
    return tuple(str(label) for label in zone_search.planned(state, "known_first", list(Z.KNOWN_FIRST)) or ())


def known_first(repo, state: dict, without: set[str]) -> dict | None:
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import standing_controls as S
    labels = leading(state)
    criterion = S.load_criterion() if labels else None
    seeds = (state.get("campaigns") or {}).get(focus.SEEDS)
    if not criterion or seeds is None:
        return None
    done, read_in = _done_centres(state, without), set(_codes(state))
    entry = Z.known_first([law for law in S.laws(criterion) if law["candidate_id"] in read_in], done=done,
                          labels=labels)
    if entry is None:
        return None
    law = focus._insert(repo, str(seeds), entry.pop("spec"))
    if law in done:
        return None
    return dict(entry, centre=law, members=[law], near_laws=[law], campaign=str(seeds))


def searched(repo, state: dict) -> dict[str, str]:
    from graph_scale_dynamics.operations import focus, study_seed, zone_search
    campaign_id = study_seed.campaign_of(state)
    out = {str(z["centre"]): "searched before" for z in state.get("zones_chosen") or [] if z.get("centre")}
    for held in zone_search.aside(state):
        for law in ((held.get("search") or {}).get("members") or {}):
            out.setdefault(str(law), "in a zone whose edges are being read")
    found = zone_search.zones(state)
    laws = [law for law in ((state.get(STATE) or {}).get("laws") or {}) if law not in out]
    specs = {law: focus._spec_of(repo, campaign_id, law) for law in laws} if found else {}
    out = out | zone_search.passed_over(found, specs)
    from graph_scale_dynamics.operations import dex_groups, register
    for law in register.central_laws(state):
        out.setdefault(law, "the central law of a zone the register holds: a reading inside its zone")
    for law, why in cannot_run(repo, state).items():
        out[law] = f"cannot run here: {why}"
    numbers = dex_groups.zone_of(state)
    taken = {numbers[centre]: centre for centre in list(out) if centre in numbers
             and out[centre].startswith(("the centre of", "searched before"))}
    for law, number in numbers.items():
        if number in taken and law not in out:
            out[law] = f"in candidate zone {number}, searched once around its centre"
    return out


def not_begun(repo, state: dict, why: str) -> dict | None:
    zone = state.get(ZONE) or {}
    if not zone.get("chosen") or zone.get("taken_utc"):
        return None
    zone[NOT_BEGUN] = str(why)[:400]
    state.setdefault("events", []).append({"at": utc_now(), "zone_not_begun": zone.get("code"), "why": str(why)[:300]})
    return next_zone(repo, state)


def next_zone(repo, state: dict) -> dict | None:
    zone = state.get(ZONE) or {}
    if zone.get("chosen"):
        state.setdefault("zones_chosen", []).append(
            {"centre": zone.get("centre"), "code": zone.get("code"), "why": zone.get("why"), "at": zone.get("at"),
             "taken_utc": zone.get("taken_utc"), "ended_utc": utc_now(),
             **({NOT_BEGUN: zone[NOT_BEGUN]} if zone.get(NOT_BEGUN) else {})})
    left = searched(repo, state)
    state["passed_over"] = {law: str(why)[:120] for law, why in left.items()}
    chosen = state[ZONE] = dict(choose(repo, state, without=set(left)), passed_over=len(left))
    state["events"].append({"at": utc_now(), "zone_chosen": chosen.get("code"), "why": chosen["why"][:300],
                            "passed_over": len(left)})
    return chosen


def prior_laws(state: dict | None) -> set[str]:
    from graph_scale_dynamics.operations import register
    taken = register.modes(state)
    out: set[str] = set()
    for record in records(state):
        if taken.get(str(record.get("bundle"))) != register.PRIOR:
            continue
        out |= {str(law) for law in (record.get("laws") or {})} | {str(law) for law in (record.get("laws_only") or {})}
    return out


def beside_prior(entry: dict) -> dict:
    confirmed = entry.get("verdict") == Z.CONFIRMED and not int(entry.get("differ") or 0)
    return dict(entry, verdict=Z.CONFIRMED if confirmed else Z.READ, prior=True)


def beside_hand_fed(entry: dict) -> dict:
    return dict(entry, verdict=Z.READ, hand_fed=True)


@study_mutation
def keep(repo, root: Path | None, *, blobs: Path | None, now: float | None = None, force: bool = False
         ) -> dict | None:
    from graph_scale_dynamics.operations import dex_groups, focus, imports, prior, register, study_seed
    from graph_scale_dynamics.reporting import science_contract
    state = focus.load(repo)
    if not first(state) or not records(state):
        return None
    chosen_before = bool(state.get(ZONE))
    clock = time.monotonic() if now is None else float(now)
    every = IN_TURN_SECONDS if focus.by_hand(state) and not chosen_before else EVERY_SECONDS
    if not force and clock - _LAST.get(str(state["study"]), -1e18) < every:
        return None
    _LAST[str(state["study"])] = clock
    if chosen_before and not register.verifying(state) and not register.sample_owed(state) \
            and not to_judge(repo, state):
        if read_behind(repo, state, root, blobs, science_contract.science()[0].get("sha256")):
            focus.save(repo, state)
        return None
    campaign_id = study_seed.campaign_of(state)
    check = state.setdefault(STATE, {"contract": CONTRACT, "began_utc": utc_now(), "laws": {}})
    check["campaign"] = campaign_id
    check["bundles"] = [r["bundle"] for r in records(state)]
    check["verify_to"] = level_of(dex_level.spec_of(repo, campaign_id))[1] if campaign_id else None
    note_seconds(repo, state, None if root is None else Path(root) / imports.FOLDER)
    science = science_contract.science()[0].get("sha256")
    added = read_again(repo, state, root, blobs, science)
    pending = [law for law in to_judge(repo, state) if law not in register.verifying(state)]
    read = read_to_level(repo, campaign_id, pending)
    probing = dex_groups.busy(repo, campaign_id, pending) if pending else set()
    bought = {law for law, sizes in (check.get(LONGER) or {}).items() if any(
        (entry or {}).get("jobs") for entry in sizes.values())}
    ready = [law for law in pending if (law in read or (law not in bought and decided(repo, campaign_id, law)))
             and law not in probing]
    if ready:
        folder = None if root is None else Path(root) / imports.FOLDER
        rows: list[dict] = []
        for record in records(state):
            path = path_of(folder, str(record["bundle"]))
            if path is not None:
                found = recorded(path)
                rows += [row for law in ready for row in found.get(law) or []]
        own = chains_here(repo, campaign_id, blobs, set(ready), study=str(state["study"]), science=science)
        held_back = set()
        verdicted = [row for row in rows if not prior.prior_chain(row)]
        longer = {} if focus.by_hand(state) else longer_owed(verdicted, own, ready, int(check.get("verify_to") or 0),
                                                             check.get(LONGER))
        for law, sizes in sorted(longer.items()):
            for n, wanted in sorted(sizes.items()):
                made = buy_longer(repo, str(campaign_id), law, n, wanted)
                check.setdefault(LONGER, {}).setdefault(law, {})[str(n)] = {"starts": wanted, "jobs": made, "at": utc_now()}
                if made:
                    held_back.add(law)
        ready = [law for law in ready if law not in held_back]
        known = _codes(state)
        unverified = prior_laws(state) | {str(row.get("law")) for row in rows if prior.prior_chain(row)}
        fed = study_seed.hand_fed(state)
        for law, entry in judged(rows, own, ready, by=by_of(str(state["study"])), science=science).items():
            if law in unverified:
                entry = beside_prior(entry)
            elif law in fed and not any(str(row.get("law")) == law for row in rows):
                entry = beside_hand_fed(entry)
            check["laws"][law] = dict(entry, code=(known.get(law) or {}).get("code"),
                                      score=(known.get(law) or {}).get("score"),
                                      bundle=(known.get(law) or {}).get("bundle"))
            added += 1
    left = len(pending) + len(register.verifying(state)) - len(ready)
    check["counts"] = dict(Z.counts(check["laws"]), owed=left, held=len(laws_held(repo, campaign_id)))
    check["matched_to"] = matched_to(check["laws"])
    if chosen_before:
        released = sample_first(repo, state, root) if not left else 0
        if added or released:
            dex_groups.group(repo, state, root)
            state["events"].append({"at": utc_now(), "verified_again": added, "owed": left + released})
        focus.save(repo, state)
        return {"checked": added, "owed": left + released, "chosen": None, "none": False}
    chosen = None
    if focus.by_hand(state):
        compare_so_far(repo, state, check, [law for law in pending if law not in set(ready)], root, blobs, science)
        if not left:
            dex_groups.group(repo, state, root)
            state[ZONE] = {"chosen": None, "why": CHECK_ENDED, "at": utc_now()}
            check["done_utc"] = utc_now()
            state["events"].append({"at": utc_now(), "dex_check_ended": len(check["laws"])})
        elif added:
            state["events"].append({"at": utc_now(), "dex_checked": added, "owed": left})
        focus.save(repo, state)
        return {"checked": added, "owed": left, "chosen": None, "none": not left}
    released = sample_first(repo, state, root)
    if released:
        check["counts"]["owed"] = left + released
    if not owed(repo, state):
        dex_groups.group(repo, state, root)
        sampled = (register.verify_again(repo, state, why=register.sample_why(state))
                   if register.sample_owed(state) else None)
        if sampled and sampled["released"]:
            check["counts"]["owed"] = sampled["released"]
        else:
            second = dex_groups.second_size(repo, state, root=root)
            if second and second["changed"]:
                dex_groups.group(repo, state, root)
            check["second"] = second
            drawn = (register.verify_again(repo, state, why=register.DRAWN_WHY)
                     if (not second or not second["waiting"]) and register.sampled(state)
                     and register.one_of_each(state) else None)
            if drawn and drawn["released"]:
                check["counts"]["owed"] = drawn["released"]
            elif not second or not second["waiting"]:
                left_out = searched(repo, state)
                state["passed_over"] = {law: str(why)[:120] for law, why in left_out.items()}
                chosen = state[ZONE] = dict(choose(repo, state, without=set(left_out)), passed_over=len(left_out))
                check["done_utc"] = utc_now()
                state["events"].append({"at": utc_now(), "zone_chosen": chosen.get("code"),
                                        "why": chosen["why"][:300]})
    elif added:
        state["events"].append({"at": utc_now(), "dex_checked": added, "owed": check["counts"]["owed"]})
    from graph_scale_dynamics.scheduling import work_groups
    repo.set_flag(work_groups.VERIFYING_FLAG, str(check.get("verify_to") or ""))
    focus.save(repo, state)
    return {"checked": added, "owed": check["counts"]["owed"], "chosen": (chosen or {}).get("code"),
            "none": chosen is not None and chosen.get("chosen") is None}


def taken(state: dict) -> dict | None:
    zone = (state or {}).get(ZONE) or {}
    if not zone.get("chosen") or zone.get("taken_utc"):
        return None
    return zone


def taken_words(taken: dict[str, str]) -> str:
    from graph_scale_dynamics.operations import register

    def how(mode: str | None) -> str:
        return ("as recorded" if mode in register.SAMPLED else "as unverified prior" if mode == register.PRIOR
                else "verified")
    if len(taken) > 1:
        return "the dexes read in: " + "; ".join(f"{bundle} {how(mode)}" for bundle, mode in taken.items())
    one = next(iter(taken.values()), None)
    return "the dex verified" if how(one) == "verified" else f"the dex read in {how(one)}"


def words(state: dict) -> str | None:
    from graph_scale_dynamics.operations import focus, register
    if not first(state):
        return None
    check = (state or {}).get(STATE) or {}
    zone = (state or {}).get(ZONE)
    if zone is None and not records(state):
        return None
    tally = check.get("counts") or {}
    carried = int(tally.get("carried") or 0)
    read = int(tally.get(Z.READ) or 0)
    said = (f"{tally.get('confirmed', 0):,} confirmed, {tally.get('denied', 0):,} denied, "
            f"{tally.get('unmatched', 0):,} with no chain to compare"
            + (f", {carried:,} read in as recorded and not run again" if carried else "")
            + (f", {read:,} read here beside an unverified prior record" if read else ""))
    held = tally.get("held") or len({law for r in records(state) for law in list((r.get("laws") or {}))
                                     + list((r.get("laws_only") or {}))})
    sampled, again = register.sampled(state), len(register.verifying(state))
    taken = taken_words(register.modes(state))
    second = check.get("second") or {}
    if zone is None and second.get("waiting"):
        return (f"{taken} ({said}); before a zone is chosen every law that is not parked is read at "
                f"N={int(second['n']):,}: {int(second['read']):,} of {int(second['wanted']):,} read")
    left = int(tally.get("owed") or 0)
    if zone is None and sampled and left and not again:
        return (f"{taken} ({said}); {left:,} law{'' if left == 1 else 's'} the record holds no whole reading of "
                f"{'is' if left == 1 else 'are'} run here first, then a zone is chosen")
    if zone is None and sampled and again:
        own = max(0, left - again)
        return (f"{taken} ({said}); one reading a zone is run here and compared with the dex before a zone is "
                f"chosen: {again:,} still to read"
                + (f", beside {own:,} law{'' if own == 1 else 's'} the record holds no whole reading of" if own else ""))
    longer = sum(1 for law, sizes in (check.get(LONGER) or {}).items()
                 if law not in (check.get("laws") or {}) and any((entry or {}).get("jobs") for entry in sizes.values()))
    if zone is None:
        return (f"verifying the dex first: {len(check.get('laws') or {}):,} of {held:,} laws read "
                f"again ({said})" + (f"; {longer:,} run once more on the longer chain their record ran" if longer
                                     else "") + ("; the laws of the design's list run on every worker it leaves free"
                                                 if focus.by_hand(state) else
                                                 "; no law is taken into focus before every law has read"))
    if zone.get("chosen") is None:
        return f"{taken} ({said}); {zone['why']}"
    return None


def reading(state: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import zone_search
    if not first(state):
        return None
    check = (state or {}).get(STATE) or {}
    rows = [dict(entry, law=law) for law, entry in (check.get("laws") or {}).items()]
    order = {Z.DENIED: 0, Z.UNMATCHED: 1, Z.READ: 2, Z.CONFIRMED: 2, Z.CARRIED: 3}
    rows.sort(key=lambda r: (order.get(r.get("verdict"), 3), -int(r.get("score") or 0), str(r.get("code") or "")))
    return {"contract": CONTRACT, "campaign": check.get("campaign"), "bundles": check.get("bundles") or [],
            "counts": check.get("counts") or {}, "began_utc": check.get("began_utc"), "done_utc": check.get("done_utc"),
            "verify_to": check.get("verify_to"), "laws": rows, "zone": (state or {}).get(ZONE), "words": words(state or {}),
            "zones": [{k: z.get(k) for k in ("centre", "of", "label", "stage", "why", "region", "kind", "held_to",
                                            "central", "ended_utc")} | {"members": len(z.get("members") or []),
                                                                        "edges": len(z.get("edges") or {})}
                      for z in zone_search.zones(state)]}


__all__ = ["AFTER_ZONES", "BY_SCORE", "CANNOT", "CONTRACT", "LONGER", "LONGER_RULE", "NEXT_DEX", "NOT_BEGUN", "SCORES_FLAG",
           "STATE", "ZONE", "beside_hand_fed", "beside_prior", "buy_longer", "by_of", "cannot", "cannot_run", "chains_here", "choose", "controls", "decided",
           "first", "in_hand", "judged", "longer_owed", "matched_to", "unjudged",
           "imported_first", "keep", "known_first", "laws_held", "level_of", "next_zone", "not_begun", "owed", "path_of",
           "prior_laws", "SO_FAR", "compare_so_far", "counted_of", "reached_of", "run_so_far", "whole_to",
           "problems_here", "read_behind", "read_to_level", "reading", "recorded",
           "records", "note_scores", "note_seconds", "scores_of", "scores_recorded", "searched", "seconds_of",
           "seconds_recorded", "taken", "taken_words", "to_judge", "verdict_of", "waiting", "words", "zones_only"]
