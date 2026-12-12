from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.research import own_space_screen as S
from graph_scale_dynamics.research import own_space_healing as H

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
CONFIGS = ROOT / "graph_scale_dynamics" / "resources" / "configs"
PROBED = ("half_volume_radius", "d_s", "d_V", "d_B", "d_w")


def _torus(side: int) -> list[tuple[int, int]]:
    return sorted({tuple(sorted(e)) for e in
                   [(r * side + c, r * side + (c + 1) % side) for r in range(side) for c in range(side)]
                   + [(r * side + c, ((r + 1) % side) * side + c) for r in range(side) for c in range(side)]})


def _cell(probed: bool, **values) -> dict:
    return {key: values.get(key, 1.0) for key in H.READOUTS if probed or key not in PROBED}


def _record(seed: int, hurt_d_s: float) -> dict:
    jitter = seed * 0.01
    return {"seed": seed,
            "whole": {H.AT_START: _cell(False), "250": _cell(False), "2500": _cell(True, d_s=2.0 + jitter)},
            "damages": {"d": {"removed": 3, H.AT_START: _cell(False), "250": _cell(False),
                              "2500": _cell(True, d_s=hurt_d_s + jitter),
                              "unchanged": {"250": False, "2500": False}}}}


def test_without_probes_a_reading_holds_no_probe_and_costs_none():
    edges = _torus(8)
    cheap = H.readouts(64, edges, 1, H.OWN, probes=False)
    whole = H.readouts(64, edges, 1, H.OWN)
    assert not set(PROBED) & set(cheap) and set(PROBED) <= set(whole)
    assert {key: cheap[key] for key in cheap if key != "seconds"} == {
        key: whole[key] for key in cheap if key != "seconds"}, "the five cheap readouts are the same either way"


def test_a_run_reads_the_probes_only_at_each_arm_s_long_end():
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    calls = []

    def read(n, edges, seed, name, *, probes=True):
        calls.append(probes)
        return _cell(probes, mean_degree=2 * len(edges) / n)
    record = H.run_start(H.gas(), 64, 3, "square", _torus(8), simulate=simulate_of("python"), engine="python",
                         damages=[(H.NONE, 1), (H.SCATTERED, 16)], read=read, probes_at=H.LONG)
    assert record["probes_at"] == H.LONG and len(calls) == 3 * 3 and calls.count(True) == 3
    assert set(PROBED) <= set(record["whole"]["2500"]) and not set(PROBED) & set(record["whole"]["250"])
    assert all(set(PROBED) <= set(record["damages"][name]["2500"]) for name in record["damages"])


def test_a_readout_read_only_at_the_arms_ends_counts_at_the_end_alone():
    far = [_record(seed, 9.0) for seed in (1, 2, 3)]
    found = H.word_of(far, "d", H.LONG)
    assert "put" not in found["distances"]["d_s"] and found["distances"]["d_s"]["end"] > H.BAND
    assert found["word"] == H.SPREADS and found["put"] == 0.0, "the cheap readouts saw no damage put"
    near = H.word_of([_record(seed, 2.0) for seed in (1, 2, 3)], "d", H.LONG)
    assert near["word"] == H.RESTORES and not near["unread"]
    short = H.word_of(far, "d", H.SWEEPS)
    assert set(short["not_read"]) == set(PROBED) and not short["unread"], "not read by design is not unread"
    assert short["word"] == H.RESTORES


def test_criterion_three_asks_criterion_two_s_checks_and_one_more_on_new_seeds_with_the_probes_at_the_end():
    second = json.loads((READINGS / H.SECOND_CRITERION).read_text())
    third = json.loads((READINGS / H.THIRD_CRITERION).read_text())
    first = json.loads((READINGS / H.FIRST_CRITERION).read_text())
    assert third["contract"] == "gsd-own-space-healing-criterion-3" and third["committed_utc"] > second["committed_utc"]
    assert third["probes_at"] == H.LONG and third["band"] == second["band"]
    seen = {seed for criterion in (first, second) for case in criterion["cases"] for seed in case["seeds"]}
    assert not seen & {seed for case in third["cases"] for seed in case["seeds"]}, "new seeds"
    for old, new in zip(second["cases"], third["cases"], strict=True):
        assert new["checks"][:len(old["checks"])] == old["checks"]
    assert [c["kind"] for c in third["cases"][1]["checks"][2:]] == ["not_restores"]


def test_each_class_s_central_law_is_read_from_the_class_table():
    document = {"classes": {"table": {"classes": [
        {"number": 3, "name": "C3", "centre": "a" * 64, "members": ["a" * 64, "b" * 64], "words": {"empty": "kept"}},
        {"number": 4, "name": "C4", "members": ["c" * 64]}]}}}
    assert S.centres(document) == [{"law": "a" * 64, "class": "C3", "number": 3, "members": 2,
                                     "words": {"empty": "kept"}}]


def test_a_start_is_healed_only_where_the_law_made_and_certified_its_end_state():
    entry = {"law": "L", "n": 64, "seed": 1, "chains": [
        {"start": "empty", "ran": True, "held_back": False, "refused_alone": None},
        {"start": "cubic", "ran": True, "held_back": False, "refused_alone": None},
        {"start": "bcc", "ran": True, "held_back": True, "refused_alone": None},
        {"start": "fcc", "ran": False, "held_back": False, "refused_alone": None},
        {"start": "given", "ran": True, "held_back": False, "refused_alone": "budget"}]}
    accepted = {("L", 64, 1, "empty"): 40, ("L", 64, 1, "cubic"): 0}
    assert [(chain["start"], why) for chain, why in S.eligible(entry, accepted)] == [
        ("empty", S.MADE), ("cubic", S.NOT_MADE), ("bcc", S.NOT_CERTIFIED), ("fcc", S.NOT_CERTIFIED),
        ("given", S.NOT_CERTIFIED)]


def test_a_class_s_words_are_shares_of_its_central_law_s_cells_at_the_long_arm():
    chosen = [{"law": "L", "class": "C1", "number": 1}, {"law": "M", "class": "C2", "number": 2}]
    words = [{"law": "L", "start": "empty", "length": H.LONG, "word": H.RESTORES},
             {"law": "L", "start": "cubic", "length": H.LONG, "word": H.SPREADS},
             {"law": "L", "start": "cubic", "length": H.SWEEPS, "word": H.SPREADS},
             {"law": "L", "start": "fcc", "length": H.LONG, "word": None}]
    found = S.shares(words, chosen)
    assert found[0]["cells"] == 2 and found[0]["shares"] == {H.RESTORES: 0.5, H.SPREADS: 0.5}
    assert found[0]["starts"] == ["cubic", "empty"] and not found[0]["restores_all"]
    assert found[1]["cells"] == 0 and found[1]["shares"] == {}


def test_the_screen_heals_an_archived_run_and_resumes_where_it_stopped(tmp_path):
    from graph_scale_dynamics.artifact_store import graph_archive as A
    from graph_scale_dynamics.domain import chain_list as CL
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.operations import graph_keep as G
    from graph_scale_dynamics.operations import zone_bench as B
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    law = json.loads((CONFIGS / "candidate_sparse_anchor.json").read_text())
    campaign = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text())
    policy = dict(one_shot_policy(campaign), work_budget=10 ** 15, max_sweeps_multiplier=4, mean_degree_cap=16.0)
    held = B.execution_of({"execution": {"sweeps_multiplier": 1, "one_shot": policy}, "record_points": 60,
                           "engine_version": ENGINE_VERSION})
    envelope = B.run_again(law, held, 64, 5, "python")
    weights = (held["execution"]["one_shot"].get("work_unit") or {}).get("weights")
    job = {"law": fingerprint(law), "n": 64, "seed": 5, "run": B.key_of(held), "campaign_id": "2",
           "recorded": B.digests_of(envelope, 64, weights)}
    archive = A.GraphArchive(tmp_path / "graphs")
    G.fill(archive, {"contract": B.SPEC_CONTRACT, "dex": "dex_test", "laws": {job["law"]: law},
                     "executions": {job["run"]: held}, "jobs": [job]}, "python")
    entries = archive.entries()
    accepted = {(job["law"], 64, 5, str(r.get("start"))): 1 for r in CL.records(envelope)}
    damages = [(H.NONE, 1), (H.SCATTERED, 16)]
    records = list(S.run(archive, entries, accepted, "python", damages=damages))
    made = [r for r in records if not r.get("left")]
    assert made and all(r["probes_at"] == H.LONG and set(r["damages"]) == {"none_1", "scattered_16"} for r in made)
    def read(cell):
        return {key: value for key, value in cell.items() if key != "seconds"}
    assert all(read(r["damages"]["none_1"]["2500"]) == read(r["whole"]["2500"]) for r in made), "nothing out, one run"
    done = {(r["law"], r["n"], r["seed"], r["start"]) for r in records}
    assert list(S.run(archive, entries, accepted, "python", done=done, damages=damages)) == []
    with pytest.raises(StopIteration):
        next(iter(S.run(archive, [], accepted, "python")))


def test_the_price_with_the_probes_read_once_counts_one_reading_an_arm():
    rows = [{"law": "a", "starts": 2, "seconds_per_move": {4096: 0.0}}]
    every = H.price(rows, sizes=(4096,), seeds=3, read_seconds={4096: 3600.0})
    once = H.price(rows, sizes=(4096,), seeds=3, read_seconds={4096: 3600.0}, probes_at=H.LONG)
    assert every["sizes"][4096]["core_hours"] == (1 + len(H.DAMAGES)) * 3 * 2 * 3
    assert once["sizes"][4096]["core_hours"] == (1 + len(H.DAMAGES)) * 2 * 3 and once["probes_at"] == H.LONG
