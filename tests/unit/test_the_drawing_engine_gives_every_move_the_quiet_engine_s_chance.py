from __future__ import annotations

import copy
import itertools
import math
import random

import numpy as np
import pytest

from graph_scale_dynamics.research import babe_draws as D
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import sheet_moves as S

NEEDS_IT = pytest.mark.skipif(bool(S.lacking(needs=D.NEEDS)), reason=f"this processor lacks {', '.join(S.lacking(needs=D.NEEDS))}")
BABE = {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": weight, "scale": "one"}} for op, params, weight in
                                                    (("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0))],
        "dynamics": {"kind": "equilibrium", "beta": 4.0, "zero_temperature": False, "locality": 0.0, "sweeps": 250, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}


def _near(draw):
    law, kind = copy.deepcopy(BABE), draw.choice(["same", "same", "anchor", "colder", "at_rest", "mix"])
    if kind == "anchor":
        law["terms"][0].update(params={"k": draw.choice([3, 5])}, coeff={"c0": float(draw.choice([1, 2, 4])), "scale": "one"})
    if kind == "colder":
        law["dynamics"]["beta"] = draw.choice([3.75, 6.0])
    law["dynamics"]["zero_temperature"] = kind == "at_rest"
    if kind == "mix":
        law["dynamics"]["move_mix"] = dict(zip(("add", "delete", "swap"), draw.choice([(0.3, 0.3, 0.4), (0.5, 0.5, 0.0), (0.0, 0.5, 0.5)]), strict=True))
    return law


def _start(draw, n, most=7):
    links, whole = [0] * n, []
    side = draw.choice([3, 4, 5])
    sheet = {tuple(sorted((i, j))) for i in range(n) for j in ((i // side) * side + (i % side + 1) % side, (i + side) % n) if i != j and j < n}
    wanted, chance = (sorted(sheet), 0.85) if draw.random() < 0.5 else (list(itertools.combinations(range(n), 2)), draw.choice([2, 3.5, 4.5, 6]) / n)
    for a, b in wanted:
        if draw.random() < chance and links[a] < most and links[b] < most:
            links[a] += 1
            links[b] += 1
            whole.append((a, b))
    return whole


def _name(a, b, c, d):
    return min((a, b, c, d), (b, a, d, c), (c, d, a, b), (d, c, b, a))


def _of_the_quiet_engine(law, n, edges):
    linked, found = {tuple(sorted(pair)) for pair in edges}, {}
    for move in Q.moves(law, n, edges):
        if move["chance"] <= 0:
            continue
        if "toggle" in move:
            pair = tuple(sorted(move["toggle"]))
            found[("deleted" if pair in linked else "added", *pair)] = (move["change"], move["chance"])
            continue
        (a, b), (c, d) = move["off"]
        on = {tuple(sorted(pair)) for pair in move["on"]}
        if on != {tuple(sorted((a, c))), tuple(sorted((b, d)))}:
            c, d = d, c
        found[("swapped", *_name(a, b, c, d))] = (move["change"], move["chance"])
    return found


@NEEDS_IT
@pytest.mark.parametrize("trial", range(30))
def test_the_candidates_of_a_move_add_up_to_its_chance(trial):
    draw = random.Random(trial)
    law, n = _near(draw), draw.randrange(7, 30)
    edges = _start(draw, n)
    known, told = _of_the_quiet_engine(law, n, edges), D.told(law, n, edges)
    held = {name: value for name, value in told["moves"].items() if value[1] > 0}
    assert set(held) == set(known)
    for name, (price, chance) in known.items():
        assert held[name][0] == price and held[name][1] == pytest.approx(chance, rel=1e-12), name
    assert math.fsum(chance for _price, chance in known.values()) <= told["most_chance"] * (1 + 1e-12)


@NEEDS_IT
@pytest.mark.parametrize("trial", range(12))
def test_what_is_held_after_every_change_is_what_a_fresh_count_gives(trial):
    draw = random.Random(100 + trial)
    law, n = _near(draw), draw.choice([12, 30, 64, 130])
    made = D.run(law, n, _start(draw, n) if trial % 3 else [], trial, moves_to=float(n) * draw.choice([20, 2000]), most=400, check=True, log=True)
    assert made["ended"] in ("target", "events", "at_rest") and made["events"] == len(made["log"]) == sum(made["taken"].values())
    assert made["energy_change"] == sum(change for _when, change, _who in made["log"])


@NEEDS_IT
def test_a_run_cut_anywhere_and_begun_again_is_the_same_run():
    whole = D.run(BABE, 100, [], 7, moves_to=1e18, most=900, log=True, marks=[5.0, 3000.0])
    first = D.run(BABE, 100, [], 7, moves_to=1e18, most=350, log=True)
    D.let_go()
    second = D.run(BABE, 100, first["edges"], 7, moves_to=1e18, most=550, last=first["last"], log=True)
    assert whole["log"] == first["log"] + second["log"] and (whole["edges"] == second["edges"]).all()
    assert [row["moves"] for row in whole["seen"]] == [5.0, 3000.0]
    for row in whole["seen"]:
        before = [one for one in whole["log"] if one[0] <= row["moves"]]
        assert row["energy_change"] == sum(change for _when, change, _who in before)


@NEEDS_IT
def test_judging_sixteen_paths_at_once_never_changes_a_run():
    start = D.run(BABE, 200, [], 3, moves_to=200 * 20000.0)
    given = {"moves_to": 1e18, "last": start["last"], "most": 1500, "log": True}
    at_once, one_by_one = (D.run(BABE, 200, start["edges"], 3, one_by_one=how, **given) for how in (False, True))
    assert at_once["log"] == one_by_one["log"] and at_once["drawn"] == one_by_one["drawn"] and at_once["drawn"]["paths"] > 16 * at_once["events"]


@NEEDS_IT
@pytest.mark.parametrize(("n", "seed", "times"), [(50, 1, 6000), (100, 2, 6000)])
def test_the_first_change_and_the_wait_for_it_are_drawn_by_the_chances(n, seed, times):
    draw = random.Random(seed)
    edges = D.run(BABE, n, _start(draw, n, 5), seed, moves_to=12.0 * n)["edges"]
    moves = D.told(BABE, n, edges)["moves"]
    whole = math.fsum(chance for _price, chance in moves.values())
    counts, waits = dict.fromkeys(moves, 0), []
    for key in range(times):
        ((when, _change, (kind, a, b, c, d)),) = D.run(BABE, n, edges, key * 0x9E3779B97F4A7C15, moves_to=1e18, most=1, log=True)["log"]
        counts[(D.KINDS[kind], *(_name(a, b, c, d) if D.KINDS[kind] == "swapped" else sorted((a, b))))] += 1
        waits.append(when)
    kinds = [(times * chance / whole, counts[name]) for name, (_price, chance) in moves.items()]
    often, rest = [pair for pair in kinds if pair[0] >= 8], [pair for pair in kinds if pair[0] < 8]
    apart = sum((got - due) ** 2 / due for due, got in often) + (sum(got for _due, got in rest) - sum(due for due, _got in rest)) ** 2 / max(1.0, sum(due for due, _got in rest))
    assert len(often) > 20 and abs(apart - len(often)) < 4 * math.sqrt(2 * len(often))
    assert abs(np.mean(waits) * whole - 1) < 4 / math.sqrt(times)
    assert abs(np.mean(np.array(waits) > math.log(2) / whole) - 0.5) < 4 * 0.5 / math.sqrt(times) + whole


@NEEDS_IT
def test_whole_runs_end_like_the_quiet_engine_s():
    n, until, told = 24, 24 * 25.0, {}
    for engine, times in ((Q, 200), (D, 2000)):
        ends = [engine.run(BABE, n, [], key, moves_to=until) for key in range(times)]
        told[engine] = np.array([(made["energy_change"], made["events"], len(made["edges"])) for made in ends], dtype=float)
    for place in range(3):
        one, other = (told[engine][:, place] for engine in (Q, D))
        assert abs(one.mean() - other.mean()) < 4 * math.sqrt(one.var() / len(one) + other.var() / len(other))


@NEEDS_IT
def test_a_node_holds_eight_links_and_a_graph_with_more_is_not_begun():
    star = [(0, other) for other in range(1, 10)]
    refused = D.run(BABE, 40, star, 1, moves_to=1e9)
    assert refused["ended"] == "room" and refused["events"] == 0 and len(refused["edges"]) == 9
    assert D.run(BABE, 40, star[:8], 1, moves_to=4e4, check=True)["ended"] == "target"
    for wrong in ([(0, 1), (1, 0)], [(2, 2)], [(0, 40)]):
        with pytest.raises(ValueError, match="name a pair twice"):
            D.run(BABE, 40, wrong, 1, moves_to=10.0)
    assert D.covers(BABE, 1 << 20) and not D.covers(BABE, D.LARGEST + 1)


@NEEDS_IT
def test_a_graph_that_cannot_move_is_at_rest_as_in_the_quiet_engine():
    law = copy.deepcopy(BABE)
    law["dynamics"]["zero_temperature"] = True
    for n, seed in ((10, 3), (24, 4)):
        made = D.run(law, n, [], seed, moves_to=1e18)
        known = Q.run(law, n, [tuple(pair) for pair in made["edges"].tolist()], seed, moves_to=1e18, most=1)
        assert (made["ended"], made["drawn"]["whole_lists"]) == ("at_rest", 1) and (known["ended"], known["events"]) == ("at_rest", 0)


@NEEDS_IT
def test_where_nearly_everything_is_refused_a_change_is_drawn_from_the_list_of_all_moves():
    old = D.run(BABE, 32, [], 1, moves_to=32 * 64000.0)
    given = {"moves_to": 1e18, "last": old["last"], "log": True}
    whole = D.run(BABE, 32, old["edges"], 1, most=60, check=True, **given)
    assert whole["events"] == 60 and whole["kept"]["whole_lists"] > 0
    cut = D.run(BABE, 32, old["edges"], 1, most=30, **given)
    assert cut["log"] + D.run(BABE, 32, cut["edges"], 1, **{**given, "last": cut["last"]}, most=30)["log"] == whole["log"]


def _energy(n, edges):
    near = [set() for _ in range(n)]
    for a, b in edges:
        near[a].add(b)
        near[b].add(a)
    shared: dict = {}
    for links in near:
        for pair in itertools.combinations(sorted(links), 2):
            shared[pair] = shared.get(pair, 0) + 1
    whole = 5 * sum((len(links) - 4) ** 2 for links in near)
    for (a, c), count in shared.items():
        if count > 1 and c not in near[a]:
            whole -= 3 * sum(y not in near[x] for x, y in itertools.combinations(near[a] & near[c], 2))
    for a, b in edges:
        squares = sum(len(near[u] & near[b]) - (a in near[u]) for u in near[a] if u != b)
        whole += squares * (squares - 1) // 2
    return whole


@NEEDS_IT
def test_a_hundred_thousand_nodes_end_at_the_energy_their_changes_add_up_to():
    n, energy, made = 100_000, 80 * 100_000, {"edges": [], "last": 0.0}
    for until in (2.0, 12.0):
        made = D.run(BABE, n, made["edges"], 1, moves_to=until * n, last=made["last"])
        energy += made["energy_change"]
    edges = [tuple(pair) for pair in made["edges"].tolist()]
    assert made["ended"] == "target" and made["events"] > 100_000 and len({tuple(sorted(pair)) for pair in edges}) == len(edges)
    assert _energy(n, edges) == energy
