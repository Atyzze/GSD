from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema")]

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -0.0113247, "scale": "one"}, "op": "degree_neighbor_gradient", "params": {}}]}
STARTS = ("empty", "random")
LONGER = {256: 8}


def _science():
    from graph_scale_dynamics.reporting import science_contract
    return science_contract.science()[0]


def _chain(law: str, n: int, seed: int, init: str, source: str, sweeps: int) -> dict:
    return {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": {"random": "given"}.get(init, init), "init": init, "moves": 1000 * n * sweeps,
            "ran": True, "accepted_moves": 400 * n, "final_edges": 2 * n + sweeps, "peak_edges": 2 * n + 3,
            "max_degree": 6, "work_units": 5000 * n * sweeps, "termination": "certified",
            "seed_ended": "completed", "certified": True, "certified_under": "gsd-certified-3",
            "science": _science()["sha256"], "source": source, "study": "177", "sweeps_multiplier": sweeps}


def _every_run(law: str, source: str) -> list[dict]:
    return ([_chain(law, n, seed, init, source, 4) for n in (64, 256) for seed in (0, 1, 2) for init in STARTS]
            + [_chain(law, n, seed, init, source, sweeps) for n, sweeps in LONGER.items() for seed in (0, 1) for init in STARTS])


def _dex(root: Path, law: str, spec: dict, code: str = "S176-C12-G1") -> Path:
    from graph_scale_dynamics.operations import dex as D
    folder = root / "study_177_2026-11-26T19-33-48Z"
    (folder / "tables").mkdir(parents=True)
    (folder / "study.json").write_text(json.dumps({"study_id": "177", "built_utc": "2026-11-26T19:33:48Z",
                                                   "build_number": 885, "science": _science()}))
    with gzip.open(folder / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        handle.write(json.dumps({"campaign_id": "12", "candidate_id": law, "code": code, "spec": spec,
                                 "law_score": {"score": 1}, "graph": 1}) + "\n")
    (folder / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": []}))
    part = D.read_part(folder)
    part["chains"] = _every_run(law, part["name"])
    made = D.merge([part], science=_science(), made_by={"study": "177", "build": 885})
    return D.write(made, root / "177" / "main" / "import", "177")


def test_a_law_its_record_ran_longer_is_run_once_more_on_that_chain_before_it_is_judged(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, focus, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import zone_choice as Z
    init_db(isolated_postgres_schema.dsn)
    spec = dsl.normalize(H12)
    law = dsl.fingerprint(spec)
    root = tmp_path / "177" / "main"
    dropped = _dex(tmp_path, law, spec)
    held = D.read_part(dropped)["chains"]
    recorded = _every_run(law, "study 178's folder")
    assert (len(held), len(recorded)) == (12, 16), "a dex holds the longer of two runs of one seed; this folder runs both"
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        D.absorb(repo, root / "import")
        made = study_seed.seeded_campaign(repo, "178")
        focus.step(repo, force=True)
        repo.set_candidate_state(law, CandidateState.DONE.value, "decision engine: ladder_complete", made)
        here = [row for row in recorded if row["sweeps_multiplier"] == 4]
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(dex_check, "chains_here", lambda *_a, **_k: list(here))

        assert dex_check.keep(repo, root, blobs=None, force=True) == {"checked": 0, "owed": 1, "chosen": None,
                                                                     "none": False}
        bought = focus.load(repo)[dex_check.STATE][dex_check.LONGER][law]
        assert list(bought) == ["256"] and {k: bought["256"][k] for k in ("starts", "jobs")} == {
            "starts": {start: {"sweeps": 8, "seeds": [0, 1], "here": 4} for start in ("empty", "given")}, "jobs": 4}, (
                "the record's length, on the record's seeds and from the starts it ran longer")
        jobs = repo.jobs(made, candidate_id=law, n=256)
        assert sorted((job["stage"], job["start"], job["seed"]) for job in jobs) == [
            ("longer_n256_x8", start, seed) for start in ("empty", "given") for seed in (0, 1)]
        assert all(job["spec"]["execution"]["sweeps_multiplier"] == 8 for job in jobs)
        assert repo.candidate(law, made)["state"] == CandidateState.EXTENDING.value, "taken up again to run it"
        assert "1 run once more on the longer chain their record ran" in focus.reading(repo)["doing"]

        assert dex_check.keep(repo, root, blobs=None, force=True)["owed"] == 1, (
            "decided before, it waits on its longer chain all the same")
        assert len(repo.jobs(made, candidate_id=law, n=256)) == 4, "bought once"

        here.extend(row for row in recorded if row["sweeps_multiplier"] == 8)
        monkeypatch.setattr(dex_check, "read_to_level", lambda _repo, _campaign, laws=None: set(laws or []))
        checked = dex_check.keep(repo, root, blobs=None, force=True)
        assert checked["checked"] == 1 and checked["owed"] == 0
        entry = focus.load(repo)[dex_check.STATE]["laws"][law]
        assert entry["verdict"] == Z.CONFIRMED and entry["agree"] == len(held) and entry["other_length"] == 4, (
            "every run the record holds is run again and the same; the four shorter ones of those seeds have no record of their own any more")


def test_a_law_its_record_named_by_a_hex_string_is_named_by_the_code_this_folder_gave_it(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, focus, register, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    spec = dsl.normalize(H12)
    law = dsl.fingerprint(spec)
    root = tmp_path / "177" / "main"
    dropped = _dex(tmp_path, law, spec, code=f"S176-C12-{law[:8]}")
    held = D.read_part(dropped)["chains"]
    recorded = _every_run(law, "study 178's folder")
    assert (len(held), len(recorded)) == (12, 16), "a dex holds the longer of two runs of one seed; this folder runs both"
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        D.absorb(repo, root / "import")
        made = study_seed.seeded_campaign(repo, "178")
        focus.step(repo, force=True)
        repo.set_candidate_state(law, CandidateState.DONE.value, "decision engine: ladder_complete", made)
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(dex_check, "chains_here", lambda *_a, **_k: [r for r in recorded if r["sweeps_multiplier"] == 4])
        dex_check.keep(repo, root, blobs=None, force=True)
        from graph_scale_dynamics.observability import rung_starts
        block = rung_starts.block({"n": 4096, "seeds": 3, "empty": {"mean_degree": {"mean": 0.0, "se": 0.0}},
                                         "given": {"mean_degree": {"mean": 6.98, "se": 0.01}}})
        repo.conn.execute(
            "INSERT INTO rung_summaries(campaign_id,candidate_id,n,analysis_version,summary_json,created_utc) "
            "VALUES(?,?,?,?,?,?)", (made, law, 4096, repo.campaign_analysis_contract(made),
                                    json.dumps({"seeds": 3, "mean_degree": {"mean": 0.0}, **block}),
                                    "2026-12-04T00:00:00Z"))
        part = D.own_part(repo, study="178", blobs=None, science=_science(), state=focus.load(repo))
        assert [row["per_start"] for row in part["rungs"] if row["law"] == law and row["n"] == 4096] == [
            {"empty": {"mean_degree": [0.0, 0.0]}, "given": {"mean_degree": [6.98, 0.01]}}], "each start rides along"
        codes = part["laws"][law]["codes"]
        assert codes[0] == f"S176-C12-{law[:8]}" and len(codes) == 2 and register.whole_code(codes[1]), codes
        assert codes[1].startswith(f"S178-C{made}-G"), "the code this folder gave it where it ran it"
        assert register.shown_name(law, codes[0], codes) == codes[1], "a whole code, never the hex string"
