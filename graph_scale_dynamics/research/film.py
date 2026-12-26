from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import time
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np

from graph_scale_dynamics.research import film_pace

CONTRACT = "gsd-film-11"
STAGES = 220
QUIET = 1000
DOUBLINGS = 5
NOISE = 2.0
STEADY = 1.5
FEWEST_STAGES = 6
UNSETTLED, SO_FAR = "unsettled", "so far"
ENDS = {"empty": "the end: no edge is left", "lowest": "the end: no graph has a lower energy under this law",
        "quiet": "the end: no move taken for the last {quiet:,} sweeps", "settled": "the end: it only shakes about one level now",
        UNSETTLED: "the run ends here, still changing", SO_FAR: "the run as far as it had come when it was saved; whether it settles is not known"}
SAME = 1e-9
STEPS = 8
FADE = 3
HOLD = 90
RESTS, REST_STEPS, REST_WORK, AT_REST = 15, (150, 4000), 8e8, 1e-5
FULL_AT, SMALLEST = 0.25, 0.25
ENCODER_THREADS = 2
FPS = 30
PIECE_SECONDS, KEPT_EVERY_SECONDS, KEPT_SHARE = 1.0, 30.0, 0.05
POINTS_A_PIECE = 2
MORPH_KEPT = 0.5
SETTLE = 40
LAID_FROM = 12
PIECES_APART = 1.0
TURNS = 64
FOLLOW = 12
AT_A_TIME = 256
WIDTH, HEIGHT, PLOT, TOP, STRIP, EDGE = 1080, 1350, 900, 172, 186, 24
ROWS_FROM, COUNTERS = 140, (1067, 1088, 1110)
UNDER, SWEEP_AT, MARKS_AT, BUILD_AT = 54, 1316, 1335, 18
SWEEP_SIZE, MARK_SIZE, MARKS_APART, POINTER, TICK = 12.5, 9.5, 16, 5, 26
QUARTERS = (0.25, 0.5, 0.75)
LABEL_PREFIX = "family_"
SHOWN = {"given": "random"}
CALLED_BEFORE = {"tesseract": "4D"}
EMPTY, GIVEN = "empty", "given"
BACKGROUND = "#000000"
COLOURS = ("#73737f", "#5999ff", "#4dd9bf", "#ffb340", "#ff594d")
MORE_COLOURS = ("#8a5cff", "#d7ff3d", "#ffffff", "#ff8ad8")
KEY_MOST = 14
KEYS_APART = 24
CHANGES_ENOUGH = 20
SAID = ("a film of one chain of a law: its seed run again by the engine from its start to the moves its record ran, the graph read at "
        "stages spaced evenly in the logarithm of the sweeps, its first 64 sweeps in steps of a few moves and slower the more its degrees change (research/film_pace.py); refused where the stage at the record's last move is not "
        "the record's end, and no sweep is run past it: after it the drawing alone has four seconds to come to rest, and the last frame is the graph the probes read. No words mark the end on the picture: its curves lie flat. How the run ended is kept beside the film: no edge is left, "
        "its energy has stood at the lowest any graph can have under its law, no move was taken for as long as it had run before and 1,000 sweeps "
        "at the least, it settled, or it was still changing; a dot's colour is its node's degree, counted in a key; "
        "each piece of twelve nodes or more laid out until it settles, the smaller ones on a ring round them, the dots moved only "
        "between stages that keep at least half their edges, else a cut with a "
        "short fade; under the graph four curves over its sweeps, the mean degree, the largest piece, the share of moves accepted and, dashed, the share of swaps among the last 20 of those or more; the law page's name, composition and rows at the top, the share of its moves that are local always among them, with the dimension and the mean degree of the graph it starts from, and the build that drew it in the corner; the sweep stands under the curves and goes along with their upright line, and beside it, from the first frame on, "
        "the sweeps at a quarter, half and three quarters of their logarithmic width and the last sweep at its end; the last frame is the file's cover, which a file manager shows")


@lru_cache(maxsize=256)
def _marks(sweeps: int, stages: int) -> tuple[int, ...]:
    grid = np.exp(np.linspace(0.0, math.log(sweeps), stages))
    return tuple(sorted({max(1, int(round(x))) for x in grid} | {sweeps}))


def marks(sweeps: int, stages: int = STAGES) -> list[int]:
    if int(sweeps) < 1:
        raise ValueError("a film needs at least one sweep")
    return list(_marks(int(sweeps), int(stages)))


def family_of(label: str) -> str:
    label = str(label)
    return label[len(LABEL_PREFIX):] if label.startswith(LABEL_PREFIX) else label


def starts_for(start: str, label: str | None, n: int, seed: int) -> dict:
    from graph_scale_dynamics.scaleflow.one_shot import given_start_of_the_chunk, starts_of_the_chunk
    if start == EMPTY:
        return {}
    if not label:
        raise ValueError(f"the {start} start's record names no family to build it from")
    family = family_of(label)
    if start == GIVEN:
        return {"given_start": given_start_of_the_chunk({"family": family}, None, int(n), int(seed))}
    return {"more_given": starts_of_the_chunk([{"name": str(start), "family": family}], None, int(n), int(seed))}


def work_of(n: int) -> dict:
    from graph_scale_dynamics.research import planted_control
    return {"work_weights": planted_control.survey(int(n))["weights"]}


def _told(progress, phase: str, done: int, of: int) -> None:
    if progress is not None:
        progress(phase, int(done), int(of))


class Until:
    def __init__(self, runner, move: int):
        self.runner, self.move = runner, int(move)

    def __getattr__(self, name):
        return getattr(self.__dict__["runner"], name)

    def __call__(self, ctx, rng, state, energy, points, *, start_move=0, **more):
        whole = int(ctx.total_moves)
        if not int(start_move) < self.move < whole:
            return self.runner(ctx, rng, state, energy, points, start_move=start_move, **more)
        ctx.total_moves = self.move
        try:
            *held, ended = self.runner(ctx, rng, state, energy, points, start_move=start_move, **more)
        finally:
            ctx.total_moves = whole
        return *held, ended or {"reason": "stop_requested", "at_move": self.move - 1}


def by_the_reference(wrapped):
    from graph_scale_dynamics.engine import engine
    from graph_scale_dynamics.services.worker import law_at_size
    return lambda spec, n, seed, **given: law_at_size.simulation(spec, n, seed, chain_runner=wrapped(engine.run_chain), **given)


def without_its_course(checkpoint: dict) -> dict:
    return dict(checkpoint, chains=[dict(chain, trajectory=(chain.get("trajectory") or [])[-1:]) for chain in checkpoint["chains"]])


class Chain:

    def __init__(self, spec: dict, n: int, seed: int, start: str, label: str | None, engine=None):
        from graph_scale_dynamics.services.worker import law_at_size
        self.run, self.spec, self.n, self.seed, self.start = law_at_size.simulation if engine is None else engine.run_simulation, spec, int(n), int(seed), str(start)
        self.with_runner, self.rules = getattr(engine, "with_runner", by_the_reference), getattr(engine, "rules", None)
        self.given = {**starts_for(start, label, n, seed), **work_of(n), "only": str(start)}
        self.checkpoint, self.at, self.pace = None, 0, None

    def to(self, sweeps: int, told=None) -> dict:
        while told is not None and self.pace is not None and self.at + max(1, int(PIECE_SECONDS * self.pace)) < int(sweeps):
            self._on(self.at + max(1, int(PIECE_SECONDS * self.pace)))
            told(self.at)
        stage = self._on(int(sweeps))
        if told is not None:
            told(self.at)
        return stage

    def until(self, moves: int) -> dict:
        run = self.with_runner(lambda runner: Until(runner, moves))
        envelope = run(self.spec, self.n, self.seed, target_sweeps=int(moves) // self.n + 1, resume_checkpoint=self.checkpoint, **self.given)
        return self._stage(envelope["sampling_checkpoint"], int(moves) / self.n)

    def _on(self, sweeps: int) -> dict:
        began, before = time.monotonic(), self.at
        envelope = self.run(self.spec, self.n, self.seed, target_sweeps=int(sweeps), resume_checkpoint=self.checkpoint, record_points=POINTS_A_PIECE, **self.given)
        if envelope.get("stopped"):
            ended = envelope["termination"]
            raise ValueError(f"the run made again stopped at move {int(ended['at_move']) + 1:,} of {int(sweeps) * self.n:,} ({ended['reason']}): its graph there is not that of sweep {int(sweeps):,}")
        self.checkpoint, self.at = without_its_course(envelope["sampling_checkpoint"]), int(sweeps)
        self.pace = max(1, self.at - before) / max(1e-6, time.monotonic() - began)
        return self._stage(self.checkpoint, int(sweeps))

    def _stage(self, checkpoint: dict, sweeps) -> dict:
        from graph_scale_dynamics.engine.engine import units_of_an_accounting
        block = next((c for c in checkpoint["chains"] if c.get("start") == self.start), None)
        if block is None:
            raise ValueError(f"the run has no chain from the {self.start} start")
        return {"sweeps": sweeps, "edges": np.array(block["edge_list"], dtype=np.int64).reshape(-1, 2), "energy": float(block["energy"]),
                "work": units_of_an_accounting(block.get("accounting"), self.given["work_weights"]),
                "swaps": int((block.get("accepted") or {}).get("swap") or 0), **{side: sum(int(v) for v in (block.get(side) or {}).values()) for side in ("proposed", "accepted")}}


def replay(chain: Chain, sweeps: int, stages: int = STAGES, *, progress=None, kept: Path | None = None, key: str = "") -> list[dict]:
    targets = marks(sweeps, stages)
    out = [] if kept is None else taken_up(kept, chain, targets, key)
    saved, cost = [time.monotonic()], [0.0]
    _told(progress, "replay", chain.at, targets[-1])

    def told(at: int) -> None:
        now = time.monotonic()
        if kept is not None and now - saved[0] >= max(KEPT_EVERY_SECONDS, cost[0] / KEPT_SHARE):
            keep(kept, chain, out, key)
            saved[0] = time.monotonic()
            cost[0] = saved[0] - now
        try:
            _told(progress, "replay", at, targets[-1])
        except Exception:
            if kept is not None:
                keep(kept, chain, out, key)
            raise
    for target in targets[len(out):]:
        out.append(chain.to(target, told if progress is not None or kept is not None else None))
    return out


def keep(path: Path, chain: Chain, run: list[dict], key: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ends = np.cumsum([0, *(len(stage["edges"]) for stage in run)])
    held = {"contract": CONTRACT, "key": key, "at": chain.at, "checkpoint": chain.checkpoint, "stages": [{name: value for name, value in stage.items() if name != "edges"} for stage in run]}
    partial = path.with_name(path.name + ".partial")
    with open(partial, "wb") as out:
        np.savez(out, ends=ends, edges=np.concatenate([stage["edges"] for stage in run] or [np.empty((0, 2), dtype=np.int64)]), held=np.frombuffer(json.dumps(held).encode(), dtype=np.uint8))
    os.replace(partial, path)


def taken_up(path: Path, chain: Chain, targets: list[int], key: str) -> list[dict]:
    try:
        with np.load(path, allow_pickle=False) as found:
            held, ends, edges = json.loads(found["held"].tobytes()), found["ends"], found["edges"]
        if (held["contract"], held["key"]) != (CONTRACT, key) or [stage["sweeps"] for stage in held["stages"]] != targets[:len(held["stages"])] or not 0 < int(held["at"]) <= targets[-1]:
            return []
        run = [dict(stage, edges=edges[a:b]) for stage, a, b in zip(held["stages"], ends, ends[1:], strict=False)]
    except (OSError, ValueError, KeyError, TypeError, EOFError, zipfile.BadZipFile):
        return []
    chain.checkpoint, chain.at = held["checkpoint"], int(held["at"])
    return run


def with_its_opening(spec: dict, chain: Chain, run: list[dict], stages: int = STAGES) -> list[dict]:
    same = max((stage for stage in run if stage["sweeps"] <= film_pace.OPENING_SWEEPS and float(stage["sweeps"]).is_integer()), key=lambda stage: stage["sweeps"], default=run[0])
    fine = film_pace.opening(spec, chain.n, chain.seed, chain.given, same["sweeps"], chain.rules)
    if sorted(map(tuple, same["edges"].tolist())) != sorted(map(tuple, fine[-1]["edges"].tolist())):
        raise ValueError("the opening's moves are not the run's")
    grid = math.log(max(2, run[-1]["sweeps"])) / max(1, stages - 1)
    return film_pace.chosen(fine, chain.n, grid) + [stage for stage in run if stage["sweeps"] > fine[-1]["sweeps"]]


def before_a_doubling(run: list[dict]) -> dict:
    return next((stage for stage in reversed(run) if 2 * stage["sweeps"] <= run[-1]["sweeps"]), run[0])


def edges_changing(run: list[dict]) -> bool:
    now, then = len(run[-1]["edges"]), len(before_a_doubling(run)["edges"])
    return abs(now - then) > NOISE * math.sqrt(max(now, then))


def energy_falling(run: list[dict]) -> bool:
    from graph_scale_dynamics.measurements.certificate import widened_line
    return any(_falls(widened_line, [stage for stage in run if span * stage["sweeps"] >= run[-1]["sweeps"]]) for span in (2, 2 ** DOUBLINGS))


def _falls(line_of, late: list[dict]) -> bool:
    if len(late) < FEWEST_STAGES:
        return False
    line = line_of(np.log2([stage["sweeps"] for stage in late]), [stage["energy"] for stage in late])
    return line is not None and line["drift"] < 0 and line["z"] > NOISE


def shares_taken(run: list[dict], doublings: int = DOUBLINGS) -> list[float]:
    ends = [next((stage for stage in reversed(run) if 2 ** back * stage["sweeps"] <= run[-1]["sweeps"]), run[0]) for back in range(doublings + 1)]
    return [(now["accepted"] - then["accepted"]) / max(1, now["proposed"] - then["proposed"]) for now, then in zip(ends, ends[1:], strict=False)]


def swapped_of(stages: list[dict], at: int) -> float | None:
    now, nothing = stages[at], {"accepted": 0, "swaps": 0}
    if now.get("swaps") is None or not now["accepted"]:
        return None
    since = next((before for before in reversed(stages[:at]) if before.get("swaps") is not None and now["accepted"] - before["accepted"] >= CHANGES_ENOUGH), nothing)
    return (now["swaps"] - since["swaps"]) / (now["accepted"] - since["accepted"])


def moves_unsteady(run: list[dict]) -> bool:
    shares = shares_taken(run)
    return max(shares) > STEADY * min(shares)


def still_changing(run: list[dict]) -> bool:
    return edges_changing(run) or energy_falling(run) or moves_unsteady(run)


def quiet_for(run: list[dict]) -> int:
    first = next(stage for stage in run if stage["accepted"] == run[-1]["accepted"])
    return int(run[-1]["sweeps"] - first["sweeps"])


def lowest_for(run: list[dict], lowest: float | None, n: int) -> int:
    if lowest is None:
        return 0
    held = None
    for stage in reversed(run):
        if stage["energy"] / int(n) > float(lowest) + SAME * max(1.0, abs(float(lowest))):
            break
        held = stage
    return 0 if held is None else int(run[-1]["sweeps"] - held["sweeps"])


def how_it_ends(run: list[dict], lowest: float | None, n: int) -> str | None:
    ended, still, held = run[-1]["sweeps"], quiet_for(run), lowest_for(run, lowest, n)
    if not len(run[-1]["edges"]):
        return "empty"
    if held >= max(QUIET, ended / 5):
        return "lowest"
    if still >= max(QUIET, ended / 2):
        return "quiet"
    return None if ended < 2 * QUIET or still_changing(run) else "settled"


def ends_as(run: list[dict], lowest: float | None, n: int, *, settled: bool) -> str:
    return how_it_ends(run, lowest, n) or ("settled" if settled else UNSETTLED)


def end_said(run: list[dict], ends: str) -> str:
    return ENDS[ends].format(quiet=quiet_for(run))


def pieces(edges: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    graph = sp.coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(int(n), int(n))) if len(edges) else sp.coo_matrix((int(n), int(n)))
    _, labels = connected_components(graph, directed=False)
    degrees = np.bincount(edges.ravel(), minlength=int(n)) if len(edges) else np.zeros(int(n), dtype=np.int64)
    return labels, degrees


def end_of(edges: np.ndarray, n: int) -> dict:
    labels, degrees = pieces(edges, n)
    sizes = np.bincount(labels)
    return {"edges": int(len(edges)), "max_degree": int(degrees.max()) if len(degrees) else 0,
            "sizes": {str(size): int(count) for size, count in zip(*np.unique(sizes, return_counts=True), strict=True)}}


def differs(made: dict, record: dict) -> list[str]:
    said = []
    if None not in (record.get("accepted_moves"), made.get("accepted")) and int(record["accepted_moves"]) != made["accepted"]:
        said.append(f"{made['accepted']:,} changes made where the record made {int(record['accepted_moves']):,}")
    if record.get("final_edges") is not None and int(record["final_edges"]) != made["edges"]:
        said.append(f"{made['edges']} edges where the record ended with {record['final_edges']}")
    if record.get("max_degree") is not None and int(record["max_degree"]) != made["max_degree"]:
        said.append(f"a largest degree of {made['max_degree']} where the record's is {record['max_degree']}")
    histogram = ((record.get("census") or {}).get("components") or {}).get("size_histogram")
    if histogram is not None and {str(k): int(v) for k, v in histogram.items()} != made["sizes"]:
        said.append(f"pieces {made['sizes']} where the record's are {histogram}")
    return said


def graph_digest(edges) -> str:
    pairs = sorted((min(int(u), int(v)), max(int(u), int(v))) for u, v in edges)
    return hashlib.sha256(json.dumps(pairs, separators=(",", ":")).encode("utf-8")).hexdigest()


def kept_share(before: np.ndarray, after: np.ndarray, n: int) -> float:
    if not len(after):
        return 1.0
    one = set((before[:, 0] * int(n) + before[:, 1]).tolist()) if len(before) else set()
    two = (after[:, 0] * int(n) + after[:, 1]).tolist()
    return sum(1 for key in two if key in one) / len(two)


def classical(distances: np.ndarray) -> np.ndarray:
    from scipy.sparse.linalg import LinearOperator, eigsh
    count = len(distances)
    if count < 8:
        centre = np.eye(count) - 1.0 / count
        values, vectors = np.linalg.eigh(-0.5 * centre @ (distances ** 2) @ centre)
    else:
        squared = distances ** 2
        means = squared.mean(0)

        def centred(x: np.ndarray) -> np.ndarray:
            x = x.reshape(count)
            return -0.5 * (squared @ x - means * x.sum() - means @ x + means.mean() * x.sum())

        values, vectors = eigsh(LinearOperator((count, count), matvec=centred, dtype=np.float64), k=2, which="LA",
                                v0=np.random.RandomState(7).uniform(-1, 1, count))
    order = np.argsort(values)[::-1][:2]
    return vectors[:, order] * np.sqrt(np.maximum(values[order], 1e-9))


def settling(distances: np.ndarray, start: np.ndarray):
    from scipy.linalg import cho_factor, cho_solve
    from scipy.spatial.distance import cdist
    pulls = np.divide(1.0, distances, out=np.zeros_like(distances), where=distances > 0)
    held = -(pulls ** 2)
    np.fill_diagonal(held, 0.0)
    np.fill_diagonal(held, -held.sum(1))
    held += 1.0 / len(distances)
    held = cho_factor(held.T, lower=True, overwrite_a=True, check_finite=False)
    place = start
    while True:
        drawn = np.empty_like(place)
        for at in range(0, len(place), AT_A_TIME):
            here = place[at:at + AT_A_TIME]
            pull = np.maximum(cdist(here, place), 1e-9)
            np.divide(pulls[at:at + AT_A_TIME], pull, out=pull)
            drawn[at:at + AT_A_TIME] = pull.sum(1)[:, None] * here - pull @ place
        place = cho_solve(held, drawn, check_finite=False)
        yield place


def settled(distances: np.ndarray, start: np.ndarray, steps: int) -> np.ndarray:
    place = start
    for _, place in zip(range(int(steps)), settling(distances, start), strict=False):
        pass
    return place


def comes_to_rest(distances: np.ndarray, start: np.ndarray, looks: int = RESTS) -> list[np.ndarray]:
    most = int(min(REST_STEPS[1], max(REST_STEPS[0], REST_WORK / len(distances) ** 2)))
    course, gone, widest = [start], [0.0], max(1e-9, float(np.abs(start).max()))
    for _, place in zip(range(most), settling(distances, start), strict=False):
        moved = float(np.linalg.norm(place - course[-1], axis=1).max())
        course.append(place)
        gone.append(gone[-1] + moved)
        if moved < AT_REST * widest:
            break
    share = [math.sin(math.pi / 2 * look / looks) * gone[-1] for look in range(1, looks + 1)]
    return [course[min(len(course) - 1, int(np.searchsorted(gone, at)))] for at in share[:-1]] + [course[-1]]


def turned_onto(place: np.ndarray, nodes: np.ndarray, before: tuple | None) -> np.ndarray:
    place = place - place.mean(0)
    if before is None:
        return place
    common = np.intersect1d(nodes, before[0])
    if len(common) < 3:
        return place
    mine, theirs = place[np.searchsorted(nodes, common)], before[1][np.searchsorted(before[0], common)]
    left, _, right = np.linalg.svd((mine - mine.mean(0)).T @ (theirs - theirs.mean(0)))
    if np.linalg.det(left @ right) < 0:
        left[:, -1] *= -1
    return (place - mine.mean(0)) @ (left @ right)


def beside(taken: list[tuple[np.ndarray, float]], reach: float, angle: float) -> np.ndarray:
    turns = angle + np.array([(-1) ** step * ((step + 1) // 2) for step in range(TURNS)]) * 2 * math.pi / TURNS
    centres, reaches = np.array([centre for centre, _ in taken]), np.array([held for _, held in taken])
    away = float(reaches[0]) + reach + PIECES_APART
    while True:
        tried = away * np.stack([np.cos(turns), np.sin(turns)], axis=1)
        free = (np.linalg.norm(tried[:, None] - centres[None], axis=2) >= reaches[None] + reach + 0.999 * PIECES_APART).all(axis=1)
        if free.any():
            return tried[int(np.argmax(free))]
        away += PIECES_APART


def layouts(stages: list[dict], n: int, *, progress=None, far_from: int | None = None, after: dict | None = None) -> list[dict]:
    from graph_scale_dynamics.research import far_layout
    from scipy.sparse.csgraph import shortest_path
    import scipy.sparse as sp
    n = int(n)
    held = np.random.RandomState(7).uniform(-1, 1, (n, 2))
    before, out, resting = None, [], {}
    if after is not None:
        held = np.array(after["place"], dtype=np.float64)
        labels, _ = pieces(after["edges"], n)
        nodes = np.where(labels == np.bincount(labels).argmax())[0]
        before = (nodes, held[nodes])
    for place_in_run, stage in enumerate(stages):
        _told(progress, "layout", place_in_run, len(stages))
        edges = stage["edges"]
        labels, degrees = pieces(edges, n)
        sizes = np.bincount(labels)
        largest = int(sizes.argmax())
        nodes = np.where(labels == largest)[0]
        kept = kept_share(stages[place_in_run - 1]["edges"], edges, n) if place_in_run else 1.0 if after is None else kept_share(after["edges"], edges, n)
        place = np.zeros((n, 2))
        scale = 1.0
        if len(nodes) >= 3:
            graph = sp.coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(n, n)).tocsr()
            graph = graph + graph.T
            far = far_from is not None and len(nodes) > far_from
            distances = None if far else shortest_path(graph[nodes][:, nodes], unweighted=True, directed=False)
            moved, rest = kept >= MORPH_KEPT and before is not None, stage.get("rest")
            if rest == 1 and not far:
                resting[largest] = comes_to_rest(distances, held[nodes].copy())
            laid = far_layout.placed(graph[nodes][:, nodes]) if far else resting[largest][rest - 1].copy() if rest else settled(distances, held[nodes].copy() if moved else classical(distances), FOLLOW if moved else SETTLE)
            laid = turned_onto(laid, nodes, before)
            before = (nodes, laid.copy())
            place[nodes] = laid
            held[nodes] = laid
            taken, widest = [(np.zeros(2), float(np.linalg.norm(laid, axis=1).max()))], float(np.abs(laid).max())
            large = [int(piece) for piece in np.where(sizes >= LAID_FROM)[0] if piece != largest]
            for piece in sorted(large, key=lambda piece: (-sizes[piece], int(np.argmax(labels == piece)))):
                members = np.where(labels == piece)[0]
                far = far_from is not None and len(members) > far_from
                distances = None if far else shortest_path(graph[members][:, members], unweighted=True, directed=False)
                follows = moved and len(np.unique(held[members], axis=0)) == len(members)
                if rest == 1 and not far:
                    resting[piece] = comes_to_rest(distances, held[members] - held[members].mean(0))
                laid = far_layout.placed(graph[members][:, members]) if far else resting[piece][rest - 1].copy() if rest else settled(distances, held[members] - held[members].mean(0) if follows else classical(distances), FOLLOW if follows else SETTLE)
                laid -= laid.mean(0)
                reach = float(np.linalg.norm(laid, axis=1).max())
                laid += beside(taken, reach, 2 * math.pi * (members.min() / n))
                taken.append((laid.mean(0), reach))
                place[members] = held[members] = laid
                widest = max(widest, float(np.abs(laid).max()))
            scale = 0.80 * min(1.0, max(SMALLEST, math.sqrt(len(nodes) / (FULL_AT * n)))) / max(1e-9, widest)
        small = np.where((labels != largest) & (sizes[labels] < LAID_FROM))[0]
        others = sorted({int(labels[i]) for i in small}, key=lambda piece: int(np.where(labels == piece)[0].min()))
        for turn, piece in enumerate(others):
            members = np.where(labels == piece)[0]
            angle = 2 * math.pi * (members.min() / n)
            radius = 0.92 + 0.05 * ((turn % 3) / 2.0)
            centre = np.array([radius * math.cos(angle), radius * math.sin(angle)])
            for place_in_piece, node in enumerate(members):
                around = 2 * math.pi * place_in_piece / max(1, len(members))
                reach = 0.008 * math.sqrt(len(members))
                place[node] = (centre + reach * np.array([math.cos(around), math.sin(around)])) / scale
                if len(members) > 1:
                    held[node] = place[node]
        since = next((stages[at] for at in range(place_in_run - 1, -1, -1) if stage["sweeps"] - stages[at]["sweeps"] >= 1), stages[0]) if place_in_run else {"proposed": 0, "accepted": 0}
        proposed, accepted = stage["proposed"] - since["proposed"], stage["accepted"] - since["accepted"]
        out.append({"place": place * scale, "degrees": degrees, "kept": kept, "pieces": int(len(sizes)),
                    "accepted": accepted / proposed if proposed > 0 else 0.0, "swapped": swapped_of(stages, place_in_run),
                    "largest": float(len(nodes)) / n, "mean_degree": 2.0 * len(edges) / n, "junctions": int((degrees >= 3).sum()),
                    "h": stage["energy"] / n, "sweeps": stage["sweeps"]})
    return out


def dynamics_rows(spec: dict, n: int | None = None) -> list[tuple[str, str]]:
    from graph_scale_dynamics.services.worker import law_at_size
    dynamics = spec.get("dynamics") or {}
    mix = dynamics.get("move_mix") or {}
    total = sum(float(v) for v in mix.values()) or 1.0
    share = lambda x: f"{100 * x:.1f}%"
    rows = []
    if dynamics.get("zero_temperature"):
        beta = dynamics.get("beta")
        rows.append(("temperature", "zero: a move is taken only if it does not raise the energy"
                     + (f" (the beta drawn with the law, {float(beta):g}, is not used)" if beta is not None else "")))
    else:
        rows.append(("temperature", law_at_size.words(spec, n)))
    locality = float(dynamics.get("locality") or 0.0)
    rows.append(("locality", f"{locality:g}: {share(locality)} of the moves are local, a {dynamics.get('local_move') or 'toggle'} between two neighbours of a node, {share(1 - locality)} global"
                 if locality > 0 else "0: none of the moves are local, every one is global, between any two nodes"))
    rows.append(("global moves", " \u00b7 ".join(f"{kind} {share(float(mix.get(kind, 0)) / total)}" for kind in ("add", "delete", "swap"))))
    return rows


def start_said(start: str, label: str | None) -> str:
    from graph_scale_dynamics.measurements import random_starts, starts
    if start == EMPTY:
        return "0D, mean degree 0"
    family = family_of(label or "")
    lattice = starts.of_family(family) or starts.named(start)
    if lattice is not None and lattice.dimension is not None:
        return f"{lattice.dimension}D, mean degree {lattice.neighbours}"
    degree = random_starts.parse(family)
    return "" if degree is None else f"no dimension, mean degree {degree:.4g}"


def told_of_its_cooling(rows: list[tuple[str, str]], rules: dict | None) -> list[tuple[str, str]]:
    from graph_scale_dynamics.services.worker import cooled
    said = cooled.words(cooled.of(rules))
    return [(key, f"{text}, {said}") if said and key == "temperature" else (key, text) for key, text in rows]


def header(law: str, class_number: int | None, spec: dict, *, start: str, n: int, seed: int,
           init: str | None = None) -> dict:
    from graph_scale_dynamics.domain.version import BUILD_NUMBER
    from graph_scale_dynamics.operations import law_code
    from graph_scale_dynamics.research import degree_screen
    from graph_scale_dynamics.services.api.overview import law_label
    return {"name": law_code.name(law, class_number), "label": law_label(spec), "rows": dynamics_rows(spec, n),
            "terms": len(spec.get("terms") or []), "start": SHOWN.get(str(start), str(start)), "start_said": start_said(str(start), init), "n": int(n), "seed": int(seed),
            "lowest": degree_screen.floor_per_node(spec, int(n)), "build": BUILD_NUMBER}


def file_name(name: str, n: int, start: str, seed: int, sweep: int | None = None, *, shown: dict = SHOWN) -> str:
    return f"{str(name).replace(' ', '_')}_N{int(n)}_{shown.get(str(start), str(start))}_seed{int(seed)}{'' if sweep is None else f'_sweep{int(sweep)}'}.mp4"


def names_before(law: str, n: int, start: str, seed: int) -> list[str]:
    from graph_scale_dynamics.operations import law_code
    short = law_code.short(law)
    return list(dict.fromkeys(file_name(short, n, start, seed, shown=shown) for shown in (SHOWN, SHOWN | CALLED_BEFORE)))


MONO = {"family": "DejaVu Sans Mono"}
MONO_WIDE = 0.6021 * 100 / 72
LINE_COLOUR = (0.75, 0.8, 0.9)
DEGREE, PIECE, ACCEPTED, SWAPPED = "#4dd9bf", "#ffb340", "#c79bff", "#3987e5"


def wide(text: str, size: float) -> float:
    return len(text) * size * MONO_WIDE


def fitting(text: str, size: float, room: float = WIDTH - 2 * EDGE) -> float:
    return min(size, room / max(1, len(text)) / MONO_WIDE)


def inside(middle: float, text: str, size: float) -> dict:
    half = wide(text, size) / 2
    if middle - half < EDGE:
        return {"x": EDGE / WIDTH, "ha": "left"}
    return {"x": 1 - EDGE / WIDTH, "ha": "right"} if middle + half > WIDTH - EDGE else {"x": middle / WIDTH, "ha": "center"}


def quarters(first: float, last: float) -> list[tuple[float, str]]:
    told: dict[str, float] = {}
    for share in QUARTERS:
        told.setdefault(swept(round(10 ** (first + share * (last - first)), 6)), share)
    return [(share, said) for said, share in told.items()]


def last_said(sweeps: float, so_far: bool) -> str:
    said = swept(sweeps)
    return f"{said} so far" if so_far else f"{said} sweep{'' if said == '1' else 's'}"


def colour_of(degree: int) -> str:
    return COLOURS[degree] if degree < len(COLOURS) else MORE_COLOURS[(degree - len(COLOURS)) % len(MORE_COLOURS)]


def key_of(degrees: np.ndarray) -> list[tuple[str, str]]:
    counts = np.bincount(degrees)
    shown = sorted(sorted(np.nonzero(counts)[0].tolist(), key=lambda degree: (-counts[degree], degree))[:KEY_MOST])
    left = int(np.count_nonzero(counts)) - len(shown)
    return [("nodes of degree", "#999ead")] + [(f"{degree}: {counts[degree]:,}", colour_of(degree)) for degree in shown] + (
        [(f"and {left} more", "#999ead")] if left else [])


def share_said(share: float) -> str:
    percent = 100 * float(share)
    if percent <= 0:
        return "none"
    return f"{percent:.1f}%" if percent >= 1 else f"{percent:.{1 - math.floor(math.log10(percent))}f}%"


def decades_of(course: list[dict]) -> int:
    seen = [c["accepted"] for c in course if c["accepted"] > 0]
    return max(1, math.floor(-math.log10(min(seen))) + 1) if seen else 1


class Screen:

    def __init__(self, head: dict, course: list[dict]):
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.collections import LineCollection
        from matplotlib.colors import to_rgba_array
        from matplotlib.figure import Figure
        self.head = head
        self.colours = to_rgba_array([colour_of(degree) for degree in range(1 + max(int(np.max(c["degrees"])) for c in course))])
        figure = Figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=100, facecolor=BACKGROUND)
        self.canvas, self.figure = FigureCanvasAgg(figure), figure
        self.board = figure.add_axes((0, (HEIGHT - TOP - PLOT) / HEIGHT, 1, PLOT / HEIGHT), facecolor=BACKGROUND)
        self.board.set_xlim(-1.064 * WIDTH / PLOT, 1.064 * WIDTH / PLOT)
        self.board.set_ylim(-1.064, 1.064)
        self.board.axis("off")
        self.lines = [self.board.add_collection(LineCollection([], linewidths=0.8, animated=True)) for _ in range(3)]
        self.dots = None
        if head.get("build") is not None:
            self._write(WIDTH - EDGE, BUILD_AT, f"B{head['build']}", color="#777c8a", fontsize=8, ha="right")
        self._write(EDGE, 44, head["name"], color="#f2f5fa", fontsize=22)
        self._write(EDGE + wide(head["name"], 22) + 40, 44, f"from {head['start']} \u00b7 N = {head['n']:,} \u00b7 seed {head['seed']}",
                    color="#b3b8c7", fontsize=11.5)
        if head.get("start_said"):
            self._write(EDGE + wide(head["name"], 22) + 40, 70, f"the start: {head['start_said']}", color="#b3b8c7", fontsize=11.5)
        self._write(EDGE, 70, f"Hamiltonian composition \u00b7 {head['terms']} terms", color="#999ead", fontsize=9.5)
        self._write(EDGE, 98, head["label"], color="#ffdb8c", fontsize=fitting(head["label"], 14.5))
        for line, (key, text) in enumerate(head["rows"]):
            self._write(EDGE, 122 + 17 * line, key, color="#8c919f", fontsize=9)
            self._write(ROWS_FROM, 122 + 17 * line, text, color="#d1d6e0", fontsize=fitting(text, 9, WIDTH - EDGE - ROWS_FROM))
        self.state = [self._write(EDGE, y, "", color="#f2f5fa", fontsize=11, animated=True) for y in COUNTERS[:2]]
        self.wiring = self._write(EDGE, COUNTERS[2], "", fontsize=10, animated=True)
        self.key = [self._write(EDGE, HEIGHT - STRIP - 32, "", fontsize=9.5, animated=True) for _ in range(KEY_MOST + 2)]
        strip = figure.add_axes((EDGE / WIDTH, UNDER / HEIGHT, 1 - 2 * EDGE / WIDTH, (STRIP - UNDER) / HEIGHT), facecolor=BACKGROUND)
        sweeps = np.log10([max(film_pace.FIRST_LOOK, c["sweeps"]) for c in course])
        last = float(sweeps.max())
        first = float(sweeps.min()) if sweeps.min() < last else last - 1
        self.scale = first, last
        most, decades = max([c["mean_degree"] for c in course] + [1e-9]), decades_of(course)
        strip.plot(sweeps, [max(0.0, 1 + math.log10(c["accepted"]) / decades) if c["accepted"] > 0 else 0.0 for c in course],
                   color=ACCEPTED, linewidth=1.4)
        strip.plot(sweeps, [c["largest"] for c in course], color=PIECE, linewidth=1.6)
        strip.plot(sweeps, [c["mean_degree"] / most for c in course], color=DEGREE, linewidth=1.8)
        strip.plot(sweeps, [math.nan if c.get("swapped") is None else c["swapped"] for c in course], color=SWAPPED, linewidth=2.0, linestyle=(0, (3.2, 1.6)))
        marked, end, room = quarters(first, last), last_said(max(c["sweeps"] for c in course), bool(head.get("so_far"))), WIDTH - 2 * EDGE
        size = min(MARK_SIZE, *(((1 - share) * room - MARKS_APART) / (len(said) / 2 + len(end)) / MONO_WIDE for share, said in marked))
        for share, said in marked:
            strip.axvline(first + share * (last - first), ymin=-TICK / (STRIP - UNDER), color="#40444f", linewidth=1, zorder=0, clip_on=False)
            self._write(EDGE + share * room, MARKS_AT, said, color="#999ead", fontsize=size, ha="center")
        self._write(WIDTH - EDGE, MARKS_AT, end, color="#d1d6e0", fontsize=size, ha="right")
        self.now = strip.axvline(0.0, ymin=-POINTER / (STRIP - UNDER), color="#e6e6f2", linewidth=1.2, clip_on=False, animated=True)
        self.counter = self._write(EDGE, SWEEP_AT, "", color="#f2f5fa", fontsize=SWEEP_SIZE, animated=True, bbox={"facecolor": BACKGROUND, "edgecolor": "none", "pad": 1})
        strip.set_xlim(first, last)
        strip.set_ylim(-0.03, 1.05)
        strip.set_xticks([])
        strip.set_yticks([])
        for side in strip.spines.values():
            side.set_color("#40444f")
        across, floor = EDGE, f"{100 * 10.0 ** -decades:.{max(0, decades - 2)}f}%"
        keys = ((f"mean degree, 0 to {most:.2f}", DEGREE), ("largest piece, 0 to all nodes", PIECE), (f"moves accepted, {floor} to 100%, log", ACCEPTED), ("swaps among them, 0 to 100%", SWAPPED))
        size = fitting("".join(text for text, _ in keys), 9.5, WIDTH - 2 * EDGE - KEYS_APART * (len(keys) - 1))
        for text, colour in keys:
            self._write(across, HEIGHT - STRIP - 9, text, color=colour, fontsize=size)
            across += wide(text, size) + KEYS_APART
        self.canvas.draw()
        self.still = self.canvas.copy_from_bbox(figure.bbox)

    def _write(self, x: float, y: float, text: str, **style):
        return self.figure.text(x / WIDTH, 1 - y / HEIGHT, text, **MONO, **style)

    def _stand_at(self, sweep: float, renderer) -> None:
        at, (first, last), said = math.log10(max(film_pace.FIRST_LOOK, sweep)), self.scale, f"sweep {swept(sweep)}"
        self.now.set_xdata([at] * 2)
        self.counter.set(text=said, **inside(EDGE + (at - first) / (last - first) * (WIDTH - 2 * EDGE), said, SWEEP_SIZE))
        self.now.draw(renderer)
        self.counter.draw(renderer)

    def standing_at(self, picture: np.ndarray, sweep: float) -> np.ndarray:
        self.canvas.restore_region(self.still)
        self._stand_at(sweep, self.canvas.get_renderer())
        curves = HEIGHT - STRIP
        return np.concatenate([picture[:curves], np.asarray(self.canvas.buffer_rgba())[curves:, :, :3]])

    def draw(self, laid: dict, place: np.ndarray, edges: list[tuple[np.ndarray, float]], sweep: float) -> np.ndarray:
        renderer = self.canvas.get_renderer()
        self.canvas.restore_region(self.still)
        for held, (pairs, alpha) in zip(self.lines, edges, strict=False):
            if len(pairs) and alpha > 0.01:
                held.set_segments(place[pairs])
                held.set_color([(*LINE_COLOUR, alpha)])
                held.draw(renderer)
        colours = self.colours[laid["degrees"]]
        if self.dots is None:
            self.dots = self.board.scatter(place[:, 0], place[:, 1], s=13, c=colours, linewidths=0, zorder=3, animated=True)
        self.dots.set_offsets(place)
        self.dots.set_facecolor(colours)
        self.dots.draw(renderer)
        lowest = f" (lowest {self.head['lowest']:.3f})" if self.head.get("lowest") is not None else ""
        self.state[0].set_text(f"mean degree {laid['mean_degree']:.3f}  H per node {laid['h']:.3f}{lowest}")
        self.state[1].set_text(f"junctions {laid['junctions']:,}  moves accepted {share_said(laid['accepted'])}{'' if laid.get('swapped') is None or not laid['accepted'] else f", {100 * laid['swapped']:.0f}% of them swaps"}  largest piece "
                               f"{100 * laid['largest']:.1f}%  pieces {laid['pieces']:,}")
        moved = laid["kept"] >= MORPH_KEPT
        self.wiring.set_text(f"edges kept from the stage before: {100 * laid['kept']:.1f}%"
                             + ("  \u2192 moved" if moved else "  \u2192 a new wiring: cut, not moved"))
        self.wiring.set_color("#99d9b3" if moved else "#d9bfff")
        said, across = key_of(laid["degrees"]), float(EDGE)
        size = min(9.5, 9.5 * (WIDTH - 2 * EDGE) / sum(wide(text, 9.5) + 16 for text, _ in said))
        for held, (text, colour) in zip(self.key, said + [("", BACKGROUND)] * (len(self.key) - len(said)), strict=True):
            held.set(text=text, color=colour, x=across / WIDTH, fontsize=size)
            across += wide(text, size) + 16
        for artist in (*self.state, self.wiring, *self.key):
            artist.draw(renderer)
        self._stand_at(sweep, renderer)
        return np.asarray(self.canvas.buffer_rgba())[:, :, :3].copy()


def frames(head: dict, stages: list[dict], laid: list[dict], paces: list[int] | None = None):
    screen, stills = Screen(head, laid), {}
    paces = paces or [STEPS] * (len(stages) - 1)

    def still(at: int) -> np.ndarray:
        if at not in stills:
            stills.clear()
            stills[at] = screen.draw(laid[at], laid[at]["place"], [(stages[at]["edges"], 0.55)], laid[at]["sweeps"])
        return stills[at]

    for at in range(len(stages) - 1):
        nxt, steps = at + 1, paces[at]
        if laid[nxt]["kept"] >= MORPH_KEPT:
            old = {tuple(e) for e in stages[at]["edges"].tolist()}
            new = {tuple(e) for e in stages[nxt]["edges"].tolist()}
            both = np.array(sorted(old & new), dtype=np.int64).reshape(-1, 2)
            gone = np.array(sorted(old - new), dtype=np.int64).reshape(-1, 2)
            came = np.array(sorted(new - old), dtype=np.int64).reshape(-1, 2)
            for step in range(steps):
                share = step / steps
                place = (1 - share) * laid[at]["place"] + share * laid[nxt]["place"]
                shown = laid[nxt] if share > 0.5 else laid[at]
                sweep = between(laid[at]["sweeps"], laid[nxt]["sweeps"], share)
                yield screen.draw(shown, place, [(both, 0.55), (gone, 0.55 * (1 - share)), (came, 0.55 * share)], sweep)
        else:
            first = still(at)
            fade = min(FADE, steps - 1)
            for _ in range(steps - fade):
                yield first
            second = still(nxt)
            for step in range(fade):
                share = (step + 1) / (fade + 1)
                yield screen.standing_at(((1 - share) * first + share * second).astype(np.uint8), between(laid[at]["sweeps"], laid[nxt]["sweeps"], share))
    last = still(len(stages) - 1)
    for _ in range(HOLD):
        yield last


def between(one: float, other: float, share: float) -> float:
    if one == other:
        return float(other)
    return (one + film_pace.FIRST_LOOK) ** (1 - share) * (other + film_pace.FIRST_LOOK) ** share - film_pace.FIRST_LOOK


def swept(sweeps: float) -> str:
    return f"{int(sweeps):,}" if sweeps >= 100 or sweeps == int(sweeps) else f"{sweeps:.1f}" if sweeps >= 10 else f"{sweeps:.2f}"


def frames_of(stages: int) -> int:
    return (int(stages) - 1 + RESTS) * STEPS + HOLD + film_pace.USUAL_FRAMES


def drawn_of(stages: int) -> int:
    return int(stages) + film_pace.USUAL_STAGES + RESTS


def encode(pictures, path: Path, *, progress=None, of: int = 0) -> int:
    import imageio_ffmpeg
    writer = imageio_ffmpeg.write_frames(str(path), (WIDTH, HEIGHT), fps=FPS, codec="libx264", quality=None, macro_block_size=1,
                                         output_params=["-preset", "veryfast", "-tune", "animation", "-crf", "30", "-threads", str(ENCODER_THREADS)],
                                         ffmpeg_log_level="error")
    writer.send(None)
    count = 0
    try:
        for frame in pictures:
            if count % STEPS == 0:
                _told(progress, "frames", count, of)
            writer.send(np.ascontiguousarray(frame))
            count += 1
    finally:
        writer.close()
    return count


def _ffmpeg(*given) -> str:
    import imageio_ffmpeg
    done = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostdin", "-y", *map(str, given)], capture_output=True, text=True)
    if done.returncode:
        raise ValueError(f"ffmpeg: {done.stderr.strip()[-400:]}")
    return done.stdout + done.stderr


def has_cover(path: Path) -> bool:
    return "(attached pic)" in _ffmpeg("-i", path, "-map", "0:v:0", "-frames:v", 1, "-f", "null", "-")


def pictures_hash(path: Path) -> str:
    return next(line for line in _ffmpeg("-i", path, "-map", "0:v:0", "-c", "copy", "-f", "streamhash", "-").splitlines() if "SHA256=" in line)


def last_frame(path: Path, picture: Path) -> None:
    _ffmpeg("-sseof", -1, "-i", path, "-map", "0:v:0", "-update", 1, "-q:v", 2, "-f", "image2", picture)


def scaled(picture: Path, sides: dict[Path, int]) -> None:
    _ffmpeg("-i", picture, *(word for out, side in sides.items() for word in (
        "-map", "0:v:0", "-vf", f"scale={side}:{side}:force_original_aspect_ratio=decrease:flags=lanczos", "-pix_fmt", "rgb24", "-frames:v", 1,
        "-update", 1, "-f", "image2", "-c:v", "png", out)))


def cover(path: Path, *, keep: Path | None = None) -> None:
    path = Path(path)
    last, part = (path.with_name(f".{path.stem}.{os.getpid()}.cover{kind}") for kind in (".jpg", ".mp4"))
    try:
        last_frame(path, last)
        _ffmpeg("-i", path, "-i", last, "-map", "0:v:0", "-map", "1:v:0", "-c", "copy", "-disposition:v:1", "attached_pic", "-movflags", "+faststart", part)
        if pictures_hash(part) != pictures_hash(path):
            raise ValueError(f"{path.name}: its pictures did not come through whole, so the film is left as it was")
        os.replace(part, path)
        if keep is not None:
            os.replace(last, keep)
    finally:
        last.unlink(missing_ok=True)
        part.unlink(missing_ok=True)


TOO_SHORT = "the run had not made one sweep of its nodes when it was saved: there is nothing to draw yet"


def refusal(record: dict, n: int) -> str | None:
    moves = int(record.get("moves") or 0)
    if moves <= 0 or moves % int(n):
        return f"the record ran {moves} moves, not whole sweeps of {n} nodes: no film"
    if record.get("ended_at_cap"):
        return "the record ended at the mean-degree cap: a film runs the moves its record ran and cannot end it there"
    return None


def film(*, law: str, class_number: int | None, spec: dict, start: str, n: int, seed: int, record: dict, out: Path,
         stages: int = STAGES, engine=None, progress=None, kept: Path | None = None, key: str = "", so_far: dict | None = None) -> dict:
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize(spec)
    moves = int((so_far or record).get("moves") or 0)
    refused = refusal(record, n) if so_far is None else None if moves >= int(n) else TOO_SHORT
    if refused:
        raise ValueError(refused)
    clock = {"began": time.monotonic()}
    chain = Chain(spec, n, seed, start, record.get("init"), engine)
    run = replay(chain, moves // int(n), stages, progress=progress, kept=kept, key=key)
    if kept is not None:
        keep(kept, chain, run, key)
    if moves % int(n):
        run.append(chain.until(moves))
    made = end_of(run[-1]["edges"], n)
    if so_far is not None and graph_digest(run[-1]["edges"]) != so_far["graph"]:
        raise ValueError("the last graph of the run made again is not the one that was saved, link for link")
    wrong = [] if so_far is not None else differs(dict(made, accepted=run[-1]["accepted"]), record)
    if wrong:
        raise ValueError("the film's last stage is not its record's end: " + "; ".join(wrong))
    head = header(law, class_number, spec, start=start, n=n, seed=seed, init=record.get("init"))
    ends = SO_FAR if so_far is not None else ends_as(run, head["lowest"], n, settled=bool(record.get("certified")))
    head.update(end_said=end_said(run, ends), so_far=so_far is not None, rows=told_of_its_cooling(head["rows"], chain.rules))
    clock["replay"] = time.monotonic()
    drawn = with_its_opening(spec, chain, run, stages)
    paces = film_pace.paces(drawn, n, frames=(len(marks(moves // int(n), stages)) - 1) * STEPS, fps=FPS) + [STEPS] * RESTS
    drawn += [dict(run[-1], rest=look) for look in range(1, RESTS + 1)]
    laid = layouts(drawn, n, progress=progress)
    clock["layout"] = time.monotonic()
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    count = encode(frames(head, drawn, laid, paces), out, progress=progress, of=sum(paces) + HOLD)
    cover(out, keep=out.with_suffix(".jpg"))
    clock["frames"] = time.monotonic()
    said = {"contract": CONTRACT, "said": SAID, "law": law, "name": head["name"], "start": start, "n": int(n), "seed": int(seed),
            "moves": moves, **({"so_far": moves // int(n)} if so_far is not None else {}), "stages": len(drawn), "opening": len(drawn) - len(run) - RESTS, "rests": RESTS, "frames": count, "film": str(out), "end": made, "ends": ends, "end_said": head["end_said"],
            "seconds": {"replay": round(clock["replay"] - clock["began"], 3), "layout": round(clock["layout"] - clock["replay"], 3),
                        "frames": round(clock["frames"] - clock["layout"], 3)},
            "course": {key: [None if one.get(key) is None else round(float(one[key]), 8) for one in laid[:-RESTS]]
                       for key in ("sweeps", "mean_degree", "h", "junctions", "accepted", "swapped", "largest", "pieces", "kept")}}
    out.with_suffix(".json").write_text(json.dumps(said, indent=1) + "\n", encoding="utf-8")
    return said


__all__ = ["CONTRACT", "between", "Chain", "DOUBLINGS", "ENCODER_THREADS", "ENDS", "FADE", "HOLD", "MORPH_KEPT", "QUIET", "SAID", "SHOWN", "SO_FAR", "STAGES", "STEPS", "Screen", "TOO_SHORT", "UNSETTLED", "Until",
           "cover", "decades_of", "differs", "drawn_of", "dynamics_rows", "encode", "end_of", "end_said", "ends_as", "family_of", "file_name", "film", "fitting", "frames",
           "frames_of", "graph_digest", "has_cover", "header", "how_it_ends", "inside", "keep", "last_frame", "last_said", "kept_share", "layouts", "lowest_for", "marks", "names_before", "quarters", "quiet_for", "refusal", "replay", "scaled", "settled", "share_said", "start_said", "starts_for",
           "still_changing", "swept", "taken_up", "wide", "with_its_opening"]
