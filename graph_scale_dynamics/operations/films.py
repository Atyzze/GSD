from __future__ import annotations

import json
import os
import time
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-films-2"
WORK_KIND = "film"
AT_ONCE = 1
LAYOUT_BYTES_PER_NODE_PAIR = 89
EDGE_BYTES = 16
SUBMITTED, RUNNING, DONE, REFUSED, FAILED = "submitted", "running", "done", "refused", "failed"
OPEN = (SUBMITTED, RUNNING)
STALE_SECONDS = 3600.0
TOLD_EVERY_SECONDS = 2.0
LOCK_KEY = 1_117_001
GIB = 1024 ** 3
NEWEST = 3
PHASES = ("replay", "layout", "frames")
VIDEO_FOLDER = "video"
SHOWN = {"given": "random", "tesseract": "4D"}
SAID = ("a film is a chain's seed run again by the fleet's engine, the graph read at stages spaced evenly in the logarithm of the "
        "sweeps, laid out, drawn and dropped; it is asked for one law, size, start and seed of this folder's own runs, priced from "
        "that seed's own record (its memory and its chains' seconds) and the layout's arrays (89 bytes a pair of nodes), refused "
        "where it would not fit the host's room or its record cannot be filmed, and made by one slot at a time beside the "
        "study's own work; the film and its JSON go to the blob store, never a graph, and the film is kept in the folder's "
        "video/ as the law's id, N, the start and the seed, offered on the law's page as a download")


class Stopped(Exception):
    pass


def attempt_id(law: str, n: int, start: str, seed: int) -> str:
    return f"film-{str(law)[:16]}-{start}-n{int(n)}-s{int(seed)}"


def video_name(law: str, n: int, start: str, seed: int) -> str:
    return f"{law}_N{int(n)}_{SHOWN.get(str(start), str(start))}_seed{int(seed)}.mp4"


def video_of(var) -> Path:
    return Path(var).resolve().parent / VIDEO_FOLDER


def kept_in(video: Path, name: str, source: Path) -> Path:
    import shutil
    video.mkdir(parents=True, exist_ok=True)
    target = video / name
    part = video / f".{name}.{os.getpid()}.part"
    try:
        shutil.copyfile(source, part)
        os.replace(part, target)
    finally:
        part.unlink(missing_ok=True)
    return target


def _kept(blobs, video: Path | None, film: dict) -> dict:
    name = video_name(film["law"], int(film["n"]), str(film["start"]), int(film["seed"]))
    if video is None:
        return {"file": name, "video": None}
    artifact = str((film.get("film") or {}).get("artifact") or "")
    try:
        source = blobs.path_of(artifact) if artifact else None
        if source is None or not Path(source).is_file():
            return {"file": name, "video": None, "video_error": "the film is not in the blob store"}
        kept_in(Path(video), name, Path(source))
    except (OSError, ValueError) as exc:
        return {"file": name, "video": None, "video_error": f"{type(exc).__name__}: {exc}"[:300]}
    return {"file": name, "video": f"{VIDEO_FOLDER}/{name}"}


def keep_every_film(repo, blobs, video: Path) -> list[str]:
    written = []
    for film in films_of(repo):
        if film["status"] != DONE or not (film.get("film") or {}).get("artifact"):
            continue
        name = video_name(film["law"], int(film["n"]), str(film["start"]), int(film["seed"]))
        if (Path(video) / name).is_file() and (film.get("film") or {}).get("video"):
            continue
        found = _kept(blobs, video, film)
        meta = json.loads(repo.conn.execute("SELECT metadata_json FROM auxiliary_attempts WHERE auxiliary_attempt_id=?",
                                            (film["attempt"],)).fetchone()["metadata_json"] or "{}")
        meta["film"] = dict(meta.get("film") or {}, **found)
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=? WHERE auxiliary_attempt_id=? AND status=?",
                          (json.dumps(meta, sort_keys=True), film["attempt"], DONE))
        if found["video"]:
            written.append(found["video"])
    return written


def record_of(repo, law: str, n: int, start: str, seed: int | None = None) -> dict | None:
    from graph_scale_dynamics.operations import rows
    found = [row for row in rows.chain_runs(repo, law=str(law), n=int(n))
             if str(row.get("start")) == str(start) and row.get("ran") is not False
             and (seed is None or int(row["seed"]) == int(seed))]
    if not found:
        return None
    return max(found, key=lambda row: (int(row.get("moves") or 0), -int(row["seed"])))


def replay_seconds(repo, record: dict) -> float:
    from graph_scale_dynamics.engine.chains import FROM_EMPTY, GIVEN
    from graph_scale_dynamics.operations import rows
    wanted = {FROM_EMPTY, GIVEN, str(record["start"])}
    return round(sum(float(row.get("seconds") or 0.0) for row in rows.chain_runs(repo, law=str(record["candidate_id"]),
                                                                                    n=int(record["n"]))
                     if str(row["job_id"]) == str(record["job_id"]) and str(row.get("start")) in wanted), 3)


def seed_peak_bytes(repo, job_id: str) -> int | None:
    row = repo.conn.execute(
        "SELECT MAX(COALESCE(peak_pss_bytes, peak_uss_bytes, peak_rss_bytes)) AS b FROM attempts WHERE job_id=?",
        (str(job_id),)).fetchone()
    return int(row["b"]) if row is not None and row["b"] is not None else None


def needed_bytes(n: int, peak_edges: int, stages: int, seed_bytes: int | None) -> int:
    held_stages = int(stages) * max(0, int(peak_edges or 0)) * EDGE_BYTES
    layout = LAYOUT_BYTES_PER_NODE_PAIR * int(n) * int(n)
    return int(max(int(seed_bytes or 0), layout) + held_stages)


def room_bytes(repo) -> int:
    from graph_scale_dynamics.scheduling import memory
    total = max(1, int(memory.system_memory().total))
    return max(0, total - int(memory.host_available_floor_bytes(total)))


def largest_fitting(room: int, mean_degree: float, stages: int) -> int | None:
    from graph_scale_dynamics.operations.scouts import LADDER
    fits = [n for n in LADDER if needed_bytes(n, int(n * max(0.0, mean_degree) / 2), stages, None) <= int(room)]
    return max(fits) if fits else None


def made_here(repo) -> list[dict]:
    return [film for film in films_of(repo) if film["status"] == DONE and film.get("seconds")]


def other_seconds(made: list[dict], n: int, stages: int) -> dict | None:
    if not made:
        return None
    nearest = max(made, key=lambda film: (int(film["n"]), film.get("finished_utc") or ""))
    layout = float(nearest["seconds"].get("layout") or 0.0)
    spent = layout + float(nearest["seconds"].get("frames") or 0.0)
    each = spent / max(1, int(nearest.get("stages") or 1))
    return {"seconds": round(each * int(stages) * (int(n) / int(nearest["n"])) ** 3, 1),
            "layout_share": round(layout / spent, 4) if spent > 0 else None,
            "from": {"n": int(nearest["n"]), "stages": int(nearest.get("stages") or 0), "seconds": round(spent, 1)}}


def price(repo, record: dict, *, stages: int | None = None) -> dict:
    from graph_scale_dynamics.research import film as F
    stages = int(stages or F.STAGES)
    n = int(record["n"])
    sweeps = int(record.get("moves") or 0) // max(1, n)
    made = len(F.marks(sweeps, stages)) if sweeps >= 1 else stages
    seed_bytes = seed_peak_bytes(repo, str(record["job_id"]))
    need = needed_bytes(n, int(record.get("peak_edges") or record.get("final_edges") or 0), made, seed_bytes)
    room = room_bytes(repo)
    replay = replay_seconds(repo, record)
    rest = other_seconds(made_here(repo), n, made)
    peak = int(record.get("peak_edges") or record.get("final_edges") or 0)
    return {"n": n, "stages": made, "bytes": need, "seed_bytes": seed_bytes, "room_bytes": room, "fits": need <= room,
            "largest_n": largest_fitting(room, 2.0 * peak / max(1, n), made),
            "replay_seconds": replay, "rest": rest,
            "seconds": None if rest is None else round(replay + rest["seconds"], 1)}


def _gib(value: int) -> str:
    return f"{value / GIB:.1f} GiB"


def refused_by_room(found: dict) -> str | None:
    if found["fits"]:
        return None
    largest = found.get("largest_n")
    return (f"a film at N={found['n']:,} needs {_gib(found['bytes'])} and the host's room is {_gib(found['room_bytes'])}: "
            + (f"the largest N that fits is {largest:,}" if largest else "no size of the ladder fits"))


def row_of(repo, attempt: str) -> dict | None:
    row = repo.conn.execute("SELECT * FROM auxiliary_attempts WHERE auxiliary_attempt_id=? AND work_kind=?",
                            (str(attempt), WORK_KIND)).fetchone()
    return None if row is None else shown(dict(row))


def shown(row: dict) -> dict:
    meta = json.loads(row.get("metadata_json") or "{}")
    return {"attempt": str(row["auxiliary_attempt_id"]), "status": str(row["status"]), "law": str(row.get("candidate_id")),
            "campaign": str(row["campaign_id"]), "n": meta.get("n"), "start": meta.get("start"), "seed": meta.get("seed"),
            "name": meta.get("name"), "asked_utc": row.get("submitted_utc"), "started_utc": row.get("started_utc"),
            "finished_utc": row.get("finished_utc"), "worker": row.get("worker"), "price": meta.get("price"),
            "progress": meta.get("progress"), "film": meta.get("film"), "json": meta.get("json"),
            "stages": meta.get("stages_made"), "frames": meta.get("frames"), "seconds": meta.get("seconds"),
            "phases": meta.get("phases"),
            "end": meta.get("end"), "error": meta.get("error"), "wall_seconds": row.get("wall_seconds")}


def films_of(repo, law: str | None = None) -> list[dict]:
    where, values = ("work_kind=?", (WORK_KIND,)) if law is None else ("work_kind=? AND candidate_id=?", (WORK_KIND, str(law)))
    return [shown(dict(row)) for row in repo.conn.execute(
        f"SELECT * FROM auxiliary_attempts WHERE {where} ORDER BY submitted_utc DESC, auxiliary_attempt_id", values).fetchall()]


def ask(repo, *, law: str, n: int, start: str, seed: int | None = None, stages: int | None = None) -> dict:
    from graph_scale_dynamics.operations import law_code, names
    from graph_scale_dynamics.research import film as F
    record = record_of(repo, law, n, start, seed)
    if record is None:
        return {"refused": f"no run of this law from the {start} start at N={int(n):,}"
                           + (f" on seed {int(seed)}" if seed is not None else "") + " in this folder"}
    said = F.refusal(record, int(n))
    if said:
        return {"refused": said}
    found = price(repo, record, stages=stages)
    said = refused_by_room(found)
    if said:
        return {"refused": said, "price": found}
    attempt = attempt_id(law, n, start, int(record["seed"]))
    before = row_of(repo, attempt)
    if before is not None and before["status"] in OPEN + (DONE,):
        return {"asked": False, "attempt": attempt, "status": before["status"], "price": before.get("price")}
    meta = {"contract": CONTRACT, "law": str(law), "n": int(n), "start": str(start), "seed": int(record["seed"]),
            "name": law_code.name(str(law), names.law_numbers(repo).get(str(law))), "stages": int(stages or F.STAGES),
            "job_id": str(record["job_id"]), "price": found,
            "record": {key: record.get(key) for key in ("moves", "init", "final_edges", "peak_edges", "max_degree", "ended_at_cap")}}
    now = utc_now()
    repo.conn.execute(
        "INSERT INTO auxiliary_attempts(auxiliary_attempt_id,campaign_id,candidate_id,work_kind,status,submitted_utc,metadata_json) "
        "VALUES(?,?,?,?,?,?,?) ON CONFLICT(auxiliary_attempt_id) DO UPDATE SET status=excluded.status,"
        "submitted_utc=excluded.submitted_utc,metadata_json=excluded.metadata_json,worker=NULL,child_pid=NULL,"
        "started_utc=NULL,finished_utc=NULL,wall_seconds=NULL,process_cpu_seconds=NULL",
        (attempt, str(record["campaign_id"]), str(law), WORK_KIND, SUBMITTED, now, json.dumps(meta, sort_keys=True)))
    return {"asked": True, "attempt": attempt, "status": SUBMITTED, "price": found}


def pressed(repo, body: dict) -> dict:
    seed = body.get("seed")
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise ValueError("seed is a whole number")
    found = ask(repo, law=str(body.get("law") or ""), n=int(body.get("n") or 0), start=str(body.get("start") or ""), seed=seed)
    if found.get("refused"):
        raise ValueError(found["refused"])
    return found


def _alive(pid) -> bool:
    if not pid:
        return False
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _age(stamp: str | None) -> float | None:
    from datetime import datetime, timezone
    if not stamp:
        return None
    try:
        then = datetime.strptime(str(stamp), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    return (datetime.now(timezone.utc) - then).total_seconds()


def recover(repo, *, alive=_alive) -> list[str]:
    given = []
    for row in repo.conn.execute("SELECT auxiliary_attempt_id,worker,child_pid,started_utc,metadata_json FROM auxiliary_attempts "
                                 "WHERE work_kind=? AND status=?", (WORK_KIND, RUNNING)).fetchall():
        meta = json.loads(row["metadata_json"] or "{}")
        quiet = _age((meta.get("progress") or {}).get("at") or row["started_utc"])
        if alive(row["child_pid"]) and (quiet is None or quiet < STALE_SECONDS):
            continue
        changed = repo.conn.execute(
            "UPDATE auxiliary_attempts SET status=?,worker=NULL,child_pid=NULL,started_utc=NULL WHERE auxiliary_attempt_id=? "
            "AND status=? AND worker IS NOT DISTINCT FROM ?", (SUBMITTED, row["auxiliary_attempt_id"], RUNNING, row["worker"]))
        if getattr(changed, "rowcount", 1):
            given.append(str(row["auxiliary_attempt_id"]))
    return given


def claim(repo, owner: str, *, build: int | None = None, alive=_alive) -> dict | None:
    if repo.conn.execute("SELECT 1 FROM auxiliary_attempts WHERE work_kind=? AND status=? LIMIT 1",
                         (WORK_KIND, SUBMITTED)).fetchone() is None:
        return None
    recover(repo, alive=alive)
    row = repo.conn.execute(
        "WITH held AS (SELECT pg_try_advisory_xact_lock(?) AS got), picked AS (SELECT a.auxiliary_attempt_id FROM "
        "auxiliary_attempts a, held WHERE held.got AND a.work_kind=? AND a.status=? AND (SELECT COUNT(*) FROM auxiliary_attempts r "
        "WHERE r.work_kind=? AND r.status=?) < ? ORDER BY a.submitted_utc, a.auxiliary_attempt_id LIMIT 1 FOR UPDATE OF a SKIP LOCKED) "
        "UPDATE auxiliary_attempts t SET status=?,worker=?,child_pid=?,started_utc=?,build_number=? FROM picked "
        "WHERE t.auxiliary_attempt_id=picked.auxiliary_attempt_id AND t.status=? RETURNING t.*",
        (LOCK_KEY, WORK_KIND, SUBMITTED, WORK_KIND, RUNNING, AT_ONCE, RUNNING, str(owner), os.getpid(), utc_now(),
         build, SUBMITTED)).fetchone()
    return None if row is None else dict(row)


def counted(repo) -> dict:
    found = {str(row["status"]): int(row["c"]) for row in repo.conn.execute(
        "SELECT status, COUNT(*) AS c FROM auxiliary_attempts WHERE work_kind=? AND status IN (?,?) GROUP BY status",
        (WORK_KIND, SUBMITTED, RUNNING)).fetchall()}
    running = found.get(RUNNING, 0)
    return {"queued": max(0, min(found.get(SUBMITTED, 0), AT_ONCE - running)), "leased": running}


def _merged(repo, attempt: str, owner: str, more: dict, **columns) -> bool:
    sets = "".join(f",{key}=?" for key in columns)
    changed = repo.conn.execute(
        f"UPDATE auxiliary_attempts SET metadata_json=(COALESCE(metadata_json,'{{}}')::jsonb || ?::jsonb)::text{sets} "
        "WHERE auxiliary_attempt_id=? AND worker=?",
        (json.dumps(more, sort_keys=True), *columns.values(), str(attempt), str(owner)))
    return bool(getattr(changed, "rowcount", 1))


def tell(repo, attempt: str, owner: str, phase: str, done: int, of: int, *, phases: dict | None = None) -> bool:
    more = {"progress": {"phase": str(phase), "done": int(done), "of": int(of), "at": utc_now()}}
    if phases is not None:
        more["phases"] = dict(phases)
    return _merged(repo, attempt, owner, more)


def give_back(repo, attempt: str, owner: str) -> bool:
    changed = repo.conn.execute(
        "UPDATE auxiliary_attempts SET status=?,worker=NULL,child_pid=NULL,started_utc=NULL,"
        "metadata_json=(COALESCE(metadata_json,'{}')::jsonb - 'progress')::text WHERE auxiliary_attempt_id=? AND worker=? AND status=?",
        (SUBMITTED, str(attempt), str(owner), RUNNING))
    return bool(getattr(changed, "rowcount", 1))


def finish(repo, attempt: str, owner: str, status: str, more: dict, *, wall: float, cpu: float) -> bool:
    return _merged(repo, attempt, owner, dict(more, progress=None), status=str(status), finished_utc=utc_now(),
                   wall_seconds=round(max(0.0, float(wall)), 3), process_cpu_seconds=round(max(0.0, float(cpu)), 3))


def make(repo, blobs, owner: str, row: dict, *, stop_requested=lambda: False, engine=None, heartbeat=None,
         video: Path | None = None) -> dict:
    from graph_scale_dynamics.operations import names
    from graph_scale_dynamics.research import film as F
    attempt = str(row["auxiliary_attempt_id"])
    meta = json.loads(row.get("metadata_json") or "{}")
    law, n, start, seed = str(row["candidate_id"]), int(meta["n"]), str(meta["start"]), int(meta["seed"])
    began, cpu = time.monotonic(), time.process_time()
    last, phases = [0.0], {}

    def told(phase: str, done: int, of: int) -> None:
        if stop_requested():
            raise Stopped(phase)
        now = time.monotonic()
        if phase not in phases:
            phases[phase] = utc_now()
        if now - last[0] >= TOLD_EVERY_SECONDS or done == 0:
            last[0] = now
            tell(repo, attempt, owner, phase, done, of, phases=phases)
            if heartbeat is not None:
                heartbeat({"film": attempt, "phase": phase, "done": int(done), "of": int(of)})

    candidate = repo.candidate(law, str(row["campaign_id"])) or repo.candidate(law)
    if candidate is None:
        finish(repo, attempt, owner, FAILED, {"error": "the law is not in this folder"}, wall=0.0, cpu=0.0)
        return {"status": FAILED}
    if engine is None:
        from graph_scale_dynamics.services.worker import engine_rs as engine
    staging = Path(blobs.staging_dir(attempt))
    out = staging / f"{attempt}.mp4"
    try:
        said = F.film(law=law, class_number=names.law_numbers(repo).get(law), spec=candidate["spec"], start=start, n=n, seed=seed,
                      record=meta.get("record") or {}, out=out, stages=int(meta.get("stages") or F.STAGES), engine=engine,
                      progress=told)
    except Stopped:
        give_back(repo, attempt, owner)
        for leftover in (out, out.with_suffix(".json")):
            leftover.unlink(missing_ok=True)
        return {"status": SUBMITTED, "given_back": True}
    except ValueError as refused:
        finish(repo, attempt, owner, REFUSED, {"error": str(refused)[:500]}, wall=time.monotonic() - began,
               cpu=time.process_time() - cpu)
        return {"status": REFUSED, "error": str(refused)}
    except Exception as exc:  # noqa: BLE001
        finish(repo, attempt, owner, FAILED, {"error": f"{type(exc).__name__}: {exc}"[:500]}, wall=time.monotonic() - began,
               cpu=time.process_time() - cpu)
        return {"status": FAILED, "error": f"{type(exc).__name__}: {exc}"}
    film_hash, film_bytes = blobs.commit_file(out)
    json_hash, json_bytes = blobs.commit_file(out.with_suffix(".json"))
    kept = _kept(blobs, video, {"law": law, "n": n, "start": start, "seed": seed, "film": {"artifact": film_hash}})
    more = {"film": {"artifact": film_hash, "bytes": film_bytes, **kept},
            "json": {"artifact": json_hash, "bytes": json_bytes}, "name": said["name"], "stages_made": said["stages"],
            "frames": said["frames"], "seconds": said["seconds"], "end": said["end"]}
    finish(repo, attempt, owner, DONE, more, wall=time.monotonic() - began, cpu=time.process_time() - cpu)
    return {"status": DONE, "film": film_hash, "json": json_hash}


def _longest(row: dict) -> tuple[int, int]:
    return int(row.get("moves") or 0), -int(row["seed"])


def offers(repo, law: str) -> dict:
    from graph_scale_dynamics.operations import rows
    from graph_scale_dynamics.research import film as F
    runs: dict[tuple[str, int], dict[int, dict]] = {}
    for row in rows.chain_runs(repo, law=str(law)):
        if row.get("ran") is False or row.get("start") is None:
            continue
        seeds = runs.setdefault((str(row["start"]), int(row["n"])), {})
        held = seeds.get(int(row["seed"]))
        if held is None or _longest(row) > _longest(held):
            seeds[int(row["seed"])] = row
    every = films_of(repo, law)
    by_cell: dict[tuple[str, int], list[dict]] = {}
    for film in every:
        by_cell.setdefault((str(film["start"]), int(film["n"] or 0)), []).append(film)
    room = room_bytes(repo)
    cells = []
    for (start, n), seeds in sorted(runs.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        here = by_cell.get((start, n), [])
        taken = {int(film["seed"]) for film in here if film["status"] in OPEN + (DONE,)}
        free = sorted((row for seed, row in seeds.items() if seed not in taken), key=_longest, reverse=True)
        cells.append({"start": start, "n": n, "record": free[0] if free else None,
                      "made": [{"attempt": film["attempt"], "seed": int(film["seed"]), "file": video_name(law, n, start, int(film["seed"])),
                                "video": (film.get("film") or {}).get("video")} for film in here if film["status"] == DONE],
                      "making": [{"attempt": film["attempt"], "seed": int(film["seed"]), "status": film["status"]}
                                 for film in here if film["status"] in OPEN],
                      "seeds": [{"seed": int(row["seed"]), "moves": int(row.get("moves") or 0)} for row in free]})
    jobs = sorted({str(cell["record"]["job_id"]) for cell in cells if cell["record"] is not None})
    peaks = {}
    if jobs:
        marks = ",".join("?" for _ in jobs)
        peaks = {str(row["job_id"]): int(row["b"]) for row in repo.conn.execute(
            f"SELECT job_id, MAX(COALESCE(peak_pss_bytes, peak_uss_bytes, peak_rss_bytes)) AS b FROM attempts WHERE job_id IN ({marks}) "
            "GROUP BY job_id", tuple(jobs)).fetchall() if row["b"] is not None}
    out = []
    for cell in cells:
        record, start, n = cell.pop("record"), cell["start"], cell["n"]
        status = cell["making"][0]["status"] if cell["making"] else (DONE if cell["made"] else None)
        if record is None:
            out.append(dict(cell, seed=None, stages=None, bytes=None, attempt=None, status=status,
                            refused="every seed of this start at this size has its film"))
            continue
        sweeps = int(record.get("moves") or 0) // max(1, n)
        stages = len(F.marks(sweeps)) if sweeps >= 1 else F.STAGES
        need = needed_bytes(n, int(record.get("peak_edges") or record.get("final_edges") or 0), stages,
                            peaks.get(str(record["job_id"])))
        refused = F.refusal(record, n) or (None if need <= room else refused_by_room(
            {"n": n, "bytes": need, "room_bytes": room, "fits": False,
             "largest_n": largest_fitting(room, 2.0 * int(record.get("peak_edges") or 0) / max(1, n), stages)}))
        out.append(dict(cell, seed=int(record["seed"]), stages=stages, bytes=need, refused=refused, status=status,
                        attempt=attempt_id(law, n, start, int(record["seed"]))))
    return {"contract": CONTRACT, "said": SAID, "at_once": AT_ONCE, "room_bytes": room, "video": VIDEO_FOLDER, "offers": out,
            "films": every}


def _seconds_since(stamp: str | None, now: float) -> float | None:
    from datetime import datetime, timezone
    if not stamp:
        return None
    try:
        return max(0.0, now - datetime.strptime(str(stamp), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())
    except ValueError:
        return None


def left_of(film: dict, now: float | None = None) -> dict:
    now = time.time() if now is None else float(now)
    progress, price = film.get("progress") or {}, film.get("price") or {}
    phase, done, of = str(progress.get("phase") or PHASES[0]), int(progress.get("done") or 0), int(progress.get("of") or 0)
    place = PHASES.index(phase) if phase in PHASES else 0
    spent = _seconds_since((film.get("phases") or {}).get(phase), now)
    this = None if not done or spent is None or not of else spent / done * max(0, of - done)
    rest = price.get("rest") or {}
    share = rest.get("layout_share")
    after = {"replay": rest.get("seconds"),
             "layout": None if rest.get("seconds") is None or share is None else rest["seconds"] * (1 - share),
             "frames": 0.0}[PHASES[place]]
    left = None if this is None or after is None else round(this + after, 1)
    fraction = (place + (done / of if of else 0.0)) / len(PHASES)
    elapsed = _seconds_since(film.get("started_utc"), now)
    if left is not None and elapsed is not None and elapsed + left > 0:
        fraction = elapsed / (elapsed + left)
    said = (f"{phase}: {done:,} of {of:,}" + (f", about {round(this):,} s of it left" if this is not None else "")
            + ("" if after is not None else "; the layout and the frames are not timed in this folder yet"))
    return {"phase": phase, "done": done, "of": of, "share": round(min(1.0, max(0.0, fraction)), 4), "elapsed_seconds": elapsed,
            "left_seconds": left, "said": said}


def now(repo, *, clock: float | None = None) -> dict:
    every = films_of(repo)
    making = [dict(film, left=left_of(film, clock) if film["status"] == RUNNING else None)
              for film in sorted((f for f in every if f["status"] in OPEN), key=lambda f: (f["status"] != RUNNING, f["asked_utc"] or ""))]
    newest = sorted((f for f in every if f["status"] == DONE), key=lambda f: f.get("finished_utc") or "", reverse=True)[:NEWEST]
    return {"contract": CONTRACT, "at_once": AT_ONCE, "making": making, "newest": newest,
            "said": "each film being made, with its phase, a bar and its time left; the newest films made, each a download on its "
                    "law's page and a file in this folder's video/"}


PARTS = {"film": ("film", "video/mp4"), "json": ("json", "application/json; charset=utf-8")}


def served(repo, attempt: str, part: str) -> tuple[str, str, str]:
    if part not in PARTS:
        raise ValueError(f"a film's part is {' or '.join(PARTS)}")
    film = row_of(repo, str(attempt))
    if film is None:
        raise ValueError(f"no film {attempt!r} in this folder")
    key, content_type = PARTS[part]
    held = film.get(key) or {}
    if film["status"] != DONE or not held.get("artifact"):
        raise ValueError(f"the film {attempt!r} is {film['status']}, not made")
    name = video_name(film["law"], int(film["n"]), str(film["start"]), int(film["seed"]))
    return str(held["artifact"]), content_type, name if part == "film" else name[:-4] + ".json"


def one_if_asked(repo, blobs, owner: str, *, stop_requested=lambda: False, build: int | None = None, heartbeat=None,
                 engine=None, video: Path | None = None) -> dict | None:
    row = claim(repo, owner, build=build)
    if row is None:
        return None
    return dict(make(repo, blobs, owner, row, stop_requested=stop_requested, engine=engine, heartbeat=heartbeat, video=video),
                attempt=str(row["auxiliary_attempt_id"]))


__all__ = ["AT_ONCE", "CONTRACT", "DONE", "EDGE_BYTES", "FAILED", "LAYOUT_BYTES_PER_NODE_PAIR", "OPEN", "REFUSED", "RUNNING", "SAID",
           "SHOWN", "VIDEO_FOLDER", "keep_every_film", "kept_in", "video_name", "video_of",
           "STALE_SECONDS", "SUBMITTED", "Stopped", "WORK_KIND", "ask", "attempt_id", "claim", "counted", "films_of", "finish", "give_back",
           "largest_fitting", "left_of", "made_here", "make", "needed_bytes", "NEWEST", "now", "offers", "one_if_asked", "PHASES",
           "other_seconds", "PARTS", "pressed", "price",
           "record_of", "recover", "refused_by_room", "replay_seconds", "room_bytes", "row_of", "seed_peak_bytes", "served", "shown",
           "tell"]
