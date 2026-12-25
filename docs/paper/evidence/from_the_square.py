import json
import sys

import count_sheets
import grow_and_follow
from from_every_shape import rings_around
from graph_scale_dynamics.research import babe_moves, sheet_moves


def distances(nodes, links):
    near, _ = count_sheets.squares_of(nodes, links)
    return sorted(rings_around(near, node) for node in range(nodes))


def followed(side, seed, sweeps):
    nodes = side * side
    links = sorted({tuple(sorted(pair)) for i in range(side) for j in range(side)
                    for pair in ((i * side + j, i * side + (j + 1) % side), (i * side + j, (i + 1) % side * side + j))})
    planted, plain = distances(nodes, links), "the planted square"
    run = grow_and_follow.Run.__new__(grow_and_follow.Run)
    run.engine = sheet_moves if nodes <= 128 else babe_moves
    run.nodes, run.key, run.lowest = nodes, seed, -4.0 * nodes
    run.links, run.energy, run.at, run.changes = links, run.lowest, 0.0, 0
    now, end, whole, highest, first_move, first_other = plain, sweeps * nodes, 0.0, 0.0, None, None
    while run.at < end:
        part, log = run.step(1, end)
        then = log[0][0] if log else end
        whole += (then - run.at) * run.lowest_reached()
        if not log:
            break
        first_move = first_move or then / nodes
        run.take(part, log)
        highest = max(highest, run.energy - run.lowest)
        if run.lowest_reached():
            now = grow_and_follow.shape(nodes, run.links)
            if now.startswith("torus") and distances(nodes, run.links) == planted:
                now = plain
            if first_other is None and now != plain:
                first_other = run.at / nodes, now
    return {"n": nodes, "seed": seed, "sweeps": round(sweeps), "first_move": first_move and round(first_move), "first_other": first_other and round(first_other[0]),
            "first_other_is": first_other and first_other[1], "ends": now, "lowest_share": round(whole / end, 5), "highest": highest}


if __name__ == "__main__":
    side, first, runs, sweeps = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    for seed in range(first, first + runs):
        print(json.dumps(followed(side, seed, sweeps)), flush=True)
