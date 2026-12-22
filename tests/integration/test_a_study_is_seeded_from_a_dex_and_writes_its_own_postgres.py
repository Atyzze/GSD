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
                 {"coeff": {"c0": -0.0113247, "scale": "one"}, "op": "degree_neighbor_gradient", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}


def _science():
    from graph_scale_dynamics.reporting import science_contract
    return science_contract.science()[0]


def _law(beta: float) -> tuple[str, dict]:
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize(dict(H12, dynamics=dict(H12["dynamics"], beta=beta)))
    return dsl.fingerprint(spec), spec


def _bundle(root: Path, laws) -> Path:
    folder = root / "study_176_2026-11-26T10-38-46Z"
    (folder / "tables").mkdir(parents=True)
    (folder / "study.json").write_text(json.dumps({"study_id": "176", "built_utc": "2026-11-26T10:38:46Z",
                                                   "build_number": 880, "science": _science()}))
    with gzip.open(folder / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for i, (law, spec, score) in enumerate(laws):
            handle.write(json.dumps({"campaign_id": "11", "candidate_id": law, "code": f"S176C11G{i + 1}",
                                     "spec": spec, "law_score": {"score": score}}) + "\n")
    (folder / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": []}))
    return folder


def _held(repo, campaign_id) -> set[str]:
    return {r["candidate_id"] for r in repo.conn.execute(
        "SELECT candidate_id FROM campaign_candidates WHERE campaign_id=?", (str(campaign_id),)).fetchall()}


def test_a_dex_in_the_import_folder_seeds_the_study_and_its_own_dex_carries_it_on(isolated_postgres_schema,
                                                                                  tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import focus, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    best, best_spec = _law(0.188203)
    next_one, next_spec = _law(0.3)
    part = D.read_part(_bundle(tmp_path, [(best, best_spec, 38), (next_one, next_spec, 19)]))
    part["chains"] = [{"law": law, "n": 64, "seed": 0, "replicate": 0, "chain": "empty", "init": "empty",
                       "moves": 64 * 30, "ran": True, "accepted_moves": 9, "final_edges": 9, "peak_edges": 9,
                       "max_degree": 3, "work_units": 9, "termination": None, "science": _science()["sha256"],
                       "source": part["name"], "study": "176", "seed_ended": "completed", "certified": True,
                       "certified_under": "gsd-certified-3"} for law in (best, next_one)]
    made = D.merge([part], science=_science(), made_by={"study": "176"})
    root = tmp_path / "177" / "main"
    dropped = D.write(made, root / "import", "176")
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        found = D.absorb(repo, root / "import")
        assert [f["bundle"] for f in found] == [D.name_of(dropped)] and found[0]["laws_standing"] == 2
        assert D.absorb(repo, root / "import") == [], "a dex is read in once"
        seeded = study_seed.seeded_campaign(repo, "177")
        assert _held(repo, seeded) == {best, next_one}
        focus.step(repo, force=True)
        state = focus.load(repo)
        assert state["current"]["law"] == best and state["current"]["chosen_by"] == focus.BY_BUNDLE, (
            "the focus takes the dex's best law at its first step, on its score in the dex")
        assert state["depth_now"] is None, "the depth worker pushes only the push list"
        assert "(score 38 in dex_176_" in focus.reading(repo)["doing"]

        written = D.write_folder(repo, root, blobs=None, build=882)
        assert written.parent == root / D.FOLDER and written.name.startswith("dex_177_")
        took = D.written(repo)["parts"]
        assert len(took) == D.OWN_PARTS and all(seconds >= 0 for seconds in took.values()), (
            "every part of the first step timed, as many as the bar counts")
        assert json.loads(D.files(written, (D.NAME,))[D.NAME])["took"]["parts"] == took, "the dex keeps them too"
        again = D.read_part(written)
        assert set(again["laws"]) == set(), (
            "a law it was seeded with and has not verified is a suggestion: held here, not written out")
        held = json.loads(D.files(written, (D.NAME,))[D.NAME])["held_back"]
        assert held["laws"] == 2 and set(held["law_ids"]) == {best[:12], next_one[:12]}
        assert D.name_of(dropped) in {s["name"] for s in again["sources"]}, "what was read in is still named"
        assert any("held back" in words for words in D.written(repo)["changes"])
        full = D.of_folder(repo, blobs=None, import_folder=root / "import")
        assert {e["law"] for e in full["laws"]} == {best, next_one}, "the folder itself still reads both"
        table = full["classes"]["table"]
        assert table["contract"] == D.CLASS_TABLE_CONTRACT and set(table["not_classed"]["members"]) | {
            law for row in table["classes"] for law in row["members"]} == {best, next_one}, (
            "1002: every law of the folder's dex in its class table, classed or not")
        assert all(entry["trail"]["contract"] == D.TRAIL_CONTRACT for entry in full["laws"])
        assert full["central"]["contract"] == "gsd-central-held-2" and [
            need["name"] for need in full["central"]["requirements"]] == ["healing of the law's own space",
                                                               "healing of the law's own space, ten times longer"], (
            "1058: the dex says what the register asks of every class's central law, and what each holds")
        assert D.keep(repo, root, blobs=None) is None, "written once an hour"
        assert D.written(repo)["counts"]["laws"] == 0 and D.written(repo)["held_back"]["laws"] == 2
        assert D.written(repo)["class_table"]["contract"] == D.CLASS_TABLE_CONTRACT, (
            "the Dex page reads the classes of the last dex written, each with its centre and bounds")
        assert [need["name"] for need in D.written(repo)["class_table"]["required"]] == [
            "healing of the law's own space", "healing of the law's own space, ten times longer"], (
            "and what each centre must hold")
        assert D.written(repo)["early_gate"]["contract"] == "gsd-early-gate-1", D.written(repo)["early_gate"]
        assert D.written(repo)["early_gate"]["mode"] == "measured"
        assert D.written(repo)["compression"]["contract"] == "gsd-class-compression-1", (
            "the Dex page reads how few rules tell the last dex's classes")
        from graph_scale_dynamics.services.api import focus_route
        monkeypatch.setattr(focus_route, "import_folder", lambda: root / "import")
        monkeypatch.setattr(focus_route, "blobs_of", lambda found: None)
        pressed = focus_route.act(repo, {"do": "dex"}, open_repo=None)
        assert pressed["ok"] and Path(pressed["dex"]).parent == root / D.FOLDER
        import time
        D_LOG = "dex_writer.log"
        before = D.written(repo)["path"]
        time.sleep(1.1)
        by = D.started(repo, root, blobs=None, why="written in a process of its own")
        assert D.writing_now(repo)["pid"] == by["pid"], "the claim names the writer's own process"
        ends = time.monotonic() + 240
        while D.writing_now(repo) is not None and time.monotonic() < ends:
            time.sleep(0.5)
        failed = D.write_failed(repo) or {}
        assert D.writing_now(repo) is None and not failed.get("why"), (failed, (root / D_LOG).read_text()[-2000:]
                                                                       if (root / D_LOG).exists() else None)
        assert D.written(repo)["path"] != before and D.written(repo)["why"] == "written in a process of its own", (
            "the writer process wrote the folder's dex and its record")
        repo.set_flag(D.WRITING, json.dumps({"step": "own", "index": 1, "of": len(D.WRITE_STEPS),
                                             "words": dict(D.WRITE_STEPS)["own"], "started": time.time() - 3 * 3600,
                                             "utc": "2026-12-10T16:04:39Z", "done": {}}, sort_keys=True))
        assert D.writing_now(repo) is None and D.write_failed(repo)["no_process"], (
            "a claim that names no process, as the builds before 1039 left one, holds no write")
        before = D.written(repo)["path"]
        time.sleep(1.1)
        pressed = focus_route.write_dex(repo, root, open_repo=lambda: None)
        assert "already" not in pressed and D.writing_now(repo)["pid"] == pressed["by"]["pid"]
        ends = time.monotonic() + 240
        while D.writing_now(repo) is not None and time.monotonic() < ends:
            time.sleep(0.5)
        failed = D.write_failed(repo) or {}
        assert D.writing_now(repo) is None and not failed.get("why"), (failed, (root / D_LOG).read_text()[-2000:]
                                                                       if (root / D_LOG).exists() else None)
        assert D.written(repo)["path"] != before and D.written(repo)["why"] == "written on the Dex page", (
            "the press wrote the folder's dex past the claim that named no process")
        assert focus_route.answer(repo)["dex"]["folder"] == str(root / D.FOLDER)
        from graph_scale_dynamics.classes import pages
        assert pages.listing(repo)["digest"] and pages.listing(repo)["study"], "the dex keeps its list of classes beside it"
        from graph_scale_dynamics.operations import dex_press
        monkeypatch.setattr(focus_route, "folder_root", lambda: root)
        merging = focus_route.act(repo, {"do": "merge", "own": True, "dexes": [dropped.name]},
                                  open_repo=lambda: None)
        assert merging["pressing"]["pid"] == merging["by"]["pid"], "the merge runs in a process of its own"
        ends = time.monotonic() + 240
        while dex_press.pressing(repo) is not None and time.monotonic() < ends:
            time.sleep(0.5)
        pressed = dex_press.pressed(repo) or {}
        assert dex_press.pressing(repo) is None and not pressed.get("failed"), (
            pressed, (root / D_LOG).read_text()[-2000:] if (root / D_LOG).exists() else None)
        assert pressed["name"].startswith("dex_176_177_merged_") and Path(pressed["path"]).exists(), pressed


def test_no_outlier_before_a_law_scores_and_an_early_one_yields_to_a_scoring_law(isolated_postgres_schema,
                                                                                 monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import outliers as OUT
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        blind = sorted(focus.own_campaigns(repo, "177"), key=int)
        flicker = study_map._insert(repo, blind[3], H12)
        outlier = {"candidate_id": flicker, "campaign": blind[3], "outlier": {"probe": "d_V", "n": 1024, "value": 3.5,
                                                                             "seeds_over": [0, 1, 2], "seeds": 3}}
        monkeypatch.setattr(OUT, "next_outlier", lambda *a, **k: dict(outlier, score=0, graph=10))
        scored: list[dict] = []
        monkeypatch.setattr(focus, "best", lambda repo, study, state=None: [dict(e) for e in scored])
        focus.step(repo, force=True)
        assert focus.load(repo)["current"] is None, "no outlier while no law of the study scores"

        state = focus.load(repo)
        focus.start_next(repo, state, chosen={"candidate_id": flicker, "campaign": blind[3], "score": 0})
        focus.push_step(repo, state, [])
        focus.save(repo, state)
        assert state["depth_now"] is None, "893: no law of its own for the push, a score 0 one least"

        real = study_map._insert(repo, blind[1], dict(H12, dynamics=dict(H12["dynamics"], beta=0.3)))
        scored.append({"candidate_id": real, "campaign": blind[1], "score": 1, "graph": 2, "label": "S177C2G2"})
        focus.step(repo, force=True)
        state = focus.load(repo)
        assert flicker in state["set_aside"] and state["current"]["law"] == real
        assert state["current"]["chosen_by"] == focus.BY_SCORE
        assert focus.DEPTH not in state["campaigns"], "no depth campaign is made"
        from graph_scale_dynamics.operations import modes
        assert modes.here(repo)["mode"] == modes.ZONE and state["depth_now"] is None, (
            "the law in focus is the zone search's; the depth worker pushes nothing of its own")


def test_the_dex_reads_the_chains_of_its_own_laws_alone(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.reporting import study_tables as T
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        blind = sorted(focus.own_campaigns(repo, "177"), key=int)
        kept = study_map._insert(repo, blind[0], H12)
        other = study_map._insert(repo, blind[0], dict(H12, dynamics=dict(H12["dynamics"], beta=0.4)))
        for law in (kept, other):
            repo.insert_job(job_id=f"job-{law[:8]}", campaign_id=blind[0], candidate_id=law, kind="simulate",
                            stage="base", n=64, seed=0, spec={})
        repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=?", (blind[0],))
        store = BlobStore(tmp_path / "blobs")
        rows = list(T.chain_rows(repo, [blind[0]], store, laws={kept}))
        assert [r["candidate_id"] for r in rows] == [kept] and rows[0]["evidence"].startswith("no compact evidence")
        assert list(T.chain_rows(repo, [blind[0]], store, laws=set())) == []
        assert {r["candidate_id"] for r in T.chain_rows(repo, [blind[0]], store)} == {kept, other}


def test_a_law_in_several_campaigns_opens_in_the_one_it_was_drawn_or_seeded_in(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_seed
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        made = focus.load(repo)["campaigns"]
        blind = sorted(focus.own_campaigns(repo, "177"), key=int)
        seeded = study_seed.seeded_campaign(repo, "177")
        assert focus.home_campaign(repo, [made[focus.SEEDS], blind[3]]) == blind[3]
        assert focus.home_campaign(repo, [made[focus.SEEDS], seeded, made[focus.NEIGHBOURS]]) == seeded
        assert focus.home_campaign(repo, [made[focus.SEEDS], made[focus.NEIGHBOURS]]) == made[focus.NEIGHBOURS]
        assert focus.home_campaign(repo, []) is None


def test_a_law_skipped_on_881_but_left_to_the_depth_worker_is_dropped_for_the_law_in_focus(isolated_postgres_schema,
                                                                                           monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        blind = sorted(focus.own_campaigns(repo, "177"), key=int)
        flicker = study_map._insert(repo, blind[3], H12)
        state = focus.begin(repo, "177", law=flicker[:12], tree=ROOT)
        assert state.get("depth_now") is None
        focus.skip(repo, flicker[:12])
        assert flicker in focus.load(repo)["contenders"], "as 881 left it: skipped, still the depth worker's law"
        seeded = study_map._insert(repo, blind[1], dict(H12, dynamics=dict(H12["dynamics"], beta=0.3)))
        scored = [{"candidate_id": seeded, "campaign": blind[1], "score": 27, "graph": 37, "label": "S177-C2-G37"}]
        monkeypatch.setattr(focus, "best", lambda repo, study, state=None: [dict(e) for e in scored])
        focus.step(repo, force=True)
        state = focus.load(repo)
        assert flicker not in state["contenders"] and state["current"]["law"] == seeded
        assert focus.DEPTH not in state["campaigns"] and state["depth_now"] is None
        assert any(e.get("depth_dropped") == flicker[:12] for e in state["events"])
        needs = {n["what"]: n for n in focus.reading(repo)["current"]["needs"]}
        assert set(needs) == {"its kind", "ring 0.1", "its depth", "its seeds", "every ring", "each term switched off"}
        assert not needs["its kind"]["done"] and "not read at N=16,384" in needs["its kind"]["said"]
