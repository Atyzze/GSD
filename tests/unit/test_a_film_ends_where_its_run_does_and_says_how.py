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
    assert F.how_it_ends(_run(stops, 50_000), None, N) is None
    run = _run(stops, 70_000)
    assert F.how_it_ends(run, None, N) == "quiet" and F.end_said(run, "quiet") == f"the end: no move taken for the last {F.quiet_for(run):,} sweeps"
    short = _run(_Told(lambda at: 0.0, lambda at: 0), 600)
    assert F.how_it_ends(short, None, N) is None, "nothing taken, but for less than a thousand sweeps"


def test_a_level_energy_is_no_end_while_fewer_and_fewer_moves_are_taken():
    slowing, steady = _Told(lambda at: -240.0, _slowing), _Told(lambda at: -240.0, lambda at: at // 3)
    assert not F.energy_falling(_run(slowing, 200_000)) and F.how_it_ends(_run(slowing, 200_000), None, N) is None
    assert F.how_it_ends(_run(steady, 200_000), None, N) == "settled"


def test_a_chain_that_stands_on_the_lowest_energy_of_its_law_has_ended():
    falls = _Told(lambda at: -248.0 if at < 100_000 else -256.0, _slowing)
    assert F.how_it_ends(_run(falls, 110_000), -4.0, N) is None and F.how_it_ends(_run(falls, 140_000), -4.0, N) == "lowest"
    assert F.how_it_ends(_run(falls, 140_000), None, N) is None, "with no floor worked out it is not known to be the end"


def test_a_film_runs_no_sweep_past_its_record_and_its_last_stage_is_the_graph_the_record_ended_on(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.services.worker import engine_rs
    spec, asked, drawn = dsl.normalize(LATTICE_LAW), [], {}

    def counted(*args, target_sweeps, **kwargs):
        asked.append(target_sweeps)
        return engine_rs.run_simulation(*args, target_sweeps=target_sweeps, **kwargs)
    engine = SimpleNamespace(run_simulation=counted)
    end = F.Chain(spec, 25, 3, F.EMPTY, None, engine_rs).to(2000)
    monkeypatch.setattr(F, "layouts", lambda run, n, progress=None: drawn.update(run=run) or [{"sweeps": one["sweeps"], "mean_degree": 0.0, "h": 0.0, "junctions": 0, "accepted": 0.0, "largest": 0.0, "pieces": 0, "kept": 0.0} for one in run])
    monkeypatch.setattr(F, "encode", lambda *_a, **_k: 1)
    monkeypatch.setattr(F, "cover", lambda *_a, **_k: None)
    for certified, ends in ((False, F.UNSETTLED), (True, "settled")):
        asked.clear()
        said = F.film(law="a" * 64, class_number=None, spec=spec, start=F.EMPTY, n=25, seed=3, record={"moves": 50_000, "init": "empty", "final_edges": len(end["edges"]), "certified": certified}, out=tmp_path / "one.mp4",
                      stages=60, engine=engine)
        assert max(asked) == 2000 and said["ends"] == ends and "carried_on" not in said, "whether it had settled or not: 199's films ran on for up to 500 times their run"
        assert np.array_equal(drawn["run"][-1]["edges"], end["edges"]) and drawn["run"][-1]["energy"] == end["energy"]


def test_the_last_frame_says_how_the_chain_ended_and_no_frame_before_it_does():
    head = {"name": "C0 a283", "label": "law", "rows": [], "terms": 3, "start": "empty", "start_said": "", "n": 4, "seed": 0, "lowest": -4.0}
    laid = [{"sweeps": at, "mean_degree": 1.0, "largest": 1.0, "accepted": 0.1, "degrees": np.array([1, 1, 1, 1]), "h": -1.0, "junctions": 0, "pieces": 2,
             "kept": 1.0, "place": np.zeros((4, 2))} for at in (1, 10, 100)]
    for ends in F.ENDS:
        said = F.ENDS[ends].format(quiet=12_345_678)
        screen = F.Screen(dict(head, end_said=said), laid)
        pairs = [(np.array([[0, 1], [2, 3]]), 0.5)]
        screen.draw(laid[1], laid[1]["place"], pairs, 60)
        assert screen.after.get_text() == ""
        screen.draw(laid[2], laid[2]["place"], pairs, 100)
        box, beside = (text.get_window_extent(screen.canvas.get_renderer()) for text in (screen.after, screen.wiring))
        assert screen.after.get_text() == said and box.x0 > beside.x1 and box.x1 <= F.WIDTH
