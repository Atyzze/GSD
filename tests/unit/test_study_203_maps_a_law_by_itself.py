from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import study_design as SD
from tests.unit.test_the_edges_of_a_law_are_walked_out_to_and_halved import _spec as law_of

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
BABE = "a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe"


def _spec(at: int) -> dict:
    from graph_scale_dynamics.operations import campaign_control as control
    now = SD.design_for(ROOT, "203")
    found = SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, at), at)
    return SD.ladder_to(found, now, SD.verify_level(now)) if at == len(now["campaigns"]) else found


def test_203_is_202_with_no_list_of_seeds_and_the_edges_asked_for():
    from graph_scale_dynamics.operations import law_edges
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from graph_scale_dynamics.services.worker import quiet_phase
    was, now = SD.design_for(ROOT, "202"), SD.design_for(ROOT, "203")
    assert {key for key in set(was) | set(now) if was.get(key) != now.get(key)} == {"study", "name", "question", "decided", "limits", "campaigns", "search_seeds", "listed", "dex", "path", "sha256"}
    assert {key: value for key, value in now["limits"].items() if was["limits"].get(key) != value} == {law_edges.KEY: "gsd-law-edges-1", quiet_phase.KEY: quiet_phase.SOONER} and set(was["limits"]) < set(now["limits"])
    assert now["law_budget"] == 0 and [entry["kind"] for entry in now["campaigns"]] == [SD.BLIND] and "listed" not in now
    few = _spec(1)
    assert few["engine"]["policy"]["base_sizes"] + few["engine"]["policy"]["deep_sizes"] == [64, 256] and SD.verify_level(now) == 256 and SD.verify_level(was) == 1024
    assert validate_campaign(_spec(0)) == validate_campaign(few) == []
    policy = {n: one_shot_policy(few, n, BABE, law_of()) for n in (64, 256)}
    assert all(one[quiet_phase.KEY] == quiet_phase.SOONER for one in policy.values()) and policy[64]["probe_share_along"] == 0.0 and "probe_share_along" not in policy[256]


def _entry(**more) -> dict:
    edge = lambda held, lost, word="ends as a web": {"held_to": held, "lost_at": lost, "closed": True, "at_held": None, "at_lost": None if lost is None else {"yes": 3, "asked": 56, "else": [[word, 53]]}}
    told = lambda slow, asked=112, **values: {"values": values, "why": "", "yes": asked, "of": asked, "asked": asked, "slow_sweep": slow, "middle_sweep": slow / 4, "middle_seconds": 3.0, "else": []}
    return {"law": BABE, "phase": "done", "word": "a flat closed sheet", "share": 0.99, "best": "f" * 64, "asked": {BABE: {"values": {}}, "f" * 64: {"values": {"swaps": 0.5}}}, "given_up": {}, "larger": {BABE: told(4e9, 14)},
            "told": {BABE: told(3e7), "f" * 64: told(6e6, swaps=0.5)},
            "edges": {"degree_anchor": {"own": 5.0, "down": edge(1.2, 1.1), "up": edge(20.0, None)}, "induced_square_count": {"own": -6.0, "down": edge(-5.3, -5.1, "not there in time"), "up": edge(-7.6, -7.8)},
                      "square_edge_overlap": {"own": 1.0, "down": edge(0.8, 0.77), "up": edge(1.2, 1.24)}, "locality": {"own": 0.0, "up": edge(0.9, None)}}, **more}


def test_the_reader_judges_each_bar_and_leaves_open_what_is_not_closed():
    from tools import study_203_reading as T
    bars, entry = T.criterion()["bars"], _entry()
    assert T.criterion()["law"] == BABE and set(T.criterion()["predictions"]) == set(T.BARS)
    assert T.e2(entry, bars["E2"])["holds"] is True and T.e2(dict(entry, share=0.8), bars["E2"])["holds"] is False and T.e2(None, bars["E2"])["holds"] is None
    assert T.e3(entry, bars["E3"])["holds"] is True
    entry["edges"]["induced_square_count"]["up"]["held_to"] = -8.5
    assert T.e3(entry, bars["E3"])["holds"] is False and T.e3(entry, bars["E3"])["beyond"] == ["induced_square_count"]
    entry["edges"]["induced_square_count"]["up"].update(held_to=-7.6, closed=False)
    assert T.e3(entry, bars["E3"])["holds"] is None and "not closed yet" in T.e3(entry, bars["E3"])["read"]
    assert T.e4(entry, bars["E4"])["holds"] is True and T.e4(entry, bars["E4"])["times"] == 5.0
    assert T.e4(dict(entry, phase="the fastest"), bars["E4"])["holds"] is None and T.e4(dict(entry, best=BABE), bars["E4"])["holds"] is False


def test_the_reading_of_a_log_tells_the_edges_and_the_fastest(tmp_path):
    from tools import study_203_reading as T
    (tmp_path / "focus.json").write_text(json.dumps({"law_edges": {"laws": {BABE: _entry()}}}))
    (tmp_path / "tables").mkdir()
    with gzip.open(tmp_path / "tables" / "chains.ndjson.gz", "wt") as out:
        out.write("")
    (tmp_path / "study.json").write_text("{}")
    said = "\n".join(T.lines(T.reading(tmp_path)))
    assert "square_edge_overlap, as drawn 1: down between 0.8 and 0.77, then ends as a web" in said and "then not there in time" in said and "held to 20, the furthest tried" in said and "locality, as drawn 0: down it begins there" in said
    assert "1. 6,000,000 sweeps for the slowest quarter" in said and "swaps 0.5" in said and "at N=256: as drawn: 14 of 14" in said and "law a283415b10db at N=64: done" in said


def test_its_criterion_stands_on_its_design_and_paper_says_where_the_sheet_is_the_lowest():
    criterion = json.loads((READINGS / "study_203_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((ROOT / criterion["design"]).read_bytes()).hexdigest()
    a_link = lambda b, c, squares: b * squares / 4 + c * squares * (squares - 1) / 2
    for b, c, sheet in ((-6, 1, True), (-3.9, 1, False), (-8.1, 1, False), (-6, 0.74, False), (-6, 1.51, False), (-6, 0.76, True), (-6, 1.49, True)):
        assert (min(range(12), key=lambda squares: a_link(b, c, squares)) == 2) is sheet
    assert [limit for _axis, _side, limit, _inside in criterion["bars"]["E3"]["edges"]] == pytest.approx([4.0, 8.0, 0.75, 1.5, 1.0])
