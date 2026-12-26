from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-films-7"
WORK_KIND = "film"
PASSED_BY_SECONDS = 600.0
UNFIT_SECONDS = 60.0
LAYOUT_BYTES_PER_NODE_PAIR = 40
EDGE_BYTES = 16
SUBMITTED, RUNNING, DONE, REFUSED, FAILED, REMOVED, CANCELLED = "submitted", "running", "done", "refused", "failed", "removed", "cancelled"
OPEN = (SUBMITTED, RUNNING)
FIRST_ENDS = "its_run_ends_first"
DUE_SQL = f"COALESCE((metadata_json::jsonb ->> '{FIRST_ENDS}')::boolean, FALSE) IS NOT TRUE"
OWN, GAVE, LOST, LOST_AT_MOST = "own", "gave_way", "lost", 3
OWN_SQL = f"COALESCE((metadata_json::jsonb ->> '{OWN}')::boolean, FALSE)"
OWN_TURN_SECONDS, CHEAPER_BY = 600.0, 3.0
REPLAY_SQL = "COALESCE((metadata_json::jsonb #>> '{price,replay_seconds}')::double precision, 0)"
RECORD_KEPT = ("moves", "accepted_moves", "init", "final_edges", "peak_edges", "max_degree", "ended_at_cap", "certified")
STALE_SECONDS = 3600.0
TOLD_EVERY_SECONDS = 1.0
GIB = 1024 ** 3
PHASES = ("replay", "layout", "frames")
VIDEO_FOLDER = "video"
CLASS_IN_FRONT = re.compile(r"C(\d+) ")
CLASS_AT_THE_END = re.compile(r"(?:^|(?<=_))C\d+_$")
CLASS_IN_FRONT_OF = re.compile(r"(?:C\d+_)?$")
CALLED = r"_N(?P<n>\d+)_(?P<start>[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*?)_seed(?P<seed>\d+)(?:_sweep(?P<sweep>\d+))?\.mp4$"
NOT_SAVED = "nothing of this run is saved yet: a run is saved once it has computed for 20 seconds and come to the end of a stretch, and whenever it is paused or stopped"
ENDED_EARLY = "its run was ended before it had settled, so there is no end to draw to"
SAID = ("a film is a chain's seed run again by the fleet's engine, the graph read at stages spaced evenly in the logarithm of the "
        "sweeps, laid out, drawn and dropped; it is asked for one law, size, start and seed of this folder's own runs, priced from "
        "that seed's own record (its memory and its chains' seconds) and the layout's arrays (40 bytes a pair of nodes); it adds no sweep to that run, and where the run has not "
        "ended the run goes on to its end first, before any other work, and the film waits for it; refused "
        "where it would not fit the host's room or its record cannot be filmed; every free slot takes one while its memory fits beside "
        "what runs, after the seeds pressed for and before any other work, and the blind draw starts nothing while a film asked for waits; where a seed is "
        "pressed for that a worker could take now and no slot is free the newest film gives its place while it runs the seed again, goes on from the same "
        "sweep later, and gives it again only once a seed pressed for has started; a film can be cancelled; those the folder makes by itself "
        "(`operations/own_films.py`) take no more than their own share of the slots; each film's "
        "time, phase by phase, its size, its frames and the most memory its slot held are kept with the build that made it, and time "
        "the next; the film is one file, in the folder's video/ under the law's class and short id, N, the start and the seed, and the pages play and "
        "download that file: deleted there it is gone everywhere, and can be asked for again; its JSON and its last frame are in the blob store, never a graph")


class Stopped(Exception):
    pass


class Cancelled(Exception):
    pass


def attempt_id(law: str, n: int, start: str, seed: int, sweep: int | None = None) -> str:
    return f"film-{str(law)[:16]}-{start}-n{int(n)}-s{int(seed)}{'' if sweep is None else f'-w{int(sweep)}'}"


def file_of(film: dict) -> str:
    from graph_scale_dynamics.operations import law_code
    from graph_scale_dynamics.research import film as F
    drawn = CLASS_IN_FRONT.match(str(film.get("name")))
    return F.file_name(law_code.name(film["law"], drawn and drawn[1]), int(film["n"]), str(film["start"]), int(film["seed"]), film.get("sweep"))


def video_of(var) -> Path:
    return Path(var).resolve().parent / VIDEO_FOLDER


def pictured(film: Path, read: Path | None = None) -> dict:
    from graph_scale_dynamics.operations import film_thumbnails as T
    if not T.a_desktop_keeps_them():
        return {}
    try:
        if read is None:
            T.shown(film)
        else:
            T.keep(film, read, read.stat().st_mtime_ns)
    except (OSError, ValueError) as exc:
        return {"thumbnail_error": f"{type(exc).__name__}: {exc}"[:300]}
    return {}


def kept_in(video: Path, name: str, source: Path) -> dict:
    import shutil
    video.mkdir(parents=True, exist_ok=True)
    target = video / name
    part = video / f".{name}.{os.getpid()}.part"
    try:
        shutil.copyfile(source, part)
        noted = pictured(target, part)
        os.replace(part, target)
    finally:
        part.unlink(missing_ok=True)
    return noted


def _kept(blobs, video: Path | None, film: dict, made: Path) -> dict:
    name, size = file_of(film), made.stat().st_size
    noted: dict = {"video": None}
    if video is not None:
        try:
            called_as_now(Path(video), film)
            noted = dict(kept_in(Path(video), name, made), video=f"{VIDEO_FOLDER}/{name}")
            made.unlink(missing_ok=True)
        except (OSError, ValueError) as exc:
            noted = {"video": None, "video_error": f"{type(exc).__name__}: {exc}"[:300]}
    if noted["video"] is None:
        noted["artifact"] = blobs.commit_file(made)[0]
    return {"file": name, "bytes": size, **noted}


def named_for(video: Path, name: str) -> Path | None:
    found = sorted(path for path in Path(video).glob("*.mp4") if path.name.endswith(name)) if Path(video).is_dir() else []
    return next((path for path in found if path.name == name), found[0] if found else None)


def called_as_now(video: Path, film: dict) -> Path | None:
    from graph_scale_dynamics.research import film as F
    name = file_of(film)
    there = named_for(video, name)
    if there is not None or film.get("sweep") is not None:
        return there
    for tail in F.names_before(film["law"], int(film["n"]), str(film["start"]), int(film["seed"])):
        old = named_for(video, tail)
        if old is not None:
            target = old.with_name(CLASS_AT_THE_END.sub("", old.name[:-len(tail)]) + name)
            os.replace(old, target)
            return target
    return None


def covered(blobs, film: dict, held: Path | None) -> dict:
    from graph_scale_dynamics.research import film as F
    picture = Path(blobs.staging_dir(film["attempt"])) / f"{film['attempt']}.jpg"
    try:
        F.last_frame(held if held is not None else blobs.path_of(str(film["film"]["artifact"])), picture)
        digest, size = blobs.commit_file(picture)
        if held is not None and not F.has_cover(held):
            F.cover(held)
    except (OSError, ValueError) as exc:
        return {"cover": {"error": f"{type(exc).__name__}: {exc}"[:300]}}
    finally:
        picture.unlink(missing_ok=True)
    return {"cover": {"artifact": digest, "bytes": size}}


def moved_out(blobs, video: Path, film: dict) -> dict:
    name = file_of(film)
    try:
        source = blobs.path_of(str(film["film"]["artifact"]))
        if not Path(source).is_file():
            return {"file": name, "video": None, "video_error": "the film is not in the blob store"}
        return {"file": name, "video": f"{VIDEO_FOLDER}/{name}", **kept_in(Path(video), name, Path(source))}
    except (OSError, ValueError) as exc:
        return {"file": name, "video": None, "video_error": f"{type(exc).__name__}: {exc}"[:300]}


def told_by_name(name: str, law: str) -> dict | None:
    from graph_scale_dynamics.operations import law_code
    from graph_scale_dynamics.research import film as F
    found = re.search(re.escape(law_code.short(law)) + CALLED, str(name))
    if found is None:
        return None
    starts = {said: start for start, said in (*F.SHOWN.items(), *F.CALLED_BEFORE.items())}
    return {"n": int(found["n"]), "start": starts.get(found["start"], found["start"]), "seed": int(found["seed"]),
            "sweep": None if found["sweep"] is None else int(found["sweep"])}


def in_video(video: Path, law: str) -> list[dict]:
    out = []
    for path in sorted(Path(video).iterdir()):
        told = None if path.name.startswith(".") else told_by_name(path.name, law)
        if told is None:
            continue
        try:
            size = path.stat()
        except OSError:
            continue
        out.append({"file": path.name, **told, "bytes": size.st_size, "at": size.st_mtime_ns})
    return out


def _cell(one: dict) -> tuple:
    return int(one["n"] or 0), str(one["start"]), int(one["seed"] or 0), one.get("sweep")


def shelf(films: list[dict], files: list[dict] | None) -> list[dict]:
    made = {_cell(film): film for film in films if film["status"] == DONE and film.get("film")}
    out = []
    for file in files or []:
        film = made.get(_cell(file)) or {}
        out.append({**{key: file[key] for key in ("file", "n", "start", "seed", "sweep", "bytes")}, "attempt": film.get("attempt"),
                    "cover": bool((film.get("cover") or {}).get("artifact")), "end_said": film.get("end_said")})
    there = {_cell(one) for one in out}
    for cell, film in made.items():
        if cell not in there and (files is None or film["film"].get("artifact")):
            out.append({"file": None, "n": cell[0], "start": cell[1], "seed": cell[2], "sweep": cell[3], "bytes": film["film"].get("bytes"),
                        "attempt": film["attempt"], "cover": bool((film.get("cover") or {}).get("artifact")), "end_said": film.get("end_said")})
    return sorted(out, key=lambda one: (one["n"], one["start"], one["seed"], one["sweep"] is not None, one["sweep"] or 0, one["file"] or ""))


def with_its_files(found: dict, law: str, video: Path | None) -> dict:
    kept = shelf(found["films"], None if video is None or not Path(video).is_dir() else in_video(video, law))
    whole = {_cell(one) for one in kept if one["sweep"] is None}
    seeds = [dict(seed, made=_cell(seed) in whole) for seed in found["seeds"]]
    return dict(found, kept=kept, seeds=seeds, owed=sum(1 for seed in seeds if is_owed(seed)))


def digest_of(video: Path | None, law: str) -> str:
    import hashlib
    if video is None or not Path(video).is_dir():
        return "none"
    return hashlib.sha256(json.dumps([(one["file"], one["bytes"], one["at"]) for one in in_video(video, law)]).encode("utf-8")).hexdigest()[:12]


def is_owed(seed: dict) -> bool:
    return not seed["made"] and seed["status"] is None and not seed["refused"] and not seed["failed"]


def standing(video: Path, film: dict) -> Path | None:
    noted = (film.get("film") or {}).get("video")
    held = Path(video) / Path(noted).name if noted else None
    return called_as_now(video, film) or (held if held is not None and held.is_file() else None)


def removed(repo, video: Path, blobs=None) -> list[str]:
    if not Path(video).is_dir():
        return []
    gone = []
    for film in films_of(repo, so_far=True):
        if film["status"] != DONE or not (film.get("film") or {}).get("video") or standing(video, film) is not None:
            continue
        changed = repo.conn.execute(
            "UPDATE auxiliary_attempts SET status=?, metadata_json=(COALESCE(metadata_json,'{}')::jsonb - 'film' - 'json' - 'cover')::text "
            "WHERE auxiliary_attempt_id=? AND status=?", (REMOVED, film["attempt"], DONE))
        if not getattr(changed, "rowcount", 1):
            continue
        gone.append(str(film["film"]["video"]))
        for part in ("film", "json", "cover"):
            _let_go(blobs, (film.get(part) or {}).get("artifact"))
    return gone


def _let_go(blobs, digest) -> None:
    if blobs is None or not digest:
        return
    try:
        blobs.delete(str(digest))
    except (OSError, ValueError):
        return


def keep_every_film_once(repo, blobs, video: Path) -> list[str]:
    import fcntl
    Path(blobs.staging_root).mkdir(parents=True, exist_ok=True)
    with open(Path(blobs.staging_root) / "films_kept.lock", "w") as held:
        try:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return []
        return keep_every_film(repo, blobs, video)


def keep_every_film(repo, blobs, video: Path) -> list[str]:
    removed(repo, video, blobs)
    written = []
    for film in films_of(repo, so_far=True):
        if film["status"] != DONE or not film.get("film"):
            continue
        name, artifact, before = file_of(film), film["film"].get("artifact"), film["film"].get("video")
        there = standing(video, film)
        if there is not None and not there.name.endswith(name):
            os.replace(there, Path(video) / name)
            there = Path(video) / name
        if there is None and not artifact:
            continue
        found = {"file": name, "video": f"{VIDEO_FOLDER}/{there.name}"} if there is not None else moved_out(blobs, video, film)
        held = named_for(video, name)
        more = {} if film.get("cover") else covered(blobs, film, held)
        found.update(pictured(held) if held is not None else {})
        kept = {key: value for key, value in film["film"].items() if key not in ("thumbnail_error", "video_error")}
        spare = artifact if held is not None else None
        if found["video"] == before and not more and not spare and found.get("thumbnail_error") == film["film"].get("thumbnail_error"):
            continue
        if spare:
            kept.pop("artifact")
        meta = json.loads(repo.conn.execute("SELECT metadata_json FROM auxiliary_attempts WHERE auxiliary_attempt_id=?",
                                            (film["attempt"],)).fetchone()["metadata_json"] or "{}")
        meta["film"] = dict(kept, **found)
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=? WHERE auxiliary_attempt_id=? AND status=?",
                          (json.dumps(dict(meta, **more), sort_keys=True), film["attempt"], DONE))
        _let_go(blobs, spare)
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
    chosen = max(found, key=lambda row: (int(row.get("moves") or 0), -int(row["seed"])))
    return dict(chosen, certified=(str(start), int(n), int(chosen["seed"])) not in unsettled(repo, law))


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
    return [film for film in films_of(repo, so_far=True) if film["status"] == DONE and film.get("seconds")]


def _median(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[len(ordered) // 2]


def costs(made: list[dict]) -> dict | None:
    if not made:
        return None
    newest = max(int(film.get("build") or 0) for film in made)
    by_n: dict[int, list[dict]] = {}
    for film in made:
        if int(film.get("build") or 0) == newest:
            by_n.setdefault(int(film["n"]), []).append(film)

    def middle(found: list[dict], total, of) -> float:
        return _median([float(total(film)) / max(1, int(film.get(of) or 1)) for film in found])

    return {"build": newest, "sizes": {n: {
        "films": len(found),
        "layout": middle(found, lambda film: film["seconds"].get("layout") or 0.0, "stages"),
        "frames": middle(found, lambda film: film["seconds"].get("frames") or 0.0, "frames"),
        "bytes": middle(found, lambda film: (film.get("film") or {}).get("bytes") or 0, "frames"),
        "seconds": _median([float(sum(film["seconds"].values())) for film in found])} for n, found in sorted(by_n.items())}}


def _at(sizes: dict[int, dict], n: int, key: str, power: float) -> float:
    if n in sizes:
        return float(sizes[n][key])
    near = min(sizes, key=lambda size: (abs(size - n), -size))
    others = [size for size in sizes if size != near and sizes[size][key] > 0]
    if others and sizes[near][key] > 0:
        import math
        other = min(others, key=lambda size: abs(size - near))
        grown = math.log(sizes[near][key] / sizes[other][key]) / math.log(near / other)
        power = min(LAYOUT_GROWS_AS, max(0.0, grown))
    return float(sizes[near][key]) * (n / near) ** power


LAYOUT_GROWS_AS = 3.0


def expected(found: dict | None, n: int, stages: int, replay: float) -> dict | None:
    if not found:
        return None
    from graph_scale_dynamics.research import film as F
    sizes, frames = found["sizes"], F.frames_of(int(stages))
    layout = _at(sizes, int(n), "layout", LAYOUT_GROWS_AS) * F.drawn_of(stages)
    drawn = _at(sizes, int(n), "frames", 1.0) * frames
    return {"replay": round(float(replay), 1), "layout": round(layout, 1), "frames": round(drawn, 1),
            "total": round(float(replay) + layout + drawn, 1), "bytes": int(_at(sizes, int(n), "bytes", 0.0) * frames),
            "timed_by": {"build": found["build"], "films": sum(size["films"] for size in sizes.values()),
                         "measured": int(n) in sizes}}


def replay_seconds(repo, record: dict) -> float:
    kept = repo.conn.execute("SELECT chains_json FROM seed_chains WHERE job_id=? LIMIT 1", (str(record["job_id"]),)).fetchone()
    chains = json.loads(kept["chains_json"]) if kept is not None else []
    whole = next((chain.get("whole_seconds") for chain in chains if str(chain.get("start")) == str(record.get("start"))), None)
    return round(float(whole or record.get("seconds") or 0.0), 3)


def price(repo, record: dict, *, stages: int | None = None) -> dict:
    from graph_scale_dynamics.research import film as F
    stages = int(stages or F.STAGES)
    n = int(record["n"])
    sweeps = int(record.get("moves") or 0) // max(1, n)
    made = len(F.marks(sweeps, stages)) if sweeps >= 1 else stages
    seed_bytes = seed_peak_bytes(repo, str(record["job_id"]))
    need = needed_bytes(n, int(record.get("peak_edges") or record.get("final_edges") or 0), F.drawn_of(made), seed_bytes)
    room = room_bytes(repo)
    peak = int(record.get("peak_edges") or record.get("final_edges") or 0)
    return {"n": n, "stages": made, "bytes": need, "seed_bytes": seed_bytes, "room_bytes": room, "fits": need <= room,
            "largest_n": largest_fitting(room, 2.0 * peak / max(1, n), F.drawn_of(made)),
            "replay_seconds": replay_seconds(repo, record)}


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
    film = dict(meta["film"], file=file_of(dict(meta, law=row.get("candidate_id")))) if meta.get("film") else None
    return {"attempt": str(row["auxiliary_attempt_id"]), "status": str(row["status"]), "law": str(row.get("candidate_id")),
            "campaign": str(row["campaign_id"]), "n": meta.get("n"), "start": meta.get("start"), "seed": meta.get("seed"), "sweep": meta.get("sweep"),
            "name": meta.get("name"), "asked_utc": row.get("submitted_utc"), "started_utc": row.get("started_utc"),
            "finished_utc": row.get("finished_utc"), "worker": row.get("worker"), "price": meta.get("price"),
            "progress": meta.get("progress"), "film": film, "json": meta.get("json"), "cover": meta.get("cover"),
            "stages": meta.get("stages_made"), "frames": meta.get("frames"), "seconds": meta.get("seconds"),
            "phases": meta.get("phases"), FIRST_ENDS: bool(meta.get(FIRST_ENDS)), OWN: bool(meta.get(OWN)), GAVE: meta.get(GAVE), "build": row.get("build_number"), "peak_bytes": meta.get("peak_bytes"),
            "child_pid": row.get("child_pid"),
            "end": meta.get("end"), "ends": meta.get("ends"), "end_said": meta.get("end_said"), "error": meta.get("error"), "wall_seconds": row.get("wall_seconds")}


def films_of(repo, law: str | None = None, *, so_far: bool = False) -> list[dict]:
    where, values = ("work_kind=?", (WORK_KIND,)) if law is None else ("work_kind=? AND candidate_id=?", (WORK_KIND, str(law)))
    where += "" if so_far else " AND (metadata_json::jsonb ->> 'sweep') IS NULL"
    return [shown(dict(row)) for row in repo.conn.execute(
        f"SELECT * FROM auxiliary_attempts WHERE {where} ORDER BY submitted_utc DESC, auxiliary_attempt_id", values).fetchall()]


def drawn_as_now(film: dict) -> bool:
    from graph_scale_dynamics.research import film as F
    return film["status"] != DONE or (film.get("film") or {}).get("drawn_as") == F.CONTRACT


def of_laws(repo, laws) -> list[dict]:
    wanted = {str(law) for law in laws}
    return [{"attempt": film["attempt"], "law": film["law"], "start": film["start"], "n": film["n"], "seed": film["seed"],
             "cover": bool((film.get("cover") or {}).get("artifact")), "stands": film["end"]}
            for film in films_of(repo) if film["law"] in wanted and film["status"] == DONE]


def ask(repo, *, law: str, n: int, start: str, seed: int | None = None, stages: int | None = None, own: bool = False) -> dict:
    record = record_of(repo, law, n, start, seed)
    job = None if record is not None or seed is None else under_way(repo, law).get((int(n), str(start), int(seed)))
    if record is None and job is None:
        return {"refused": f"no run of this law from the {start} start at N={int(n):,}"
                           + (f" on seed {int(seed)}" if seed is not None else "") + " in this folder"}
    return order(repo, law=law, n=n, start=start, seed=int(record["seed"]) if record is not None else int(seed), record=record, job=job, stages=stages, own=own)


def priced_ahead(repo, n: int, stages: int | None = None) -> dict:
    from graph_scale_dynamics.research import film as F
    stages, room = int(stages or F.STAGES), room_bytes(repo)
    need = needed_bytes(int(n), 0, F.drawn_of(stages), None)
    return {"n": int(n), "stages": stages, "bytes": need, "seed_bytes": None, "room_bytes": room, "fits": need <= room, "largest_n": largest_fitting(room, 0.0, F.drawn_of(stages)), "replay_seconds": 0.0}


def order(repo, *, law: str, n: int, start: str, seed: int, record: dict | None, job: str | None = None, stages: int | None = None, own: bool = False, name: str | None = None) -> dict:
    from graph_scale_dynamics.operations import law_code, names, to_the_end
    from graph_scale_dynamics.research import film as F
    said = None if record is None else F.refusal(record, int(n))
    if said:
        return {"refused": said}
    found = priced_ahead(repo, n, stages) if record is None else price(repo, record, stages=stages)
    said = refused_by_room(found)
    if said:
        return {"refused": said, "price": found}
    attempt = attempt_id(law, n, start, seed)
    before = row_of(repo, attempt)
    if before is not None and before["status"] in OPEN + (DONE,) and drawn_as_now(before):
        if before["status"] == SUBMITTED and before[OWN] and not own:
            repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=(metadata_json::jsonb - ?)::text WHERE auxiliary_attempt_id=? AND status=?", (OWN, attempt, SUBMITTED))
            return {"asked": True, "attempt": attempt, "status": SUBMITTED, "price": before.get("price")}
        return {"asked": False, "attempt": attempt, "status": before["status"], "price": before.get("price")}
    waits = record is None or not record["certified"]
    meta = {"contract": CONTRACT, "law": str(law), "n": int(n), "start": str(start), "seed": int(seed),
            "name": name or law_code.name(str(law), names.law_numbers(repo).get(str(law))), "stages": int(stages or F.STAGES),
            "job_id": str(record["job_id"]) if record is not None else str(job), "price": found,
            "record": None if record is None else {key: record.get(key) for key in RECORD_KEPT}}
    if own:
        meta[OWN] = True
    if waits:
        meta[FIRST_ENDS] = True
    campaign = str(record["campaign_id"]) if record is not None else str(repo.conn.execute("SELECT campaign_id FROM jobs WHERE job_id=?", (str(job),)).fetchone()["campaign_id"])
    if not _put(repo, attempt, campaign, law, meta):
        return {"asked": False, "attempt": attempt, "status": SUBMITTED, "price": found}
    if waits and record is not None:
        to_the_end.finish(repo, law=str(law), n=int(n), start=str(start), seed=int(seed))
    return {"asked": True, "attempt": attempt, "status": SUBMITTED, "price": found, **({FIRST_ENDS: True} if waits else {})}


def _put(repo, attempt: str, campaign: str, law: str, meta: dict) -> bool:
    put = repo.conn.execute(
        "INSERT INTO auxiliary_attempts(auxiliary_attempt_id,campaign_id,candidate_id,work_kind,status,submitted_utc,metadata_json) "
        "VALUES(?,?,?,?,?,?,?) ON CONFLICT(auxiliary_attempt_id) DO UPDATE SET status=excluded.status,"
        "submitted_utc=excluded.submitted_utc,metadata_json=excluded.metadata_json,worker=NULL,child_pid=NULL,"
        "started_utc=NULL,finished_utc=NULL,wall_seconds=NULL,process_cpu_seconds=NULL WHERE auxiliary_attempts.status NOT IN (?,?)",
        (attempt, campaign, str(law), WORK_KIND, SUBMITTED, utc_now(), json.dumps(meta, sort_keys=True), *OPEN))
    return bool(getattr(put, "rowcount", 1))


def ask_so_far(repo, job_id: str, *, saved: dict | None, video: Path | None = None, stages: int | None = None) -> dict:
    from graph_scale_dynamics.operations import law_code, names
    from graph_scale_dynamics.research import film as F
    run = repo.conn.execute("SELECT job_id,campaign_id,candidate_id,n,start,seed FROM jobs WHERE job_id=? AND kind='simulate'", (str(job_id or ""),)).fetchone()
    if run is None:
        return {"refused": f"no run {str(job_id or '')!r} in this folder"}
    if saved is None:
        return {"refused": NOT_SAVED}
    law, n, start, seed = str(run["candidate_id"]), int(run["n"]), str(run["start"]), int(run["seed"])
    if saved["moves"] < n:
        return {"refused": F.TOO_SHORT}
    sweep = saved["moves"] // n
    stages = int(stages or F.STAGES)
    room, need = room_bytes(repo), needed_bytes(n, int(saved["peak_edges"]), F.drawn_of(len(F.marks(sweep, stages))), seed_peak_bytes(repo, run["job_id"]))
    price = {"n": n, "stages": len(F.marks(sweep, stages)), "bytes": need, "seed_bytes": None, "room_bytes": room, "fits": need <= room,
             "largest_n": largest_fitting(room, 2.0 * int(saved["peak_edges"]) / max(1, n), F.drawn_of(stages)), "replay_seconds": round(float(saved["seconds"]), 3)}
    said = refused_by_room(price)
    if said:
        return {"refused": said, "price": price}
    attempt = attempt_id(law, n, start, seed, sweep)
    before = row_of(repo, attempt)
    if before is not None and before["status"] in OPEN + (DONE,) or any(_cell(one) == (n, start, seed, sweep) for one in (in_video(video, law) if video is not None and Path(video).is_dir() else [])):
        return {"asked": False, "attempt": attempt, "sweep": sweep, "status": before["status"] if before is not None else DONE, "price": price}
    meta = {"contract": CONTRACT, "law": law, "n": n, "start": start, "seed": seed, "sweep": sweep, "name": law_code.name(law, names.law_numbers(repo).get(law)), "stages": stages, "job_id": str(run["job_id"]),
            "price": price, "record": {"init": saved["init"], "moves": saved["moves"]}, "so_far": {"moves": saved["moves"], "graph": saved["graph"], "saved_utc": saved["at"]}}
    return {"asked": _put(repo, attempt, str(run["campaign_id"]), law, meta), "attempt": attempt, "sweep": sweep, "status": SUBMITTED, "price": price}


def under_way(repo, law: str) -> dict[tuple[int, str, int], str]:
    return {(int(row["n"]), str(row["start"]), int(row["seed"])): str(row["job_id"]) for row in repo.conn.execute(
        "SELECT job_id, n, start, seed FROM jobs WHERE candidate_id=? AND kind='simulate' AND (status='leased' OR (status='queued' AND lease_generation>0)) "
        "AND (spec_json::jsonb #> '{execution,central}') IS NULL ORDER BY status DESC, updated_utc, job_id", (str(law),)).fetchall()}


def its_run_is_gone(repo, law: str, n: int, start: str, seed: int) -> bool:
    row = repo.conn.execute("SELECT status FROM jobs WHERE candidate_id=? AND n=? AND start=? AND seed=? AND kind='simulate' "
                            "ORDER BY (status IN ('queued','leased')) DESC, updated_utc DESC, job_id LIMIT 1", (str(law), int(n), str(start), int(seed))).fetchone()
    return row is not None and str(row["status"]) in ("cancelled", "failed")


def unsettled(repo, law: str) -> set[tuple[str, int, int]]:
    from graph_scale_dynamics.operations import to_the_end
    return {(str(row["start"]), int(row["n"]), int(row["seed"])) for row in repo.conn.execute(
        "SELECT start, n, seed FROM seed_chains WHERE candidate_id=? GROUP BY start, n, seed HAVING BOOL_OR(chains_json LIKE ?) AND NOT BOOL_OR(chains_json LIKE ?) "
        "AND NOT BOOL_OR(chains_json LIKE ?)", (str(law), '%"certified":false%', to_the_end.AT_REST, to_the_end.AT_THE_CAP)).fetchall()}


def _noted(repo, attempt: str, more: dict, status: str = SUBMITTED) -> None:
    ended = {} if status == SUBMITTED else {"finished_utc": utc_now()}
    repo.conn.execute(f"UPDATE auxiliary_attempts SET status=?{''.join(f',{key}=?' for key in ended)},metadata_json=(COALESCE(metadata_json,'{{}}')::jsonb || ?::jsonb)::text WHERE auxiliary_attempt_id=? AND status=?",
                      (status, *ended.values(), json.dumps(more, sort_keys=True), str(attempt), SUBMITTED))


def due(repo) -> list[str]:
    from graph_scale_dynamics.operations import to_the_end
    ready = []
    if getattr(repo, "conn", None) is None:
        return ready
    for row in repo.conn.execute(f"SELECT auxiliary_attempt_id, candidate_id, metadata_json FROM auxiliary_attempts WHERE work_kind=? AND status=? AND NOT ({DUE_SQL}) "
                                 "ORDER BY submitted_utc, auxiliary_attempt_id", (WORK_KIND, SUBMITTED)).fetchall():
        attempt, law, meta = str(row["auxiliary_attempt_id"]), str(row["candidate_id"]), json.loads(row["metadata_json"])
        run = {"n": int(meta["n"]), "start": str(meta["start"]), "seed": int(meta["seed"])}
        record = record_of(repo, law, run["n"], run["start"], run["seed"])
        if record is None or not record["certified"]:
            if its_run_is_gone(repo, law, **run):
                _noted(repo, attempt, {"error": ENDED_EARLY}, REFUSED)
            elif record is not None and meta.get("record") is None:
                _noted(repo, attempt, {"record": {key: record.get(key) for key in RECORD_KEPT}})
                to_the_end.finish(repo, law=law, **run)
            continue
        found = price(repo, record, stages=meta.get("stages"))
        refused = refused_by_room(found)
        if refused:
            _noted(repo, attempt, {"error": refused}, REFUSED)
            continue
        _noted(repo, attempt, {"record": {key: record.get(key) for key in RECORD_KEPT}, "job_id": str(record["job_id"]), "price": found, FIRST_ENDS: False})
        ready.append(attempt)
    return ready


def one_for_each(seeds: list[dict]) -> list[dict]:
    first, there = {}, {(int(seed["n"]), str(seed["start"])) for seed in seeds if seed.get("made") or seed.get("status")}
    for seed in sorted(filter(is_owed, seeds), key=lambda seed: (seed["job"] is not None, int(seed["seed"]))):
        first.setdefault((int(seed["n"]), str(seed["start"])), seed)
    return [seed for where, seed in first.items() if where not in there]


def of_every_seed(repo, law: str, n: int | None = None, *, each: bool = False, video: Path | None = None, blobs=None) -> dict:
    from graph_scale_dynamics.operations import law_code, names
    law = str(law or "")
    if video is not None:
        removed(repo, video, blobs)
    records = longest_runs(repo, law)
    if not records and not under_way(repo, law):
        raise ValueError("no run of this law to make a video of yet")
    seeds = [seed for seed in with_its_files(offers(repo, law, records=records), law, video)["seeds"] if n is None or int(seed["n"]) == int(n)]
    owed = one_for_each(seeds) if each else [seed for seed in seeds if is_owed(seed)]
    name = law_code.name(law, names.law_numbers(repo).get(law))
    found = [order(repo, law=law, n=seed["n"], start=seed["start"], seed=seed["seed"], record=records.get(_cell(seed)[:3]), job=seed["job"], name=name) for seed in owed]
    asked, refused = sum(1 for one in found if one.get("asked")), [one["refused"] for one in found if one.get("refused")]
    where = "" if n is None else f" at N={int(n):,}"
    return {"asked": asked, "refused": refused, "status": SUBMITTED if asked else None,
            "said": (f"{asked} video{'' if asked == 1 else 's'} asked for{where}" if asked else f"every {'start' if each else 'seed'}{where} has {'a' if each else 'its'} video or one on its way: nothing is asked for")
                    + (f"; {len(refused)} refused: {refused[0]}" if refused else "")}


def cancel(repo, *, attempt: str | None = None, law: str | None = None, n: int | None = None) -> int:
    which, values = ("auxiliary_attempt_id=?", (str(attempt),)) if attempt else ("candidate_id=?", (str(law or ""),)) if n is None else (
        "candidate_id=? AND (metadata_json::jsonb ->> 'n')::bigint=?", (str(law or ""), int(n)))
    changed = repo.conn.execute(
        f"UPDATE auxiliary_attempts SET status=?,finished_utc=?,worker=NULL,child_pid=NULL,metadata_json=(COALESCE(metadata_json,'{{}}')::jsonb - 'progress')::text "
        f"WHERE work_kind=? AND status IN (?,?) AND {which}", (CANCELLED, utc_now(), WORK_KIND, *OPEN, *values))
    return int(getattr(changed, "rowcount", 0) or 0)


def pressed(repo, body: dict, *, video: Path | None = None, blobs=None) -> dict:
    if body.get("cancel") is not None:
        gone = cancel(repo, law=body.get("law"), n=body.get("n")) if body["cancel"] is True else cancel(repo, attempt=str(body["cancel"]))
        if not gone:
            raise ValueError("no such video is on its way: it is made already, or was cancelled")
        return {"cancelled": gone, "said": f"{gone} video{'' if gone == 1 else 's'} cancelled"}
    if body.get("every_seed") is True:
        return of_every_seed(repo, body.get("law"), body.get("n"), each=body.get("each") is True, video=video, blobs=blobs)
    seed = body.get("seed")
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise ValueError("seed is a whole number")
    if video is not None:
        removed(repo, video, blobs)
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


def _being_made(repo) -> list[dict]:
    conn = getattr(repo, "conn", None)
    return [] if conn is None else [dict(row) for row in conn.execute("SELECT auxiliary_attempt_id,worker,child_pid,started_utc,metadata_json FROM auxiliary_attempts WHERE work_kind=? AND status=?", (WORK_KIND, RUNNING)).fetchall()]


def _is_lost(row: dict, alive) -> bool:
    quiet = _age((json.loads(row["metadata_json"] or "{}").get("progress") or {}).get("at") or row["started_utc"])
    return not alive(row["child_pid"]) or (quiet is not None and quiet >= STALE_SECONDS)


def left_behind(repo, *, alive=_alive) -> bool:
    return any(_is_lost(row, alive) for row in _being_made(repo))


def recover(repo, *, alive=_alive) -> list[str]:
    given = []
    for row in _being_made(repo):
        if not _is_lost(row, alive):
            continue
        meta = json.loads(row["metadata_json"] or "{}")
        progress, before = meta.get("progress") or {}, meta.get(LOST) or {}
        phase = str(progress.get("phase") or PHASES[0])
        got = [PHASES.index(phase) if phase in PHASES else 0, int(progress.get("done") or 0)]
        lost = {"times": 1 if before.get("got") is None or got > before["got"] else int(before["times"]) + 1, "got": got}
        for_good = {"error": f"its program ended {lost['times']} times without a word at the same place, {phase}"} if lost["times"] >= LOST_AT_MOST else {}
        changed = repo.conn.execute(
            "UPDATE auxiliary_attempts SET status=?,worker=NULL,child_pid=NULL,started_utc=NULL,metadata_json=(COALESCE(metadata_json,'{}')::jsonb || ?::jsonb)::text "
            "WHERE auxiliary_attempt_id=? AND status=? AND worker IS NOT DISTINCT FROM ?",
            (FAILED if for_good else SUBMITTED, json.dumps({LOST: lost, "progress": None, **for_good}), row["auxiliary_attempt_id"], RUNNING, row["worker"]))
        if getattr(changed, "rowcount", 1):
            given.append(str(row["auxiliary_attempt_id"]))
    return given


def resident_bytes(pid) -> int:
    import psutil
    try:
        return int(psutil.Process(int(pid)).memory_info().rss) if pid else 0
    except (psutil.Error, ValueError):
        return 0


def leases(conn) -> list[dict]:
    return [{"kind": WORK_KIND, "id": str(row["auxiliary_attempt_id"]), "n": 0, "reserved_bytes": int(row["bytes"] or 0),
             "observed_bytes": None, "current_bytes": resident_bytes(row["child_pid"]), "started_utc": row["started_utc"]}
            for row in conn.execute(
                "SELECT auxiliary_attempt_id, child_pid, started_utc, (metadata_json::jsonb #>> '{price,bytes}')::bigint AS bytes "
                "FROM auxiliary_attempts WHERE work_kind=? AND status=?", (WORK_KIND, RUNNING)).fetchall()]


def free_bytes(repo) -> tuple[int, bool]:
    from graph_scale_dynamics.scheduling import memory
    found = memory.admission_headroom(repo.conn, quantiles=memory.admission_quantiles(repo.conn))
    return int(found["headroom_bytes"]), int(found["leases"]) > 0


def next_that_fits(waiting: list[dict], free: int, more_to_come: bool, now: float | None = None) -> str | None:
    for film in waiting:
        if int(film["bytes"] or 0) <= int(free):
            return str(film["attempt"])
        waited = _seconds_since(film.get("asked_utc"), time.time() if now is None else float(now))
        if more_to_come and waited is not None and waited >= PASSED_BY_SECONDS:
            return None
    return None


def waiting(repo) -> bool:
    conn = getattr(repo, "conn", None)
    return conn is not None and conn.execute(f"SELECT 1 FROM auxiliary_attempts WHERE work_kind=? AND status=? AND {DUE_SQL} AND NOT {OWN_SQL} LIMIT 1",
                                             (WORK_KIND, SUBMITTED)).fetchone() is not None


def own_may_start(repo) -> bool:
    from graph_scale_dynamics.operations import own_films
    conn = getattr(repo, "conn", None)
    if conn is None:
        return False
    row = conn.execute(f"SELECT COUNT(*) FILTER (WHERE status=? AND {DUE_SQL}) AS waits, COUNT(*) FILTER (WHERE status=?) AS runs FROM auxiliary_attempts "
                       f"WHERE work_kind=? AND status IN (?,?) AND {OWN_SQL}", (SUBMITTED, RUNNING, WORK_KIND, *OPEN)).fetchone()
    return int(row["waits"] or 0) > 0 and int(row["runs"] or 0) < own_films.at_once(repo)


def _set_aside(repo, queue: list[dict], free: int) -> None:
    for film in queue:
        if int(film["bytes"] or 0) > int(free) and (_seconds_since(film["asked_utc"], time.time()) or 0.0) >= UNFIT_SECONDS:
            repo.conn.execute(
                "UPDATE auxiliary_attempts SET status=?, finished_utc=?, metadata_json=(COALESCE(metadata_json,'{}')::jsonb || ?::jsonb)::text "
                "WHERE auxiliary_attempt_id=? AND status=?",
                (REFUSED, utc_now(), json.dumps({"error": f"the film needs {_gib(int(film['bytes']))} and the host has {_gib(max(0, int(free)))} "
                                                          "free with no seed and no other film running"}), film["attempt"], SUBMITTED))


def claim(repo, owner: str, *, build: int | None = None, alive=_alive, free=free_bytes) -> dict | None:
    from graph_scale_dynamics.scheduling.memory import MEMORY_CLAIM_LOCK
    if not waiting(repo) and not own_may_start(repo) and not left_behind(repo, alive=alive):
        return None
    repo.acquire_blocking_lock(MEMORY_CLAIM_LOCK)
    try:
        recover(repo, alive=alive)
        own = own_may_start(repo)
        queue = [{"attempt": row["auxiliary_attempt_id"], "asked_utc": row["submitted_utc"], "bytes": row["bytes"]}
                 for row in repo.conn.execute(
                       "SELECT auxiliary_attempt_id, submitted_utc, (metadata_json::jsonb #>> '{price,bytes}')::bigint AS bytes "
                       f"FROM auxiliary_attempts WHERE work_kind=? AND status=? AND {DUE_SQL}{'' if own else f' AND NOT {OWN_SQL}'} ORDER BY {OWN_SQL}, CASE WHEN {OWN_SQL} THEN {REPLAY_SQL} ELSE 0 END, submitted_utc, auxiliary_attempt_id",
                       (WORK_KIND, SUBMITTED)).fetchall()]
        room, more_to_come = free(repo)
        chosen = next_that_fits(queue, room, more_to_come)
        if chosen is None and not more_to_come:
            _set_aside(repo, queue, room)
        row = None if chosen is None else repo.conn.execute(
            "UPDATE auxiliary_attempts SET status=?,worker=?,child_pid=?,started_utc=?,build_number=? "
            "WHERE auxiliary_attempt_id=? AND status=? RETURNING *",
            (RUNNING, str(owner), os.getpid(), utc_now(), build, chosen, SUBMITTED)).fetchone()
    finally:
        repo.release_service_lock(MEMORY_CLAIM_LOCK)
    return None if row is None else dict(row)


def _merged(repo, attempt: str, owner: str, more: dict, **columns) -> bool:
    sets = "".join(f",{key}=?" for key in columns)
    changed = repo.conn.execute(
        f"UPDATE auxiliary_attempts SET metadata_json=(COALESCE(metadata_json,'{{}}')::jsonb || ?::jsonb)::text{sets} "
        "WHERE auxiliary_attempt_id=? AND worker=?",
        (json.dumps(more, sort_keys=True), *columns.values(), str(attempt), str(owner)))
    return bool(getattr(changed, "rowcount", 1))


def tell(repo, attempt: str, owner: str, phase: str, done: int, of: int, *, phases: dict | None = None, since: int = 0) -> bool:
    more = {"progress": {"phase": str(phase), "done": int(done), "of": int(of), "at": utc_now(), **({"since": int(since)} if since else {})}}
    if phases is not None:
        more["phases"] = dict(phases)
    return _merged(repo, attempt, owner, more)


def pressed_since(repo, since: str) -> bool:
    from graph_scale_dynamics.scheduling import pressed
    return repo.conn.execute("SELECT 1 FROM attempts a JOIN jobs j ON j.job_id=a.job_id WHERE j.kind='simulate' AND a.started_utc>=? "
                             f"AND {pressed.PRESSED_SQL.replace('requested_by', 'j.requested_by')} LIMIT 1", (str(since),)).fetchone() is not None


def gives_way(repo, attempt: str) -> bool:
    from graph_scale_dynamics.scheduling import pressed
    asked = len(pressed.waiting(repo, older_than=pressed.WAIT_SECONDS))
    if not asked:
        return False
    before = (row_of(repo, attempt) or {}).get(GAVE)
    if before and not pressed_since(repo, before["utc"]):
        return False
    films = [str(row["auxiliary_attempt_id"]) for row in repo.conn.execute(
        "SELECT auxiliary_attempt_id FROM auxiliary_attempts WHERE work_kind=? AND status=? ORDER BY started_utc DESC, "
        "auxiliary_attempt_id DESC", (WORK_KIND, RUNNING)).fetchall()]
    probes = int(repo.conn.execute("SELECT COUNT(*) AS c FROM analysis_queue WHERE status='leased'").fetchone()["c"])
    free = max(0, slots(repo) - len(pressed.running(repo)) - probes - len(films))
    return str(attempt) in films[:max(0, asked - free)]


def shorter_waits(repo, price: dict | None) -> bool:
    return repo.conn.execute(f"SELECT 1 FROM auxiliary_attempts WHERE work_kind=? AND status=? AND {DUE_SQL} AND {OWN_SQL} AND {REPLAY_SQL}*?<=? LIMIT 1",
                             (WORK_KIND, SUBMITTED, CHEAPER_BY, float((price or {}).get("replay_seconds") or 0.0))).fetchone() is not None


def give_back(repo, attempt: str, owner: str, *, way: bool = False) -> bool:
    before = ((row_of(repo, attempt) or {}).get(GAVE) or {}) if way else {}
    more = {GAVE: {"times": int(before.get("times") or 0) + 1, "utc": utc_now()}} if way else {}
    changed = repo.conn.execute(
        "UPDATE auxiliary_attempts SET status=?,worker=NULL,child_pid=NULL,started_utc=NULL,"
        "metadata_json=((COALESCE(metadata_json,'{}')::jsonb - 'progress') || ?::jsonb)::text WHERE auxiliary_attempt_id=? AND worker=? AND status=?",
        (SUBMITTED, json.dumps(more), str(attempt), str(owner), RUNNING))
    return bool(getattr(changed, "rowcount", 1))


def finish(repo, attempt: str, owner: str, status: str, more: dict, *, wall: float, cpu: float) -> bool:
    return _merged(repo, attempt, owner, dict(more, progress=None), status=str(status), finished_utc=utc_now(),
                   wall_seconds=round(max(0.0, float(wall)), 3), process_cpu_seconds=round(max(0.0, float(cpu)), 3))


def rules_of(repo, job_id: str | None) -> dict:
    row = None if not job_id else repo.conn.execute("SELECT spec_json FROM jobs WHERE job_id=?", (str(job_id),)).fetchone()
    return ((json.loads((row or {}).get("spec_json") or "{}").get("execution") or {}).get("one_shot")) or {} if row is not None else {}


def maker_on(repo, seed: int, job_id: str | None = None) -> tuple[str, dict]:
    from graph_scale_dynamics.scheduling import fleet_engine
    from graph_scale_dynamics.services.worker import engine_registry as R
    name = R.maker_of(fleet_engine.in_use(repo.conn), seed)
    return name if R.available_engines()[name]["available"] else R.DEFAULT_ENGINE, rules_of(repo, job_id)


def made_by(name: str, rules: dict):
    from types import SimpleNamespace
    from graph_scale_dynamics.engine import engine
    from graph_scale_dynamics.services.worker import cooled, engine_registry as R, quiet_phase, random_sources

    def with_runner(wrapped):
        runner, draws = R.runner_of(name)
        inner = quiet_phase.in_place_of(runner, rules)
        return cooled.simulation(lambda spec, n, seed, **given: engine.run_simulation(spec, n, seed, chain_runner=random_sources.runner_for(seed, wrapped(inner), draws, name), **given), rules)
    return SimpleNamespace(run_simulation=quiet_phase.simulate_of(name, rules), with_runner=with_runner, rules=rules)


def made_on(repo, seed: int, job_id: str | None = None):
    return made_by(*maker_on(repo, seed, job_id))


def make(repo, blobs, owner: str, row: dict, *, stop_requested=lambda: False, engine=None, heartbeat=None,
         video: Path | None = None) -> dict:
    from graph_scale_dynamics.operations import names
    from graph_scale_dynamics.research import film as F
    attempt = str(row["auxiliary_attempt_id"])
    meta = json.loads(row.get("metadata_json") or "{}")
    law, n, start, seed = str(row["candidate_id"]), int(meta["n"]), str(meta["start"]), int(meta["seed"])
    began, cpu = time.monotonic(), time.process_time()
    last, phases, most, since, way = [0.0], {}, [0], [0], [False]

    def told(phase: str, done: int, of: int) -> None:
        if stop_requested():
            raise Stopped(phase)
        now = time.monotonic()
        if phase == PHASES[0] and now - last[0] >= TOLD_EVERY_SECONDS and gives_way(repo, attempt):
            way[0] = True
            raise Stopped(phase)
        if phase == PHASES[0] and meta.get(OWN) and now - began >= OWN_TURN_SECONDS and now - last[0] >= TOLD_EVERY_SECONDS and shorter_waits(repo, meta.get("price")):
            raise Stopped(phase)
        if phase not in phases:
            phases[phase], since[0] = utc_now(), int(done)
        if now - last[0] >= TOLD_EVERY_SECONDS or done == 0:
            last[0] = now
            most[0] = max(most[0], resident_bytes(os.getpid()))
            if not tell(repo, attempt, owner, phase, done, of, phases=phases, since=since[0]):
                raise Cancelled(phase)
            if heartbeat is not None:
                heartbeat({"film": attempt, "phase": phase, "done": int(done), "of": int(of)})

    candidate = repo.candidate(law, str(row["campaign_id"])) or repo.candidate(law)
    if candidate is None:
        finish(repo, attempt, owner, FAILED, {"error": "the law is not in this folder"}, wall=0.0, cpu=0.0)
        return {"status": FAILED}
    engine = engine or made_on(repo, seed, meta.get("job_id"))
    staging = Path(blobs.staging_dir(attempt))
    out, kept_at = staging / f"{attempt}.mp4", staging / f"{attempt}.npz"

    def cleared(*more) -> None:
        for leftover in (out, out.with_suffix(".json"), out.with_suffix(".jpg"), *more):
            leftover.unlink(missing_ok=True)
    try:
        said = F.film(law=law, class_number=names.law_numbers(repo).get(law), spec=candidate["spec"], start=start, n=n, seed=seed,
                      record=meta.get("record") or {}, out=out, stages=int(meta.get("stages") or F.STAGES), engine=engine,
                      progress=told, kept=kept_at, so_far=meta.get("so_far"), key=f"{attempt} {(meta.get('record') or {}).get('moves')} {row.get('build_number')}")
        if not tell(repo, attempt, owner, PHASES[-1], said["frames"], said["frames"], phases=phases):
            raise Cancelled(PHASES[-1])
    except Stopped:
        give_back(repo, attempt, owner, way=way[0])
        cleared()
        return {"status": SUBMITTED, "given_back": True}
    except Cancelled:
        cleared(kept_at)
        return {"status": CANCELLED}
    except ValueError as refused:
        finish(repo, attempt, owner, REFUSED, {"error": str(refused)[:500]}, wall=time.monotonic() - began,
               cpu=time.process_time() - cpu)
        return {"status": REFUSED, "error": str(refused)}
    except Exception as exc:  # noqa: BLE001
        finish(repo, attempt, owner, FAILED, {"error": f"{type(exc).__name__}: {exc}"[:500]}, wall=time.monotonic() - began,
               cpu=time.process_time() - cpu)
        return {"status": FAILED, "error": f"{type(exc).__name__}: {exc}"}
    kept = _kept(blobs, video, {"law": law, "name": said["name"], "n": n, "start": start, "seed": seed, "sweep": meta.get("sweep")}, out)
    json_hash, json_bytes = blobs.commit_file(out.with_suffix(".json"))
    cover_hash, cover_bytes = blobs.commit_file(out.with_suffix(".jpg"))
    more = {"film": {"drawn_as": F.CONTRACT, **kept},
            "json": {"artifact": json_hash, "bytes": json_bytes}, "cover": {"artifact": cover_hash, "bytes": cover_bytes}, "name": said["name"], "stages_made": said["stages"],
            "frames": said["frames"], "seconds": said["seconds"], "end": said["end"], "ends": said["ends"],
            "end_said": said["end_said"], "peak_bytes": most[0]}
    finish(repo, attempt, owner, DONE, more, wall=time.monotonic() - began, cpu=time.process_time() - cpu)
    kept_at.unlink(missing_ok=True)
    return {"status": DONE, "film": kept["video"] or kept["artifact"], "json": json_hash}


def _longest(row: dict) -> tuple[int, int]:
    return int(row.get("moves") or 0), -int(row["seed"])


def longest_runs(repo, law: str) -> dict[tuple[int, str, int], dict]:
    from graph_scale_dynamics.operations import rows
    runs: dict[tuple[int, str, int], dict] = {}
    for row in rows.chain_runs(repo, law=str(law)):
        if row.get("ran") is False or row.get("start") is None:
            continue
        key = (int(row["n"]), str(row["start"]), int(row["seed"]))
        if key not in runs or _longest(row) > _longest(runs[key]):
            runs[key] = row
    moving = unsettled(repo, law) if runs else set()
    return {key: dict(row, certified=(key[1], key[0], key[2]) not in moving) for key, row in runs.items()}


def _peaks(repo, jobs) -> dict[str, int]:
    jobs = sorted({str(job) for job in jobs})
    if not jobs:
        return {}
    return {str(row["job_id"]): int(row["b"]) for row in repo.conn.execute(
        f"SELECT job_id, MAX(COALESCE(peak_pss_bytes, peak_uss_bytes, peak_rss_bytes)) AS b FROM attempts WHERE job_id IN ({','.join('?' for _ in jobs)}) "
        "GROUP BY job_id", tuple(jobs)).fetchall() if row["b"] is not None}


def _refused(record: dict | None, n: int, room: int, seed_bytes: int | None) -> str | None:
    from graph_scale_dynamics.research import film as F
    said = None if record is None else F.refusal(record, n)
    if said:
        return said
    sweeps, peak = int((record or {}).get("moves") or 0) // max(1, n), int((record or {}).get("peak_edges") or (record or {}).get("final_edges") or 0)
    stages = F.drawn_of(len(F.marks(sweeps)) if sweeps >= 1 else F.STAGES)
    need = needed_bytes(n, peak, stages, seed_bytes)
    return refused_by_room({"n": n, "bytes": need, "room_bytes": room, "fits": need <= room, "largest_n": largest_fitting(room, 2.0 * peak / max(1, n), stages)})


def offers(repo, law: str, *, records: dict | None = None) -> dict:
    law, room = str(law), room_bytes(repo)
    every, going = films_of(repo, law, so_far=True), under_way(repo, law)
    records = longest_runs(repo, law) if records is None else records
    peaks, whole = _peaks(repo, (record["job_id"] for record in records.values())), {_cell(film)[:3]: film for film in every if film["sweep"] is None}
    seeds = []
    for key in sorted({*records, *going, *(cell for cell, film in whole.items() if film["status"] in OPEN)}):
        record, film = records.get(key), whole.get(key) or {}
        seeds.append({"n": key[0], "start": key[1], "seed": key[2], "job": going.get(key), "settled": key not in going and record is not None and bool(record["certified"]),
                      "status": film["status"] if film.get("status") in OPEN else None, "attempt": film.get("attempt"),
                      "failed": film.get("error") if film.get("status") in (REFUSED, FAILED) else None,
                      "refused": _refused(record, key[0], room, None if record is None else peaks.get(str(record["job_id"])))})
    return with_its_files({"contract": CONTRACT, "said": SAID, "room_bytes": room, "video": VIDEO_FOLDER, "seeds": seeds, "films": timed(repo, every)}, law, None)


def _seconds_since(stamp: str | None, now: float) -> float | None:
    from datetime import datetime, timezone
    if not stamp:
        return None
    try:
        return max(0.0, now - datetime.strptime(str(stamp), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())
    except ValueError:
        return None


def left_of(film: dict, plan: dict | None, now: float | None = None) -> dict:
    now = time.time() if now is None else float(now)
    progress = film.get("progress") or {}
    phase, done, of = str(progress.get("phase") or PHASES[0]), int(progress.get("done") or 0), int(progress.get("of") or 0)
    place = PHASES.index(phase) if phase in PHASES else 0
    spent = _seconds_since((film.get("phases") or {}).get(phase), now)
    gone = done - int(progress.get("since") or 0)
    this = spent / gone * max(0, of - done) if gone > 0 and of and spent else None
    told = None if plan is None else float(plan[PHASES[place]]) - (spent or 0.0)
    if told is not None and (this is None or (place == 0 and 0 < told < this)):
        this = max(0.0, told)
    after = 0.0 if place == len(PHASES) - 1 else None if plan is None else sum(float(plan[later]) for later in PHASES[place + 1:])
    left = None if this is None or after is None else round(this + after, 1)
    fraction = (place + (done / of if of else 0.0)) / len(PHASES)
    elapsed = _seconds_since(film.get("started_utc"), now)
    if left is not None and elapsed is not None and elapsed + left > 0:
        fraction = elapsed / (elapsed + left)
    return {"phase": phase, "done": done, "of": of, "share": round(min(1.0, max(0.0, fraction)), 4), "elapsed_seconds": elapsed,
            "left_seconds": left, "said": ("starting" if not of else f"{phase}: {done:,} of {of:,}" + (" sweeps" if phase == PHASES[0] else "")) + ("" if left is not None else "; " + NOT_TIMED)}


NOT_TIMED = "no film of this folder has timed it yet"
UNSETTLED_YET = "waits until its run has settled"


def slots(repo) -> int:
    snapshot = repo.scheduler_snapshot() if callable(getattr(repo, "scheduler_snapshot", None)) else None
    return max(1, int((snapshot or {}).get("total_slots") or 1))


def timed(repo, films: list[dict], *, clock: float | None = None) -> list[dict]:
    if not any(film["status"] in OPEN for film in films):
        return films
    import heapq
    every = films_of(repo, so_far=True)
    model = costs([film for film in every if film["status"] == DONE and film.get("seconds")])
    said: dict[str, dict] = {}
    ends: list[float] = []
    known = True
    queued = []
    for film in sorted((film for film in every if film["status"] in OPEN), key=lambda film: (film["asked_utc"] or "", film["attempt"])):
        price = film.get("price") or {}
        plan = expected(model, int(film["n"] or 0), int(price.get("stages") or 1), float(price.get("replay_seconds") or 0.0))
        if film["status"] == RUNNING:
            left = left_of(film, plan, clock)
            known = known and left["left_seconds"] is not None
            ends.append(float(left["left_seconds"] or 0.0))
            said[film["attempt"]] = {"left": left, "expected": plan}
        elif film.get(FIRST_ENDS):
            said[film["attempt"]] = {"expected": plan, "waits": {"starts_in_seconds": None, "left_seconds": None, "said": UNSETTLED_YET}}
        else:
            queued.append((film["attempt"], plan))
    heapq.heapify(ends)
    ends += [0.0] * max(0, slots(repo) - len(ends))
    heapq.heapify(ends)
    for attempt, plan in queued:
        known = known and plan is not None
        starts = heapq.heappop(ends) if known else None
        ready = None if starts is None else starts + float(plan["total"])
        if ready is not None:
            heapq.heappush(ends, ready)
        said[attempt] = {"expected": plan, "waits": {
            "starts_in_seconds": None if starts is None else round(starts, 1),
            "left_seconds": None if ready is None else round(ready, 1),
            "said": NOT_TIMED if ready is None else "waits for a free slot" if starts else "starts at the next free moment"}}
    return [dict(film, **said.get(film["attempt"], {})) for film in films]


def making(repo, *, clock: float | None = None) -> list[dict]:
    return timed(repo, sorted((film for film in films_of(repo, so_far=True) if film["status"] in OPEN),
                              key=lambda film: (film["status"] != RUNNING, film["asked_utc"] or "", film["attempt"])), clock=clock)


PARTS = {"film": ("film", "video/mp4", ".mp4"), "json": ("json", "application/json; charset=utf-8", ".json"), "cover": ("cover", "image/jpeg", ".jpg")}


def served(repo, attempt: str, part: str, *, video: Path | None = None, blobs=None) -> tuple[Path, str, str]:
    if part not in PARTS:
        raise ValueError(f"a film's part is {' or '.join(PARTS)}")
    film = row_of(repo, str(attempt))
    if film is None:
        raise ValueError(f"no film {attempt!r} in this folder")
    key, content_type, suffix = PARTS[part]
    held = film.get(key) or {}
    if film["status"] != DONE or not (held.get("artifact") or held.get("video")):
        raise ValueError(f"the film {attempt!r} is {film['status']}, not made")
    name = file_of(film)[:-4] + suffix
    there = named_for(video, file_of(film)) if video is not None else None
    if key == "film" and there is not None:
        return there, content_type, name
    if held.get("artifact") and blobs is not None and (key == "film" or there is not None or video is None or not film["film"].get("video")):
        path = blobs.path_of(str(held["artifact"]))
        if Path(path).is_file():
            return Path(path), content_type, name
    raise FileNotFoundError(f"{film['film'].get('video') or name} is not in this folder: the film was deleted, and can be asked for again")


def served_by_name(video: Path | None, law: str, name: str) -> tuple[Path, str, str]:
    from graph_scale_dynamics.operations import law_code
    if video is None or not Path(video).is_dir() or name not in {one["file"] for one in in_video(video, law)}:
        raise FileNotFoundError("no such video of this law is in this folder")
    return Path(video) / name, PARTS["film"][1], CLASS_IN_FRONT_OF.search(name[:name.index(law_code.short(law))])[0] + name[name.index(law_code.short(law)):]


def one_if_asked(repo, blobs, owner: str, *, stop_requested=lambda: False, build: int | None = None, heartbeat=None,
                 engine=None, video: Path | None = None) -> dict | None:
    row = claim(repo, owner, build=build)
    if row is None:
        return None
    return dict(make(repo, blobs, owner, row, stop_requested=stop_requested, engine=engine, heartbeat=heartbeat, video=video),
                attempt=str(row["auxiliary_attempt_id"]))


__all__ = ["called_as_now", "CANCELLED", "CONTRACT", "GAVE", "OWN", "cancel", "own_may_start", "pressed_since", "shorter_waits", "DONE", "EDGE_BYTES", "REMOVED", "removed", "standing", "FAILED", "LAYOUT_BYTES_PER_NODE_PAIR", "OPEN", "REFUSED", "RUNNING", "SAID",
           "VIDEO_FOLDER", "file_of", "keep_every_film", "keep_every_film_once", "kept_in", "named_for", "of_laws", "pictured", "video_of",
           "STALE_SECONDS", "SUBMITTED", "Stopped", "WORK_KIND", "ask", "ask_so_far", "NOT_SAVED", "attempt_id", "claim", "costs", "due", "expected", "films_of", "finish",
           "free_bytes", "give_back", "gives_way", "largest_fitting", "leases", "left_behind", "left_of", "made_here", "make", "making", "needed_bytes",
           "in_video", "is_owed", "longest_runs", "next_that_fits", "NOT_TIMED", "of_every_seed", "one_for_each", "offers", "order", "one_if_asked", "PHASES", "PARTS", "PASSED_BY_SECONDS", "pressed", "price",
           "record_of", "recover", "refused_by_room", "resident_bytes", "room_bytes", "row_of", "seed_peak_bytes",
           "digest_of", "served", "served_by_name", "shelf", "shown", "slots", "tell", "timed", "told_by_name", "under_way", "unsettled", "with_its_files"]
