from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import zone_bench as B
from graph_scale_dynamics.services.worker import random_sources

ROOT = Path(__file__).resolve().parents[2]
LAW = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.31, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}


def _part(engine: str = "c") -> dict:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    spec = dsl.normalize(json.loads(json.dumps(LAW)))
    law = dsl.fingerprint(spec)
    survey = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
    held = B.execution_of({"execution": {"sweeps_multiplier": 1, "one_shot": one_shot_policy(survey, 64, law, spec)},
                           "record_points": 240, "engine_version": ENGINE_VERSION})
    key = B.key_of(held)
    made = B.run_job({"laws": {law: spec}, "executions": {key: held}},
                     {"law": law, "n": 64, "seed": 0, "run": key, "recorded": {}}, engine)
    assert made["to_the_bit"] and made["seconds"] is not None
    from graph_scale_dynamics.artifact_store.retention import compact_raw_envelope
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    envelope = run_one_shot(spec, 64, 0, one_shot=held["execution"]["one_shot"], initial_multiplier=1, record_points=240,
                            engine_contract_version=ENGINE_VERSION, simulate=simulate_of(engine))
    weights = held["execution"]["one_shot"]["work_unit"]["weights"]
    digests = B.digests_of(envelope, 64, weights)
    assert compact_raw_envelope(envelope)["chains"]
    chains = [dict(digest, law=law, n=64, seed=0, replicate=0, chain=start, ran=True, source="study 185's folder",
                   campaign_id="11", run=key) for start, digest in digests.items()]
    return {"name": "dex_185", "laws": {law: {"spec": spec}}, "science": {"sha256": "5c" * 32},
            "zones": [{"zone": 9, "central": {"law": law}, "laws": {law: {}}}], "chains": chains,
            "executions": {key: dict(held, key=key)}}


def test_a_zone_s_central_law_is_run_again_from_its_spec_alone_and_reads_to_the_bit_on_python_and_c():
    from graph_scale_dynamics.services.worker.engine_registry import available_engines
    part = _part()
    spec = B.spec_of(part, zone=9)
    assert spec["contract"] == B.SPEC_CONTRACT and spec["zone"] == 9 and len(spec["jobs"]) == 1 and spec["without_execution"] == 0
    assert set(spec["jobs"][0]["recorded"]) == {"empty", "given"} and len(spec["executions"]) == 1
    engines = [name for name in ("python", "c", "rust") if available_engines()[name]["available"]]
    found = B.run(json.loads(json.dumps(spec)), engines)
    for engine in engines:
        held = found["engines"][engine]
        assert (held["ran"], held["to_the_bit"]) == (1, 1), (engine, held["results"])
    assert B.words(found).startswith("zone 9, 1 law: ") and "1 of 1 runs to the bit with the record" in B.words(found)


def test_a_chain_that_reads_otherwise_is_named_and_an_engine_that_does_not_draw_from_a_seed_s_source_says_so():
    from graph_scale_dynamics.services.worker.engine_registry import available_engines
    part = _part()
    part["chains"] = [dict(row, moves=row["moves"] + 1) if row["chain"] == "empty" else row for row in part["chains"]]
    spec = B.spec_of(part, law=next(iter(part["laws"]))[:12])
    found = B.run(spec, ["c"])
    result = found["engines"]["c"]["results"][0]
    assert not result["to_the_bit"] and result["apart"] == [
        {"start": "empty", "what": "moves", "recorded": part["chains"][0]["moves"] if part["chains"][0]["chain"] == "empty"
         else part["chains"][1]["moves"], "read": result["apart"][0]["read"]}]
    assert result["apart"][0]["read"] == result["apart"][0]["recorded"] - 1
    if available_engines()["base_asm"]["available"]:
        assert B.run(spec, ["base_asm"])["engines"]["base_asm"]["ran"] == 1, "the base assembly engine has every term"
    other = dict(part, chains=[dict(row, seed=random_sources.first_seed(random_sources.PHILOX)) for row in part["chains"]])
    outside = B.run(B.spec_of(other, zone=9), ["c"])
    assert outside["engines"]["c"]["ran"] == 0 and "draws from mt19937 only" in outside["engines"]["c"]["outside"] and "c: not run" in B.words(outside)
    no_runs = dict(part, executions={})
    assert B.spec_of(no_runs, zone=9)["without_execution"] == 2, "a dex written before 934 records no execution"


def test_the_dex_carries_each_run_s_execution_through_its_file_and_a_merge(tmp_path):
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import register as R
    from tests.unit import test_the_register_holds_zones_only_each_with_every_reading_by_its_size as RT
    _D, dex, state, law = RT._made()
    key = B.key_of({"execution": {"sweeps_multiplier": 1}, "record_points": 240, "engine_version": "x"})
    dex["executions"] = {key: {"key": key, "execution": {"sweeps_multiplier": 1}, "record_points": 240,
                               "engine_version": "x"}}
    dex["chains"] = [dict(row, run=key) for row in dex["chains"]]
    dex["register"] = R.of(dex, state, dex.get("zones_read_in"))
    path = D.write(dex, tmp_path, "185")
    from graph_scale_dynamics.operations import dex3
    assert set(D.files(path)) == {D.NAME, D.EXECUTIONS, D.CHAINS, D.READINGS, dex3.STARTS}, (
        "a dex is written in contract 4, each start's table beside its rows")
    part = D.read_part(path)
    assert part["executions"] == dex["executions"] and all(row.get("run") == key for row in part["chains"])
    onward = D.merge([part], science=RT.SCIENCE, made_by={"study": "186", "build": 934, "folder": "study 186's folder"})
    assert onward["executions"] == dex["executions"], "a merge keeps every way of running its chains"
    unkeyed = dict(part, name="the same dex, read before 934", executions={},
                   chains=[{k: v for k, v in row.items() if k != "run"} for row in part["chains"]])
    both = D.merge([unkeyed, part], science=RT.SCIENCE, made_by={"study": "186", "build": 934, "folder": None})
    assert both["chains"] and all(row.get("run") == key for row in both["chains"]), \
        "a chain held twice, once with how it was run, keeps how it was run"
    assert "executions" not in D.document(dict(onward, register=R.of(onward, None, onward.get("zones_read_in"))))


def _recorded_zone_9() -> dict:
    held = json.loads((ROOT / "tests/fixtures/zone_9_of_study_184_at_64.json").read_text(encoding="utf-8"))
    return held, {"name": held["dex"], "laws": {held["law"]: {"spec": held["spec"]}}, "science": {"sha256": held["science"]},
                  "zones": [{"zone": 9, "central": {"law": held["law"]}, "laws": {held["law"]: {}}}],
                  "chains": [dict(row) for row in held["chains"]], "executions": {}}


def test_a_dex_written_before_its_runs_were_recorded_is_verified_by_rebuilding_them_from_the_study_s_design():
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.services.worker.engine_registry import available_engines
    held, part = _recorded_zone_9()
    assert dsl.fingerprint(dsl.normalize(held["spec"])) == held["law"]
    assert B.spec_of(part, zone=9)["without_execution"] == 8
    assert SD.design_for(ROOT, held["design"]) is not None
    again = B.rebuilt(part, ROOT)
    assert len(again["executions"]) == 1 and all(row.get("run") for row in again["chains"])
    assert next(iter(again["executions"].values()))["rebuilt"] == "from study 181's design"
    spec = B.spec_of(again, zone=9, source="study 181's folder")
    assert spec["without_execution"] == 0 and len(spec["jobs"]) == 1 and len(spec["jobs"][0]["recorded"]) == 8
    engines = [name for name in ("c", "rust") if available_engines()[name]["available"]]
    found = B.run(json.loads(json.dumps(spec)), engines)
    for engine in engines:
        assert (found["engines"][engine]["ran"], found["engines"][engine]["to_the_bit"]) == (1, 1), \
            (engine, found["engines"][engine]["results"])
    elsewhere = B.rebuilt(part, ROOT, sources=["study 182's folder"])
    assert not any(row.get("run") for row in elsewhere["chains"]), "a source not asked for is left as recorded"
    unknown = dict(part, chains=[dict(row, campaign_id="40") for row in part["chains"]])
    assert not B.rebuilt(unknown, ROOT)["executions"], "a campaign the design never made is not guessed"
    undesigned = dict(part, chains=[dict(row, study="99") for row in part["chains"]])
    assert not B.rebuilt(undesigned, ROOT)["executions"], "a study this tree holds no design of is not guessed"
    assert found["engines"][engines[0]]["recorded_seconds"] > 0
    document = {"classes": {"found": {"classes": [{"name": "K1", "zones": [30, 33]}, {"name": "K12", "zones": [9]}]}}}
    assert B.zones_of_class(document, "K12") == [9]
    with pytest.raises(ValueError, match="no class K7"):
        B.zones_of_class(document, "K7")
    of_class = B.spec_of(again, zones=B.zones_of_class(document, "K12"), of_class="K12")
    assert of_class["jobs"] == spec["jobs"] and of_class["class"] == "K12" and of_class["zones"] == [9]
    with pytest.raises(ValueError, match="no zone 30"):
        B.spec_of(again, zones=[9, 30])
