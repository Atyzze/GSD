from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.research import closed_sheets, degree_screen
from graph_scale_dynamics.services.worker import quiet_phase as P

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
BABE = "a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe"
BLIND, FIRST_BATCH = 0, 1


def _spec(study: str, at: int) -> dict:
    from graph_scale_dynamics.operations import campaign_control as control
    now = SD.design_for(ROOT, study)
    found = SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, at), at)
    return SD.ladder_to(found, now, SD.verify_level(now)) if at == len(now["campaigns"]) else found


def _few() -> dict:
    return _spec("202", len(SD.design_for(ROOT, "202")["campaigns"]))


def _batches() -> list[dict]:
    return [_spec("202", at) for at in range(FIRST_BATCH, len(SD.design_for(ROOT, "202")["campaigns"]))]


def _law() -> dict:
    from graph_scale_dynamics.dsl import dsl
    term = lambda op, c0, **params: {"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}}
    spec = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [term("degree_anchor", 5.0, k=4), term("induced_square_count", -6.0), term("square_edge_overlap", 1.0)],
                          "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}})
    return {"label": BABE[:8], "candidate_id": dsl.fingerprint(spec), "spec": spec}


def test_202_is_201_with_one_law_no_draw_and_a_report_of_each_run():
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    was, now = SD.design_for(ROOT, "201"), SD.design_for(ROOT, "202")
    assert {key for key in set(was) | set(now) if was.get(key) != now.get(key)} == {"study", "name", "question", "decided", "law_budget", "limits", "campaigns", "search_seeds", "listed", "dex", "path", "sha256"}
    assert {key: value for key, value in now["limits"].items() if was["limits"].get(key) != value} == {P.REPORT_KEY: P.REPORT_CONTRACT, P.LOWEST_KEY: degree_screen.CHORDS_CONTRACT} and set(was["limits"]) < set(now["limits"])
    assert now["law_budget"] == 0 and [entry["kind"] for entry in now["campaigns"]] == [SD.BLIND, *[SD.LISTED] * (len(now["campaigns"]) - 1)] and now["listed"]["candidate_ids"] == [BABE] == [_law()["candidate_id"]]
    assert {key for key in now["dex"] if now["dex"][key] != was["dex"].get(key)} == {"label", "verify_to", "ladder"}
    assert not set(now["search_seeds"]) & {seed for study in SD.designed_studies(ROOT) if study != "202" for seed in SD.design_for(ROOT, study).get("search_seeds") or []}
    assert all(validate_campaign(spec) == [] for spec in (_spec("202", BLIND), *_batches(), _few()))


def test_many_seeds_stop_at_256_and_a_few_go_on_to_1024_and_a_run_both_ask_for_is_one():
    from graph_scale_dynamics.operations import kept_runs
    from graph_scale_dynamics.scheduling.job_creation import seeds_of
    few, batches = _few(), _batches()
    sizes = lambda spec: spec["engine"]["policy"]["base_sizes"] + spec["engine"]["policy"]["deep_sizes"]
    seeds = [seeds_of(spec, spec["engine"]["policy"]["seeds"]) for spec in batches]
    every = [seed for batch in seeds for seed in batch]
    assert {tuple(sizes(spec)) for spec in batches} == {(64, 256)} and sizes(few) == [64, 256, 1024]
    assert len(every) == len(set(every)) == 64 and every == list(range(every[0], every[0] + 64)) and seeds_of(few, few["engine"]["policy"]["seeds"]) == every[:3]
    for n in (64, 256):
        for start in ("empty", "given", "fcc"):
            assert len({kept_runs.wanted_key(spec, BABE, _law()["spec"], n, start) for spec in (few, *batches)}) == 1


def test_the_batches_take_their_law_from_the_import_folder_and_say_what_is_missing(tmp_path):
    design = SD.design_for(ROOT, "202")
    with pytest.raises(ValueError, match="holds no file of a283415b"):
        SD.listed_laws(design, ROOT, tmp_path / "import")
    (tmp_path / "import").mkdir()
    (tmp_path / "import" / "another.json").write_text(json.dumps(dict(_law()["spec"], dynamics=dict(_law()["spec"]["dynamics"], beta=3.5))))
    (tmp_path / "import" / "broken.json").write_text("{")
    with pytest.raises(ValueError, match="put the file the law's page saves there"):
        SD.fixed_laws(design, design["campaigns"][FIRST_BATCH], {}, ROOT, tmp_path / "import")
    (tmp_path / "import" / "babe.json").write_text(json.dumps({"laws": [{"spec": _law()["spec"]}]}))
    assert SD.fixed_laws(design, design["campaigns"][FIRST_BATCH], {}, ROOT, tmp_path / "import") == [_law()] == SD.listed_laws(design, tmp_path)
    assert SD.laws_sha256([_law()]) == design["listed"]["laws_sha256"] and SD.given_laws(design["listed"]["source"], ROOT).get("dex") is None


def test_a_start_without_the_law_s_file_is_refused_in_words_and_the_folder_for_it_is_there(tmp_path):
    from graph_scale_dynamics.operations import study
    var, choice = tmp_path / "var", lambda wanted: study.study_choice(wanted, root=ROOT, var=tmp_path / "var", starting=True)
    said = choice("202")
    assert said.startswith("refusing to start: study 202 runs law a283415b") and "nothing was made" in said and list((tmp_path / "import").iterdir()) == [] and not var.exists()
    (tmp_path / "import" / "law_a283415b.json").write_text(json.dumps(_law()["spec"]))
    assert choice("202") is None and choice("201") is None


def test_a_ladder_bought_no_further_than_its_smallest_size_is_refused():
    with pytest.raises(ValueError, match="no size to begin with"):
        SD.bought_no_further({"engine": {"policy": {"base_sizes": [64, 256], "deep_sizes": []}}}, 16)


def test_a_design_that_names_no_ladder_of_its_own_takes_the_design_s():
    older = [study for study in SD.designed_studies(ROOT) if int(study) < 202]
    entries = [(study, at) for study in older for at in range(len(SD.design_for(ROOT, study)["campaigns"]) + bool(SD.dex_entry(SD.design_for(ROOT, study))))]
    assert len(entries) > 30 and not any(SD.OWN_LADDER in SD.entry_of(SD.design_for(ROOT, study), at) for study, at in entries)
    for study, at in entries[-12:]:
        design, spec = SD.design_for(ROOT, study), _spec(study, at)
        ladder, policy = design["ladder"], spec["engine"]["policy"]
        assert SD.ladder_of(design, SD.entry_of(design, at)) == ladder and policy["seeds"] == ladder["seeds"] and policy["base_sizes"] == ladder["base"]
        assert spec["ladder"] == policy["base_sizes"] + policy["deep_sizes"] == [n for n in ladder["base"] + ladder["deep"] if n in spec["ladder"]]
        assert spec["study_design"].get("first_seed", 0) == (0 if SD.entry_of(design, at)["kind"] == SD.SEED else SD.first_seed_of(design, SD.entry_of(design, at)))


def test_each_job_of_202_asks_for_its_report_and_none_of_201_does():
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    was, now = (one_shot_policy(_spec(study, at), 64, BABE, _law()["spec"]) for study, at in (("201", 1), ("202", len(SD.design_for(ROOT, "202")["campaigns"]))))
    assert P.reports(now) and not P.reports(was) and {key for key in set(was) | set(now) if now.get(key) != was.get(key)} == {P.REPORT_KEY, P.LOWEST_KEY}
    limits = {P.KEY: P.CONTRACT, P.REPORT_KEY: P.REPORT_CONTRACT}
    assert P.problems(limits) == [] and P.problems(dict(limits, **{P.REPORT_KEY: "another"})) and P.problems({P.REPORT_KEY: P.REPORT_CONTRACT})


def _run(one_shot: dict, start: str = "square", seed: int = 5) -> dict:
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.scheduling.job_creation import of_one_start
    from graph_scale_dynamics.services.worker import engine_registry as R
    name, shot, spec = "rust" if R.available_engines()["rust"]["available"] else R.REFERENCE, of_one_start(one_shot, start), _law()["spec"]
    P.SPENT.begin()
    made = P.to_its_end(lambda state: run_one_shot(spec, 64, seed, one_shot=shot, engine_contract_version=ENGINE_VERSION, simulate=P.simulate_of(name, shot), resume=state), spec, one_shot=shot, resume=None)
    return P.said_of(made, spec, shot)


def test_a_run_says_the_sheet_it_ended_as_and_what_it_cost_only_where_it_is_asked():
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    was, now = (one_shot_policy(_spec(study, at), 64, BABE, _law()["spec"]) for study, at in (("201", 1), ("202", len(SD.design_for(ROOT, "202")["campaigns"]))))
    assert _run(was) == {"contract": P.CONTRACT, P.FROM_SWEEP: None}
    said = _run(now)
    assert set(said) == {"contract", P.FROM_SWEEP, P.REPORT} and said[P.REPORT]["closed"] is True and said[P.REPORT]["contract"] == P.REPORT_CONTRACT and said[P.REPORT]["read_by"] == closed_sheets.CONTRACT
    assert said[P.REPORT]["sheets"][0]["betti"] == [1, 2, 1] and said[P.REPORT]["above_the_lowest"] == 0.0 and said[P.REPORT]["there_from_sweep"] == 0.0 and said[P.REPORT]["effort"]["cpu_seconds"] > 0


def test_a_run_that_goes_quiet_says_by_which_quiet_engine_and_build(monkeypatch):
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    now = dict(one_shot_policy(_few(), 64, BABE, _law()["spec"]), max_sweeps_multiplier=64)
    monkeypatch.setattr(P, "tries_a_change", lambda spec, n, edges: 2.0 * n)
    monkeypatch.setattr(P, "stands_still", lambda *_a: False)
    said = _run(now, "empty")[P.REPORT]
    [(name, row)] = said["effort"]["quiet"].items()
    assert name == P.made_with(P.quiet_engines.of(_law()["spec"], 64).CONTRACT) and row["looks"] > 0 and row["changes"] > 0 and 0 < row["changing_seconds"] <= said["effort"]["cpu_seconds"]
    held = P.Effort()
    held.begin({"cpu_seconds": 100.0, "quiet": {"an older engine, build 1": {"changes": 7}}})
    held.add("a newer engine, build 2", changes=5)
    assert held.said()["cpu_seconds"] >= 100.0 and held.said()["quiet"] == {"an older engine, build 1": {"changes": 7}, "a newer engine, build 2": {"changes": 5}}, "a run taken up on a later build names both"


def test_a_run_taken_up_again_goes_on_with_what_it_had_cost(tmp_path, monkeypatch):
    import gzip
    from graph_scale_dynamics.artifact_store import resume_state
    from graph_scale_dynamics.scaleflow.one_shot import RESUME_CONTRACT
    from graph_scale_dynamics.services.worker import child
    from tests.unit.test_the_course_of_a_run_is_read_at_each_chunk_s_end import _job
    checkpoint = {"cumulative_sweeps": 30, "chains": [{"start": "empty", "edge_list": [(0, 1)], "energy": 0.0, "trajectory": [{"move": 0, "energy": 0.0}]}]}
    done: list[dict] = []

    def fake(*_args, **given):
        P.SPENT.add("a quiet engine, build 1", changes=5)
        if given["resume"] is None:
            given["on_chunk"]({"contract": RESUME_CONTRACT, "checkpoint": checkpoint, "multiplier": 2, "consecutive": 0, "history": [{"work_units": 7}], "seconds_spent": 30.0, "attempts": 1})
            raise child.StopRequested("stopped")
        return {"n": 4, "rung_terminal": {"reason": "completed"}, "sampling_checkpoints": [{"work_units": 20}], "sampling_checkpoint": dict(checkpoint, cumulative_sweeps=60)}
    monkeypatch.setattr(child, "run_one_shot", fake)
    monkeypatch.setattr(P, "stands_still", lambda *_a: False)
    monkeypatch.setattr(child, "RUN_ENGINE", {})
    monkeypatch.setattr(child, "publish_envelope_artifacts", lambda _store, envelope, **_k: done.append(envelope) or {})
    for asked in ({}, {P.KEY: P.CONTRACT, P.REPORT_KEY: P.REPORT_CONTRACT}):
        job = dict(_job(tmp_path / "blobs"), n=4, resume_root=str(tmp_path / f"ram{len(asked)}"))
        job["execution"]["one_shot"].update(asked)
        (tmp_path / "job.json").write_text(json.dumps(job))
        assert child._run([str(tmp_path / "job.json"), str(tmp_path / "out.json")]) == child.STOPPED_EXIT_CODE
        with gzip.open(resume_state.resume_path(Path(job["resume_root"]), job["job_id"]), "rt") as handle:
            saved = json.load(handle)
        assert (P.EFFORT in saved) is bool(asked)
        assert child._run([str(tmp_path / "job.json"), str(tmp_path / "out.json")]) == 0
        assert ("quiet" in done[-1]["rung_terminal"]) is bool(asked)
    assert done[-1]["rung_terminal"]["quiet"][P.REPORT][P.EFFORT]["quiet"] == {"a quiet engine, build 1": {"changes": 10}} and done[-1]["rung_terminal"]["quiet"][P.REPORT]["closed"] is False


def test_a_reader_that_fails_does_not_cost_the_run(monkeypatch):
    monkeypatch.setattr(P, "report_of", lambda *_a: 1 / 0)
    said = P.said_of({"n": 4, "sampling_checkpoint": {"chains": [{"trajectory": []}]}}, {}, {P.KEY: P.CONTRACT, P.REPORT_KEY: P.REPORT_CONTRACT})
    assert said[P.REPORT]["error"].startswith("ZeroDivisionError") and "effort" in said[P.REPORT]


def test_the_log_carries_the_report_and_a_row_without_one_is_the_row_it_was():
    from graph_scale_dynamics.reporting import study_tables as T
    compact = {"chains": [{"start": "empty", "final": {"edge_count": 128, "max_degree": 4}}], "rung_terminal": {"reason": "frozen", "quiet": {"contract": P.CONTRACT, P.FROM_SWEEP: 7}}}
    [plain] = T.evidence_rows(compact, 64, None)
    compact["rung_terminal"]["quiet"][P.REPORT] = {"closed": True}
    [told] = T.evidence_rows(compact, 64, None)
    assert T.RUN_REPORT not in plain and told == dict(plain, **{T.RUN_REPORT: {"closed": True}}) and plain[P.FROM_SWEEP] == 7


def _row(start: str, seed: int, there: float, *, n: int = 64, pieces: int = 1, closed: bool = True, seconds: float = 10.0, engine: str = "q, build 1", **more) -> dict:
    sheet = {"nodes": n // pieces, "name": "torus", "faces": "squares", "betti": [1, 2, 1], "width": 8, "length": n / 8 / pieces, "long": False}
    said = {"closed": closed, "pieces": pieces, "sheets": [sheet] * pieces if closed else [{"nodes": n, "name": None}], "words": "", "there_from_sweep": there, "effort": {"cpu_seconds": seconds, "quiet": {engine: {"changes": 100, "changing_seconds": seconds / 2, "looking_seconds": 0.0}}}}
    return dict({"candidate_id": BABE, "n": n, "chain": start, "seed": seed, "ran": True, "certified": True, "moves": 1000 * n, "accepted_moves": 100, "engine": "vector", "run_report": said}, **more)


def _jobs(rows, status: str = "done") -> list[dict]:
    return [{"candidate_id": row["candidate_id"], "n": row["n"], "seed": row["seed"], "status": status} for row in rows]


def test_the_reader_judges_each_bar_and_an_unfinished_run_is_no_verdict():
    from tools import study_202_reading as T
    law, bar = T.criterion()["law"], {"n": 64, "share": 0.9, "starts": ["empty", "given", "square"], "left_out": ["square"]}
    assert law == BABE and T.criterion()["left_out"] == ["square"] and len(T.criterion()["starts"]) == 8
    rows = [_row(start, seed, 1000.0 * (seed + 1)) for seed in range(60) for start in bar["starts"]]
    runs, asked = T.runs_of(rows + rows[:5]), T.seeds_asked(_jobs(rows) + _jobs(rows[:3]))
    assert len(runs) == 180 and T.b2(runs, asked, law)["holds"] is True and T.b3(runs, asked, bar, law)["holds"] is True and T.b3(runs, asked, bar, law)["share"]["of"] == 120
    waiting = T.seeds_asked(_jobs(rows) + _jobs([_row("empty", seed, 0.0) for seed in range(100, 150)], "queued") + _jobs([_row("empty", 999, 0.0)], "cancelled"))
    assert T.b3(runs, waiting, bar, law)["holds"] is None and "100 have not ended" in T.b3(runs, waiting, bar, law)["read"], "two starts of each seed that waits; the square one is not asked for"
    poor = [_row(start, seed, 1.0, closed=seed % 2 == 0) for seed in range(50) for start in ("empty", "given")]
    assert T.b3(T.runs_of(poor), T.seeds_asked(_jobs(poor)), bar, law)["holds"] is False
    assert T.b3(T.runs_of(poor), T.seeds_asked(_jobs(poor) + _jobs([_row("empty", seed, 0.0) for seed in range(100, 900)], "leased")), bar, law)["holds"] is None, "enough wait to turn it"
    apart = T.runs_of([_row("empty", 1, 1.0, pieces=2)])
    assert not T.one_sheet(next(iter(apart.values()))) and T.closed(next(iter(apart.values())))
    other = T.runs_of([dict(_row("empty", 1, 1.0), candidate_id="f" * 64), {key: value for key, value in _row("empty", 2, 1.0).items() if key != "run_report"}])
    assert T.b2(other, {}, law)["holds"] is False and T.b2(other, {}, law)["others"] == ["f" * 64] and T.b2(other, {}, law)["unsaid"] == [[64, "empty", 2, None]]
    twice = [dict(rows[0], artifact="a", job_id=str(at)) for at in range(3)] + [dict(rows[1], artifact="b")]
    assert len(T.made_once(twice)) == 2, "a run two campaigns ask for is made once and counted once"
    late = T.b4(runs, asked, dict(bar, by=[[30_000, 0.9]]), law)
    assert late["holds"] is False and late["parts"][0]["share"]["yes"] == 60 and T.b4(runs, asked, dict(bar, by=[[60_000, 0.9]]), law)["holds"] is True


def test_runs_of_one_seed_that_end_alike_count_for_less():
    from tools import study_202_reading as T
    apart = {seed: [seed % 3 > 0, (seed + 1) % 3 > 0] for seed in range(90)}
    together = {seed: [seed % 3 > 0] * 2 for seed in range(90)}
    assert T.alike(apart) == 1.0 and T.alike(together) == pytest.approx(2.0, rel=0.05) and T.alike({1: [True, True], 2: [True]}) == 1.0
    wide, narrow = T.share_of(120, 180, T.alike(together)), T.share_of(120, 180)
    assert wide["from"] < narrow["from"] < 2 / 3 < narrow["to"] < wide["to"] and T.share_of(448, 448)["from"] > 0.99


def test_the_engines_are_set_beside_each_other_by_what_a_run_costs():
    from tools import study_202_reading as T
    runs = T.runs_of([_row("empty", seed, 1.0, seconds=float(seed + 1), engine="q, build 1" if seed < 20 else "q, build 2") for seed in range(40)] + [_row("square", 1, 0.0)])
    first, second = T.race(runs, BABE, ["square"])
    assert (first["engine"], first["runs"], second["engine"], second["runs"]) == ("vector + q, build 1", 20, "vector + q, build 2", 20)
    assert first["seconds"] == {"of": 20, "middle": 10.0, "nine_in_ten": 18.0, "slowest_tenth": 19.5, "longest": 20.0} and first["ms_a_quiet_change"]["middle"] == pytest.approx(50.0) and first["quiet_share"] == 0.5


def test_its_criterion_stands_on_its_design_and_names_its_reader():
    from tools import study_202_reading as T
    criterion = json.loads((READINGS / "study_202_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((ROOT / criterion["design"]).read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == set(T.BARS) and "tools/study_202_reading.py" in criterion["read_on"]
    ladders = [entry["ladder"] for entry in SD.design_for(ROOT, "202")["campaigns"][FIRST_BATCH:]]
    assert not {ladder["first_seed"] + at for ladder in ladders for at in range(ladder["seeds"])} & {int(seed) for tried in criterion["seeds_tried_before"] for seed in range(tried[0], tried[1] + 1)}
