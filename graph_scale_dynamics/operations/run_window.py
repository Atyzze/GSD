from __future__ import annotations

import functools
import gzip
import importlib
import importlib.util
import json
import math
import threading
from collections import OrderedDict
from pathlib import Path

CONTRACT = "gsd-run-window-1"
DRAWN_TO, READ_TO = 1024, 65536
POINTS = 320
LOOKS = 6
KEPT_STATES = 6
HOLDING = "graph_scale_dynamics.operations.held_runs"
WAITS, RUNS_NOW, PAUSED, SAVING, ENDED, OVER = "waiting", "running", "paused", "saving", "ended", "over"
PRESSES = {"pause": (WAITS, RUNS_NOW), "go_on": (SAVING, PAUSED, ENDED), "end": (WAITS, RUNS_NOW, SAVING, PAUSED)}
NOT_IN_THIS_BUILD = "one run cannot be paused or ended by itself in this build yet"
TOO_LARGE = f"a graph of more than {DRAWN_TO:,} nodes is not drawn here"
SAID = ("a run under way as it was last saved: its graph laid out as a video lays it out, its energy, links, largest piece and share of moves taken over its sweeps, how far its energy stands above the lowest any graph has under its law where that is known, "
        "and whether its graph is a closed sheet already (research/closed_sheets.py). A run saves itself at the end of each stretch, each twice as long as the one before, and whenever it is paused or stopped. Nothing here says whether it will settle")
_LOCK = threading.Lock()
_STATES: OrderedDict[tuple, dict] = OrderedDict()
_GRAPHS: OrderedDict[tuple, dict] = OrderedDict()
_SURFACES: OrderedDict[tuple, dict] = OrderedDict()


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


def holding():
    return importlib.import_module(HOLDING) if importlib.util.find_spec(HOLDING) is not None else None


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
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        state = json.load(handle, object_hook=unpacking({}))
    if state.get("contract") != RESUME_CONTRACT or len(state["checkpoint"].get("chains") or []) != 1:
        return None
    [chain], inside = state["checkpoint"]["chains"], state["checkpoint"].get("in_segment") or {}
    edges = [(int(u), int(v)) for u, v in chain["edge_list"]]
    return {"at": state.get("saved_utc"), "moves": int(inside.get("next_move") or state["checkpoint"]["cumulative_moves"]), "seconds": float(state.get("seconds_spent") or 0.0), "edges": edges, "graph": F.graph_digest(edges),
            "energy": float(chain["energy"]), "peak_edges": int(chain.get("peak_edge_count") or len(edges)), "init": chain.get("init"), "start": chain.get("start"), "trajectory": chain.get("trajectory") or [],
            "history": state.get("history") or [], "multiplier": int(state.get("multiplier") or 0), "consecutive": int(state.get("consecutive") or 0)}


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


def drawn(saved: dict, n: int, key: tuple) -> dict:
    def lay() -> dict:
        import numpy as np
        from graph_scale_dynamics.research import film as F
        edges = np.array(saved["edges"], dtype=np.int64).reshape(-1, 2)
        laid = F.layouts([{"edges": edges, "energy": saved["energy"], "sweeps": 1, "proposed": 1, "accepted": 0}], int(n))[0]
        counts = np.bincount(laid["degrees"]) if int(n) else []
        return {"place": [[round(float(x), 4), round(float(y), 4)] for x, y in laid["place"]], "degrees": [int(degree) for degree in laid["degrees"]],
                "key": [{"degree": degree, "nodes": int(count), "colour": F.colour_of(degree)} for degree, count in enumerate(counts) if count]}
    return _kept(_GRAPHS, key, lay)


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


def looks_of(saved: dict, spec: dict) -> dict:
    declared = int((spec.get("dynamics") or {}).get("sweeps") or 1)
    rows = [{"sweeps": int(row.get("cumulative_sweeps") or 0), "settled": bool(row.get("passed")),
             "still": next((str(failure.get("detail") or "").split(": ", 1)[-1] for failure in row.get("failures") or [] if failure.get("code") == "STILL_CHANGING"), None)} for row in saved["history"][-LOOKS:]]
    return {"rows": rows, "next": declared * saved["multiplier"] if saved["multiplier"] else None, "settled_running": saved["consecutive"]}


def spent_on(repo, job_id: str, status: str) -> dict:
    row = repo.conn.execute("SELECT COALESCE(SUM(wall_seconds) FILTER (WHERE finished_utc IS NOT NULL),0) AS before, MAX(started_utc) FILTER (WHERE finished_utc IS NULL) AS since FROM attempts WHERE job_id=?",
                            (str(job_id),)).fetchone()
    return {"before": round(float(row["before"] or 0.0), 1), "since": row["since"] if status == "leased" else None}


def state_of(repo, run: dict) -> str:
    held = holding()
    if held is not None:
        return str(held.state_of(repo, run["job_id"]))
    return {"leased": RUNS_NOW, "queued": WAITS}.get(str(run["status"]), ENDED if run["status"] == "cancelled" else OVER)


def presses_of(repo, state: str) -> dict[str, dict]:
    can = holding() is not None
    return {press: {"shown": state in states, "why": None if can else NOT_IN_THIS_BUILD} for press, states in PRESSES.items()}


def press(repo, body: dict) -> dict:
    held, wanted = holding(), str(body.get("press") or "")
    if wanted not in PRESSES:
        raise ValueError(f"a run is told to {', '.join(PRESSES)}, not {wanted!r}")
    if held is None:
        raise ValueError(NOT_IN_THIS_BUILD)
    return dict(getattr(held, wanted)(repo, str(body.get("job") or "")))


def videos_of(repo, run: dict, video: Path | None) -> dict:
    from graph_scale_dynamics.operations import films
    law, mine = str(run["candidate_id"]), (int(run["n"]), str(run["start"]), int(run["seed"]))
    same = lambda one: (int(one["n"] or 0), str(one["start"]), int(one["seed"] or 0)) == mine  # noqa: E731
    every = [film for film in films.films_of(repo, law, so_far=True) if same(film)]
    there = None if video is None or not Path(video).is_dir() else films.in_video(video, law)
    return {"kept": [one for one in films.shelf(every, there) if same(one)],
            "films": [{key: film.get(key) for key in ("attempt", "status", "n", "start", "seed", "sweep", "left", "waits", "error", films.FIRST_ENDS)} for film in films.timed(repo, every) if film["status"] in (*films.OPEN, films.REFUSED, films.FAILED)]}


def reading(repo, job_id: str, *, blob_root=None, video: Path | None = None) -> dict:
    from graph_scale_dynamics.operations import films, law_code, names
    from graph_scale_dynamics.research import degree_screen
    run = run_of(repo, job_id)
    law, n = str(run["candidate_id"]), int(run["n"])
    held = repo.conn.execute("SELECT spec_json FROM candidate_specs WHERE candidate_id=?", (law,)).fetchone()
    spec, state = json.loads(held["spec_json"]) if held is not None else {}, state_of(repo, run)
    saved = None if state == OVER else saved_of(blob_root, run["job_id"], n)
    lowest = degree_screen.floor_per_node(spec, n) if spec else None
    out = {"contract": CONTRACT, "said": SAID, "job": run["job_id"], "law": law, "name": law_code.name(law, names.law_numbers(repo).get(law)), "campaign": str(run["campaign_id"]), "n": n, "start": str(run["start"]), "seed": int(run["seed"]),
           "state": state, "status": str(run["status"]), "asked_by": run["requested_by"], "asked_utc": run["created_utc"], "spent": spent_on(repo, run["job_id"], str(run["status"])), "presses": presses_of(repo, state),
           "lowest": lowest, "saved": None, "not_saved": None, "graph": None, "curves": None, "looks": None, "videos": videos_of(repo, run, video)}
    if saved is None:
        return dict(out, not_saved=None if state == OVER else f"a graph of more than {READ_TO:,} nodes is not read here" if n > READ_TO else films.NOT_SAVED)
    sweep = saved["moves"] // n
    out["saved"] = {"at": saved["at"], "moves": saved["moves"], "sweeps": sweep, "seconds": round(saved["seconds"], 1), "energy": saved["energy"], "h": saved["energy"] / n, "above": None if lowest is None else saved["energy"] / n - lowest,
                    "edges": len(saved["edges"]), "mean_degree": 2.0 * len(saved["edges"]) / n, "graph": saved["graph"], "video": films.attempt_id(law, n, str(run["start"]), int(run["seed"]), sweep)}
    key = (run["job_id"], saved["graph"])
    out["graph"] = dict(dict(drawn(saved, n, key), edges=saved["edges"]) if n <= DRAWN_TO else {"too_large": TOO_LARGE}, sheets=surface(saved, n, key))
    return dict(out, curves=curves(saved["trajectory"], n, saved), looks=looks_of(saved, spec))


def ask_for_video(repo, job_id: str, *, blob_root=None, video: Path | None = None) -> dict:
    from graph_scale_dynamics.operations import films
    run = run_of(repo, job_id)
    found = films.ask_so_far(repo, run["job_id"], saved=saved_of(blob_root, run["job_id"], int(run["n"])), video=video)
    if found.get("refused"):
        raise ValueError(found["refused"])
    return dict(found, said=f"a video of the run as far as sweep {found['sweep']:,} is asked for; the run goes on" if found["asked"] else f"the video as far as sweep {found['sweep']:,} is there already, or on its way: the run has saved nothing since")


__all__ = ["CONTRACT", "DRAWN_TO", "NOT_IN_THIS_BUILD", "PRESSES", "READ_TO", "SAID", "ask_for_video", "curves", "drawn", "holding", "looks_of", "press", "presses_of", "reading", "run_of", "saved_file", "saved_of", "sheets_of", "spent_on", "state_of", "surface", "videos_of"]
