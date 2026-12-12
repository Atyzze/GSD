from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.operations import push_ladder
from graph_scale_dynamics.research import own_space_healing as H
from graph_scale_dynamics.research import own_space_screen as S
from tests.unit.test_the_healing_of_a_law_s_own_space_reads_its_damage_against_its_undamaged_run import _record

ROOT = Path(__file__).resolve().parents[2]
DESIGN = json.loads((ROOT / "graph_scale_dynamics/resources/readings/study_193_design.json").read_text())


def _state(*, central=("law-c",)) -> dict:
    return {"plan": {"search": dict(DESIGN["focus_plan"]["search"])},
            "class_pushes": {"classes": {f"C{i}": {"law": law} for i, law in enumerate(central)}}}


def test_six_seeds_on_a_central_law_from_1024_and_on_a_pushed_law_from_4096_three_elsewhere():
    state = _state()
    assert [push_ladder.seeds_at(state, "law-c", n) for n in (256, 1024, 4096, 65536)] == [3, 6, 6, 6]
    assert [push_ladder.seeds_at(state, "law-p", n) for n in (1024, 4096, 16384)] == [3, 6, 6]
    assert push_ladder.seeds_at({"plan": {"search": {}}}, "law-c", 65536) == 3, "a design that asks no six: three"
    assert push_ladder.plan(None, 1 << 40, 16, 6) == {"fits": True, "at_once": 6, "seeds": 6, "passes": 1}


def test_193_s_design_pushes_r2_s_law_once_it_is_read_in(monkeypatch):
    from graph_scale_dynamics.operations import push, study_seed

    class Conn:
        def __init__(self, laws):
            self.laws = laws

        def execute(self, sql, args):
            found = [law for law in self.laws if law.startswith(args[1].rstrip("%"))]
            return type("Rows", (), {"fetchone": lambda _self: {"candidate_id": found[0]} if found else None})()

    class Repo:
        def __init__(self, laws):
            self.conn = Conn(laws)
    monkeypatch.setattr(study_seed, "campaign_of", lambda _state: "7")
    state = dict(_state(), events=[])
    assert push_ladder.design_pushes(Repo([]), state) == 0 and not push.laws(state), "not read in yet: nothing"
    law = "23b6e2e423c7" + "0" * 52
    assert push_ladder.design_pushes(Repo([law]), state) == 1
    entry = push.entries(state)[0]
    assert entry["law"] == law and entry["by"] == push_ladder.BY_DESIGN and entry["until"] == 65536
    assert push_ladder.design_pushes(Repo([law]), state) == 0, "pushed once"


def test_healing_keeps_the_damage_put_the_worst_probe_its_gap_and_spread_and_the_component_s_share():
    records = [_record(seed, 4.0, 5.0, 4.5) for seed in (1, 2, 3)]
    found = H.word_of(records, "d", 250)
    assert found["worst"] == "mean_degree" and found["put"] > H.BAND
    assert abs(found["absolute"] - 0.5) < 1e-9 and found["spread"] > 0 and found["giant"] == [1.0, 1.0]
    assert found["removed"] == 3
    name = H.damage_name("local", 16)
    named = [dict(r, start="square", law="law-c", n=1024, damages={name: r["damages"]["d"]}) for r in records]
    summary = S.summary_of(named, damages=[("local", 16)])
    kept = summary[0]["kept"][name][H.LENGTHS.index(250)]
    assert kept["worst"] == "mean_degree" and kept["giant"] == [1.0, 1.0] and set(kept) <= set(S.KEPT)


def test_e7_is_scored_and_shown_and_judges_nothing(monkeypatch, tmp_path):
    from tools import density_reading as DR
    from tools import study_192_reading as R192
    from tools import study_193_reading as R
    monkeypatch.setattr(DR, "laws_of", lambda _root: [])
    monkeypatch.setattr(DR, "counted", lambda laws: laws)
    monkeypatch.setattr(DR, "verdicts", lambda _c, _crit: {"D1": {"verdict": "holds", "said": "d1"},
                                                          "D2": {"verdict": "holds", "said": "d2"}})
    monkeypatch.setattr(R192, "e7", lambda _root, _study: ({"holds": False, "read": "2 missed"}, None))
    found = R.r7(tmp_path, {})
    assert found["holds"] is True and "E7, scored and not judged (misses): 2 missed" in found["read"]
