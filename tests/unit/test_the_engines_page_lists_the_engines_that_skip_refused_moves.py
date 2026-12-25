from __future__ import annotations

from types import SimpleNamespace

import pytest

from graph_scale_dynamics.operations import run_window as W
from graph_scale_dynamics.operations import skipping_engines as K
from graph_scale_dynamics.research import babe_draws, babe_late, babe_moves, heat_bath, quiet_moves, sheet_moves
from graph_scale_dynamics.services.worker import quiet_phase as P

STUDY = {"engine": "study", "name": "vector", "does": W.STUDY_S}
ENGINES = (quiet_moves, sheet_moves, babe_moves, babe_draws, babe_late)


@pytest.fixture(autouse=True)
def afresh():
    K.here.cache_clear()
    yield
    K.here.cache_clear()


def _repo(*settings):
    return SimpleNamespace(active_campaigns=lambda: [{"spec": {"limits": {} if one is None else {P.KEY: one}}} for one in settings])


def test_every_engine_a_run_s_record_can_name_is_listed_by_the_name_the_run_s_page_gives_it():
    rows = K.here()
    assert {row["shown"].lower() for row in rows} == set(P.NAMES.values()) == {name for name, _does in W.ENGINES.values()}
    assert {row["fingerprint"].split("+")[0] for row in rows} == set(P.NAMES)
    for engine, row in zip(ENGINES, rows, strict=True):
        assert row["does"] == W.engine_said(engine.CONTRACT)["does"] and row["largest"] == engine.LARGEST and row["laws"]
    assert f"{len(heat_bath.TERMS)} terms" in rows[0]["laws"] and rows[3]["laws"] == K.OF_BABE
    assert rows[4]["laws"].startswith(K.OF_BABE) and rows[4]["laws"].endswith(P.SETTLED), "no other setting lets the late engine take over"


def test_an_engine_this_processor_cannot_run_is_listed_with_what_it_lacks(monkeypatch):
    monkeypatch.setattr(sheet_moves, "lacking", lambda needs=sheet_moves.NEEDS, **_given: tuple(one for one in needs if one == "bmi2"))
    rows = {row["engine"]: row for row in K.here()}
    assert rows["gsd-babe-draws"]["lacks"] == ["bmi2"] and not rows["gsd-babe-draws"]["available"] and rows["gsd-sheet-moves"]["lacks"] == [] and rows["gsd-quiet-moves"]["lacks"] == []


def test_a_fingerprint_changes_with_the_engine_s_source(tmp_path):
    source, core = tmp_path / "one.c", tmp_path / "core.c"
    source.write_text("one")
    core.write_text("core")
    engine = SimpleNamespace(CONTRACT="gsd-an-engine-1", SOURCE=source, CORE=core)
    first = K.fingerprint(engine)
    core.write_text("another")
    assert first.startswith("gsd-an-engine-1+") and K.fingerprint(engine) != first


def test_the_late_engine_s_fingerprint_covers_the_source_it_stands_on():
    assert babe_late.CORE == babe_draws.SOURCE and f'#include "{babe_draws.SOURCE.name}"' in babe_late.SOURCE.read_text(encoding="utf-8")


def test_the_page_says_whether_the_folder_s_study_asks_for_them_and_from_when():
    assert K.reading(_repo(None, None))["asked"] is None
    asked = K.reading(_repo(None, P.DRAWN))["asked"]
    assert asked["setting"] == P.DRAWN and asked["from_sweep"] == P.FROM_SWEEPS and asked["said"] == P.SAID
    assert [K.reading(_repo(setting))["asked"]["from_sweep"] for setting in (P.EVERY_SIZE, P.SETTLED)] == [0, 0], "both draw from the first move"


def _saved(course, **more):
    return {"n": 1024, "moves": 1024 * 9000, "effort": {"quiet": {"gsd-babe-draws-1, build 1153": {"changes": 5, "changing_seconds": 1.0}, **more}, "course": course},
            "trajectory": [{"move": 0}, {"move": 1024 * 1500, P.SINCE: 1024 * 1000}, {"move": 1024 * 9000 - 1, P.SINCE: 1024 * 1000}]}


def test_an_engine_that_went_on_through_an_update_is_told_once():
    course = [{"by": "babe draws", "from": 6000.25, "to": 9000.0, "changes": 7, "seconds": 3.0}]
    found = W.engines_of(_saved(course), STUDY)
    assert [(row["name"], row["from"], row["why"]) for row in found["rows"]] == [("vector", 0, W.BEGINS), ("babe draws", 1000.0, W.ITS_OWN)]
    assert found["told_from"] == 6000.25 and found["recorded"] is False and found["now"] == "babe draws" and [(one["sweeps"], one["changes"]) for one in found["made"]] == [(3000, 7)], "what the run noted is counted from where it began to"


def test_another_engine_after_an_update_is_still_told_apart():
    course = [{"by": "babe", "from": 6000.25, "to": 9000.0, "changes": 7, "seconds": 3.0}]
    assert [(row["name"], row["from"]) for row in W.engines_of(_saved(course), STUDY)["rows"]] == [("vector", 0), ("babe draws", 1000.0), ("babe", 6000.25)]
    two = W.engines_of(_saved([dict(course[0], by="babe draws")], **{"gsd-babe-moves-1, build 1153": {"changes": 2, "changing_seconds": 1.0}}), STUDY)
    assert [(row["name"], row["from"]) for row in two["rows"]] == [("vector", 0), ("babe and babe draws", 1000.0), ("babe draws", 6000.25)]
