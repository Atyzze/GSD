from __future__ import annotations

import json

import numpy as np
import pytest

from graph_scale_dynamics.research import temperature_profile as T
from graph_scale_dynamics.research import temperature_reading as R
from graph_scale_dynamics.research import temperature_search as S
from graph_scale_dynamics.resources import committed


def _row(n, profile, seed, first, **more) -> dict:
    return {"contract": T.ROW, "n": n, "start": "empty", "arm": T.name_of(profile), "profile": profile, "seed": seed, "first": first, "ran": first or 1e9, "longest": 1e9, "held": None if first is None else 0.95, "changes": 10, "seconds": 0.5, "closed": first is not None, **more}


def test_rows_packed_and_unpacked_are_the_rows():
    rows = [_row(64, T.steady(3.0), seed, 1234.5 * (seed + 1)) for seed in range(3)] + [_row(64, T.moving(T.DOUBLINGS, 2.5, 3.5, 1e6), 0, None)]
    put = {"contract": T.STAYS, "n": 64, "start": "square", "arm": "steady 3", "profile": T.steady(3.0), "seed": 4, "sweeps": 1e6, "held": 0.25, "left_it": 9, "at_the_end": 12.0, "changes": 77}
    held = R.unpacked(json.loads(json.dumps(R.packed({"map": [*rows, put], "search": []}))))
    same = lambda one: {key: one[key] for key in ("contract", "n", "start", "arm", "profile", "seed", "held", "changes")}
    assert held["search"] == [] and sorted(map(str, map(same, held["map"]))) == sorted(map(str, map(same, [*rows, put])))
    assert [row["first"] for row in held["map"] if row["contract"] == T.ROW and row["arm"] == "steady 3"] == [1234.5, 2469.0, 3703.5]


def test_the_beta_from_which_a_sheet_put_there_stays_is_read_between_two():
    assert R.held_from([2.0, 3.0, 4.0], [0.1, 0.8, 1.0], 0.9) == pytest.approx(3.5)
    assert R.held_from([2.0, 3.0], [0.95, 0.99], 0.9) is None, "nothing tried was hot enough to lose it"


def test_how_long_a_profile_stands_near_a_temperature_is_counted_over_its_stages():
    assert R.within_a_tenth(T.moving(T.ONE_STEP, 2.0, 4.0, 100.0), 4.0, 400.0) == pytest.approx(0.75)
    assert R.within_a_tenth(T.steady(4.3), 4.0, 10.0) == 1.0 and R.within_a_tenth(T.steady(4.5), 4.0, 10.0) == 0.0


def test_a_wait_with_no_memory_is_told_from_one_that_grows():
    draw = np.random.default_rng(1)
    rest = lambda times: [one["rest"] / np.mean(times) for one in T.still_to_wait([_row(64, T.steady(3.0), seed, float(time)) for seed, time in enumerate(times)])]
    assert np.allclose(rest(draw.exponential(1e6, 20000)), 1.0, atol=0.1)
    grows = rest(np.exp(2.0 * draw.standard_normal(20000)) * 1e6)
    assert grows[0] < grows[2] < grows[3] < grows[5] and grows[5] > 3


@pytest.mark.skipif(not committed.path("temperature_1_judged.json").is_file(), reason="the study's reading is not filed yet")
def test_the_filed_reading_is_what_its_rows_say():
    read = lambda name: json.loads(committed.path(name).read_text(encoding="utf-8"))
    criterion, filed = read(S.CRITERION), read("temperature_1_judged.json")
    again = json.loads(json.dumps(R.judge(criterion, read(R.AS_RUN), R.unpacked(read("temperature_1_rows.json")))))
    assert again["predictions"] == filed["predictions"]
    for n, size in filed["sizes"].items():
        assert again["sizes"][n]["best"] == size["best"] and again["sizes"][n]["table"] == size["table"]
    for n, card in filed["searches"].items():
        assert {key: again["searches"][n].get(key) for key in ("phase", "steady", "moving", "chosen", "profile")} == {key: card.get(key) for key in ("phase", "steady", "moving", "chosen", "profile")}
