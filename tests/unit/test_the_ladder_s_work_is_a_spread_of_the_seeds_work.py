from __future__ import annotations

from graph_scale_dynamics.observability import kappa_seconds as K


def test_every_seed_s_work_is_kept_as_a_sample_and_read_as_five_per_cent_median_and_ninety_five():
    state = {"contract": K.KAPPA_SECONDS_CONTRACT, "cursor": ["", ""], "rungs": {}}
    for units in range(1, 101):
        K.note_work(state, 4096, str(units * 1_000_000_000))
    K.note_work(state, 4096, None)
    K.note_work(state, 4096, "not a number")
    rung = state["rungs"]["4096"]
    assert rung["work_seeds"] == 100 and rung["work_most"] == 100_000_000_000 and len(rung["work_sample"]) == 100
    assert K.work_band(rung) == {"work_units_p05": 6_000_000_000, "work_units_median": 51_000_000_000,
                                 "work_units_p95": 96_000_000_000}
    assert K.work_band({}) == {"work_units_p05": None, "work_units_median": None, "work_units_p95": None}


def test_the_sample_stays_its_size_however_many_seeds_are_read_and_the_most_is_never_lost():
    state = {"contract": K.KAPPA_SECONDS_CONTRACT, "cursor": ["", ""], "rungs": {}}
    for units in range(1, 5001):
        K.note_work(state, 64, units)
    rung = state["rungs"]["64"]
    assert len(rung["work_sample"]) == K.SAMPLE_SIZE and rung["work_seeds"] == 5000 and rung["work_most"] == 5000
    band = K.work_band(rung)
    assert band["work_units_p05"] < band["work_units_median"] < band["work_units_p95"] <= 5000
    assert 1500 < band["work_units_median"] < 3500, "a sample of the whole run, not of its first seeds"


def test_a_state_of_the_scan_before_919_is_read_again_from_its_first_measurement():
    class Flags:
        def get_flag(self, key, default=""):
            return '{"contract":"gsd-kappa-seconds-1","cursor":["2026-12-01T10:00:00Z","x"],"rungs":{"64":{"count":3}}}'

    assert K._load(Flags(), "7") == {"contract": K.KAPPA_SECONDS_CONTRACT, "cursor": ["", ""], "rungs": {}}


def test_a_seed_past_its_own_budget_is_counted_and_one_cut_under_it_is_not():
    state = {"contract": K.KAPPA_SECONDS_CONTRACT, "cursor": ["", ""], "rungs": {}}
    tera = 1_000_000_000_000
    K.note_work(state, 4096, 1.29 * tera, budget=1.6 * tera, first=0.2 * tera)
    K.note_work(state, 4096, 1.72 * tera, budget=3.2 * tera, first=1.72 * tera)
    rung = state["rungs"]["4096"]
    assert rung.get("work_past_own", 0) == 0 and rung.get("work_first_past_own", 0) == 0, (
        "a longer chain held to twice the size's budget used 1.72 T of its 3.2 T: within its own limit")
    assert rung["work_budgets"] == [1_600_000_000_000, 3_200_000_000_000] and abs(rung["work_most_share"] - 0.80625) < 1e-4
    K.note_work(state, 4096, 1.70 * tera, budget=1.6 * tera, first=1.70 * tera)
    assert rung["work_past_own"] == 1 and rung["work_first_past_own"] == 1, "past its own budget, in its first chunk"
    K.note_work(state, 4096, 1.65 * tera, budget=1.6 * tera, first=0.4 * tera)
    assert rung["work_past_own"] == 2 and rung["work_first_past_own"] == 1, "past it, but not in its first chunk"
    K.note_work(state, 4096, 1.0 * tera)
    assert rung["work_seeds"] == 5 and rung["work_past_own"] == 2, "a seed whose budget is not written is read, not judged"
    cells = {"work_most_share", "work_budgets", "work_past_own", "work_first_past_own"}
    assert cells <= set(K.ladder_cells(type("R", (), {"get_flag": lambda self, key, default="": __import__("json").dumps(state)})(), "7")[4096])
