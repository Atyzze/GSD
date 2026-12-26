from __future__ import annotations

import json
import time
from datetime import datetime, timezone

from graph_scale_dynamics.db.control_documents import study_mutation
from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.scheduling import fleet_engine, pressed
from graph_scale_dynamics.services.worker import random_sources

CONTRACT = "gsd-engine-bench-1"
FLAG = "engine_bench"
BY = "the engines' bench"
SIZES = (64, 256, 1024, 4096, 16384, 65536)
FIRST = 4096
SIZES_AT_ONCE = 2
TOP = 100
SLOW = {"python": 4096}
MAIN = ("python", "rust", "c", "base_asm", "vector")
KEPT = 12
ASKED_AT_ONCE = 160
BASE = "rust"
WRITTEN_IN = {"python": "Python", "rust": "Rust", "c": "C", "base_asm": "the C of Vector, with its 12 inner loops in SSE2 assembly", "vector": "C, with its 12 inner loops in AVX-512 assembly"}
SHOWN = {"python": "Python", "rust": "Rust", "c": "C", "base_asm": "Base assembly", "vector": "Vector", "asm": "Assembly, the first five terms (to 1144)"}
BEST = {"python": "checking the others: the plain version they all have to match, and by far the slowest", "rust": "checking the fleet's engine at every start, being written apart from it; any processor; the others' speed is told against it", "c": "any processor: the same job as Rust, somewhat faster",
        "base_asm": "x86-64 processors without AVX-512, where it is the fastest of the five", "vector": "processors with AVX-512, where it is the fastest of the five"}
LEAD = "These make every move a run tries, the refused ones too. All five make the same run to the last bit, so only their speed differs. Every run begins with one of them, and they are at their best while a graph still changes a lot: early in a run, or in a hot one."
SECONDS_BEFORE_ANY = {64: 0.14, 256: 0.22, 1024: 0.81, 4096: 3.4, 16384: 13.5, 65536: 64.8}
TIMES_BEFORE_ANY = {"python": {64: 10.0, 256: 27.0, 1024: 45.0}, "rust": {64: 1.0}, "c": {64: 0.95, 1024: 0.88, 4096: 0.75}, "asm": {64: 1.1}, "base_asm": {64: 0.85, 256: 0.87, 1024: 0.81, 4096: 0.78},
                    "vector": {64: 0.62, 256: 0.49, 1024: 0.42, 4096: 0.35}}
STOPPED = "the engines' bench was stopped on the Engines page"
UTC = "%Y-%m-%dT%H:%M:%SZ"
AROUND_A_RUN = 0.6
PACED_FROM = 10
LEAST_SHARE = 0.05
CHOSEN_KEPT_SECONDS = 60.0
SAID = ("the central laws of the hundred best classes of the last dex written here, best score first, each from every start at the size chosen, on "
        "one seed the dex does not hold; where a class's central law does not run in this folder, its best law that does stands in for it. The fleet's own "
        "engine makes the seed, and it is probed and kept as any other: it is one more seed of the dex. In the same job every engine then runs that seed "
        "again from its first move, one after another on one core, in an order that turns from run to run, each in a process of its own; its time is the "
        "processor's, and its graph must be the seed's to the bit")


def document(repo) -> dict:
    try:
        found = json.loads(repo.get_flag(FLAG, "") or "{}")
    except (TypeError, ValueError):
        found = {}
    return found if isinstance(found, dict) and found.get("contract") == CONTRACT else {"contract": CONTRACT, "benches": []}


def _keep(repo, held: dict) -> None:
    held["benches"] = held["benches"][-KEPT:]
    repo.set_flag(FLAG, json.dumps(held, sort_keys=True, separators=(",", ":")))


def asked_by(bench: dict) -> str:
    return f"{BY} {int(bench['number'])}{f', {pressed.MARK}' if bench.get('pressed') else ''}"


def sizes_of(bench: dict) -> list[int]:
    return sorted(int(n) for n in bench.get("sizes") or [size for size in SIZES if size <= int(bench["n"])])


def homes_of(repo, laws, sizes) -> dict[str, dict]:
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    wanted = sorted({str(law) for law in laws})
    if not wanted:
        return {}
    found: dict[str, tuple[int, str, list[int]]] = {}
    for row in repo.conn.execute(
            "SELECT cc.candidate_id AS law, cc.campaign_id AS campaign, c.spec_json AS spec, (SELECT COUNT(*) FROM jobs j WHERE "
            "j.campaign_id=cc.campaign_id AND j.candidate_id=cc.candidate_id AND j.kind='simulate' AND j.status='done') AS runs "
            "FROM campaign_candidates cc JOIN campaigns c ON c.campaign_id=cc.campaign_id WHERE c.status='active' AND "
            f"{runnable_candidate_sql('cc.state')} AND cc.candidate_id IN ({','.join('?' for _ in wanted)})",
            (*TERMINAL_STATES, *wanted)).fetchall():
        ladder = sorted({int(n) for n in (json.loads(row["spec"]).get("ladder") or [])})
        if set(sizes) <= set(ladder):
            found[str(row["law"])] = max(found.get(str(row["law"]), (-1, "", [])), (int(row["runs"] or 0), str(row["campaign"]), ladder))
    return {law: {"campaign": campaign, "ladder": ladder} for law, (_runs, campaign, ladder) in found.items()}


def chosen(repo, sizes=(FIRST,)) -> tuple[list[dict], list[int]]:
    from graph_scale_dynamics.classes import pages
    classes = [pages.page(repo, row["number"]) for row in pages.listing(repo).get("classes") or []]
    homes = homes_of(repo, [member["law"] for page in classes for member in page.get("members") or []], sizes)
    laws, without = [], []
    for page in sorted(classes, key=lambda one: int(one["number"])):
        scores = {str(member["law"]): int(member.get("score") or 0) for member in page.get("members") or []}
        centre = str(page.get("centre") or "")
        law = next((law for law in ([centre] if centre in scores else []) + list(scores) if law in homes), None)
        if law is None:
            without.append(int(page["number"]))
        else:
            laws.append({"class": int(page["number"]), "law": law, "centre": law == centre, "score": scores[law], **homes[law]})
    laws.sort(key=lambda one: (-one["score"], one["class"]))
    return laws, without


def next_seed(repo, law: str, recorded: dict) -> int:
    asked = repo.conn.execute("SELECT DISTINCT seed FROM jobs WHERE candidate_id=? AND kind='simulate' AND seed IS NOT NULL", (str(law),)).fetchall()
    return random_sources.next_seed(fleet_engine.source_asked(repo), [int(row["seed"]) for row in asked] + [int(seed) for seeds in (recorded.get(law) or {}).values() for seed in seeds])


def under_way(repo, bench: dict | None) -> bool:
    if not bench or bench.get("stopped_utc"):
        return False
    return bool(bench["next"] < len(bench["cells"])) or repo.conn.execute(
        "SELECT 1 FROM jobs WHERE requested_by=? AND status IN ('queued','leased') LIMIT 1", (asked_by(bench),)).fetchone() is not None


def ready_engines(names=None) -> dict[str, dict]:
    from graph_scale_dynamics.services.worker import engine_registry as R
    found = R.available_engines()
    return {name: dict(found[name], needs=list(R.ENGINES[name].needs), covers=R.ENGINES[name].covers, draws=list(R.ENGINES[name].draws), reference=R.ENGINES[name].reference,
                       version=R.rust_source_version(None, name) if R.ENGINES[name].version_file else None,
                       default=name == R.DEFAULT_ENGINE, runs_here=R.cpu_runs(name))
            for name in R.ENGINES if names is None or name in names}


@study_mutation
def press(repo, sizes, engines) -> dict:
    from graph_scale_dynamics.operations import recorded_seeds
    asked = sizes if isinstance(sizes, list) else [sizes]
    if not 1 <= len(asked) <= SIZES_AT_ONCE or any(isinstance(n, bool) or not isinstance(n, int) or n not in SIZES for n in asked) or len(set(asked)) < len(asked):
        raise ValueError(f"choose one size, or two to compare, of {', '.join(f'N={size:,}' for size in SIZES)}")
    sizes = sorted(asked)
    held = document(repo)
    if under_way(repo, next(iter(held["benches"][::-1]), None)):
        raise ValueError("a bench is under way: stop it, or wait until it ends")
    ready = ready_engines()
    names = [name for name in ready if name in set(engines or MAIN)]
    unknown = sorted(set(engines or ()) - set(ready))
    absent = [name for name in names if not ready[name]["available"]]
    if unknown or absent or not names:
        raise ValueError(f"no engine {', '.join(unknown)}" if unknown else f"this host cannot run {', '.join(SHOWN[name] for name in absent)}"
                         if absent else "choose one engine or more")
    found, without = chosen(repo, sizes)
    if not found:
        raise ValueError(f"no class of the dex has a law this folder runs at {' and '.join(f'N={size:,}' for size in sizes)}: "
                         "the bench adds seeds to laws that run here")
    recorded = recorded_seeds.held(repo)
    laws = [dict({key: one[key] for key in ("class", "law", "campaign", "centre", "score")}, seed=next_seed(repo, one["law"], recorded))
            for one in found[:TOP]]
    number = 1 + max((int(bench["number"]) for bench in held["benches"]), default=0)
    bench = {"number": number, "asked_utc": utc_now(), "n": sizes[-1], "sizes": sizes, "engines": names, "laws": laws, "without": without, "next": 0, "pressed": True,
             "cells": [[size, at] for size in sizes for at in range(len(laws))], "runs": 0, "stopped_utc": None}
    held["benches"].append(bench)
    _keep(repo, held)
    asked = ask(repo, held)
    return {"number": number, "sizes": sizes, "laws": len(laws), "queued": asked}


def queued(repo, bench: dict) -> bool:
    return repo.conn.execute("SELECT 1 FROM jobs WHERE requested_by=? AND status='queued' LIMIT 1", (asked_by(bench),)).fetchone() is not None


def ask(repo, held: dict, *, at_once: int = ASKED_AT_ONCE) -> int:
    from graph_scale_dynamics.operations import push_ladder
    from graph_scale_dynamics.services.worker.engine_race import KEY
    bench = held["benches"][-1]
    stores: dict = {}
    made = 0
    while bench["next"] < len(bench["cells"]) and made < at_once:
        size, at = bench["cells"][bench["next"]]
        if bench["next"] and bench["cells"][bench["next"] - 1][0] < size and (made or queued(repo, bench)):
            break
        one = bench["laws"][at]
        store = stores.setdefault(one["campaign"], push_ladder._store(repo, one["campaign"]))
        made += int(store.enqueue_seeds(one["campaign"], one["law"], size, seeds=1, queue_order=0, named=[one["seed"]],
                                        by=asked_by(bench),
                                        execution={KEY: {"bench": bench["number"], "engines": bench["engines"]}}) or 0)
        bench["next"] += 1
    bench["runs"] += made
    _keep(repo, held)
    return made


@study_mutation
def keep(repo) -> int:
    held = document(repo)
    bench = next(iter(held["benches"][::-1]), None)
    if not bench or bench.get("stopped_utc") or bench["next"] >= len(bench["cells"]):
        return 0
    return ask(repo, held)


@study_mutation
def stop(repo) -> dict:
    held = document(repo)
    bench = next(iter(held["benches"][::-1]), None)
    if not under_way(repo, bench):
        raise ValueError("no bench is under way")
    bench["stopped_utc"] = utc_now()
    _keep(repo, held)
    let_go = int(repo.conn.execute(
        "UPDATE jobs SET status='cancelled',updated_utc=?,error=COALESCE(error,?) WHERE requested_by=? AND kind='simulate' AND "
        "status='queued'", (utc_now(), STOPPED, asked_by(bench))).rowcount or 0)
    return {"number": bench["number"], "let_go": let_go}


_READ: dict[str, dict] = {}
_CHOSEN: dict = {}


def chosen_of_late(repo) -> tuple[list[dict], list[int]]:
    if not _CHOSEN or time.monotonic() - _CHOSEN["at"] > CHOSEN_KEPT_SECONDS:
        found = chosen(repo)
        _CHOSEN.update(at=time.monotonic(), found=found)
    return _CHOSEN["found"]


def runs_of(repo, bench: dict) -> list[dict]:
    from graph_scale_dynamics.services.worker.engine_race import KEY
    by = asked_by(bench)
    rows = [dict(row) for row in repo.conn.execute(
        "SELECT job_id, campaign_id, candidate_id, n, start, seed, status FROM jobs WHERE requested_by=? AND kind='simulate'", (by,)).fetchall()]
    owed = [row["job_id"] for row in rows if row["status"] == "done" and row["job_id"] not in _READ]
    for first in range(0, len(owed), 500):
        some = owed[first:first + 500]
        for row in repo.conn.execute(
                f"SELECT job_id, wall_seconds, (resource_json::jsonb)->'{KEY}' AS race FROM attempts WHERE exit_code=0 AND "
                f"job_id IN ({','.join('?' for _ in some)})", tuple(some)).fetchall():
            race = row["race"]
            _READ[str(row["job_id"])] = {"seconds": float(row["wall_seconds"] or 0.0),
                                         "race": json.loads(race) if isinstance(race, str) else race}
    probed = {str(row["producer_job"]): float(row["wall_seconds"] or 0.0) for row in repo.conn.execute(
        "SELECT q.producer_job, q.wall_seconds FROM analysis_queue q JOIN jobs j ON j.job_id=q.producer_job WHERE j.requested_by=? "
        "AND q.status='done'", (by,)).fetchall()}
    return [dict(row, **(_READ.get(str(row["job_id"])) or {}), probes=probed.get(str(row["job_id"]))) for row in rows]


def _sum(cells: list[dict]) -> dict:
    seconds = sum(cell["cpu_seconds"] for cell in cells)
    return {"runs": len(cells), "seconds": round(seconds, 3), "each": round(seconds / len(cells), 4) if cells else None}


def compared(bench: dict, rows: list[dict]) -> dict:
    by_class = {one["law"]: one for one in bench["laws"]}
    whole = [row for row in rows if (row.get("race") or {}).get("engines")]
    cells = {name: [dict(row["race"]["engines"][name], n=int(row["n"]), law=str(row["candidate_id"]), start=str(row["start"]),
                         job=str(row["job_id"])) for row in whole if name in row["race"]["engines"]] for name in bench["engines"]}
    ran = {name: [cell for cell in found if "cpu_seconds" in cell] for name, found in cells.items()}
    base = {cell["job"]: cell for cell in ran.get(BASE) or []}

    def against(found: list[dict]) -> float | None:
        both = [(cell["cpu_seconds"], base[cell["job"]]["cpu_seconds"]) for cell in found if cell["job"] in base]
        mine = sum(one for one, _other in both)
        return round(sum(other for _one, other in both) / mine, 3) if mine else None

    engines = [{"engine": name, "shown": SHOWN[name], **_sum(ran[name]), "times_rust": against(ran[name]),
                "peak_bytes": max((cell["peak_rss_bytes"] - cell["resident_before_bytes"] for cell in ran[name]), default=None),
                "same": sum(1 for cell in ran[name] if cell["same"]),
                "apart": [{key: cell[key] for key in ("law", "n", "start")} for cell in ran[name] if not cell["same"]][:20],
                "outside": sum(1 for cell in cells[name] if "outside" in cell), "stopped": sum(1 for cell in cells[name] if cell.get("stopped")),
                "errors": [cell["error"] for cell in cells[name] if "error" in cell][:3],
                "sizes": {str(n): dict(_sum(at), times_rust=against(at)) for n in sizes_of(bench)
                          if (at := [cell for cell in ran[name] if cell["n"] == n])}} for name in bench["engines"]]
    laws = []
    for law, one in by_class.items():
        mine = {name: _sum([cell for cell in ran[name] if cell["law"] == law]) for name in bench["engines"]}
        done = sum(1 for row in rows if str(row["candidate_id"]) == law and row["status"] == "done")
        laws.append({"class": one["class"], "law": law, "centre": one.get("centre", True), "seed": one["seed"], "done": done,
                     "asked": sum(1 for row in rows if str(row["candidate_id"]) == law and row["status"] != "cancelled"),
                     "seconds": {name: found["seconds"] for name, found in mine.items() if found["runs"]},
                     "same": all(cell["same"] for name in bench["engines"] for cell in ran[name] if cell["law"] == law)})
    probes = [row["probes"] for row in rows if row.get("probes") is not None]
    return {"engines": engines, "laws": laws, "raced": len(whole),
            "seeds": {"made": sum(1 for row in rows if row["status"] == "done"), "read": len(probes), "failed": sum(1 for row in rows if row["status"] == "failed"),
                      "probes_each": round(sum(probes) / len(probes), 3) if probes else None}}


def times_before_any(engine: str, n: int) -> float:
    told = TIMES_BEFORE_ANY[engine]
    return told[max(size for size in told if size <= n)]


def each_of(repo, found: dict | None) -> dict[str, dict[int, float]]:
    same, spans = fleet_engine.same_sql(repo.conn, "a.started_utc")
    here = {int(row["n"]): float(row["each"]) for row in repo.conn.execute(
        "SELECT j.n AS n, AVG(a.wall_seconds) AS each, COUNT(*) AS runs FROM attempts a JOIN jobs j ON j.job_id=a.job_id WHERE j.kind='simulate' "
        f"AND j.status='done' AND a.exit_code=0 AND a.wall_seconds IS NOT NULL AND j.n<=?{same} GROUP BY j.n HAVING COUNT(*)>=15",
        (SIZES[-1], *spans)).fetchall()}
    mine = fleet_engine.in_use(repo.conn)
    rust = {n: here[n] / times_before_any(mine, n) if here.get(n) else SECONDS_BEFORE_ANY[n] for n in SIZES}
    sizes = {one["engine"]: one["sizes"] for one in (found or {}).get("engines") or []}
    return {name: {n: float(((sizes.get(name) or {}).get(str(n)) or {}).get("each") or rust[n] * times_before_any(name, n)) for n in SIZES}
            for name in TIMES_BEFORE_ANY}


def cost(each: dict, runs: dict[int, int], engines, workers: int, makes: str) -> dict:
    by_engine = {name: sum(count * each[name][n] for n, count in runs.items()) for name in engines}
    seeds = sum(count * each[makes][n] for n, count in runs.items())
    core = seeds + sum(by_engine.values())
    around = AROUND_A_RUN * sum(runs.values())
    core += around
    return {"seeds_core_seconds": round(seeds + around, 1), "core_seconds": round(core, 1), "seconds": round(core / max(1, int(workers)), 1),
            "by_engine": {name: round(seconds, 1) for name, seconds in by_engine.items()}}


def busy_of(row: dict) -> float:
    return AROUND_A_RUN + float(row["seconds"]) + float((row.get("race") or {}).get("seconds") or 0.0) + float(row.get("probes") or 0.0)


def seconds_left(bench: dict, rows: list[dict], left: dict[int, int], each: dict, workers: int, makes: str, now: datetime | None = None) -> float:
    ended = [row for row in rows if row["status"] == "done" and row.get("seconds") is not None]
    owed = 0.0
    for n, count in left.items():
        there = [busy_of(row) for row in ended if int(row["n"]) == n]
        told = AROUND_A_RUN + each[makes][n] + sum(each[name][n] for name in bench["engines"])
        owed += count * (sum(there) / len(there) if len(there) >= PACED_FROM else told)
    passed = ((now or datetime.now(timezone.utc)) - datetime.strptime(bench["asked_utc"], UTC).replace(tzinfo=timezone.utc)).total_seconds()
    share = min(1.0, max(LEAST_SHARE, sum(map(busy_of, ended)) / (passed * workers))) if len(ended) >= PACED_FROM and passed > 0 else 1.0
    return round(owed / (workers * share), 1)


_ENGINES: dict = {}


def engines_here(*, every: float = 300.0) -> list[dict]:
    if not _ENGINES or time.monotonic() - _ENGINES["at"] > every:
        found = ready_engines()
        _ENGINES.update(at=time.monotonic(), rows=[
            {"engine": name, "shown": SHOWN[name], "written_in": WRITTEN_IN[name], "best": BEST[name], "main": name in MAIN, "slow_from": SLOW.get(name), "covers": len(row["covers"]) if row["covers"] else None, "draws": row["draws"],
             **{key: row[key] for key in ("available", "fingerprint", "needs", "reference", "default", "version", "runs_here")}}
            for name, row in found.items()])
    return _ENGINES["rows"]


def reading(repo, workers: int | None, number: int | None = None) -> dict:
    from graph_scale_dynamics.operations import push_ladder, skipping_engines
    held = document(repo)
    benches = held["benches"]
    bench = next((one for one in benches[::-1] if number is None or int(one["number"]) == int(number)), None)
    if number is not None and bench is None:
        raise ValueError(f"no bench {int(number)} is kept here")
    laws, without = chosen_of_late(repo)
    offered = [n for n in SIZES if all(n in one["ladder"] for one in laws)]
    starts = 8
    at_once = int(workers or push_ladder.workers(repo) or 1)
    rows = runs_of(repo, bench) if bench else []
    found = compared(bench, rows) if bench else None
    each, makes = each_of(repo, found), fleet_engine.in_use(repo.conn)
    going = bench is not None and bench is benches[-1] and under_way(repo, bench)
    shown = None
    if bench:
        asked = {(int(row["n"]), str(row["candidate_id"])) for row in rows}
        ahead = [size for size, at in bench["cells"][bench["next"]:] if (size, bench["laws"][at]["law"]) not in asked]
        not_asked = {n: starts * ahead.count(n) for n in sizes_of(bench)}
        left = {n: (0 if bench.get("stopped_utc") else not_asked[n]) + sum(1 for row in rows if int(row["n"]) == n and row["status"] in ("queued", "leased"))
                for n in not_asked}
        done = {n: sum(1 for row in rows if int(row["n"]) == n and row["status"] == "done") for n in not_asked}
        spent, owed = (cost(each, some, bench["engines"], at_once, makes)["core_seconds"] for some in (done, left))
        shown = dict(found, number=bench["number"], sizes=sizes_of(bench), asked_utc=bench["asked_utc"], stopped_utc=bench.get("stopped_utc"),
                     going=going, without=bench["without"], runs={"done": sum(done.values()), "of": sum(done.values()) + sum(left.values())},
                     share=round(spent / (spent + owed), 4) if spent + owed else 0.0, left_seconds=seconds_left(bench, rows, left, each, at_once, makes) if going else None,
                     running=[{"law": str(row["candidate_id"]), "n": int(row["n"]), "start": str(row["start"])} for row in rows if row["status"] == "leased"])
    return {"contract": CONTRACT, "said": SAID, "sizes": offered, "first": FIRST, "engines": [dict(row, default=row["engine"] == makes) for row in engines_here()], "lead": LEAD, "skipping": skipping_engines.reading(repo), "workers": at_once,
            "random_source": {"source": fleet_engine.source_asked(repo), "said": random_sources.SAID, "sources": {name: one.said for name, one in random_sources.SOURCES.items()}}, "classes": len(laws[:TOP]), "of_classes": len(laws), "stand_ins": sum(1 for one in laws[:TOP] if not one["centre"]), "without": without, "starts": starts,
            "costs": {str(n): cost(each, {n: starts * len(laws[:TOP])}, list(WRITTEN_IN), at_once, makes) for n in offered},
            "bench": shown, "kept": [dict({key: one[key] for key in ("number", "asked_utc", "engines", "stopped_utc")}, sizes=sizes_of(one)) for one in benches[::-1]]}


__all__ = ["BY", "CONTRACT", "FIRST", "FLAG", "MAIN", "SAID", "SIZES", "asked_by", "chosen", "compared", "keep", "press", "reading", "stop"]
