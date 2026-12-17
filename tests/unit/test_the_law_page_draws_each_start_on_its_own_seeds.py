from __future__ import annotations

import copy

from graph_scale_dynamics.observability import start_by_start
from graph_scale_dynamics.observability.two_chains import two_chains
from graph_scale_dynamics.services.api import readings_route
from tests.unit.test_each_start_climbs_on_its_own_verdict_in_the_blind_draw import BLIND, FCC_DRIFT, TWINS_APART, _seed

STARTS = BLIND["sampling_contract"]["given_starts"]


def _rows(*sizes):
    return [{"n": n, "seed": seed, "metrics": _seed(n, why if seed == 1 else ())} for n, why in sizes for seed in range(3)]


def _sides(chains, n):
    rung = next(r for r in chains["rungs"] if r["n"] == n)
    return {name: bool(side.get("refused_rung")) for name, side in
            {"empty": rung["empty"], "given": rung["given"], **rung["more_given"]}.items()}


def test_a_size_one_start_holds_back_is_drawn_for_every_other_start():
    rows = _rows((1024, ()), (4096, [FCC_DRIFT]), (16384, [TWINS_APART]))
    strict = two_chains(rows, starts=STARTS)
    before = copy.deepcopy(strict)
    assert set(_sides(strict, 4096).values()) == {True}, "one seed not certified hid the size on all its starts"
    drawn = start_by_start.drawn(strict, rows, STARTS)
    assert _sides(drawn, 4096) == {"empty": False, "given": False, "square": False, "fcc": True}
    assert _sides(drawn, 16384) == {"empty": True, "given": True, "square": False, "fcc": False}
    side = drawn["rungs"][1]["more_given"]["square"]
    assert side["d_s"]["seeds"] == 3 and side["d_s"]["mean"] == 2.0 and "log_diameter" in side
    assert drawn["rungs"][0] == strict["rungs"][0] and strict == before, "a size that certified is left as it was read"
    assert start_by_start.drawn({"rungs": strict["rungs"][:1]}, rows, STARTS) == {"rungs": strict["rungs"][:1]}


class _Folder:
    def __init__(self, design):
        self.spec = dict(BLIND, study_design=design)

    def campaign(self, _campaign):
        return {"spec": self.spec}

    def candidate(self, *_given):
        return {"spec": {}}

    def engine_decisions(self, *_given):
        return []


def test_the_page_reads_the_starts_apart_where_the_study_climbs_them_apart_and_nowhere_else(monkeypatch):
    rows = _rows((1024, ()), (4096, [FCC_DRIFT]))
    monkeypatch.setattr(readings_route, "_rows", lambda *_given: rows)
    monkeypatch.setattr(readings_route, "_starts", lambda *_given: STARTS)
    from graph_scale_dynamics.services.api import law_elsewhere
    monkeypatch.setattr(law_elsewhere, "measurements", lambda _repo, _law, _campaign, found: (found, []))
    again = readings_route.structure(_Folder({"kind": "seed", "group": "A"}), "4", "a" * 64)
    classing = readings_route.structure(_Folder({"kind": "class", "group": "N"}), "4", "a" * 64)
    assert _sides(again["chains"], 4096) == {"empty": False, "given": False, "square": False, "fcc": True}
    assert set(_sides(classing["chains"], 4096).values()) == {True}
    for kept in ("score", "phenotype", "starts_reading"):
        assert again[kept] == classing[kept], f"the law's {kept} is read as it was: only what is drawn changed"
