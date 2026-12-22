from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

CONTRACT = "gsd-film-1"
STAGES = 220
STEPS = 8
FADE = 3
HOLD = 90
FPS = 30
MORPH_KEPT = 0.5
SETTLE = 40
FOLLOW = 12
WIDTH, HEIGHT, PLOT, TOP = 1080, 1500, 1080, 250
WRAP = 110
LABEL_PREFIX = "family_"
EMPTY, GIVEN = "empty", "given"
BACKGROUND = "#0d0e12"
COLOURS = ("#73737f", "#5999ff", "#4dd9bf", "#ffb340", "#ff594d")
SAID = ("a film of one chain of a law: its seed run again by the engine from its start to the moves its record ran, the graph read at "
        "stages spaced evenly in the logarithm of the sweeps and dropped once drawn; refused where the last stage is not the record's end; "
        "each stage laid out until it settles, the dots moved only between stages that keep at least half their edges, else a cut with a "
        "short fade; the law page's name, composition, rows and paper screen at the top")


def marks(sweeps: int, stages: int = STAGES) -> list[int]:
    sweeps = int(sweeps)
    if sweeps < 1:
        raise ValueError("a film needs at least one sweep")
    grid = np.exp(np.linspace(0.0, math.log(sweeps), int(stages)))
    return sorted({max(1, int(round(x))) for x in grid} | {sweeps})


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
    found = planted_control.survey(int(n))
    return {"work_budget": int(found["budget"]) * 1000, "work_weights": found["weights"]}


def _told(progress, phase: str, done: int, of: int) -> None:
    if progress is not None:
        progress(phase, int(done), int(of))


def replay(spec: dict, n: int, seed: int, start: str, label: str | None, sweeps: int, stages: int = STAGES, *, engine=None,
           progress=None) -> list[dict]:
    from graph_scale_dynamics.engine import engine as default_engine
    run = (engine or default_engine).run_simulation
    given, work = starts_for(start, label, n, seed), work_of(n)
    out, checkpoint = [], None
    targets = marks(sweeps, stages)
    for done, target in enumerate(targets):
        _told(progress, "replay", done, len(targets))
        envelope = run(spec, int(n), int(seed), target_sweeps=int(target), resume_checkpoint=checkpoint, **given, **work)
        checkpoint = envelope["sampling_checkpoint"]
        block = next((c for c in checkpoint["chains"] if c.get("start") == start), None)
        if block is None:
            raise ValueError(f"the run has no chain from the {start} start")
        out.append({"sweeps": int(target), "edges": np.array(block["edge_list"], dtype=np.int64).reshape(-1, 2),
                    "energy": float(block["energy"]), "moves": int(((block.get("accounting") or {}).get("parts") or {}).get("moves") or 0)})
    return out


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
    if record.get("final_edges") is not None and int(record["final_edges"]) != made["edges"]:
        said.append(f"{made['edges']} edges where the record ended with {record['final_edges']}")
    if record.get("max_degree") is not None and int(record["max_degree"]) != made["max_degree"]:
        said.append(f"a largest degree of {made['max_degree']} where the record's is {record['max_degree']}")
    histogram = ((record.get("census") or {}).get("components") or {}).get("size_histogram")
    if histogram is not None and {str(k): int(v) for k, v in histogram.items()} != made["sizes"]:
        said.append(f"pieces {made['sizes']} where the record's are {histogram}")
    return said


def kept_share(before: np.ndarray, after: np.ndarray, n: int) -> float:
    if not len(after):
        return 1.0
    one = set((before[:, 0] * int(n) + before[:, 1]).tolist()) if len(before) else set()
    two = (after[:, 0] * int(n) + after[:, 1]).tolist()
    return sum(1 for key in two if key in one) / len(two)


def classical(distances: np.ndarray) -> np.ndarray:
    count = len(distances)
    centre = np.eye(count) - 1.0 / count
    inner = -0.5 * centre @ (distances ** 2) @ centre
    values, vectors = np.linalg.eigh(inner)
    order = np.argsort(values)[::-1][:2]
    return vectors[:, order] * np.sqrt(np.maximum(values[order], 1e-9))


def settled(distances: np.ndarray, start: np.ndarray, steps: int) -> np.ndarray:
    weights = np.zeros_like(distances)
    joined = distances > 0
    weights[joined] = distances[joined] ** -2.0
    laplacian = -weights.copy()
    np.fill_diagonal(laplacian, weights.sum(1))
    inverse = np.linalg.pinv(laplacian)
    place = start
    for _ in range(int(steps)):
        apart = np.sqrt(((place[:, None, :] - place[None, :, :]) ** 2).sum(-1))
        apart[apart == 0] = 1e-9
        pull = -weights * distances / apart
        np.fill_diagonal(pull, 0)
        np.fill_diagonal(pull, -pull.sum(1))
        place = inverse @ (pull @ place)
    return place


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


def layouts(stages: list[dict], n: int, *, progress=None) -> list[dict]:
    from scipy.sparse.csgraph import shortest_path
    import scipy.sparse as sp
    n = int(n)
    held = np.random.RandomState(7).uniform(-1, 1, (n, 2))
    before, out = None, []
    for place_in_run, stage in enumerate(stages):
        _told(progress, "layout", place_in_run, len(stages))
        edges = stage["edges"]
        labels, degrees = pieces(edges, n)
        sizes = np.bincount(labels)
        largest = int(sizes.argmax())
        nodes = np.where(labels == largest)[0]
        kept = 1.0 if place_in_run == 0 else kept_share(stages[place_in_run - 1]["edges"], edges, n)
        place = np.zeros((n, 2))
        scale = 1.0
        if len(nodes) >= 3:
            graph = sp.coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(n, n)).tocsr()
            graph = graph + graph.T
            distances = shortest_path(graph[nodes][:, nodes], unweighted=True, directed=False)
            moved = kept >= MORPH_KEPT and before is not None
            laid = settled(distances, held[nodes].copy() if moved else classical(distances), FOLLOW if moved else SETTLE)
            laid = turned_onto(laid, nodes, before)
            before = (nodes, laid.copy())
            place[nodes] = laid
            held[nodes] = laid
            scale = 0.80 / max(1e-9, float(np.abs(laid).max()))
        others = sorted({int(labels[i]) for i in np.where(labels != largest)[0]}, key=lambda piece: int(np.where(labels == piece)[0].min()))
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
        out.append({"place": place * scale, "degrees": degrees, "kept": kept, "pieces": int(len(sizes)),
                    "largest": float(len(nodes)) / n, "mean_degree": 2.0 * len(edges) / n, "junctions": int((degrees >= 3).sum()),
                    "h": stage["energy"] / n, "sweeps": stage["sweeps"]})
    return out


def dynamics_rows(spec: dict) -> list[tuple[str, str]]:
    dynamics = spec.get("dynamics") or {}
    mix = dynamics.get("move_mix") or {}
    total = sum(float(v) for v in mix.values()) or 1.0
    share = lambda x: f"{100 * x:.1f}%"
    rows = []
    if dynamics.get("zero_temperature"):
        beta = dynamics.get("beta")
        rows.append(("temperature", "zero: a move is taken only if it does not raise the energy"
                     + (f"; the beta drawn with the law, {float(beta):g}, is not used" if beta is not None else "")))
    else:
        rows.append(("temperature", f"beta {float(dynamics.get('beta') or 0):g}"))
    locality = float(dynamics.get("locality") or 0.0)
    if locality > 0:
        rows.append(("locality", f"{locality:g}: {share(locality)} of the moves are local, a {dynamics.get('local_move') or 'toggle'} of the "
                                 f"edge between two neighbours of a node; the other {share(1 - locality)} are global, between any two nodes"))
    rows.append(("global moves", " \u00b7 ".join(f"{kind} {share(float(mix.get(kind, 0)) / total)}" for kind in ("add", "delete", "swap"))))
    return rows


def wrapped(rows: list[tuple[str, str]], width: int = WRAP) -> list[tuple[str, str]]:
    out = []
    for key, text in rows:
        while len(text) > width:
            cut = text.rfind(" ", 0, width)
            cut = width if cut <= 0 else cut
            out.append((key, text[:cut]))
            key, text = "", text[cut:].lstrip()
        out.append((key, text))
    return out


def header(law: str, class_number: int | None, spec: dict, *, start: str, n: int, seed: int) -> dict:
    from graph_scale_dynamics.operations import law_code
    from graph_scale_dynamics.research import degree_screen
    from graph_scale_dynamics.services.api.overview import law_label
    screen = degree_screen.screen(spec)
    rows = dynamics_rows(spec)
    if screen.get("words"):
        rows.append(("on paper", f"{screen.get('verdict')}: {screen['words']}"))
    lowest = screen.get("per_node")
    return {"name": law_code.name(law, class_number), "label": law_label(spec), "rows": wrapped(rows),
            "terms": len(spec.get("terms") or []), "start": str(start), "n": int(n), "seed": int(seed),
            "lowest": None if lowest is None else float(lowest)}


def file_name(head: dict) -> str:
    return f"{head['name'].replace(' ', '_').replace('~', '-')}_{head['start']}_N{head['n']}_seed{head['seed']}.mp4"


def _figure():
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    figure = Figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=100, facecolor=BACKGROUND)
    FigureCanvasAgg(figure)
    return figure


def _pixels(figure) -> np.ndarray:
    figure.canvas.draw()
    return np.asarray(figure.canvas.buffer_rgba())[:, :, :3].copy()


def picture(head: dict, laid: dict, place: np.ndarray, edges: list[tuple[np.ndarray, float]], course: list[dict], sweep: float) -> np.ndarray:
    from matplotlib.collections import LineCollection
    figure = _figure()
    board = figure.add_axes((0, (HEIGHT - TOP - PLOT) / HEIGHT, PLOT / WIDTH, PLOT / HEIGHT), facecolor=BACKGROUND)
    board.set_xlim(-1.064, 1.064)
    board.set_ylim(-1.064, 1.064)
    board.axis("off")
    for pairs, alpha in edges:
        if len(pairs) and alpha > 0.01:
            board.add_collection(LineCollection(place[pairs], colors=[(0.75, 0.8, 0.9, alpha)], linewidths=0.8))
    colours = [COLOURS[min(int(d), 4)] for d in laid["degrees"]]
    board.scatter(place[:, 0], place[:, 1], s=13, c=colours, linewidths=0, zorder=3)
    write = lambda x, y, text, **style: figure.text(x / WIDTH, 1 - y / HEIGHT, text, **style)
    write(24, 44, head["name"], color="#f2f5fa", fontsize=22, family="DejaVu Sans Mono")
    write(440, 44, f"from {head['start']} \u00b7 N = {head['n']:,} \u00b7 seed {head['seed']}", color="#b3b8c7", fontsize=11.5,
          family="DejaVu Sans Mono")
    write(24, 70, f"Hamiltonian composition \u00b7 {head['terms']} terms", color="#999ead", fontsize=9.5, family="DejaVu Sans Mono")
    write(24, 98, head["label"], color="#ffdb8c", fontsize=14.5, family="DejaVu Sans Mono")
    for line, (key, text) in enumerate(head["rows"][:6]):
        write(24, 122 + 17 * line, key, color="#8c919f", fontsize=9, family="DejaVu Sans Mono")
        write(140, 122 + 17 * line, text, color="#d1d6e0", fontsize=9, family="DejaVu Sans Mono")
    lowest = f" (lowest {head['lowest']:.3f})" if head.get("lowest") is not None else ""
    write(24, 232, f"sweep {sweep:,.0f}  mean degree {laid['mean_degree']:.3f}  H per node {laid['h']:.3f}{lowest}  junctions {laid['junctions']}"
          f"  largest piece {100 * laid['largest']:.1f}%  pieces {laid['pieces']}", color="#f2f5fa", fontsize=11, family="DejaVu Sans Mono")
    moved = laid["kept"] >= MORPH_KEPT
    write(24, TOP + 22, f"edges kept from the stage before: {100 * laid['kept']:.1f}%"
          + ("  \u2192 moved" if moved else "  \u2192 a new wiring: cut, not moved"),
          color="#99d9b3" if moved else "#d9bfff", fontsize=10, family="DejaVu Sans Mono")
    strip = figure.add_axes((60 / WIDTH, 30 / HEIGHT, (WIDTH - 90) / WIDTH, (HEIGHT - TOP - PLOT - 50) / HEIGHT), facecolor=BACKGROUND)
    sweeps = np.log10([max(1, c["sweeps"]) for c in course])
    strip.plot(sweeps, [c["mean_degree"] / 2.2 for c in course], color="#4dd9bf", linewidth=1.6)
    strip.plot(sweeps, [c["largest"] for c in course], color="#ffb340", linewidth=1.6)
    strip.axvline(math.log10(max(1.0, sweep)), color="#e6e6f2", linewidth=1.2)
    strip.set_xlim(float(sweeps.min()), float(sweeps.max()) if sweeps.max() > sweeps.min() else float(sweeps.min()) + 1)
    strip.set_ylim(0, 1.05)
    strip.set_xticks([])
    strip.set_yticks([])
    for side in strip.spines.values():
        side.set_color("#40444f")
    strip.text(0.01, 0.9, "mean degree (top = 2.2)", color="#4dd9bf", fontsize=10, transform=strip.transAxes)
    strip.text(0.22, 0.9, "largest piece (top = all nodes)", color="#ffb340", fontsize=10, transform=strip.transAxes)
    strip.text(0.8, 0.9, "sweeps, log scale", color="#999ead", fontsize=10, transform=strip.transAxes)
    return _pixels(figure)


def frames(head: dict, stages: list[dict], laid: list[dict]):
    stills = {}

    def still(at: int) -> np.ndarray:
        if at not in stills:
            stills.clear()
            stills[at] = picture(head, laid[at], laid[at]["place"], [(stages[at]["edges"], 0.55)], laid, laid[at]["sweeps"])
        return stills[at]

    for at in range(len(stages) - 1):
        nxt = at + 1
        if laid[nxt]["kept"] >= MORPH_KEPT:
            old = {tuple(e) for e in stages[at]["edges"].tolist()}
            new = {tuple(e) for e in stages[nxt]["edges"].tolist()}
            both = np.array(sorted(old & new), dtype=np.int64).reshape(-1, 2)
            gone = np.array(sorted(old - new), dtype=np.int64).reshape(-1, 2)
            came = np.array(sorted(new - old), dtype=np.int64).reshape(-1, 2)
            for step in range(STEPS):
                share = step / STEPS
                place = (1 - share) * laid[at]["place"] + share * laid[nxt]["place"]
                shown = laid[nxt] if share > 0.5 else laid[at]
                sweep = laid[at]["sweeps"] ** (1 - share) * laid[nxt]["sweeps"] ** share
                yield picture(head, shown, place, [(both, 0.55), (gone, 0.55 * (1 - share)), (came, 0.55 * share)], laid, sweep)
        else:
            first = still(at)
            for _ in range(STEPS - FADE):
                yield first
            second = picture(head, laid[nxt], laid[nxt]["place"], [(stages[nxt]["edges"], 0.55)], laid, laid[nxt]["sweeps"])
            for step in range(FADE):
                share = (step + 1) / (FADE + 1)
                yield ((1 - share) * first + share * second).astype(np.uint8)
            stills.clear()
            stills[nxt] = second
    last = still(len(stages) - 1)
    for _ in range(HOLD):
        yield last


def frames_of(stages: int) -> int:
    return (int(stages) - 1) * STEPS + HOLD


def encode(pictures, path: Path, *, progress=None, of: int = 0) -> int:
    import imageio_ffmpeg
    writer = imageio_ffmpeg.write_frames(str(path), (WIDTH, HEIGHT), fps=FPS, codec="libx264", quality=None, macro_block_size=1,
                                         output_params=["-preset", "veryfast", "-tune", "animation", "-crf", "30"],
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


def refusal(record: dict, n: int) -> str | None:
    moves = int(record.get("moves") or 0)
    if moves <= 0 or moves % int(n):
        return f"the record ran {moves} moves, not whole sweeps of {n} nodes: no film"
    if record.get("ended_at_cap"):
        return "the record ended at the mean-degree cap: a film runs the moves its record ran and cannot end it there"
    return None


def film(*, law: str, class_number: int | None, spec: dict, start: str, n: int, seed: int, record: dict, out: Path,
         stages: int = STAGES, engine=None, progress=None) -> dict:
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize(spec)
    refused = refusal(record, n)
    if refused:
        raise ValueError(refused)
    moves = int(record.get("moves") or 0)
    clock = {"began": time.monotonic()}
    run = replay(spec, n, seed, start, record.get("init"), moves // int(n), stages, engine=engine, progress=progress)
    clock["replay"] = time.monotonic()
    made = end_of(run[-1]["edges"], n)
    wrong = differs(made, record)
    if wrong:
        raise ValueError("the film's last stage is not its record's end: " + "; ".join(wrong))
    head = header(law, class_number, spec, start=start, n=n, seed=seed)
    laid = layouts(run, n, progress=progress)
    clock["layout"] = time.monotonic()
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    count = encode(frames(head, run, laid), out, progress=progress, of=frames_of(len(run)))
    clock["frames"] = time.monotonic()
    said = {"contract": CONTRACT, "said": SAID, "law": law, "name": head["name"], "start": start, "n": int(n), "seed": int(seed),
            "moves": moves, "stages": len(run), "frames": count, "film": str(out), "end": made,
            "seconds": {"replay": round(clock["replay"] - clock["began"], 3), "layout": round(clock["layout"] - clock["replay"], 3),
                        "frames": round(clock["frames"] - clock["layout"], 3)},
            "kept": [round(one["kept"], 4) for one in laid], "sweeps": [one["sweeps"] for one in laid]}
    out.with_suffix(".json").write_text(json.dumps(said, indent=1) + "\n", encoding="utf-8")
    return said


__all__ = ["CONTRACT", "FADE", "HOLD", "MORPH_KEPT", "SAID", "STAGES", "STEPS", "differs", "dynamics_rows", "encode", "end_of", "family_of",
           "file_name", "film", "frames", "frames_of", "header", "kept_share", "layouts", "marks", "picture", "refusal", "replay",
           "starts_for", "wrapped"]
