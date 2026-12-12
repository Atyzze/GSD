from __future__ import annotations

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
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}


def _execution(multiplier: int) -> dict:
    return {"sweeps_multiplier": multiplier, "proposal_locality": 0.0,
            "one_shot": {"budget": 1000 * multiplier, "work_unit": {"weights": {"moves": 1}}}}


def test_a_folder_s_dex_names_the_run_of_each_chain_and_carries_every_way_of_running(isolated_postgres_schema,
                                                                                    tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.operations import zone_bench as B
    from graph_scale_dynamics.reporting import science_contract
    from graph_scale_dynamics.reporting import study_tables as T
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        blind = sorted(focus.own_campaigns(repo, "177"), key=int)
        kept = study_map._insert(repo, blind[0], H12)
        other = study_map._insert(repo, blind[0], dict(H12, dynamics=dict(H12["dynamics"], beta=0.4)))
        jobs = [("a", kept, 1, 0, True), ("b", kept, 2, 1, True), ("c", kept, 1, 2, True), ("d", other, 4, 0, True),
                ("e", kept, 8, 3, False)]
        for name, law, multiplier, seed, done in jobs:
            repo.insert_job(job_id=f"job-{name}", campaign_id=blind[0], candidate_id=law, kind="simulate",
                            stage="base", n=64, seed=seed, spec={"execution": _execution(multiplier),
                                                                 "record_points": 240, "engine_version": "v"})
            if done:
                repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (f"job-{name}",))
        repo.insert_job(job_id="job-bare", campaign_id=blind[0], candidate_id=kept, kind="simulate", stage="base",
                        n=64, seed=4, spec={})
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id='job-bare'")
        monkeypatch.setattr(B, "PAGE", 1)
        by_job, held = B.executions_of(repo, [blind[0]], {kept})
        assert set(by_job) == {"job-a", "job-b", "job-c"}, "done jobs of the law asked for, each with an execution"
        assert by_job["job-a"] == by_job["job-c"] != by_job["job-b"] and len(held) == 2
        assert held[by_job["job-b"]]["execution"]["sweeps_multiplier"] == 2
        assert B.executions_of(repo, [blind[0]], set()) == ({}, {})
        assert set(B.executions_of(repo, [blind[0]])[0]) == {"job-a", "job-b", "job-c", "job-d"}

        def rows(_repo, _campaigns, _store, laws=None):
            for name, law, multiplier, seed, _done in jobs[:3] + [("bare", kept, 1, 4, True)]:
                if laws is None or law in laws:
                    yield {"candidate_id": law, "job_id": f"job-{name}", "campaign_id": blind[0], "n": 64,
                           "seed": seed, "replicate": 0, "chain": "empty", "ran": True, "moves": 10 * multiplier,
                           "sweeps_multiplier": multiplier}
        monkeypatch.setattr(T, "chain_rows", rows)
        (tmp_path / "blobs").mkdir()
        from graph_scale_dynamics.artifact_store import graph_archive as A
        from graph_scale_dynamics.operations import graph_keep as G
        archive = A.GraphArchive(G.root_of(tmp_path / "blobs"))
        ring = archive.put_graph(64, [(i, (i + 1) % 64) for i in range(64)])
        assert archive.add({"contract": A.ENTRY_CONTRACT, "name": "job-b", "job_id": "job-b", "n": 64,
                            "chains": [{"start": "empty", "sha256": ring["sha256"]}]})
        state = {"central": [{"law": kept, "label": "S177-C1-G1", "of": blind[0]}]}
        part = D.own_part(repo, study="177", blobs=tmp_path / "blobs", science=science_contract.science()[0],
                          state=state)
        runs = {row["seed"]: row.get("run") for row in part["chains"]}
        assert runs[0] == runs[2] == by_job["job-a"] and runs[1] == by_job["job-b"]
        assert runs[4] is None, "a chain whose job recorded no execution names none"
        graphs = {row["seed"]: row.get("final_graph") for row in part["chains"]}
        assert graphs == {0: None, 1: ring["sha256"][:G.NAME_HEX], 2: None, 4: None}, (
            "the dex names an archived chain's final graph by its hash, and no other")
        assert archive.graph(64, graphs[1]).shape == (64, 2)
        assert set(part["executions"]) == {by_job["job-a"], by_job["job-b"]}
        written = D.write(D.merge([part], science=science_contract.science()[0],
                                  made_by={"study": "177", "build": 934, "folder": None}), tmp_path / "out", "177")
        assert D.EXECUTIONS in D.files(written)
        again = D.read_part(written)
        assert again["executions"] == part["executions"]
        assert {row["seed"]: row.get("final_graph") for row in again["chains"]} == graphs
        spec = B.spec_of(again, law=kept)
        assert spec["without_execution"] == 1 and len(spec["jobs"]) == 3 and len(spec["executions"]) == 2
