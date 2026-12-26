from __future__ import annotations

import functools
import gzip
import json
import math
import re
import threading
from collections import OrderedDict
from pathlib import Path

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import next_decision
from graph_scale_dynamics.research import motion

CONTRACT = "gsd-run-window-3"
READ_TO = 65536
POINTS = 320
KEPT_STATES = 6
WAITS, RUNS_NOW, PAUSED, SAVING, ENDED, OVER = "waiting", "running", "paused", "saving", "ended", "over"
STOP, START, TO_THE_FRONT = "stop", "start", "to_the_front"
PRESS_AT = {RUNS_NOW: STOP, SAVING: START, PAUSED: START, ENDED: START, WAITS: TO_THE_FRONT}
DRAWING = "its graph is being drawn: a minute or two at 65,536 nodes"
SAID = (f"a run under way as it was last saved: to {motion.LARGEST:,} nodes the way its graph came there, as its worker filmed it (services/worker/camera.py), above that a still picture of it laid out by the distances to some of its nodes (research/far_layout.py), its energy, links, largest piece and share of moves taken over its sweeps, how far its energy stands above the lowest any graph has under its law where that is known, "
        "and whether its graph is a closed sheet already (research/closed_sheets.py). A run saves itself at the end of each stretch, each twice as long as the one before, and whenever it is paused or stopped. At each such end it decides: it finishes if it has settled as often "
        f"running as its study asks, and goes on to twice as many sweeps if not; every decision so far is told with its reasons, and which engine made which stretch, from where the run has kept it. Nothing here says whether it will settle. When it decides next is told ahead: {next_decision.SAID}")
ENGINES = {"gsd-quiet-moves": ("quiet", "it weighs every move the graph can take and makes only those that are taken"),
           "gsd-sheet-moves": ("sheet", "it weighs the whole graph anew after each change, 32 exchanges of links at a time; its runs are Quiet's to the bit"),
           "gsd-babe-moves": ("tally", "it counts the pairs of links far from each other by what they cost instead of listing each, and weighs again only what stands near a change; its runs are Quiet's to the bit"),
           "gsd-babe-draws": ("sampler", "it picks moves at random by what each costs instead of weighing them all, so nearly all the refused ones are never tried; its runs are its own, with the same chances"),
           "gsd-babe-late": ("sampler", "it picks moves at random by what each costs instead of weighing them all, and once a graph has settled it picks them another way, with far fewer tries; its runs are its own, with the same chances")}
STUDY_S = "the study's engine: it makes every move, the refused ones too"
BEGINS = "every run begins with the study's engine"
LEAVES_OUT = "so few of its moves were taken that the refused ones are left out from here on"
MANY, FEW = "its graph changes so often that drawing its moves costs less than weighing every change", "so few of the moves drawn were taken that weighing every change costs less"
ITS_OWN = "this law has engines of its own, and after 1,000 sweeps they take over: they make no refused move"
TAKES_BACK = "its moves were taken too often again for leaving out the refused ones to be worth it"
HOW = {"level": "nothing it is watched for moved any more", "lowest": "it had stood on the lowest energy of its law for a fifth of its run", "quiet": "no move was taken for as long as it had run before"}
DRIFT = re.compile(r"^its (.+?) went by ([+-][0-9.e+-]+) over the (last doubling|last five doublings), [0-9.e+]+ of its own errors$")
TOO_FEW = re.compile(r"effective samples ([0-9.e+]+) < ([0-9.e+]+)$")
_LOCK = threading.Lock()
_STATES: OrderedDict[tuple, dict] = OrderedDict()
_GRAPHS: OrderedDict[tuple, dict] = OrderedDict()
_SURFACES: OrderedDict[tuple, dict] = OrderedDict()
_LOOKS: OrderedDict[tuple, dict] = OrderedDict()
_LAID: OrderedDict[tuple, dict] = OrderedDict()
_BUSY: set[tuple] = set()
_SAVES: OrderedDict[str, OrderedDict] = OrderedDict()
RUNS_FOLLOWED, SAVES_KEPT = 64, 512


def _kept(shelf: OrderedDict, key: tuple, read):
    with _LOCK:
        if key in shelf:
            shelf.move_to_end(key)
            return shelf[key]
    found = read()
    with _LOCK:
        shelf[key] = found
        while len(shelf) > KEPT_STATES:
            shelf.popitem(last=False)
    return found


def run_of(repo, job_id: str) -> dict:
    row = repo.conn.execute("SELECT job_id, campaign_id, candidate_id, n, start, seed, status, requested_by, created_utc, updated_utc, error, spec_json FROM jobs WHERE job_id=? AND kind='simulate'",
                            (str(job_id or ""),)).fetchone()
    if row is None:
        raise ValueError(f"no run {str(job_id or '')[:80]!r} in this folder")
    return dict(row)


@functools.lru_cache(maxsize=4)
def _in_ram(blob_root: str) -> Path:
    from graph_scale_dynamics.artifact_store.resume_state import resume_root
    return resume_root(blob_root)


def saved_file(blob_root, job_id: str) -> Path | None:
    from graph_scale_dynamics.artifact_store.resume_state import resume_path
    if blob_root is None:
        return None
    found = [path for root in (_in_ram(str(blob_root)), blob_root) if (path := resume_path(root, str(job_id))) is not None and path.is_file()]
    return max(found, key=lambda path: path.stat().st_mtime_ns, default=None)


def saved_of(blob_root, job_id: str, n: int) -> dict | None:
    path = saved_file(blob_root, job_id) if int(n) <= READ_TO else None
    if path is None:
        return None
    try:
        return _kept(_STATES, (str(path), path.stat().st_mtime_ns), lambda: read_state(path))
    except (OSError, ValueError, EOFError, KeyError):
        return None


def read_state(path: Path) -> dict | None:
    from graph_scale_dynamics.artifact_store.resume_state import unpacking
    from graph_scale_dynamics.research import film as F
    from graph_scale_dynamics.scaleflow.one_shot import RESUME_CONTRACT
    from graph_scale_dynamics.services.worker import camera
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        state = json.load(handle, object_hook=unpacking({}))
    if state.get("contract") != RESUME_CONTRACT or len(state["checkpoint"].get("chains") or []) != 1:
        return None
    [chain], inside = state["checkpoint"]["chains"], state["checkpoint"].get("in_segment") or {}
    edges = [(int(u), int(v)) for u, v in chain["edge_list"]]
    return {"at": state.get("saved_utc"), "n": int(state["checkpoint"]["n"]), "moves": int(inside.get("next_move") or state["checkpoint"]["cumulative_moves"]), "seconds": float(state.get("seconds_spent") or 0.0), "edges": edges, "graph": F.graph_digest(edges),
            "energy": float(chain["energy"]), "peak_edges": int(chain.get("peak_edge_count") or len(edges)), "init": chain.get("init"), "start": chain.get("start"), "trajectory": chain.get("trajectory") or [],
            "history": state.get("history") or [], "multiplier": int(state.get("multiplier") or 0), "consecutive": int(state.get("consecutive") or 0), "cap": state.get("cap"),
            "effort": state.get("effort") or {}, "film": camera.unpacked(state.get(camera.KEY))}


def curves(trajectory: list[dict], n: int, saved: dict | None = None) -> dict[str, list]:
    n, rows, largest, before = int(n), [], None, None
    for point in trajectory:
        sweeps = (int(point["move"]) + 1) / n
        largest = float(point["largest_component"]) / n if "largest_component" in point else largest
        moves, taken = (sum(int(point.get(f"{side}_{kind}") or 0) for kind in ("add", "delete", "swap")) for side in ("proposed", "accepted"))
        rows.append((sweeps, float(point["energy"]) / n, float(point["mean_degree"]), largest, moves, taken))
    if not rows:
        return {}
    if saved is not None and saved["moves"] / n > rows[-1][0]:
        rows.append((saved["moves"] / n, saved["energy"] / n, 2.0 * len(saved["edges"]) / n, largest, 0, 0))
    first, last = math.log(max(rows[0][0], 1.0)), math.log(max(rows[-1][0], 1.0))
    wanted = [math.exp(first + (last - first) * step / (POINTS - 1)) for step in range(POINTS)]
    chosen, at = [], 0
    for mark in wanted:
        while at + 1 < len(rows) and rows[at + 1][0] <= mark + 1e-9:
            at += 1
        if not chosen or chosen[-1] != at:
            chosen.append(at)
    chosen = sorted({0, *chosen, len(rows) - 1})
    out: dict[str, list] = {"sweeps": [], "h": [], "mean_degree": [], "largest": [], "taken": []}
    for place in chosen:
        sweeps, h, degree, largest, moves, taken = rows[place]
        share = None if before is None or moves <= before[0] else (taken - before[1]) / (moves - before[0])
        before = (moves, taken)
        for name, value in zip(out, (round(sweeps, 3), round(h, 6), round(degree, 5), None if largest is None else round(largest, 5), share), strict=True):
            out[name].append(value)
    return out


def laid_after(edges, energy: float, n: int, before: dict | None) -> dict:
    from graph_scale_dynamics.research import film as F
    stage = [{"edges": edges, "energy": energy, "sweeps": 1, "proposed": 1, "accepted": 0}]
    return dict(F.layouts(stage, n, far_from=motion.LARGEST, **({} if before is None else {"after": before}))[0], **({"kept": None} if before is None else {}))


def drawn(saved: dict, n: int, key: tuple) -> dict:
    def lay() -> dict:
        import numpy as np
        from graph_scale_dynamics.research import film as F
        edges = np.array(saved["edges"], dtype=np.int64).reshape(-1, 2)
        with _LOCK:
            before = _LAID.get(key[:1])
        laid = laid_after(edges, saved["energy"], int(n), before)
        with _LOCK:
            _LAID[key[:1]] = {"edges": edges, "place": laid["place"]}
            _LAID.move_to_end(key[:1])
            while len(_LAID) > KEPT_STATES:
                _LAID.popitem(last=False)
        counts = np.bincount(laid["degrees"]) if int(n) else []
        return {"drawn": saved["graph"], "sweeps": saved["moves"] // int(n), "edges": saved["edges"], "place": [[round(float(x), 4), round(float(y), 4)] for x, y in laid["place"]], "kept": None if laid["kept"] is None else round(laid["kept"], 4), "degrees": [int(degree) for degree in laid["degrees"]],
                "key": [{"degree": degree, "nodes": int(count), "colour": F.colour_of(degree)} for degree, count in enumerate(counts) if count]}
    return _kept(_GRAPHS, key, lay)


def drawn_beside(saved: dict, n: int, key: tuple, *, begin=lambda work: threading.Thread(target=work, name="run-drawing", daemon=True).start()) -> dict | None:
    with _LOCK:
        if key in _GRAPHS:
            return _GRAPHS[key]
        before = next((_GRAPHS[one] for one in reversed(_GRAPHS) if one[0] == key[0]), None)
        if _BUSY:
            return before
        _BUSY.add(key)

    def work() -> None:
        try:
            drawn(saved, n, key)
        finally:
            with _LOCK:
                _BUSY.discard(key)
    begin(work)
    return before


def in_motion(saved: dict, n: int, key: tuple, have: str | None, degree: int | None) -> dict:
    from graph_scale_dynamics.research import shape_so_far
    looks = _kept(_LOOKS, key, lambda: shape_so_far.read(n, saved["edges"], degree))
    return {"drawn": saved["graph"], "sweeps": saved["moves"] / n, "energy": saved["energy"] / n, **looks, "same": saved["graph"] == have, **({} if saved["graph"] == have else {"edges": saved["edges"]}), "sheets": surface(saved, n, key)}


def graph_of(saved: dict, n: int, key: tuple, have: str | None) -> dict:
    found = drawn_beside(saved, n, key)
    if found is None:
        return {"none": DRAWING, "sheets": surface(saved, n, key)}
    parts = ("place", "degrees", "edges")
    return {**{name: value for name, value in found.items() if name not in parts or found["drawn"] != have}, "same": found["drawn"] == have, "sheets": surface(saved, n, key)}


def surface(saved: dict, n: int, key: tuple) -> dict:
    from graph_scale_dynamics.research import closed_sheets
    return _kept(_SURFACES, key, lambda: sheets_of(closed_sheets.pieces(int(n), saved["edges"])))


def sheets_of(pieces: list[dict]) -> dict:
    from graph_scale_dynamics.research import closed_sheets
    closed = [piece for piece in pieces if piece["sheet"] is not None]
    if len(pieces) == 1:
        said = closed_sheets.words(closed[0]["sheet"]) if closed else "no closed sheet yet"
    elif not closed:
        said = f"no closed sheet yet, in {len(pieces):,} pieces, the largest of {pieces[0]['nodes']:,} nodes"
    else:
        said = "; ".join(f"{piece['nodes']:,} nodes: {closed_sheets.words(piece['sheet'])}" for piece in closed[:4]) + ("" if len(closed) == len(pieces) else "; the other piece is none" if len(pieces) - len(closed) == 1 else f"; the other {len(pieces) - len(closed):,} pieces are none")
    return {"pieces": len(pieces), "closed": len(closed), "whole": bool(closed) and len(closed) == len(pieces), "said": said}


def still_moving(told: list[str], n: int) -> list[str]:
    said = []
    for one in told:
        found = DRIFT.match(str(one))
        if found is None:
            said.append("the share of its moves taken was not steady" if str(one).startswith("the share of its moves taken went between") else str(one))
            continue
        what, by, span = found[1], float(found[2]), found[3]
        said.append(f"its energy {'fell' if by < 0 else 'rose'} by {abs(by) / int(n):.2g} a node over the {span}" if what == "energy" else
                    f"it {'lost' if by < 0 else 'gained'} {abs(by):.3g} links over the {span}" if what == "edges" else f"its {what} {'fell' if by < 0 else 'rose'} by {abs(by):.3g} over the {span}")
    return sorted(said, key=lambda words: not words.startswith("its energy"))


def why_of(row: dict, n: int) -> str:
    found = next(iter(((row.get("certificate") or {}).get("settled") or {}).values()), None) or {}
    if found.get("moving"):
        return "; ".join(still_moving(found["moving"], n))
    if row.get("passed"):
        return HOW.get(str(found.get("how")), "nothing it is watched for moved any more")
    said = []
    for failure in row.get("failures") or []:
        told = str(failure.get("detail") or failure.get("code"))
        few = TOO_FEW.search(told)
        said.append(f"too little to tell yet: its course counts as {float(few[1]):.2g} independent readings, and it takes {float(few[2]):g}" if few else "its energy still drifts" if "late energy drift" in told else told)
    return "; ".join(dict.fromkeys(said))


def decisions_of(saved: dict, spec: dict, asked: dict | None = None, past=()) -> dict:
    n, declared, needs = int(saved["n"]), int((spec.get("dynamics") or {}).get("sweeps") or 1), max(1, int((asked or {}).get("required_consecutive_passes") or 1))
    multiplier, rows, running = int(saved["multiplier"]), [], 0
    for row in saved["history"]:
        running = running + 1 if row.get("passed") else 0
        rows.append({"sweeps": int(row.get("cumulative_sweeps") or 0), "seconds": round(float(row.get("wall_seconds_so_far") or 0.0), 2), "settled": bool(row.get("passed")), "running": running, "why": why_of(row, n)})
    if not multiplier:
        return {"rows": rows, "needs": needs, "next": None}
    coming, at, spent = declared * multiplier, saved["moves"] / n, float(saved["seconds"])
    told = next_decision.told(rows, at, spent, coming, past) or {}
    pace, last = told.pop("pace", None), saved.get("cap") is not None and multiplier >= int(saved["cap"])
    return {"rows": rows, "needs": needs, "next": {"sweeps": coming, "then": None if last else 2 * coming, "running": int(saved["consecutive"]), "left_seconds": None, **told, "picture": picture_after(saved, at, coming, pace)}}


def picture_after(saved: dict, at: float, coming: float, pace: float | None) -> dict | None:
    from graph_scale_dynamics.scaleflow.one_shot import SAVE_EVERY_UNITS
    counted = [(0, 0), *((int(row.get("cumulative_sweeps") or 0), int(row.get("work_units") or 0)) for row in saved["history"])][-2:]
    if not pace or len(counted) < 2 or counted[1][0] <= counted[0][0] or counted[1][1] <= counted[0][1]:
        return None
    apart = SAVE_EVERY_UNITS * (counted[1][0] - counted[0][0]) / (counted[1][1] - counted[0][1])
    return {"sweeps": round(min(coming, at + apart)), "left_seconds": round((min(coming, at + apart) - at) / pace, 1), "every_seconds": round(apart / pace, 1), "with_the_decision": at + apart >= coming}


def saves_seen(job_id: str, at: float, spent: float) -> list[tuple[float, float]]:
    with _LOCK:
        held = _SAVES.setdefault(str(job_id), OrderedDict())
        _SAVES.move_to_end(str(job_id))
        held[at] = spent
        while len(held) > SAVES_KEPT:
            held.popitem(last=False)
        while len(_SAVES) > RUNS_FOLLOWED:
            _SAVES.popitem(last=False)
        return list(held.items())


def engine_said(contract: str) -> dict:
    found = next((name for name in ENGINES if str(contract).startswith(name)), None)
    return {"engine": found or str(contract), "name": ENGINES[found][0] if found else str(contract), "does": ENGINES[found][1] if found else ""}


def studys_engine(repo, run: dict) -> dict:
    from graph_scale_dynamics.operations.engine_bench import SHOWN
    from graph_scale_dynamics.scheduling import fleet_engine
    began = repo.conn.execute("SELECT MIN(started_utc) AS began FROM attempts WHERE job_id=?", (str(run["job_id"]),)).fetchone()["began"]
    name = fleet_engine.made_by(fleet_engine.spans(repo.conn), began or run["created_utc"], int(run["seed"]))["engine"]
    return {"engine": "study", "name": SHOWN.get(name, name).split(",")[0].lower(), "does": STUDY_S}


def told_course(course: list[dict], study: dict) -> dict:
    from graph_scale_dynamics.services.worker import quiet_phase as P
    said = {noted: engine_said(contract) for contract, noted in P.NAMES.items()}
    rows, made, was, before = [], {}, None, None
    for one in course:
        engine = said.get(one["by"], study)
        why = BEGINS if not one["from"] else MANY if (before, engine["engine"]) == ("gsd-babe-moves", "gsd-babe-draws") else FEW if (before, engine["engine"]) == ("gsd-babe-draws", "gsd-babe-moves") else TAKES_BACK if engine is study else ITS_OWN if engine["engine"].startswith("gsd-babe") else LEAVES_OUT
        rows.append(dict(engine, why=why, **{"from": one["from"], "to": one["to"], "changes": one["changes"], "seconds": one["seconds"]}))
        held = made.setdefault(engine["name"], dict(engine, sweeps=0.0, changes=0, seconds=0.0, times=0))
        held.update(sweeps=held["sweeps"] + one["to"] - one["from"], changes=held["changes"] + one["changes"], seconds=held["seconds"] + one["seconds"], times=held["times"] + 1)
        was, before = engine["name"], engine["engine"]
    return {"recorded": not course[0]["from"], "told_from": course[0]["from"], "now": was, "rows": rows, "made": [dict(one, sweeps=round(one["sweeps"]), seconds=round(one["seconds"], 1)) for one in made.values()]}


def engines_of(saved: dict, study: dict) -> dict:
    course = saved["effort"].get("course") or []
    if course and not course[0]["from"]:
        return told_course(course, study)
    found = worked_out(saved, study)
    if not course:
        return found
    told, before = told_course(course, study), [row for row in found["rows"] if row["from"] < course[0]["from"]]
    if before and before[-1]["name"] == told["rows"][0]["name"]:
        told["rows"][0].update({key: before[-1][key] for key in ("from", "why")})
        before.pop()
    return dict(told, rows=[*before, *told["rows"]])


def worked_out(saved: dict, study: dict) -> dict:
    from graph_scale_dynamics.services.worker import quiet_phase as P
    n = int(saved["n"])
    made = [dict(engine_said(name), changes=int(row.get("changes") or 0), seconds=round(float(row.get("changing_seconds") or 0.0), 1)) for name, row in (saved["effort"].get("quiet") or {}).items() if row.get("changes")]
    rows, was, last = [dict(study, why=BEGINS, **{"from": 0})], None, 0
    without = made[0] if len({one["engine"] for one in made}) == 1 else {"engine": "several", "name": " and ".join(sorted({one["name"] for one in made})) or "without its refused moves", "does": "engines that make no refused move"}
    stands = (saved["trajectory"][-1] if saved["trajectory"] else {}).get(P.STANDS) or {}
    by, own = stands.get("by"), "by" in stands or any(one["engine"] == "gsd-babe-draws" for one in made)
    for point in saved["trajectory"]:
        since, move = point.get(P.SINCE), int(point["move"])
        if since != was:
            looks = P.looks(n, last + 1, move + 1) if since is None else [int(since)]
            rows.append(dict(study if since is None else {key: without[key] for key in ("engine", "name", "does")}, why=TAKES_BACK if since is None else ITS_OWN if own else LEAVES_OUT, **{"from": (looks[-1] if looks else move) / n}))
        was, last = since, move
    lists = sorted({one["name"] for one in made if one["engine"] != "gsd-babe-draws"})
    now = rows[-1]["name"] if rows[-1]["engine"] != "several" else ENGINES["gsd-babe-draws"][0] if by == "draws" else lists[0] if by == "lists" and len(lists) == 1 else None
    return {"recorded": False, "told_from": None, "made": made, "now": now, "rows": rows}


def ended_as(repo, blob_root, run: dict, spec: dict) -> dict:
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    row = None if blob_root is None else repo.conn.execute("SELECT r.compact_artifact AS compact FROM jobs j JOIN artifact_retention r ON r.artifact_hash=j.result_artifact WHERE j.job_id=? AND j.status='done'", (str(run["job_id"]),)).fetchone()
    if row is None or not row["compact"]:
        return {}
    try:
        kept = BlobStore.reader(blob_root).get_json(str(row["compact"]), verify=True)
    except (KeyError, OSError, ValueError):
        return {}
    report = ((kept.get("rung_terminal") or {}).get("quiet") or {}).get("report") or {}
    course, history = (report.get("effort") or {}).get("course") or [], kept.get("sampling_checkpoints") or []
    sweeps = course[-1]["to"] if course else int(kept.get("cumulative_sweeps") or 0) or None
    return {**({"ended": {"words": report.get("words"), "closed": report.get("closed"), "energy": report.get("energy"), "above": report.get("above_the_lowest"), "there_from": report.get("there_from_sweep"), "sweeps": sweeps}} if report else {}),
            **({"engines": told_course(course, studys_engine(repo, run))} if course else {}),
            **({"decisions": decisions_of({"n": int(run["n"]), "multiplier": 0, "history": history}, spec, asked_of(run))} if history else {})}


def asked_of(run: dict) -> dict | None:
    asked = json.loads(run["spec_json"]) if isinstance(run["spec_json"], str) else run["spec_json"] or {}
    return (asked.get("execution") or {}).get("one_shot")


def spent_on(repo, job_id: str, status: str) -> dict:
    row = repo.conn.execute("SELECT COALESCE(SUM(wall_seconds) FILTER (WHERE finished_utc IS NOT NULL),0) AS before, MAX(started_utc) FILTER (WHERE finished_utc IS NULL) AS since FROM attempts WHERE job_id=?",
                            (str(job_id),)).fetchone()
    return {"before": round(float(row["before"] or 0.0), 1), "since": row["since"] if status == "leased" else None}


def line_of(repo, job_id: str, state: str) -> dict:
    from graph_scale_dynamics.operations import held_runs
    found = held_runs.in_line(repo, job_id) if state == WAITS else None
    first = found is not None and found["first"]
    return {"first": first, "but": None if found is None else found["but"], "press": None if first else PRESS_AT.get(state)}


def press(repo, body: dict) -> dict:
    from graph_scale_dynamics.operations import held_runs
    presses, wanted = {STOP: held_runs.pause, START: held_runs.go_on, TO_THE_FRONT: held_runs.to_the_front}, str(body.get("press") or "")
    if wanted not in presses:
        raise ValueError(f"a run is told to {', '.join(presses)}, not {wanted!r}")
    return presses[wanted](repo, str(body.get("job") or ""))


def videos_of(repo, run: dict, video: Path | None) -> dict:
    from graph_scale_dynamics.operations import films
    law, mine = str(run["candidate_id"]), (int(run["n"]), str(run["start"]), int(run["seed"]))
    same = lambda one: (int(one["n"] or 0), str(one["start"]), int(one["seed"] or 0)) == mine  # noqa: E731
    every = [film for film in films.films_of(repo, law, so_far=True) if same(film)]
    there = None if video is None or not Path(video).is_dir() else films.in_video(video, law)
    return {"kept": [one for one in films.shelf(every, there) if same(one)],
            "films": [{key: film.get(key) for key in ("attempt", "status", "n", "start", "seed", "sweep", "left", "waits", "error", films.FIRST_ENDS)} for film in films.timed(repo, every) if film["status"] in (*films.OPEN, films.REFUSED, films.FAILED)]}


def reading(repo, job_id: str, *, blob_root=None, video: Path | None = None, have: str | None = None) -> dict:
    from graph_scale_dynamics.operations import films, held_runs, law_code, names
    from graph_scale_dynamics.research import degree_screen, shape_so_far
    run = run_of(repo, job_id)
    law, n = str(run["candidate_id"]), int(run["n"])
    held = repo.conn.execute("SELECT spec_json FROM candidate_specs WHERE candidate_id=?", (law,)).fetchone()
    spec, state = json.loads(held["spec_json"]) if held is not None else {}, held_runs.state_of(repo, run["job_id"])
    saved = None if state == OVER else saved_of(blob_root, run["job_id"], n)
    lowest = degree_screen.floor_per_node(spec, n) if spec else None
    out = {"contract": CONTRACT, "said": SAID, "job": run["job_id"], "law": law, "name": law_code.name(law, names.law_numbers(repo).get(law)), "campaign": str(run["campaign_id"]), "spec": spec or None, "n": n, "start": str(run["start"]), "seed": int(run["seed"]), "in_motion": n <= motion.LARGEST,
           "state": state, "status": str(run["status"]), "asked_by": run["requested_by"], "asked_utc": run["created_utc"], "spent": spent_on(repo, run["job_id"], str(run["status"])), "line": line_of(repo, run["job_id"], state),
           "lowest": lowest, "saved": None, "not_saved": None, "graph": None, "curves": None, "decisions": None, "engines": None, "ended": None, "videos": videos_of(repo, run, video)}
    if state == OVER:
        return dict(out, **ended_as(repo, blob_root, run, spec))
    if saved is None:
        return dict(out, not_saved=f"a graph of more than {READ_TO:,} nodes is not read here" if n > READ_TO else films.NOT_SAVED)
    sweep = saved["moves"] // n
    out["saved"] = {"at": saved["at"], "moves": saved["moves"], "sweeps": sweep, "seconds": round(saved["seconds"], 1), "energy": saved["energy"], "h": saved["energy"] / n, "above": None if lowest is None else saved["energy"] / n - lowest,
                    "edges": len(saved["edges"]), "mean_degree": 2.0 * len(saved["edges"]) / n, "graph": saved["graph"], "video": films.attempt_id(law, n, str(run["start"]), int(run["seed"]), sweep)}
    key = (run["job_id"], saved["graph"])
    return dict(out, graph=in_motion(saved, n, key, have, shape_so_far.degree_of(spec)) if n <= motion.LARGEST else graph_of(saved, n, key, have), curves=curves(saved["trajectory"], n, saved), decisions=decisions_of(saved, spec, asked_of(run), saves_seen(run["job_id"], saved["moves"] / n, float(saved["seconds"]))), engines=engines_of(saved, studys_engine(repo, run)))


def way_of(repo, job_id: str, *, var: Path | None, blob_root=None, held: str | None = None, after: int = 0) -> dict:
    from graph_scale_dynamics.operations import films, held_runs, run_films, run_motion
    run = run_of(repo, job_id)
    law, n, start, seed = str(run["candidate_id"]), int(run["n"]), str(run["start"]), int(run["seed"])
    if n > motion.LARGEST:
        raise ValueError(f"a graph of more than {motion.LARGEST:,} nodes is not shown in motion")
    over = held_runs.state_of(repo, run["job_id"]) == OVER
    found = None if over else saved_of(blob_root, run["job_id"], n)
    film = run_films.film_of(blob_root, run["job_id"]) if over and blob_root is not None else (found or {}).get("film")
    if film and (frames := motion.split(film)[1]):
        return run_motion.told(f"filmed-{run['job_id']}", n, frames, motion.sweeps_of(frames[-1]) if over else found["moves"] / n, held=held, after=after, ended=over, state="whole")
    found = films.record_of(repo, law, n, start, seed) if over else found
    spec = repo.conn.execute("SELECT spec_json FROM candidate_specs WHERE candidate_id=?", (law,)).fetchone()
    if var is None or spec is None or found is None or int(found.get("moves") or 0) < n:
        return {"contract": run_motion.CONTRACT, "state": None, "count": 0}
    engine, rules = films.maker_on(repo, seed, run["job_id"])
    goal = {"moves": int(found["moves"]), **({"record": {key: found.get(key) for key in films.RECORD_KEPT}} if over else {"graph": found["graph"]})}
    return run_motion.reading(var, {"spec": dsl.normalize(json.loads(spec["spec_json"])), "n": n, "seed": seed, "start": start, "label": found.get("init"), "engine": engine, "rules": rules, "goal": goal}, held=held, after=after)


def ask_for_video(repo, job_id: str, *, blob_root=None, video: Path | None = None) -> dict:
    from graph_scale_dynamics.operations import films
    run = run_of(repo, job_id)
    found = films.ask_so_far(repo, run["job_id"], saved=saved_of(blob_root, run["job_id"], int(run["n"])), video=video)
    if found.get("refused"):
        raise ValueError(found["refused"])
    return dict(found, said=f"a video of the run as far as sweep {found['sweep']:,} is asked for; the run goes on" if found["asked"] else f"the video as far as sweep {found['sweep']:,} is there already, or on its way: the run has saved nothing since")


__all__ = ["CONTRACT", "DRAWING", "READ_TO", "SAID", "ask_for_video", "curves", "decisions_of", "drawn", "drawn_beside", "ended_as", "engines_of", "graph_of", "in_motion", "line_of", "press", "reading", "run_of", "saved_file", "saved_of", "sheets_of", "spent_on", "studys_engine", "surface", "told_course", "videos_of", "way_of", "worked_out"]
