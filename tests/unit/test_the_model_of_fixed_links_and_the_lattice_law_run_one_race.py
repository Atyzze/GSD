import json
import os
import random
import signal
import subprocess
import sys
import time

import pytest

from graph_scale_dynamics.research import fixed_links as F
from tools import replication as R


def torus(wide, high, shift=0, mirror=False):
    def at(x, y):
        turns, y = divmod(y, high)
        if turns % 2 and mirror:
            x = -x
        return ((x + turns * shift) % wide) + wide * y
    return sorted({tuple(sorted((at(x, y), other))) for x in range(wide) for y in range(high) for other in (at(x + 1, y), at(x, y + 1))})


class Told:
    def __init__(self, i, j):
        self.left = [i, j]

    def randrange(self, _most):
        return self.left.pop(0)

    def random(self):
        return 0.0


@pytest.mark.parametrize("n,beta", [(36, 0.0), (64, 0.3), (64, 1.0), (100, 0.6)])
def test_every_move_is_weighed_as_the_replication_weighs_it(n, beta):
    rng = random.Random(n)
    known = R.BipartiteGraph(n, 4, rng)
    for _ in range(20 * len(known.edges)):
        known.step(rng, beta)
    before = list(known.edges)
    ours = F.FixedLinks(n, before, 5)
    assert ours.action == known._action
    for i in range(len(before)):
        for j in range(i % 5, len(before), 5):
            change, held = ours.weigh(i, j), known._action
            assert known.step(Told(i, j), 0.0) == (change is not None)
            if change is None:
                continue
            assert known._action - held == change
            (a, b), (c, d) = before[i], before[j]
            known.step(Told(known.index[R._e(a, d)], known.index[R._e(c, b)]), 0.0)
            assert known._action == held
            known.edges[:] = before
            known.index = {edge: k for k, edge in enumerate(before)}
    assert ours.edges() == before


def test_a_run_keeps_the_rules_and_its_own_count():
    ours = F.FixedLinks(64, F.random_start(64, random.Random(2)), 2)
    for beta in (0.0, 0.2, 0.5, 3.0):
        assert ours.run(beta, 200_000) > 0
        edges = ours.edges()
        assert len(set(edges)) == 128 and all(u < 32 <= v for u, v in edges)
        assert ours.action == R.configuration_action("ktb2", 64, edges)


def test_the_two_samplers_hold_the_same_mean():
    means = []
    rng = random.Random(3)
    known = R.BipartiteGraph(36, 4, rng)
    ours = F.FixedLinks(36, known.edges, 3)
    for step in (lambda: [known.step(rng, 0.1) for _ in range(72)], lambda: ours.run(0.1, 72)):
        graph = known if not means else ours
        for _ in range(400):
            step()
        held = []
        for _ in range(3000):
            step()
            held.append(graph._action if graph is known else graph.action)
        means.append(sum(held) / len(held) / 36)
    assert means[0] == pytest.approx(means[1], rel=0.02)


def test_a_start_is_four_links_a_node_and_breaks_no_rule():
    for seed in range(5):
        edges = F.random_start(64, random.Random(seed))
        assert len(set(edges)) == 128
        F.FixedLinks(64, edges, seed)
        assert R.configuration_action("ktb2", 64, edges) > 0


def test_only_a_closed_square_lattice_is_flat():
    assert F.flat(64, torus(8, 8)) and F.flat(64, torus(8, 8, shift=3)) and F.flat(63, torus(9, 7, mirror=True))
    assert not F.flat(64, torus(4, 16)) and not F.flat(64, torus(8, 8)[1:]) and not F.flat(64, [])
    two = torus(6, 6) + [(u + 36, v + 36) for u, v in torus(6, 6)]
    assert F.flat(72, two) and F.pieces(72, two) == 2 and F.pieces(64, torus(8, 8)) == 1


def test_a_flat_graph_is_the_least_energy_of_both_models():
    from graph_scale_dynamics.engine.engine import configuration_energy
    for edges, n in ((torus(8, 8), 64), (torus(10, 6, shift=2), 60)):
        assert configuration_energy(F.lattice_law(), n, edges) == -4 * n
        assert R.configuration_action("ktb2", n, sides(n, edges)) == 0


def sides(n, edges):
    near = {u: set() for u in range(n)}
    for u, v in edges:
        near[u].add(v)
        near[v].add(u)
    side, stack = {0: 0}, [0]
    while stack:
        u = stack.pop()
        for v in near[u]:
            if v not in side:
                side[v] = 1 - side[u]
                stack.append(v)
    order = {u: k for k, u in enumerate(sorted(range(n), key=lambda u: (side[u], u)))}
    return sorted(tuple(sorted((order[u], order[v]))) for u, v in edges)


def test_both_models_run_from_their_starts_and_are_read_by_one_line():
    rows = [F.one({"arm": arm, "n": 36, "seed": 1, "most": 36 * 3000, "beta": 0.4}) for arm in F.ARMS]
    for row in rows:
        assert 0 < row["proposals"] <= 36 * 3000 and row["flat"] == F.flat(36, [tuple(edge) for edge in row["edges"]])
    assert F.one({"arm": F.FIXED, "n": 36, "seed": 1, "most": 36 * 3000, "beta": 0.4})["edges"] == rows[0]["edges"]
    assert {cell["arm"]: cell["runs"] for cell in F.summed(rows)} == dict.fromkeys(F.ARMS, 1)


def test_the_predictions_are_read_from_the_file_that_was_committed():
    criterion = json.loads(F.CRITERION.read_text(encoding="utf-8"))
    sizes = {size["n"] for size in criterion["design"]["sizes"]}
    assert all(said["arm"] in F.ARMS and said["n"] in sizes and said["between"][0] <= said["between"][1] for said in criterion["predictions"])
    first = criterion["predictions"][0]
    reading = {"arm": first["arm"], "n": first["n"], first["reading"]: first["between"][0]}
    assert F.judged([reading], {"predictions": [dict(first, over=None)]})[0]["held"] is True
    assert F.judged([], criterion)[0]["held"] is None


def test_a_middle_that_was_not_reached_is_said_so():
    row = {"arm": F.FIXED, "n": 64, "pieces": 1}
    rows = [dict(row, flat=True, proposals=640), dict(row, flat=False, proposals=6400), dict(row, flat=False, proposals=6400)]
    assert F.summed(rows)[0]["middle"] is None and F.summed(rows[:1])[0]["middle"] == 10


def small(tmp_path, seeds=2, proposals_a_node=2000):
    design = {"beta": 0.37, "first_seed": 7, "sizes": [{"n": 36, "seeds": seeds, "proposals_a_node": proposals_a_node}]}
    return {"committed_utc": "a time", "design": design, "predictions": []}, tmp_path / "readings"


def test_a_stopped_race_is_carried_on_where_it_stopped(tmp_path):
    criterion, folder = small(tmp_path)
    out, rows, whole = F.run(criterion, folder, 2)
    assert whole and len(rows) == 6 and F.unfinished(folder, criterion) is None
    held = json.loads(out.read_text(encoding="utf-8"))
    kept = held["rows"][:4]
    out.write_text(json.dumps(dict(held, rows=kept)), encoding="utf-8")
    assert F.unfinished(folder, dict(criterion, committed_utc="another")) is None
    again, after, whole = F.run(criterion, folder, 2)
    assert whole and again == out
    assert json.loads(json.dumps([dict(row, seconds=0) for row in after])) == json.loads(json.dumps([dict(row, seconds=0) for row in rows]))


def test_a_race_stops_at_once_when_it_is_told_to(tmp_path):
    criterion, folder = small(tmp_path, proposals_a_node=10 ** 9)
    criterion["design"]["beta"] = 0.01
    said = f"import json, pathlib; from graph_scale_dynamics.research import fixed_links as F; print(F.run(json.loads({json.dumps(criterion)!r}), pathlib.Path({str(folder)!r}), 2)[2])"
    going = subprocess.Popen([sys.executable, "-c", said], cwd=F.ROOT, stdout=subprocess.PIPE, text=True, start_new_session=True)
    assert "6 runs to do" in going.stdout.readline()
    time.sleep(3)
    before = time.monotonic()
    os.killpg(going.pid, signal.SIGINT)
    told, _ = going.communicate(timeout=30)
    assert told.strip().endswith("False") and time.monotonic() - before < 10
