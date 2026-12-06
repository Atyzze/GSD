from __future__ import annotations

import gzip
import json
import types
from pathlib import Path

from graph_scale_dynamics.research import proof_rehearsal as PR
from graph_scale_dynamics.research import study_compare as SC

ROOT = Path(__file__).resolve().parents[2]
A, B, C, D, E = ("a" * 64, "b" * 64, "c" * 64, "d" * 64, "e" * 64)
LAW_SPEC = {"terms": [["edge_count", None, 0.5, "one", None]], "beta": 1.0, "local_move": "toggle",
            "regime": "equilibrium", "sweeps": 30}


def _write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


def test_a_longer_chain_is_rebuilt_with_the_ceiling_and_budget_its_folder_gave_it():
    from graph_scale_dynamics.operations import zone_bench
    part = {"laws": {A: {"spec": LAW_SPEC}},
            "chains": [{"law": A, "n": 4096, "seed": 0, "chain": "empty", "study": "183", "campaign_id": "5",
                        "sweeps_multiplier": multiplier, "ran": True} for multiplier in (16, 128)]}
    found = zone_bench.rebuilt(part, ROOT)
    held = {row["sweeps_multiplier"]: found["executions"][row["run"]] for row in found["chains"]}
    assert held[16]["execution"]["one_shot"]["max_sweeps_multiplier"] == 64
    longer = held[128]["execution"]["one_shot"]
    assert longer["max_sweeps_multiplier"] == 256, "four times the design's ceiling, as the decision store sets it"
    assert longer["work_budget"] == 2 * held[16]["execution"]["one_shot"]["work_budget"], (
        "the design's longer_chain_budget_scale")
    assert held[128]["rebuilt"].endswith("a longer chain") and not held[16]["rebuilt"].endswith("a longer chain")


def test_a_decision_sequence_186_has_not_finished_is_still_deciding_and_not_apart(tmp_path, monkeypatch):
    from graph_scale_dynamics.decisions import replay as R
    monkeypatch.setattr(R, "replay", lambda inputs: types.SimpleNamespace(**inputs["gives"]))
    longer = {"action": "run_next", "rule": "longer_chain", "next_n": 4096, "at_n": 4096}
    deeper = {"action": "run_next", "rule": "starts_apart", "next_n": 16384, "at_n": 4096}
    stop = {"action": "stop", "rule": "starts_alike", "next_n": None, "at_n": 4096}
    was = [dict(longer, decision_id="01-a", campaign_id="1", candidate_id=A, inputs_json=json.dumps({"gives": longer})),
           dict(deeper, decision_id="01-b", campaign_id="1", candidate_id=A, inputs_json=json.dumps({"gives": deeper})),
           dict(longer, decision_id="01-c", campaign_id="1", candidate_id=B, inputs_json=json.dumps({"gives": longer})),
           dict(deeper, decision_id="01-d", campaign_id="1", candidate_id=B, inputs_json=json.dumps({"gives": deeper}))]
    _write(tmp_path / "185" / SC.TABLE, was)
    _write(tmp_path / "186" / SC.TABLE, [dict(longer, decision_id="02-a", campaign_id="1", candidate_id=A),
                                         dict(stop, decision_id="02-b", campaign_id="1", candidate_id=B)])
    found = SC.decisions(tmp_path / "186", tmp_path / "185")
    assert found["still_deciding_count"] == 1 and found["still_deciding"][0]["law"] == A, (
        "its longer chain still running: the decision made is 185's first")
    assert found["compared"] == 2 and found["same"] == 0
    assert found["apart_count"] == 1 and found["apart"][0]["law"] == B, "a sequence that ends otherwise is apart"
    assert SC.still_deciding([longer], [longer, deeper]) and not SC.still_deciding([stop], [stop, deeper])
    assert not SC.still_deciding([longer, deeper], [longer, deeper]) and not SC.still_deciding([], [longer])


def _zone(centre, *, name="keeps bcc", core=("square_count",), lo=0.5, hi=0.75, label=None, terms=None) -> dict:
    zone = {"class": {"name": name}, "centre": centre, "core": list(core), "label": label,
            "edges": {"term 1 c0 +": {"param": "term 1 c0", "sign": 1, "lo": lo, "hi": hi, "held": True}}}
    if terms is not None:
        zone["terms"] = list(terms)
    return zone


def test_a_zone_is_read_against_the_old_study_s_zone_of_its_centre_then_of_its_very_class_and_terms():
    here = [_zone(A, label="first"), _zone(B, label="second"), _zone(C, core=("wedge_count",), label="moved"),
            _zone(D, core=("triangle_count",), label="alone")]
    own = [_zone(A), _zone(E, core=("wedge_count",))]
    in_dex = [_zone(None, terms=["square_count"]), _zone(A, lo=5.0, hi=5.25, terms=["square_count"])]
    found = SC.mapped(here, own, in_dex, tried={B: {"label": "S185-C8-bb", "stage": "unconfirmed", "why": "1 of 2"}})
    assert (found["compared"], found["centres_same"], found["matched_by_pool"]) == (3, 1, [2, 0])
    assert found["second_zones_count"] == 1 and found["second_zones"][0]["label"] == "second", (
        "a second zone of a class and term set the old study mapped once is apart, with the old study's try at "
        "its centre said")
    assert found["second_zones"][0]["tried_here"]["stage"] == "unconfirmed" and found["second_zones"][0]["was"] == [A]
    assert found["centres_apart"] == [{"class": "keeps bcc", "terms": ["wedge_count"], "here": C, "was": E}]
    assert found["mapped_here_alone_count"] == 1 and found["mapped_here_alone"][0]["label"] == "alone"
    assert found["edges_further_count"] == 0 and found["edges"]["the law's"] == 1, (
        "edges are read against the zone of the same centre the old study's own focus mapped, not the dex's")
    assert SC.judged({"P1": {"compared": 1, "apart_count": 0},
                      "P2": {"numbers": {"compared": 1, "apart_count": 0}, "rungs": {"compared": 0, "apart_count": 0}},
                      "P3": {"compared": 1, "apart_count": 0}, "P4": {"compared": 1, "apart_count": 0},
                      "P5": found})["holds"]["P5"] is False


def _readings(law, campaign, start, **values) -> dict:
    return {"candidate_id": law, "campaign_id": campaign, "n": 4096, "start": start, "d_s": None, "d_v": None,
            "d_b": None, "d_w": None, "mean_degree": None, "giant_fraction": None, **values}


def test_each_start_apart_is_named_by_the_reading_its_number_is_of(tmp_path):
    bundle = tmp_path / "186"
    _write(bundle / "tables" / "rung_readings.ndjson.gz", [
        _readings(A, "8", "square", mean_degree=4.0), _readings(A, "5", "square", mean_degree=4.2),
        _readings(B, "8", "square", mean_degree=4.0), _readings(C, "8", "square", mean_degree=4.0)])
    _write(bundle / "tables" / "readings.ndjson.gz", [
        {"candidate_id": B, "campaign_id": "8", "n": 4096, "seed": seed, "start": "square", "d_s": d, "d_v": None,
         "d_b": None, "d_w": None, "half_volume_radius": None} for seed, d in ((0, 1.9), (1, 2.1), (2, 2.3))])
    _write(bundle / "tables" / "chains.ndjson.gz", [
        {"candidate_id": B, "campaign_id": "8", "n": 4096, "seed": seed, "chain": "square", "final_edges": 8192,
         "sweeps_multiplier": 16, "ran": True} for seed in (0, 1, 2)])
    new = {"laws": {law: {"conditions": {"n": 4096, "numbers": {"square": {"mean_degree": [4.0, 0.0]}}}}
                    for law in (A, C)}}
    new["laws"][B] = {"conditions": {"n": 4096, "numbers": {"square": {"d_s": [2.1, 0.11547], "mean_degree": [4.0, 0.0]}}}}
    was = {"laws": {A: {"conditions": {"n": 4096, "numbers": {"square": {"mean_degree": [4.2, 0.0]}}}},
                    B: {"conditions": {"n": 4096, "numbers": {"square": {"d_s": [2.0, 0.1], "mean_degree": [4.0, 0.0]}}}},
                    C: {"conditions": {"n": 4096, "numbers": {"square": {"mean_degree": [4.4, 0.0]}}}}}}
    found = SC.provenance(new, was, [A, B, C], SC.tables_of(bundle, [A, B, C]))
    assert found["laws"][A]["new_number_of"] == ["8"] and found["laws"][A]["old_number_read_here_in"] == ["5"]
    assert found["laws"][A]["reading"] == SC.READ_HERE
    assert found["laws"][B]["starts"]["square"] == {"reading": SC.ON_FEWER_SEEDS, "seeds": {"8": [[0, 1]]}}, (
        "the old number is the mean and spread of two of the very same seeds")
    assert found["laws"][C]["reading"] == SC.NOT_RUN_HERE, "read on chains this study did not run"
    assert found["laws_by_reading"] == {SC.READ_HERE: [A], SC.ON_FEWER_SEEDS: [B], SC.NOT_RUN_HERE: [C]}
    assert SC.provenance(new, was, [A], None)["read"] is False
    assert SC.seeds_give("empty", {"d_s": [9.0, None], "mean_degree": [4.0, None]},
                         {0: {"d_s": None, "mean_degree": 4.0}}) == [[0]], (
        "the per-seed rows carry no dimension of the chain from empty, so its number is read on what they carry")


def test_the_rehearsal_runs_the_record_s_longest_chain_at_4096_on_every_seed_and_reads_it(monkeypatch):
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.observability import two_chains
    from graph_scale_dynamics.operations import zone_bench
    row = {"law": A, "n": 4096, "replicate": 0, "source": "s", "campaign_id": "5", "chain": "empty", "ran": True,
           "termination": None, "final_edges": 10, "peak_edges": 11, "max_degree": 3, "accepted_moves": 1,
           "work_units": 5, "moves": 7}
    part = {"laws": {A: {"spec": {"terms": []}, "conditions": {"numbers": {"square": {"mean_degree": [4.0, 0.0]}}}}},
            "executions": {"x16": {"execution": {"sweeps_multiplier": 16}},
                           "x128": {"execution": {"sweeps_multiplier": 128}}},
            "chains": [dict(row, run=run, seed=seed) for run in ("x16", "x128") for seed in (0, 1, 2)]
            + [dict(row, run="x16", seed=seed, n=1024) for seed in (0, 1, 2)]}
    found = zone_bench.spec_of(part, law=A, to_n=4096)
    assert PR.longest_runs(found["jobs"], found["executions"]) == {A: "x128"}
    _spec, jobs = PR.jobs_of(part, [A], {A: {"source": "s"}}, longer=True)
    assert sorted((job["n"], job["run"], job["seed"]) for job in jobs if job["n"] == 4096) == [
        (4096, "x128", 0), (4096, "x128", 1), (4096, "x128", 2)]
    _spec, jobs = PR.jobs_of(part, [A], {A: {"source": "s"}})
    assert sorted((job["run"], job["seed"]) for job in jobs if job["n"] == 4096) == [("x128", 0), ("x16", 0)]
    monkeypatch.setattr(two_chains, "chains_per_rung", lambda rows, *_a, **_k: {"rows": rows})
    monkeypatch.setattr(S, "enriched", lambda name, chains, n, **_k: {
        "numbers": {"square": {"mean_degree": [4.0, 0.0]}},
        "starts": {start: {"state": "kept" if start == "square" else "dark"} for start in C.ORDER}})
    record = {"letters": {"kept": "K", "dark": "D"}, "laws": {A: {"words": "DDKDDDDD"}}}
    results = [{"law": A, "n": 4096, "seed": seed, "run": "x128", "to_the_bit": True, "metrics": {}}
               for seed in (0, 1, 2)]
    top = PR.top_read(part, results, record)
    assert top == [{"law": A, "run": "x128", "seeds": [0, 1, 2], "chains_to_the_bit": True, "starts": 1,
                    "numbers_the_dex_s": True, "numbers_apart": [],
                    "words": {"read": "DDKDDDDD", "record": "DDKDDDDD", "the_record_s": True}}]


def test_the_scouts_read_no_campaign_of_known_answers():
    from graph_scale_dynamics.operations import scouts, standing_controls
    campaigns = [{"campaign_id": "1", "spec": {"name": "study 186: laws drawn blind"}},
                 {"campaign_id": "9", "spec": {"name": standing_controls.NAME,
                                               "controls_criterion": "gsd-controls-criterion-2"}},
                 {"campaign_id": "12", "spec": {"name": "campaign-growth-controls",
                                                "controls_criterion": "gsd-controls-criterion-3"}},
                 {"campaign_id": "4", "spec": {"name": "study 186: batch 4"}, "status": "deleted"}]
    repo = types.SimpleNamespace(all_campaigns=lambda: campaigns)
    assert scouts.blind_campaigns(repo) == ["1"], (
        "a control's known answer is a check of the instrument, never a hit of the study")
    assert scouts.known_answers({"name": standing_controls.NAME}) and not scouts.known_answers(None)
