from __future__ import annotations

import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from graph_scale_dynamics.operations import engine_bench as B
from graph_scale_dynamics.operations import run_window as W
from graph_scale_dynamics.operations import skipping_engines as K
from graph_scale_dynamics.research import babe_draws, babe_late, babe_moves, heat_bath, quiet_moves, sheet_moves
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import quiet_phase as P

ROOT = Path(__file__).resolve().parents[2]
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
    rows = {row["engine"]: row for row in K.here()}
    assert {row["fingerprint"].split("+")[0] for row in rows.values()} == set(P.NAMES)
    for engine in ENGINES:
        row = rows[W.engine_said(engine.CONTRACT)["engine"]]
        assert row["shown"].lower() == W.engine_said(engine.CONTRACT)["name"] and row["does"] == W.engine_said(engine.CONTRACT)["does"] and row["largest"] == engine.LARGEST
    assert f"{len(heat_bath.TERMS)} terms" in rows["gsd-quiet-moves"]["exactly"] and {name for name, row in rows.items() if row["laws"] == K.OF_SQUARES} == {"gsd-babe-moves", "gsd-babe-draws", "gsd-babe-late"}


@pytest.mark.parametrize("setting, sampler", [(None, "gsd-babe-draws"), (P.DRAWN, "gsd-babe-draws"), (P.EVERY_SIZE, "gsd-babe-draws"), (P.SETTLED, "gsd-babe-late")])
def test_the_page_has_four_and_the_sampler_is_the_one_the_folder_s_study_uses(monkeypatch, setting, sampler):
    monkeypatch.setattr(sheet_moves, "lacking", lambda needs=sheet_moves.NEEDS, **_given: ())
    rows = K.reading(_repo(setting))["engines"]
    assert [row["shown"] for row in rows] == ["Sheet", "Tally", "Sampler", "Quiet"] and rows[2]["engine"] == sampler
    K.here.cache_clear()
    monkeypatch.setattr(sheet_moves, "lacking", lambda needs=sheet_moves.NEEDS, **_given: tuple(one for one in needs if one == "avx512vbmi"))
    assert K.reading(_repo(setting))["engines"][2]["engine"] == "gsd-babe-draws", "where the processor lacks it the setting's runs are made by the first way"


def test_a_reader_is_told_when_each_is_good_and_when_it_is_not_without_the_names_of_terms():
    said = K.reading(_repo())
    words = " ".join([said["lead"], *(row[key] for row in said["engines"] for key in ("best", "weak", "does", "laws"))])
    assert all(row["best"] and row["weak"] and row["best"] != row["weak"] for row in said["engines"])
    assert not [name for name in ("induced", "anchor", "overlap", "beta", "babe", "a283415b", *heat_bath.TERMS) if name in words]


def test_each_engine_that_makes_every_move_says_what_it_is_best_for():
    rows = B.engines_here()
    assert {row["engine"] for row in rows} == set(B.WRITTEN_IN) == set(B.BEST) and all(row["best"] == B.BEST[row["engine"]] for row in rows)
    assert len(set(B.BEST.values())) == len(B.BEST) and "the same run to the last bit" in B.LEAD


def test_the_list_says_what_each_engine_is_made_of_and_its_sources_bear_it_out():
    rows = {row["engine"]: row for row in K.here()}
    for engine in ENGINES:
        said, files = rows[W.engine_said(engine.CONTRACT)["engine"]]["written_in"], K.sources(engine.SOURCE)
        text = "".join(path.read_text(encoding="utf-8") for path in files)
        assert "no assembly" in said and {path.suffix for path in files} == {".c"} and not re.search(r'asm[^"\n]*"[^"\n]+"', text)
        assert ("AVX-512" in said) == ("_mm512_" in text) and ("Quiet's" in said) == (engine is not quiet_moves and quiet_moves.SOURCE in files)
    for name in R.ENGINES:
        files = [path for pattern in R.ENGINES[name].sources for path in ROOT.glob(pattern)]
        kernels = [len(re.findall(r"^\s*\.globl", path.read_text(encoding="utf-8"), re.M)) for path in files if path.suffix == ".S"]
        assert [int(found) for found in re.findall(r"(\d+) inner loops", B.WRITTEN_IN[name])] == kernels and ("assembly" in B.WRITTEN_IN[name]) == bool(kernels)


def test_an_engine_this_processor_cannot_run_is_listed_with_what_it_lacks(monkeypatch):
    monkeypatch.setattr(sheet_moves, "lacking", lambda needs=sheet_moves.NEEDS, **_given: tuple(one for one in needs if one == "bmi2"))
    rows = {row["engine"]: row for row in K.here()}
    assert rows["gsd-babe-draws"]["lacks"] == ["bmi2"] and not rows["gsd-babe-draws"]["available"] and rows["gsd-sheet-moves"]["lacks"] == [] and rows["gsd-quiet-moves"]["lacks"] == []


def test_a_fingerprint_changes_with_the_engine_s_source_and_with_every_source_it_includes(tmp_path):
    source, core, deeper = (tmp_path / name for name in ("one.c", "core.c", "deeper.c"))
    source.write_text('#include <math.h>\n#include "core.c"\n')
    core.write_text('#include "deeper.c"\n#include "one.c"\n')
    deeper.write_text("int one;")
    engine = SimpleNamespace(CONTRACT="gsd-an-engine-1", SOURCE=source)
    first = K.fingerprint(engine)
    deeper.write_text("int another;")
    assert first.startswith("gsd-an-engine-1+") and K.fingerprint(engine) != first and K.sources(source) == [source, core, deeper]
    assert [[path.name for path in K.sources(engine.SOURCE)] for engine in ENGINES] == [["quiet_moves.c"], ["sheet_moves.c", "quiet_moves.c"], ["babe_moves.c", "quiet_moves.c", "babe_core.c"], ["babe_draws.c"], ["babe_late.c", "babe_draws.c"]]


def test_sheet_and_tally_make_quiet_s_runs_and_the_sampler_its_own():
    rows = {row["engine"]: row for row in K.here()}
    assert {name for name, row in rows.items() if "Quiet's to the bit" in row["does"]} == {"gsd-sheet-moves", "gsd-babe-moves"}
    law = {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}} for op, params, c0 in (("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0), ("square_edge_overlap", {}, 1.0))],
           "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}
    if not sheet_moves.lacking(needs=babe_draws.NEEDS):
        quiet, sheet, tally, sampler = (engine.run(law, 48, [], 9, moves_to=1e9, most=60, seconds=60.0, log=True)["log"] for engine in ENGINES[:4])
        assert quiet == sheet == tally and len(quiet) == 60 and [one[0] for one in sampler] != [one[0] for one in quiet]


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
    assert [(row["name"], row["from"], row["why"]) for row in found["rows"]] == [("vector", 0, W.BEGINS), ("sampler", 1000.0, W.ITS_OWN)]
    assert found["told_from"] == 6000.25 and found["recorded"] is False and found["now"] == "sampler" and [(one["sweeps"], one["changes"]) for one in found["made"]] == [(3000, 7)], "what the run noted is counted from where it began to"


def test_another_engine_after_an_update_is_still_told_apart():
    course = [{"by": "babe", "from": 6000.25, "to": 9000.0, "changes": 7, "seconds": 3.0}]
    assert [(row["name"], row["from"]) for row in W.engines_of(_saved(course), STUDY)["rows"]] == [("vector", 0), ("sampler", 1000.0), ("tally", 6000.25)]
    two = W.engines_of(_saved([dict(course[0], by="babe draws")], **{"gsd-babe-moves-1, build 1153": {"changes": 2, "changing_seconds": 1.0}}), STUDY)
    assert [(row["name"], row["from"]) for row in two["rows"]] == [("vector", 0), ("sampler and tally", 1000.0), ("sampler", 6000.25)]


def test_every_name_a_record_holds_is_shown_as_its_engine_and_the_record_stays_as_it_is():
    course = [{"by": noted, "from": 1000.0 * at, "to": 1000.0 * (at + 1), "changes": 1, "seconds": 1.0} for at, noted in enumerate(["vector", *P.NAMES.values()])]
    kept = [dict(one) for one in course]
    assert [row["name"] for row in W.told_course(course, STUDY)["rows"]] == ["vector", "quiet", "sheet", "tally", "sampler", "sampler"] and course == kept


@pytest.mark.skipif(bool(sheet_moves.lacking(needs=babe_draws.NEEDS)), reason="this processor lacks what the engine needs")
def test_the_laws_named_are_those_the_two_engines_take():
    def law(squares=-6.0, overlaps=1.0, links=4, weight=5.0, **dynamics):
        terms = (("degree_anchor", {"k": links}, weight), ("induced_square_count", {}, squares), ("square_edge_overlap", {}, overlaps))
        return {"dsl_version": 1, "init": "empty", "terms": [{"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}} for op, params, c0 in terms],
                "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, **dynamics}}
    said = next(row["exactly"] for row in K.here() if row["engine"] == "gsd-babe-draws")
    assert "at -6 and" in said and "at +1," in said and said.endswith("at beta 3.75 or colder")
    for engine in (babe_moves, babe_draws):
        assert all(engine.covers(one, 1024) for one in (law(), law(beta=3.75), law(beta=7.0), law(zero_temperature=True), law(links=6, weight=2.0)))
        assert not any(engine.covers(one, 1024) for one in (law(beta=3.5), law(squares=-5.0), law(overlaps=2.0)))
