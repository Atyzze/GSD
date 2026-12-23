from __future__ import annotations

import numpy as np

from graph_scale_dynamics.research import film as F

LATTICE_LAW = {"dsl_version": 1, "init": "empty",
               "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}},
               "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}},
                         {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                         {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}]}
N = 64


class _Told:

    def __init__(self, energy_at, accepted_at, edges=128, work_a_sweep=1):
        self.energy_at, self.accepted_at, self.edges, self.work = energy_at, accepted_at, edges, work_a_sweep

    def to(self, sweeps):
        return {"sweeps": int(sweeps), "edges": np.zeros((self.edges, 2), dtype=np.int64), "energy": float(self.energy_at(sweeps)),
                "proposed": N * int(sweeps), "accepted": int(self.accepted_at(sweeps)), "work": int(sweeps) * self.work}


def _run(chain, sweeps):
    return [chain.to(at) for at in F.marks(sweeps)]


def _slowing(at):
    return 40.0 * at ** 0.5


def test_a_thousand_quiet_sweeps_are_no_end_while_the_run_was_longer_and_as_many_as_it_had_run_are():
    now_and_then = _Told(lambda at: -240.0, lambda at: at // 5000)
    run = _run(now_and_then, 24_900)
    assert F.quiet_for(run) >= F.QUIET and F.how_it_ends(run, None, N) != "quiet"
    stops = _Told(lambda at: -240.0, lambda at: min(_slowing(at), _slowing(30_000)))
    run = _run(stops, 20_000)
    found = F.carried_on(stops, run)
    assert found["ended"] == "quiet" and 60_000 <= found["to"] < 70_000 and F.end_said(run, "quiet") == f"the end: no move taken for the last {F.quiet_for(run):,} sweeps"
    short = _run(_Told(lambda at: 0.0, lambda at: 0), 600)
    assert F.how_it_ends(short, None, N) is None, "nothing taken, but for less than a thousand sweeps"


def test_a_level_energy_is_no_end_while_fewer_and_fewer_moves_are_taken():
    slowing, steady = _Told(lambda at: -240.0, _slowing), _Told(lambda at: -240.0, lambda at: at // 3)
    assert not F.energy_falling(_run(slowing, 200_000)) and F.how_it_ends(_run(slowing, 200_000), None, N) is None
    assert F.how_it_ends(_run(steady, 200_000), None, N) == "settled"


def test_a_chain_that_stands_on_the_lowest_energy_of_its_law_has_ended():
    falls = _Told(lambda at: -248.0 if at < 100_000 else -256.0, _slowing)
    run = _run(falls, 90_000)
    assert F.carried_on(falls, run, lowest=-4.0, n=N)["ended"] == "lowest" and 125_000 <= run[-1]["sweeps"] < 140_000
    unknown = _run(falls, 90_000)
    assert F.carried_on(falls, unknown, lowest=None, n=N)["to"] > run[-1]["sweeps"], "with no floor worked out it is not known to be the end"


def test_a_chain_cut_at_the_film_s_limit_is_said_to_be_still_changing():
    never = _Told(lambda at: -np.log2(at), _slowing, work_a_sweep=F.CARRIED_WORK // 1_000_000)
    run = _run(never, 50_000)
    found = F.carried_on(never, run)
    assert found["ended"] == F.LIMIT and run[-1]["work"] >= F.CARRIED_WORK and "still changing" in F.end_said(run, found["ended"])


def test_the_lattice_law_from_an_empty_graph_is_followed_to_a_closed_square_lattice():
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.research import degree_screen
    from graph_scale_dynamics.services.worker import engine_rs
    spec = dsl.normalize(LATTICE_LAW)
    chain = F.Chain(spec, 25, 3, F.EMPTY, None, engine_rs)
    run = F.replay(chain, 2000, 60)
    assert run[-1]["energy"] > -100.0 and F.how_it_ends(run, -4.0, 25) is None, "cut here, as its record would be, it is not at its end"
    found = F.carried_on(chain, run, lowest=degree_screen.floor_per_node(spec, 25), n=25)
    assert found["ended"] == "lowest" and run[-1]["energy"] == -100.0
    assert np.bincount(run[-1]["edges"].ravel(), minlength=25).tolist() == [4] * 25


def test_the_last_frame_says_how_the_chain_ended_and_no_frame_before_it_does():
    head = {"name": "C0 a283", "label": "law", "rows": [], "terms": 3, "start": "empty", "start_said": "", "n": 4, "seed": 0, "ran_to": 10, "lowest": -4.0}
    laid = [{"sweeps": at, "mean_degree": 1.0, "largest": 1.0, "accepted": 0.1, "degrees": np.array([1, 1, 1, 1]), "h": -1.0, "junctions": 0, "pieces": 2,
             "kept": 1.0, "place": np.zeros((4, 2))} for at in (1, 10, 100)]
    for ends in F.ENDS:
        said = F.ENDS[ends].format(quiet=12_345_678)
        screen = F.Screen(dict(head, end_said=said), laid)
        pairs = [(np.array([[0, 1], [2, 3]]), 0.5)]
        screen.draw(laid[1], laid[1]["place"], pairs, 60)
        assert screen.after.get_text().startswith("after the run's end")
        screen.draw(laid[2], laid[2]["place"], pairs, 100)
        box, beside = (text.get_window_extent(screen.canvas.get_renderer()) for text in (screen.after, screen.wiring))
        assert screen.after.get_text() == said and box.x0 > beside.x1 and box.x1 <= F.WIDTH
    for ran_to in (2, 10, 99):
        screen = F.Screen(dict(head, ran_to=ran_to), laid)
        box = next(text for text in screen.figure.texts if text.get_text() == F.STOPPED).get_window_extent(screen.canvas.get_renderer())
        assert box.x0 >= 0 and box.x1 <= F.WIDTH, "where the run was stopped is said inside the picture, however near an edge"
