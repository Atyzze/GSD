from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import retired
from graph_scale_dynamics.research import behaviours

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
EMPTY = {"mean_degree": [0.0, 0.0], "giant_fraction": [1.0 / 4096, 0.0]}
LINE = {"mean_degree": [2.0, 0.001], "giant_fraction": [1.0, 0.0], "reach": [900.0, 5.0], "d_s": [1.01, 0.01], "d_V": [1.02, 0.01]}


def _law(beta: float) -> tuple[str, dict]:
    spec = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": 1.5, "scale": "one"}}],
                          "dynamics": {"kind": "equilibrium", "beta": beta, "move_mix": {"add": 0.25, "delete": 0.25, "swap": 0.5}, "sweeps": 30}})
    return dsl.fingerprint(spec), spec


def _dex(folder: Path, ends: dict[str, dict], specs: dict[str, dict], science: dict, deeper=()) -> Path:
    from graph_scale_dynamics.operations import dex as D
    at = {"source": "study 177's folder", "campaign_id": "4", "folder": "177", "study": "177", "science": science["sha256"]}
    rows = [{"law": law, "n": n, "seeds": 3, "seed_list": [1, 2, 3], "per_start": {start: ended for start in behaviours.order()},
             "mean_degree": 2.0, "chains": 24, **at} for law, ended in ends.items() for n in (64, 256, 1024, 4096)]
    rows += [{"law": law, "n": 16384, "seeds": 2, "seed_list": [1, 2], "per_start": dict.fromkeys(behaviours.order(), EMPTY) | {"square": LINE},
              "mean_degree": 2.0, "chains": 24, **at} for law in deeper]
    runs = [{"law": law, "n": 4096, "seed": seed, "replicate": 0, "chain": start, "init": start, "moves": 1920 * 4096, "ran": True, "accepted_moves": 9,
             "final_edges": 0, "peak_edges": 9, "max_degree": 1, "work_units": 99, "termination": "certified", "seed_ended": "completed", "certified": True,
             "certified_under": "gsd-certified-3", **at} for law in specs for start in behaviours.order() for seed in (1, 2, 3)]
    part = {"name": "study 177's folder", "kind": D.OWN, "study": "177", "science": science, "regions": [], "lucky": [], "chains": runs,
            "rungs": rows, "sources": [{"name": "study 177's folder", "kind": D.OWN, "study": "177", "science": science["sha256"]}],
            "laws": {law: dict(D._entry(law, spec), codes=[f"S177-C4-G{i}"], seen=[{"source": "study 177's folder", "study": "177", "score": 9, "science": science["sha256"]}])
                     for i, (law, spec) in enumerate(specs.items(), 1)}}
    made = D.merge([part], science=science, made_by={"study": "177", "build": 1096})
    retired.mark(made, None)
    return D.write(made, folder, "177")


def _states(repo, campaign: str) -> dict[str, str]:
    return {str(row["candidate_id"]): str(row["state"]) for row in repo.conn.execute(
        "SELECT candidate_id, state FROM campaign_candidates WHERE campaign_id=?", (campaign,)).fetchall()}


def test_the_law_waits_as_a_record_is_written_into_the_next_dex_and_starts_at_a_press(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, dex_law, focus, study, study_seed
    from graph_scale_dynamics.reporting import science_contract
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "178" / "main" / "var"
    folder = study.make_import_folder(var)
    (nothing, shown), specs = (_law(1.0)[0], _law(1.1)[0]), dict([_law(1.0), _law(1.1)])
    path = _dex(folder, {nothing: EMPTY, shown: LINE}, specs, science_contract.science()[0])
    assert {law for law, entry in D.read_part(path)["laws"].items() if entry.get(retired.KEY)} == {nothing}
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="178", log=lambda *_a: None)
        home = study_seed.seeded_campaign(repo, "178")
        assert _states(repo, home) == {nothing: "STOPPED", shown: "PROPOSED"}, "the law with nothing left to read is not started"
        state = focus.load(repo)
        assert set(retired.here(state)) == {nothing} and dex_check.to_judge(repo, state) == [shown]
        assert state["dex_check"]["laws"][nothing]["verdict"] == "carried"
        read = state["register"]["reads"][D.name_of(path)]
        assert "1 law with nothing left to read there is in the dex's archive, kept as a record only and not run" in read["why"]
        full, written = D.of_folder_and_export(repo, blobs=None, import_folder=folder)
        kept = {entry["law"]: entry for entry in written["laws"]}
        assert set(kept) == {nothing} and kept[nothing][retired.KEY]["starts"] == {start: "empty" for start in behaviours.order()}, (
            "its record goes on into the next dex though it did not run here; the other law waits for its own run")
        assert [row["n"] for row in written["rungs"]] == [64, 256, 1024, 4096] and written["register"]["counts"]
        assert any("1 law kept as a record only, nothing left to read at N=4,096" in line for line in written["changes"]["words"])

        rows = {row["law"]: row for row in dex_law.listing(repo, folder)["laws"]}
        assert rows[nothing]["retired"]["again"] is None and "retired" not in rows[shown]
        with pytest.raises(ValueError, match="is not kept as a record only"):
            retired.pressed(repo, [shown], folder)
        assert retired.pressed(repo, [nothing], folder) == {"laws": 1, "runs_here": 1}
        assert _states(repo, home)[nothing] == "PROPOSED" and set(dex_check.to_judge(repo, focus.load(repo))) == {nothing, shown}
        assert dex_law.listing(repo, folder)["laws"][0]["law"] in specs and retired.here(focus.load(repo)) == {}
        assert {row["law"]: (row.get("retired") or {}).get("again") for row in dex_law.listing(repo, folder)["laws"]}[nothing], "said as asked for"
        again = D.of_folder_and_export(repo, blobs=None, import_folder=folder)[0]
        entry = next(entry for entry in again["laws"] if entry["law"] == nothing)
        assert retired.KEY not in entry and entry[retired.BACK]["readings"] == 1, "the next dex says it is to run again"
        with pytest.raises(ValueError, match="name the laws to run again"):
            retired.pressed(repo, retired.ALL, folder)

        from graph_scale_dynamics.operations import push_ladder
        store = push_ladder._store(repo, home)
        assert store.set_law_state(home, nothing, "BASE_BLOCK_RUNNING", rule="started", next_n=64) == 0, "only the engine admits a proposed law"
        repo.conn.execute("UPDATE campaign_candidates SET state='BASE_BLOCK_RUNNING' WHERE campaign_id=? AND candidate_id=?", (home, nothing))
        assert store.set_law_state(home, nothing, "PROPOSED", rule="again", next_n=None, done_ok=True, stopped_ok=True) == 0, "a law under way is not proposed anew"


def test_a_law_a_space_probe_reads_above_4096_is_a_member_and_runs_though_every_start_ended_empty_there(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import focus, study, study_seed
    from graph_scale_dynamics.reporting import science_contract
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "178" / "main" / "var"
    folder = study.make_import_folder(var)
    (nothing, deeper), specs = (_law(1.0)[0], _law(1.1)[0]), dict([_law(1.0), _law(1.1)])
    path = _dex(folder, {nothing: EMPTY, deeper: EMPTY}, specs, science_contract.science()[0], deeper=(deeper,))
    marks = {law: entry.get(retired.KEY) for law, entry in D.read_part(path)["laws"].items()}
    assert marks[deeper]["read"] is True and not retired.archived({retired.KEY: marks[deeper]}), "1104: a space probe read it at 16,384, on two seeds"
    assert retired.archived({retired.KEY: marks[nothing]})
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="178", log=lambda *_a: None)
        home = study_seed.seeded_campaign(repo, "178")
        assert _states(repo, home) == {nothing: "STOPPED", deeper: "PROPOSED"}, "only an archived law is held at the import"
        assert set(retired.here(focus.load(repo))) == {nothing}
