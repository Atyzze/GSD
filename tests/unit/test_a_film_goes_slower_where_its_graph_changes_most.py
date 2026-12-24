from __future__ import annotations

import numpy as np
import pytest

from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.research import film_pace as P
from tests.unit.test_a_run_goes_over_to_the_quiet_engine_at_fixed_looks import SQUARES

N, SEED = 32, 4


def _given(start="empty", label=None):
    return dict(F.starts_for(start, label, N, SEED), **F.work_of(N), only=start)


@pytest.mark.parametrize("start, label", [("empty", None), ("given", "family_random_mean_degree_3.6")])
def test_the_opening_is_the_run_s_own_moves_read_more_often(start, label):
    chain = F.Chain(SQUARES, N, SEED, start, label)
    whole = chain.to(20)
    fine = P.opening(SQUARES, N, SEED, _given(start, label), 20)
    assert fine[0]["sweeps"] == 0 and fine[-1]["sweeps"] == 20 and len(fine) > 200
    assert sorted(map(tuple, fine[-1]["edges"].tolist())) == sorted(map(tuple, whole["edges"].tolist())) and fine[-1]["accepted"] == whole["accepted"] and fine[-1]["proposed"] == whole["proposed"]
    at_five = next(stage for stage in fine if stage["sweeps"] == 5)
    assert sorted(map(tuple, at_five["edges"].tolist())) == sorted(map(tuple, F.Chain(SQUARES, N, SEED, start, label).to(5)["edges"].tolist()))
    assert (len(fine[0]["edges"]) == 0) == (start == "empty")


def test_the_time_a_stretch_gets_follows_what_changes_in_it():
    fine = P.opening(SQUARES, N, SEED, _given(), 64)
    kept = P.chosen(fine, N, 0.05)
    assert kept[0] is fine[0] and kept[-1] is fine[-1] and len(kept) < len(fine)
    turned = P.turnovers(kept, N)
    still = [dict(kept[-1], sweeps=64 * 2 ** (step / 4)) for step in range(1, 40)]
    paces = P.paces(kept + still, N, frames=600, fps=30)
    assert len(paces) == len(kept) + len(still) - 1 and min(paces) >= P.FEWEST_FRAMES and max(paces) <= P.MOST_FRAMES
    building = sum(pace for stage, pace in zip(kept, paces, strict=False) if stage["sweeps"] < 8)
    assert building > 0.35 * sum(paces) and sum(turned) > 2, "an empty graph is built within some sweeps, and those get a third of the film or more"
    assert np.std(paces[-20:]) < 1, "where nothing changes the time goes evenly by the logarithm of the sweeps"


def test_the_drawing_comes_to_rest_after_the_last_move(tmp_path):
    chain = F.Chain(SQUARES, N, SEED, "empty", None)
    run = F.replay(chain, 40, 8)
    laid = F.layouts(run + [dict(run[-1], rest=look) for look in range(1, F.RESTS + 1)], N)
    moved = [np.abs(one["place"] - other["place"]).max() for one, other in zip(laid[-F.RESTS - 1:], laid[-F.RESTS:], strict=False)]
    assert moved[-1] < 0.5 * max(moved) and max(moved) < 0.35, "it eases into its place"
    further = F.layouts([run[-1]] + [dict(run[-1], rest=look) for look in range(1, F.RESTS + 1)] * 2, N)
    assert np.abs(further[-1]["place"] - further[F.RESTS]["place"]).max() < 0.02, "and stays there"
    made = F.film(law="a" * 64, class_number=None, spec=SQUARES, start="empty", n=N, seed=SEED, record={"moves": 40 * N, "init": "empty"}, out=tmp_path / "film.mp4", stages=8)
    assert made["rests"] == F.RESTS and made["opening"] > 0 and made["frames"] >= F.RESTS * F.STEPS + F.HOLD and made["course"]["sweeps"][-1] == 40
    assert len(made["course"]["sweeps"]) == made["stages"] - made["rests"]


def test_a_small_piece_is_drawn_small_and_a_sweep_is_said_to_its_part():
    pairs = np.array([[0, 1], [1, 2], [2, 3]], dtype=np.int64)
    stage = {"sweeps": 1, "edges": pairs, "energy": 0.0, "proposed": 10, "accepted": 1}
    small, large = (np.abs(F.layouts([stage], n)[0]["place"][:4]).max() for n in (400, 8))
    assert small < 0.35 * large and large == pytest.approx(0.8)
    assert [F.swept(value) for value in (0, 0.25, 7.5, 12.34, 99.96, 1234.5, 3)] == ["0", "0.25", "7.50", "12.3", "100.0", "1,234", "3"]
    assert F.between(0, 0, 0.5) == pytest.approx(0) and 1 < F.between(1, 4, 0.5) < 4
