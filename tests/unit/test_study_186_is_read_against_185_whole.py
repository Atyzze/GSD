from __future__ import annotations

import gzip
import json
import types
from pathlib import Path

from graph_scale_dynamics.research import proof_rehearsal as PR
from graph_scale_dynamics.research import study_compare as SC

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
LAW = "a" * 64
ORDER = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def _chain(**more) -> dict:
    row = {"law": LAW, "n": 1024, "seed": 0, "chain": "empty", "run": "r1", "ran": True, "source": "s", "campaign_id": "5",
           "termination": None, "final_edges": 900, "peak_edges": 950, "max_degree": 9, "moves": 10, "accepted_moves": 4,
           "work_units": 12}
    return dict(row, **more)


def _rung(**more) -> dict:
    row = {"law": LAW, "n": 1024, "source": "s", "campaign_id": "5", "seeds": 3, "analysis_version": "analysis-5.3.0",
           "d_s": 1.5, "d_s_se": 0.1, "mean_degree": 2.0}
    return dict(row, **more)


def _conditions(states: dict, numbers: dict | None = None) -> dict:
    return {"n": 4096, "starts": {name: {"state": states.get(name, "dark")} for name in ORDER},
            "numbers": numbers or {"square": {"mean_degree": [4.0, 0.0]}},
            "above": {"read": True, "states": {name: states.get(name, "dark") for name in ORDER}}}


def test_a_chain_or_rung_is_compared_only_with_the_one_run_the_same_way():
    was = {"chains": [_chain(), _chain(seed=1), _chain(n=256, run="r9")], "rungs": [_rung()]}
    same = SC.chains({"chains": [_chain(source="186"), _chain(seed=1, source="186")]}, was)
    assert same["compared"] == 2 and same["same"] == 2
    moved = SC.chains({"chains": [_chain(final_edges=901)]}, was)
    assert moved["apart"] == [{"law": LAW, "n": 1024, "seed": 0, "start": "empty", "what": ["final_edges"]}]
    assert SC.chains({"chains": [_chain(run="another way")]}, was)["compared"] == 0
    new = {"chains": [_chain(source="186"), _chain(seed=1, source="186")], "rungs": [_rung(source="186")]}
    assert SC.rungs(new, {"chains": [_chain()], "rungs": [_rung()]}) == {
        "compared": 0, "same": 0, "on_other_chains": 1, "apart": [], "apart_count": 0}, (
        "a rung of other seeds is not this rung")
    assert SC.rungs(new, was)["same"] == 1
    new_one = {"chains": [_chain(source="186")], "rungs": [_rung(source="186", d_s=1.5000001)]}
    was_one = {"chains": [_chain()], "rungs": [_rung()]}
    assert SC.rungs(new_one, was_one)["apart"] == [{"law": LAW, "n": 1024, "what": ["d_s"]}], "to the last digit"


def test_the_words_the_class_and_each_start_s_numbers_are_read_against_the_record_and_the_dex():
    record = {"letters": {"kept": "K", "dark": "D", "empty": "E", "full": "F", "a line": "L", "another": "A",
                          "unsettled": "U"},
              "laws": {LAW: {"n": 4096, "words": "DDKDDDDD", "above": "DDKDDDDD", "class_916": None}}}
    from graph_scale_dynamics.observability import schemes as S
    found = _conditions({"square": "kept"})
    record["laws"][LAW]["class_916"] = S.class_name(S.class_of("916", found))
    assert SC.words({"laws": {LAW: {"conditions": found}}}, record)["same"] == 1
    other = _conditions({"square": "dark"})
    assert SC.words({"laws": {LAW: {"conditions": other}}}, record)["apart"][0]["what"][:2] == ["words", "above"]
    assert SC.numbers({"laws": {LAW: {"conditions": found}}}, {"laws": {LAW: {"conditions": found}}})["same"] == 1
    moved = _conditions({"square": "kept"}, {"square": {"mean_degree": [4.00001, 0.0]}})
    assert SC.numbers({"laws": {LAW: {"conditions": moved}}}, {"laws": {LAW: {"conditions": found}}})["apart_count"] == 1


def _decisions(root: Path, rows: list[dict]) -> Path:
    (root / "tables").mkdir(parents=True)
    with gzip.open(root / "tables" / "decisions.ndjson.gz", "wt", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    return root


def test_each_decision_is_the_one_185_s_own_facts_give_on_these_rules(tmp_path, monkeypatch):
    from graph_scale_dynamics.decisions import replay as R
    monkeypatch.setattr(R, "replay", lambda inputs: types.SimpleNamespace(**inputs["gives"]))
    run = {"action": "run_next", "rule": "base_block", "next_n": 4096, "at_n": 1024}
    stop = {"action": "stop", "rule": "over_budget", "next_n": None, "at_n": 1024}
    was = _decisions(tmp_path / "185", [dict(run, decision_id="01-a", campaign_id="1", candidate_id=LAW,
                                             inputs_json=json.dumps({"gives": stop}))])
    same = _decisions(tmp_path / "186", [dict(stop, decision_id="02-a", campaign_id="1", candidate_id=LAW)])
    found = SC.decisions(same, was)
    assert found["same"] == 1 and found["was_otherwise_on_these_rules"] == 1, (
        "185 decided otherwise under its own price; 186 is read against what its facts give now")
    other = _decisions(tmp_path / "186b", [dict(run, decision_id="02-a", campaign_id="1", candidate_id=LAW)])
    assert SC.decisions(other, was)["apart_count"] == 1


def test_a_zone_is_matched_by_its_class_and_terms_its_centre_and_edges_read():
    def zone(centre, lo, hi):
        return {"zone": 3, "class": {"name": "keeps square"}, "terms": ["edge_count"], "centre": centre,
                "edges": {"4096": {"edges": [{"param": "term 1 c0", "sign": 1, "lo": lo, "hi": hi}], "found": 1}}}
    was = {"zones": [zone(LAW, 0.5, 0.75)]}
    held = SC.zones({"zones": [zone(LAW, 0.75, 1.0)]}, was)
    assert held["compared"] == 1 and held["centres_same"] == 1 and held["edges_further_count"] == 0
    moved = SC.zones({"zones": [zone("b" * 64, 0.5, 0.75)]}, was)
    assert moved["compared"] == 1 and moved["centres_same"] == 0, "a zone whose centre moved is apart"
    far = SC.zones({"zones": [zone(LAW, 2.0, 2.25)]}, was)
    assert far["centres_same"] == 1 and far["edges_further_count"] == 1, "an edge more than a step away is apart"
    whole = SC.judged({"P1": {"compared": 1, "apart_count": 0}, "P2": {"numbers": {"compared": 1, "apart_count": 0},
                                                                       "rungs": {"compared": 0, "apart_count": 0}},
                       "P3": {"compared": 1, "apart_count": 0}, "P4": {"compared": 1, "apart_count": 0}, "P5": held})
    assert whole["passes"] and whole["failing"] == []


def test_the_rehearsal_takes_its_laws_by_rule_one_class_at_a_time():
    record = {"laws": {"1" * 64: {"class_916": "keeps bcc"}, "2" * 64: {"class_916": "keeps bcc"},
                       "3" * 64: {"class_916": "keeps square"}, "4" * 64: {"class_916": "keeps bcc"}}}
    usable = {law: {"source": "s"} for law in record["laws"]}
    from unittest import mock
    with mock.patch.object(PR, "sources_of", return_value=dict(usable, **{"5" * 64: {"source": "s"}})):
        assert PR.chosen({}, ROOT, record, 3) == ["1" * 64, "3" * 64, "5" * 64]
        assert PR.chosen({}, ROOT, record, 5) == ["1" * 64, "3" * 64, "5" * 64, "2" * 64, "4" * 64], (
            "a law with no class in the record is taken after the classes, and not left out")
    assert PR.rung_apart({"d_s": 1.0, "n": 64, "seeds": 3}, {"d_s": 1.0, "n": 64, "seeds": 3}) == []
    assert PR.rung_apart({"d_s": 1.0, "study": "x"}, {"d_s": 1.1, "study": "y"}) == [
        {"what": "d_s", "recorded": 1.1, "read": 1.0}]


def test_a_seed_run_twice_under_two_executions_is_two_runs_each_against_its_own_chains():
    from graph_scale_dynamics.operations import zone_bench
    row = {"law": LAW, "n": 4096, "seed": 0, "replicate": 0, "source": "s", "campaign_id": "4", "chain": "bcc",
           "ran": True, "termination": None, "final_edges": 10, "peak_edges": 11, "max_degree": 3, "accepted_moves": 1,
           "work_units": 5}
    part = {"laws": {LAW: {"spec": {"terms": []}}}, "executions": {"x16": {"execution": {"sweeps_multiplier": 16}},
                                                                    "x128": {"execution": {"sweeps_multiplier": 128}}},
            "chains": [dict(row, run="x128", moves=31457280), dict(row, run="x16", moves=7864320)]}
    jobs = zone_bench.spec_of(part, law=LAW)["jobs"]
    assert sorted((job["run"], job["recorded"]["bcc"]["moves"]) for job in jobs) == [("x128", 31457280),
                                                                                     ("x16", 7864320)]
    assert PR.repeated(jobs) == {(LAW, 4096, 0)}


def test_a_run_today_s_budget_refuses_is_said_and_the_rehearsal_goes_on(monkeypatch):
    from graph_scale_dynamics.scaleflow import one_shot
    from graph_scale_dynamics.services.worker import engine_registry

    def refused(*_a, **_k):
        raise one_shot.PastBudgetBeforeAWholeChunk({"budget": 1, "units": 2, "at_move": 3, "chain": "tesseract",
                                                    "multiplier": 32, "chunks": 0})
    monkeypatch.setattr(one_shot, "run_one_shot", refused)
    monkeypatch.setattr(engine_registry, "simulate_of", lambda _engine: None)
    spec = {"laws": {LAW: {}}, "executions": {"x32": {"execution": {"sweeps_multiplier": 32, "one_shot": {}}}}}
    found = PR.run_job(spec, {"law": LAW, "n": 4096, "seed": 0, "run": "x32", "recorded": {"bcc": {}}}, "rust",
                       analyse=False)
    assert not found["to_the_bit"] and "budget" in found["refused"]


def test_a_decision_185_kept_nothing_to_replay_is_read_as_recorded_and_one_under_942_s_price_may_differ(
        tmp_path, monkeypatch):
    from graph_scale_dynamics.decisions import replay as R
    monkeypatch.setattr(R, "replay", lambda inputs: types.SimpleNamespace(**inputs["gives"]))
    refused = {"action": "stop", "rule": "invalid_spec", "next_n": None, "at_n": None}
    longer = {"action": "run_next", "rule": "starts_apart", "next_n": 16384, "at_n": 4096}
    parked = {"action": "stop", "rule": "over_budget", "next_n": None, "at_n": 4096}
    past = {"budget_use": [{"seed": 0, "budget_fraction": 1.134515, "reached": True}]}
    within = {"budget_use": [{"seed": 0, "budget_fraction": 0.95, "reached": False}]}
    other = "b" * 64
    was = _decisions(tmp_path / "185", [
        dict(refused, decision_id="01-a", campaign_id="8", candidate_id=LAW),
        dict(longer, decision_id="01-b", campaign_id="5", candidate_id=LAW, facts_json=json.dumps(past),
             inputs_json=json.dumps({"gives": longer})),
        dict(longer, decision_id="01-c", campaign_id="5", candidate_id=other, facts_json=json.dumps(within),
             inputs_json=json.dumps({"gives": longer}))])
    here = _decisions(tmp_path / "186", [dict(refused, decision_id="02-a", campaign_id="8", candidate_id=LAW),
                                         dict(parked, decision_id="02-b", campaign_id="5", candidate_id=LAW),
                                         dict(parked, decision_id="02-c", campaign_id="5", candidate_id=other)])
    found = SC.decisions(here, was)
    assert found["compared"] == 3 and found["same"] == 1 and found["was_without_inputs"] == 1, \
        "a refusal 185 kept no inputs for is read as it was recorded, and is the same"
    assert found["under_942s_price_count"] == 1 and found["under_942s_price"][0]["law"] == LAW, \
        "a seed 185 ran past its budget is a law decided under 942's price, which the criterion lets differ"
    assert found["apart_count"] == 1 and found["apart"][0]["law"] == other, "one within its budget is apart"


def test_without_dex_185_the_zones_are_read_from_the_zones_each_bundle_s_focus_mapped(tmp_path):
    def bundle(root: Path, lo: float, hi: float, stage: str = "mapped") -> Path:
        root.mkdir(parents=True)
        zone = {"class": {"name": "keeps square"}, "core": ["wedge_count", "edge_count"], "centre": LAW, "stage": stage,
                "edges": {"term 1 c0 +": {"param": "term 1 c0", "sign": 1, "lo": lo, "hi": hi, "held": True}}}
        (root / "focus.json").write_text(json.dumps({"zones": [zone]}))
        return root
    was = bundle(tmp_path / "185", 0.5, 0.75)
    here = bundle(tmp_path / "186", 0.5, 0.75)
    assert [z["terms"] for z in SC.focus_zones(here)] == [["edge_count", "wedge_count"]]
    found = SC.zones({"zones": SC.focus_zones(here)}, {"zones": SC.focus_zones(was)})
    assert (found["compared"], found["centres_same"], found["edges_further_count"]) == (1, 1, 0)
    assert SC.focus_zones(bundle(tmp_path / "unmapped", 0.5, 0.75, stage="searching")) == [], "only a mapped zone"
    assert SC.focus_zones(None) == [] and SC.focus_zones(tmp_path / "nowhere") == []
