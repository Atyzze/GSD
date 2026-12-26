import collections
import json
import sys

import count_sheets
import grow_and_follow
from graph_scale_dynamics.research import closed_sheets, sheet_moves

NODES = 64


def straight_lines(near, squares):
    beside = collections.defaultdict(set)
    for a, b, c, d in squares:
        for node, one, other in ((a, b, d), (b, a, c), (c, b, d), (d, a, c)):
            beside[node, one].add(other)
            beside[node, other].add(one)
    ahead = {(came, node): next(on for on in near[node] if on != came and on not in beside[node, came]) for node in range(NODES) for came in near[node]}
    seen, lengths = set(), []
    for step in ahead:
        if step in seen:
            continue
        length = 0
        while step not in seen:
            seen |= {step, step[::-1]}
            step = (step[1], ahead[step])
            length += 1
        lengths.append(length)
    return tuple(sorted(lengths))


def rings_around(near, node):
    seen, ring, sizes = {node}, [node], []
    while ring:
        sizes.append(len(ring))
        ring = [on for at in ring for on in near[at] if not (on in seen or seen.add(on))]
    return tuple(sizes)


def mark(links):
    links = [tuple(sorted(link)) for link in links]
    sheet, squares = closed_sheets.read(NODES, links), count_sheets.lowest(NODES, links)
    if sheet is None or squares is None:
        return None
    near, _ = count_sheets.squares_of(NODES, links)
    return sheet["name"], sheet["width"], straight_lines(near, squares), tuple(sorted(rings_around(near, node) for node in range(NODES)))


def started_from(links, key):
    run = grow_and_follow.Run.__new__(grow_and_follow.Run)
    run.engine, run.nodes, run.key, run.lowest = sheet_moves, NODES, key, -4.0 * NODES
    run.links, run.energy, run.at, run.changes = [tuple(link) for link in links], run.lowest, 0.0, 0
    return run


def main(sweeps, first, seeds):
    shapes = count_sheets.shapes(NODES)
    known = {mark(links): i for i, (_, _, _, links) in enumerate(shapes)}
    if len(known) != len(shapes):
        raise SystemExit("two shapes have one mark")
    for i, (surface, symmetries, fold, links) in enumerate(shapes):
        lines = mark(links)[2]
        for seed in range(first, first + seeds):
            run, now, path = started_from(links, seed * 100 + i), i, [(0.0, i)]
            while run.at < sweeps * NODES:
                part, log = run.step(1, sweeps * NODES)
                if not log:
                    break
                run.take(part, log)
                if run.lowest_reached():
                    found = known.get(mark(run.links), "other")
                    if found != now:
                        path.append((run.at / NODES, found))
                    now = found
            print(json.dumps({"shape": i, "surface": surface, "symmetries": symmetries, "fold": str(fold), "shortest_line": lines[0], "seed": seed,
                              "first": path[1][0] if len(path) > 1 else None, "steps": len(path) - 1}), flush=True)


if __name__ == "__main__":
    main(float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
