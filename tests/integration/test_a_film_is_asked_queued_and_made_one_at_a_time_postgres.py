from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
SPEC = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 5.11008, "kind": "equilibrium", "locality": 0.813754, "sweeps": 30, "zero_temperature": True,
                     "move_mix": {"add": 0.016128, "delete": 0.016128, "swap": 0.967744}},
        "terms": [{"coeff": {"c0": 4.67761, "scale": "one"}, "op": "degree_anchor_abs", "params": {"k": 25}},
                  {"coeff": {"c0": 0.353496, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}
N, SEED, SWEEPS = 64, 5, 60


def _ran():
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.engine import engine as E
    from graph_scale_dynamics.research import film as F
    out = E.run_simulation(dsl.normalize(json.loads(json.dumps(SPEC))), N, SEED, target_sweeps=SWEEPS, **F.work_of(N))
    block = next(c for c in out["sampling_checkpoint"]["chains"] if c["start"] == "empty")
    return np.array(block["edge_list"], dtype=np.int64).reshape(-1, 2)


def _folder(dsn):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.research import film as F
    init_db(dsn)
    repo = Repo(dsn)
    SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    campaign = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                       if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
    law = study_map._insert(repo, campaign, json.loads(json.dumps(SPEC)))
    end = F.end_of(_ran(), N)
    job = f"film-test-{law[:8]}"
    chains = [{"start": "empty", "init": "empty", "termination": "certified", "seconds": 0.25, "accepted_moves": 100,
               "final": {"edge_count": end["edges"], "peak_edge_count": end["edges"] + 2, "max_degree": end["max_degree"]},
               "parts": {"moves": SWEEPS * N}},
              {"start": "given", "init": "family_random_mean_degree_4.5", "termination": "certified", "seconds": 0.5,
               "final": {"edge_count": 1, "peak_edge_count": 1, "max_degree": 1}, "parts": {"moves": SWEEPS * N}}]
    repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,replicate,sweeps_multiplier,execution_key,"
                      "result_artifact,chains_json,created_utc) VALUES(?,?,?,?,?,0,1,'k','r',?,'2026-12-20T20:00:00Z')",
                      (job, campaign, law, N, SEED, json.dumps(chains)))
    return repo, campaign, law, job


def _counts(repo):
    return {table: int(repo.conn.execute(f"SELECT COUNT(*) AS c FROM {table}").fetchone()["c"])
            for table in ("jobs", "seed_chains", "analysis_queue", "attempts")}


def test_a_film_is_asked_for_a_run_of_the_folder_queued_once_and_made_by_one_slot_at_a_time(isolated_postgres_schema, tmp_path,
                                                                                             monkeypatch):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.observability.log import Log
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.research import film as F
    from graph_scale_dynamics.services.executor import main as X
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        before = _counts(repo)
        assert films.ask(repo, law=law, n=N, start="square")["refused"].startswith("no run of this law from the square start")
        asked = films.ask(repo, law=law, n=N, start="empty", stages=10)
        assert asked["asked"] and asked["status"] == films.SUBMITTED and asked["price"]["fits"]
        assert asked["price"]["replay_seconds"] == 0.75, "the record's own chains that a replay runs: from empty and the random start"
        assert asked["price"]["seconds"] is None and asked["price"]["rest"] is None, "no film made here yet: no time is said"
        assert films.ask(repo, law=law, n=N, start="empty", stages=10)["asked"] is False, "asked once, queued once"

        blobs = BlobStore(tmp_path / "blobs")
        first = films.claim(repo, "executor-1-1")
        assert first is not None and first["status"] == films.RUNNING
        assert films.claim(repo, "executor-2-1") is None, "one film at a time"
        films.give_back(repo, first["auxiliary_attempt_id"], "executor-1-1")

        beats = []
        monkeypatch.setattr(repo, "heartbeat", lambda owner, detail=None, **_kw: beats.append((owner, detail)) or True)
        detail = {"slot": 3, "role": "simulation"}
        assert X._film_once(repo, blobs, Log(tmp_path / "var", "executor-3-1"), "executor-3-1", detail)
        made = films.films_of(repo, law)[0]
        assert made["status"] == films.DONE and detail["tried"]["what"] == "a film: done", made.get("error")
        assert blobs.exists(made["film"]["artifact"]) and blobs.stat(made["film"]["artifact"]).st_size > 0
        kept = json.loads(blobs.get_bytes(made["json"]["artifact"]))
        assert kept["end"]["edges"] == made["end"]["edges"] and kept["stages"] == made["stages"] == len(F.marks(SWEEPS, 10))
        assert made["film"]["file"] == f"{law}_N{N}_empty_seed{SEED}.mp4" and set(made["seconds"]) == {"replay", "layout", "frames"}
        assert made["film"]["video"] is None, "a slot given no video folder keeps the film in the blob store alone"
        assert beats and all(detail["role"] == "film" for _owner, detail in beats), "the slot says it works on a film"
        assert _counts(repo) == before, "a film runs no job, writes no chain, reading or attempt: a study's tables stay as they were"
        later = films.price(repo, films.record_of(repo, law, N, "empty"), stages=10)
        assert later["rest"]["from"]["n"] == N and later["seconds"] is not None, "once one is made here, the next is timed from it"
        assert films.ask(repo, law=law, n=N, start="empty", stages=10)["status"] == films.DONE
    finally:
        repo.close()


def test_a_film_that_cannot_be_its_record_s_end_or_fit_the_room_is_refused_and_a_stopped_one_goes_back(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.operations import films
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        monkeypatch.setattr(films, "room_bytes", lambda _repo: 1024)
        refused = films.ask(repo, law=law, n=N, start="empty", stages=10)
        assert "the host's room is 0.0 GiB" in refused["refused"] and not films.films_of(repo)
        monkeypatch.undo()

        attempt = films.ask(repo, law=law, n=N, start="empty", stages=10)["attempt"]
        blobs = BlobStore(tmp_path / "blobs")
        row = films.claim(repo, "executor-4-1")
        stopped = films.make(repo, blobs, "executor-4-1", row, stop_requested=lambda: True)
        assert stopped == {"status": films.SUBMITTED, "given_back": True} and films.row_of(repo, attempt)["status"] == films.SUBMITTED
        assert not list((tmp_path / "blobs").rglob("*.mp4")), "nothing of a stopped film is kept"

        row = films.claim(repo, "executor-5-1", alive=lambda _pid: False)
        assert row is not None
        assert films.claim(repo, "executor-6-1", alive=lambda _pid: True) is None
        assert films.recover(repo, alive=lambda _pid: False) == [attempt], "a film whose slot is gone goes back to the queue"

        meta = json.loads(repo.conn.execute("SELECT metadata_json FROM auxiliary_attempts WHERE auxiliary_attempt_id=?",
                                            (attempt,)).fetchone()["metadata_json"])
        meta["record"]["final_edges"] += 1
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=? WHERE auxiliary_attempt_id=?", (json.dumps(meta), attempt))
        row = films.claim(repo, "executor-7-1")
        ended = films.make(repo, blobs, "executor-7-1", row)
        assert ended["status"] == films.REFUSED and "not its record's end" in ended["error"]
        assert films.row_of(repo, attempt)["status"] == films.REFUSED
        assert films.ask(repo, law=law, n=N, start="empty", stages=10)["status"] == films.SUBMITTED, "a refused film may be asked again"
    finally:
        repo.close()


class _Answer:
    def __init__(self):
        self.sent, self.json, self.download = None, None, None

    def _send_file(self, path, content_type, code=200, *, download=None):
        self.sent, self.download = (Path(path), content_type, code), download
        return True

    def _json(self, payload, code=200):
        self.json = (payload, code)
        return True


def test_the_law_page_asks_for_a_film_offers_one_a_cell_and_serves_it_from_the_blob_store(isolated_postgres_schema, tmp_path,
                                                                                          monkeypatch):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.operations import films, focus
    from graph_scale_dynamics.research import film as F
    from graph_scale_dynamics.services.api import focus_route, readings_route
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        with pytest.raises(ValueError, match="no run of this law from the square start"):
            focus.act(repo, {"do": "film", "law": law, "n": N, "start": "square"})
        with pytest.raises(ValueError, match="seed is a whole number"):
            focus.act(repo, {"do": "film", "law": law, "n": N, "start": "empty", "seed": "5"})
        offered = films.offers(repo, law)
        cells = {(o["start"], o["n"]): o for o in offered["offers"]}
        assert set(cells) == {("empty", N), ("given", N)} and cells[("empty", N)]["seed"] == SEED and cells[("empty", N)]["status"] is None
        assert cells[("empty", N)]["refused"] is None and cells[("empty", N)]["stages"] == len(F.marks(SWEEPS))
        said = focus.act(repo, {"do": "film", "law": law, "n": N, "start": "empty"})
        assert said["ok"] and said["did"] == "film" and said["asked"] and said["status"] == films.SUBMITTED
        assert focus.act(repo, {"do": "film", "law": law, "n": N, "start": "empty"})["asked"] is False
        waiting = films.now(repo)["making"]
        assert [(f["attempt"], f["status"], f["left"]) for f in waiting] == [(said["attempt"], films.SUBMITTED, None)]
        assert {(o["start"], o["status"]) for o in films.offers(repo, law)["offers"]} == {("empty", films.SUBMITTED), ("given", None)}

        answer = _Answer()
        with pytest.raises(ValueError, match="is submitted, not made"):
            focus_route.film(answer, repo, {"attempt": [said["attempt"]], "part": ["film"]})
        blobs = BlobStore(tmp_path / "blobs")
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=(metadata_json::jsonb || '{\"stages\": 10}'::jsonb)::text")
        made = films.one_if_asked(repo, blobs, "executor-8-1")
        assert made["status"] == films.DONE, made
        monkeypatch.setattr(readings_route, "BLOBS_ROOT", tmp_path / "blobs")
        assert focus_route.film(answer, repo, {"attempt": [said["attempt"]], "part": ["film"]})
        path, content_type, code = answer.sent
        assert content_type == "video/mp4" and code == 200 and path.read_bytes()[4:8] == b"ftyp", "an mp4 from the blob store"
        assert answer.download == f"{law}_N{N}_empty_seed{SEED}.mp4", "a download named for the law, its size, its start and its seed"
        focus_route.film(answer, repo, {"attempt": [said["attempt"]], "part": ["json"]})
        assert answer.sent[1].startswith("application/json") and json.loads(answer.sent[0].read_text())["n"] == N
        assert answer.download == f"{law}_N{N}_empty_seed{SEED}.json"
        with pytest.raises(ValueError, match="a film's part is film or json"):
            focus_route.film(answer, repo, {"attempt": [said["attempt"]], "part": ["graph"]})
        listed = films.offers(repo, law)
        assert listed["films"][0]["status"] == films.DONE and listed["films"][0]["film"]["file"] == f"{law}_N{N}_empty_seed{SEED}.mp4"
        assert {(o["start"], o["status"]) for o in listed["offers"]} == {("empty", films.DONE), ("given", None)}
        home = films.now(repo)
        assert home["making"] == [] and [f["attempt"] for f in home["newest"]] == [said["attempt"]], "the home page's newest films"
    finally:
        repo.close()


def test_a_pressed_seed_and_a_film_get_slots_when_the_fleet_s_mode_offers_only_an_empty_campaign(isolated_postgres_schema,
                                                                                                   tmp_path):
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    from graph_scale_dynamics.operations import films, modes
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.executor import main as X
    from graph_scale_dynamics.services.worker import main as W
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        repo.conn.execute("UPDATE jobs SET status='done' WHERE status IN ('queued','leased')")
        repo.conn.execute("DELETE FROM analysis_queue")
        empty = sorted(str(c["campaign_id"]) for c in repo.all_campaigns() if str(c["campaign_id"]) != campaign)[0]
        repo.set_flag(modes.FLAG, json.dumps({"mode": modes.BLIND, "campaigns": [empty], "laws": [],
                                              "why": "no law is pushed and no zone has work"}))

        def slots():
            repo._next_scheduler_publish_at = 0.0
            repo.refresh_scheduler_state(analysis_version=ANALYSIS_VERSION, total_slots=16, max_analyzers=4)
            snapshot = repo.scheduler_snapshot()
            return snapshot, [X._role(snapshot, slot) for slot in range(16)]

        snapshot, roles = slots()
        assert snapshot["simulation_slots"] == 0 and set(roles) == {None}, "nothing asked: every slot rests"

        asked = films.ask(repo, law=law, n=N, start="empty", stages=10)
        assert asked["asked"]
        snapshot, roles = slots()
        assert snapshot["simulation_slots"] > 0 and "simulation" in roles, (
            "a film asked while the mode offers only an empty campaign is work for a slot (195, 2026-12-21: two films "
            "asked at 10:24Z waited with all 16 slots resting, the mode the blind ladder on campaign 1 alone)")
        repo.conn.execute("UPDATE auxiliary_attempts SET status='done' WHERE auxiliary_attempt_id=?", (asked["attempt"],))
        snapshot, roles = slots()
        assert snapshot["simulation_slots"] == 0

        repo.insert_job(job_id="pressed-64", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=N,
                        seed=18, spec={}, priority=0, requested_by=pressed.BY + "; chosen starts: random")
        repo.conn.execute("UPDATE jobs SET created_utc='2026-12-21T10:24:12Z' WHERE job_id='pressed-64'")
        snapshot, roles = slots()
        assert snapshot["simulation_slots"] > 0 and snapshot["queued_simulations"] == 1, (
            "a seed pressed for in a campaign the mode does not offer is work for a slot: it runs before any other, whatever mode")
        taken = W.claim_simulation_for_owner(repo, "executor-0-1", {})
        assert taken is not None and taken["job_id"] == "pressed-64"
        snapshot, roles = slots()
        assert snapshot["leased_simulations"] == 1 and snapshot["simulation_slots"] > 0, "a pressed seed running keeps its slot"
    finally:
        repo.close()


def _another_seed(repo, campaign, law, seed, sweeps):
    chains = [{"start": "empty", "init": "empty", "termination": "certified", "seconds": 0.2, "accepted_moves": 90,
               "final": {"edge_count": 50, "peak_edge_count": 52, "max_degree": 5}, "parts": {"moves": sweeps * N}}]
    repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,replicate,sweeps_multiplier,execution_key,"
                      "result_artifact,chains_json,created_utc) VALUES(?,?,?,?,?,0,1,'k','r2',?,'2026-12-20T20:00:00Z')",
                      (f"film-test-{law[:8]}-{seed}", campaign, law, N, seed, json.dumps(chains)))


def test_a_made_film_is_kept_in_the_folder_s_video_and_its_cell_then_offers_it_or_a_new_one_of_another_seed(
        isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.observability.log import Log
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.services.executor import main as X
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        _another_seed(repo, campaign, law, 6, SWEEPS // 2)
        cell = {(o["start"], o["n"]): o for o in films.offers(repo, law)["offers"]}[("empty", N)]
        assert cell["seed"] == SEED and cell["made"] == [] and cell["making"] == [] and cell["status"] is None
        assert cell["seeds"] == [{"seed": SEED, "moves": SWEEPS * N}, {"seed": 6, "moves": SWEEPS // 2 * N}], "longest run first"

        blobs = BlobStore(tmp_path / "blobs")
        assert films.video_of(tmp_path / "var") == (tmp_path / "video").resolve(), "video/ stands beside the folder's var/"
        asked = films.ask(repo, law=law, n=N, start="empty", stages=10)
        assert X._film_once(repo, blobs, Log(tmp_path / "var", "executor-9-1"), "executor-9-1", {"slot": 1}, video=films.video_of(tmp_path / "var"))
        name = f"{law}_N{N}_empty_seed{SEED}.mp4"
        made = films.row_of(repo, asked["attempt"])
        kept = (tmp_path / "video" / name)
        assert made["status"] == films.DONE and made["film"]["file"] == name and made["film"]["video"] == f"video/{name}"
        assert kept.read_bytes() == blobs.get_bytes(made["film"]["artifact"]), "the file in video/ is the film the blob store holds"
        assert not [p for p in kept.parent.iterdir() if p.name.endswith(".part")], "written whole, never half"

        cell = {(o["start"], o["n"]): o for o in films.offers(repo, law)["offers"]}[("empty", N)]
        assert cell["status"] == films.DONE and cell["made"] == [
            {"attempt": asked["attempt"], "seed": SEED, "file": name, "video": f"video/{name}"}]
        assert cell["seed"] == 6 and cell["seeds"] == [{"seed": 6, "moves": SWEEPS // 2 * N}] and cell["refused"] is None, (
            "a new film is offered on the longest run with no film yet")
        again = films.ask(repo, law=law, n=N, start="empty", seed=6, stages=10)
        assert again["asked"] and again["attempt"] != asked["attempt"]
        cell = {(o["start"], o["n"]): o for o in films.offers(repo, law)["offers"]}[("empty", N)]
        assert [m["seed"] for m in cell["made"]] == [SEED] and cell["making"] == [
            {"attempt": again["attempt"], "seed": 6, "status": films.SUBMITTED}]
        assert cell["seed"] is None and cell["seeds"] == [] and cell["refused"] == "every seed of this start at this size has its film"

        kept.unlink()
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=(metadata_json::jsonb #- '{film,video}')::text "
                          "WHERE auxiliary_attempt_id=?", (asked["attempt"],))
        assert films.row_of(repo, asked["attempt"])["film"].get("video") is None
        assert X._films_kept(repo, blobs, Log(tmp_path / "var", "executor-9-2"), films.video_of(tmp_path / "var")) == [f"video/{name}"], (
            "a film made before its folder kept films in video/ is put there when a slot starts")
        assert kept.is_file() and films.row_of(repo, asked["attempt"])["film"]["video"] == f"video/{name}"
        assert films.keep_every_film(repo, blobs, films.video_of(tmp_path / "var")) == [], "a film kept is not written again"
    finally:
        repo.close()
