from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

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
    return {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": 0, "init": init, "moves": 1000 * n * sweeps,
            "ran": True, "accepted_moves": 400 * n, "final_edges": 2 * n + sweeps, "peak_edges": 2 * n + 3,
            "max_degree": 6, "work_units": 5000 * n * sweeps, "termination": "certified",
            "science": _science()["sha256"], "source": source, "study": "177", "sweeps_multiplier": sweeps}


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
    part["chains"] = ([_chain(law, n, seed, init, part["name"], 4) for n in (64, 256) for seed in (0, 1, 2)
                       for init in STARTS]
                      + [_chain(law, n, seed, init, part["name"], sweeps) for n, sweeps in LONGER.items()
                         for seed in (0, 1) for init in STARTS])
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
    recorded = [dict(row, source="study 178's folder") for row in D.read_part(dropped)["chains"]]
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
        assert list(bought) == ["256"] and {k: bought["256"][k] for k in ("sweeps", "seeds", "here", "jobs")} == {
            "sweeps": 8, "seeds": [0, 1], "here": 4, "jobs": 2}, "the record's length, on the record's seeds"
        jobs = repo.jobs(made, candidate_id=law, n=256)
        assert sorted((job["stage"], job["seed"]) for job in jobs) == [("longer_n256_x8", 0), ("longer_n256_x8", 1)]
        assert all(job["spec"]["execution"]["sweeps_multiplier"] == 8 for job in jobs)
        assert repo.candidate(law, made)["state"] == CandidateState.EXTENDING.value, "taken up again to run it"
        assert "1 run once more on the longer chain their record ran" in focus.reading(repo)["doing"]

        assert dex_check.keep(repo, root, blobs=None, force=True)["owed"] == 1, (
            "decided before, it waits on its longer chain all the same")
        assert len(repo.jobs(made, candidate_id=law, n=256)) == 2, "bought once"

        here.extend(row for row in recorded if row["sweeps_multiplier"] == 8)
        monkeypatch.setattr(dex_check, "read_to_level", lambda _repo, _campaign, laws=None: set(laws or []))
        checked = dex_check.keep(repo, root, blobs=None, force=True)
        assert checked["checked"] == 1 and checked["owed"] == 0
        entry = focus.load(repo)[dex_check.STATE]["laws"][law]
        assert entry["verdict"] == Z.CONFIRMED and entry["agree"] == len(recorded) and entry["other_length"] == 0, (
            "every chain the record holds, both lengths, run again and the same")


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
    recorded = [dict(row, source="study 178's folder") for row in D.read_part(dropped)["chains"]]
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


def test_the_ladder_and_the_ring_run_beside_the_read_in_in_a_campaign_that_steers_nothing(
        isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import beside, focus, law_code, modes, study_map, study_seed
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import job_creation
    from graph_scale_dynamics.services.api import focus_route
    init_db(isolated_postgres_schema.dsn)
    spec = dsl.normalize(H12)
    law = dsl.fingerprint(spec)
    root = tmp_path / "177" / "main"
    _dex(tmp_path, law, spec)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        assert (focus_route.answer(repo)["beside"] or {}).get("campaigns") in (None, [])
        D.absorb(repo, root / "import")
        read_in = study_seed.seeded_campaign(repo, "178")
        state = focus.load(repo)
        assert focus_route.answer(repo)["beside"]["campaigns"] == [], "the button stands until it is pressed"
        done = focus_route.act(repo, {"do": "beside"})["beside"]
        made = done["campaign"]
        assert done["created"] and done["added"] == 1 and done["of"] == read_in and made != read_in
        assert beside.run(repo, state) == dict(done, created=False, added=0), "a second press adds nothing"
        held = repo.campaign(made)["spec"]
        starts = held["sampling_contract"]["given_starts"]
        first = repo.campaign(read_in)["spec"]["sampling_contract"]["given_starts"][0]
        assert starts == [first, {"name": "ladder", "family": "registry:ladder"},
                          {"name": "ring", "family": "registry:ring"}], "its random start beside the new two"
        assert held["sampling_contract"]["seed_policy"] == "islands"
        assert "study" not in held["study_design"] and held["study_design"]["beside"]["study"] == "178"
        assert modes.kind_of(held) == modes.BLIND, "the fleet gives it what the zones and the push leave free"
        assert made not in focus.own_campaigns(repo, "178") and made not in study_map.study_campaigns(repo, "178")
        assert made not in D.study_campaigns(repo, "178") and beside.campaigns(repo, "178") == [made]
        assert law_code.study_of(repo, made) == "178"
        assert repo.candidate(law, made)["state"] == "PROPOSED"
        policy = job_creation.one_shot_policy(held, 256, law, spec)
        assert [s["name"] for s in policy["more_given"]] == ["ladder", "ring"] and policy["seed_policy"] == "islands"
        shown = focus_route.answer(repo)["beside"]
        assert shown["read_in"] == read_in and [(c["campaign"], c["laws"], c["read"]) for c in shown["campaigns"]] == [
            (made, 1, 0)]


def test_the_recompute_puts_each_law_on_the_push_list_until_the_deepest_size_the_dex_holds_it(
        isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import focus, push, recompute, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.services.api import focus_route
    init_db(isolated_postgres_schema.dsn)
    spec = dsl.normalize(H12)
    law = dsl.fingerprint(spec)
    root = tmp_path / "177" / "main"
    _dex(tmp_path, law, spec)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        D.absorb(repo, root / "import")
        read_in = study_seed.seeded_campaign(repo, "178")
        assert recompute.reading(repo, focus.load(repo)) is None, "no dex written here: nothing to price"
        D.write_folder(repo, root, blobs=None)
        shown = focus_route.answer(repo)["recompute"]
        assert (shown["laws"], shown["readings"], shown["on_the_list"], shown["done"]) == (1, 2, 0, 0)
        assert sorted(shown["by_n"]) == ["256", "64"], "every size the dex holds it at, none run here yet"
        done = focus_route.act(repo, {"do": "recompute"})["recompute"]
        assert (done["added"], done["listed_already"], done["not_held_here"]) == (1, 0, 0)
        state = focus.load(repo)
        entry = next(e for e in push.entries(state) if e["law"] == law)
        assert (entry["by"], entry["until"], entry["of"]) == (recompute.BY, 256, read_in)
        assert push.ceiling_of(state, law) == 256, "pushed until its deepest size in the dex, no further"
        assert recompute.run(repo, state)["added"] == 0, "a second press adds nothing"
        assert focus_route.answer(repo)["recompute"]["on_the_list"] == 1
