from __future__ import annotations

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
    now = SD.design_for(ROOT, "204")
    return SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, at), at)


def test_it_is_203_without_the_map_with_six_laws_of_its_own_to_4096_nodes():
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    from graph_scale_dynamics.services.worker import quiet_phase
    was, now = SD.design_for(ROOT, "203"), SD.design_for(ROOT, "204")
    assert {key for key in set(was) | set(now) if was.get(key) != now.get(key)} == {"study", "name", "question", "decided", "limits", "campaigns", "listed", "dex", "search_seeds", "path", "sha256"}
    assert now["limits"] == {**{key: value for key, value in was["limits"].items() if key != "law_edges"}, quiet_phase.KEY: quiet_phase.DRAWN}
    assert now["law_budget"] == 0 and [entry["kind"] for entry in now["campaigns"]] == [SD.BLIND, SD.LISTED]
    listed = _spec(1)
    assert listed["engine"]["policy"]["base_sizes"] == [64, 256, 1024, 4096] and not listed["engine"]["policy"]["deep_sizes"] and validate_campaign(listed) == validate_campaign(_spec(0)) == []
    assert listed["study_design"].get("first_seed", 0) == 0 and int(listed["policy"].get("seeds_per_rung") or listed["engine"]["policy"].get("seeds_per_rung") or 4) == 4


def test_its_laws_are_the_operator_s_file_at_six_temperatures_and_the_engine_covers_each_to_4096_nodes(monkeypatch, tmp_path):
    from graph_scale_dynamics.research import babe_draws, babe_moves
    from graph_scale_dynamics.research import sheet_moves as S
    with pytest.raises(ValueError, match="put the file the law's page saves there"):
        SD.listed_laws(SD.design_for(ROOT, "204"), ROOT, tmp_path)
    (tmp_path / "babe.json").write_text(json.dumps(law_of()))
    laws = SD.listed_laws(SD.design_for(ROOT, "204"), ROOT, tmp_path)
    assert laws[0]["candidate_id"] == BABE and [law["spec"]["dynamics"]["beta"] for law in laws] == [4.0, 4.5, 5.0, 5.5, 6.0, 7.0] and [law["label"] for law in laws[1:3]] == ["beta 4.5", "beta 5"]
    criterion = json.loads((READINGS / "study_204_criterion.json").read_text(encoding="utf-8"))
    assert criterion["laws"] == {law["candidate_id"]: law["spec"]["dynamics"]["beta"] for law in laws}
    alike = [json.dumps(dict(law["spec"], dynamics=dict(law["spec"]["dynamics"], beta=0)), sort_keys=True) for law in laws]
    assert len(set(alike)) == 1 and SD.laws_sha256(laws) == SD.design_for(ROOT, "204")["listed"]["laws_sha256"]
    monkeypatch.setattr(S, "lacking", lambda *a, **k: ())
    assert all(engine.covers(law["spec"], n) for engine in (babe_moves, babe_draws) for law in laws for n in (1024, 4096))


def _row(closed: bool, above: float = 0.0) -> dict:
    return {"run_report": {"closed": closed, "pieces": 1, "sheets": [{"faces": "squares", "name": "a torus", "width": 8, "length": 128, "betti": [1, 2, 1]}] if closed else [], "words": "a closed sheet of squares" if closed else "none",
                           "above_the_lowest": above, "there_from_sweep": 1e8, "effort": {"cpu_seconds": 100.0, "quiet": {}}}, "engine": "vector", "accepted_moves": 1000}


def test_the_reader_judges_each_bar_and_leaves_open_what_has_not_ended():
    from tools import study_204_reading as T
    bars, betas = T.criterion()["bars"], T.laws()
    by = {beta: law for law, beta in betas.items()}
    assert set(T.criterion()["predictions"]) == set(T.BARS) and by[4.0] == BABE
    runs = {(by[beta], 1024, start, seed): _row(beta == 5.0, 0.0 if beta == 5.0 else 300.0) for beta in (4.0, 5.0) for start in ("empty", "given") for seed in range(4)}
    asked = {(law, 1024, seed): True for law in betas for seed in range(4)}
    assert T.h2(runs, asked, bars["H2"], betas)["holds"] is True and T.h3(runs, asked, bars["H3"], betas)["there"] == [5.0] and T.h3(runs, asked, bars["H3"], betas)["holds"] is True
    assert T.h2({}, asked, bars["H2"], betas)["holds"] is None and T.h3({}, asked, bars["H3"], betas)["holds"] is None
    warm = {**runs, **{key: _row(True) for key in runs if key[0] == by[4.0]}}
    assert T.h2(warm, asked, bars["H2"], betas)["holds"] is False
    none = {(law, 1024, start, seed): _row(False) for law in betas for start in ("empty", "given") for seed in range(4)}
    assert T.h3(none, asked, bars["H3"], betas)["holds"] is False
    held = {(law, n, "square", seed): _row(True) for law in betas for n in (1024, 4096) for seed in range(4)}
    every = {(law, n, seed): True for law in betas for n in (1024, 4096) for seed in range(4)}
    assert T.h4(held, every, bars["H4"], betas)["holds"] is True and T.h4({}, every, bars["H4"], betas)["holds"] is None
    assert T.h4({**held, (by[6.0], 4096, "square", 1): _row(False)}, every, bars["H4"], betas)["left"][0][:3] == [6.0, 4096, 1]
    known = (by[5.0], 1024, "empty", 0)
    assert T.seen_before() == {known, (by[6.0], 4096, "square", 0)} and T.share_at(runs, asked, by[5.0], 1024, ["empty", "given"]) == {"yes": 7, "of": 7, "waiting": 0}
    assert T.share_at({key: row for key, row in runs.items() if key != known}, asked, by[5.0], 1024, ["empty", "given"]) == {"yes": 7, "of": 7, "waiting": 0}
    [first, *_] = [row for row in T.table(runs, asked, betas) if row["from"] == "nothing" and row["beta"] == 4.0]
    assert first["ended"] == 4 and first["closed"] == 0 and round(first["above_a_node"], 3) == 0.293


def test_its_criterion_stands_on_its_design():
    criterion = json.loads((READINGS / "study_204_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((ROOT / criterion["design"]).read_bytes()).hexdigest() and criterion["bars"]["H4"]["sizes"] == [1024, 4096]


def test_each_of_its_campaigns_has_a_search_seed_of_its_own():
    design = SD.design_for(ROOT, "204")
    seeds = [SD.seed_of(design, index) for index in range(len(design["campaigns"]))]
    assert len(set(seeds)) == len(seeds) == 2
