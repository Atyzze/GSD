from __future__ import annotations

import fcntl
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
    chains = [{"start": "empty", "init": "empty", "termination": "certified", "seconds": 0.05, "whole_seconds": 0.25, "accepted_moves": 100,
               "final": {"edge_count": end["edges"], "peak_edge_count": end["edges"] + 2, "max_degree": end["max_degree"]},
               "parts": {"moves": SWEEPS * N}},
              {"start": "given", "init": "family_random_mean_degree_4.5", "termination": "certified", "seconds": 0.5,
               "final": {"edge_count": 1, "peak_edge_count": 1, "max_degree": 1}, "parts": {"moves": SWEEPS * N}}]
    for chain, name in zip(chains, (job, f"{job}-given"), strict=True):
        repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,execution_key,"
                          "result_artifact,chains_json,created_utc) VALUES(?,?,?,?,?,?,0,1,'k',?,?,'2026-12-20T20:00:00Z')",
                          (name, campaign, law, N, SEED, chain["start"], f"r-{chain['start']}", json.dumps([chain])))
    return repo, campaign, law, job


def _counts(repo):
    return {table: int(repo.conn.execute(f"SELECT COUNT(*) AS c FROM {table}").fetchone()["c"])
            for table in ("jobs", "seed_chains", "analysis_queue", "attempts")}


@pytest.fixture(autouse=True)
def _a_store_of_its_own(tmp_path_factory, monkeypatch):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path_factory.mktemp("cache")))


def test_a_film_is_asked_for_a_run_of_the_folder_queued_once_and_made_by_a_slot(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.observability.log import Log
    from graph_scale_dynamics.operations import films, law_code
    from graph_scale_dynamics.research import film as F
    from graph_scale_dynamics.services.executor import main as X
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        before = _counts(repo)
        assert films.ask(repo, law=law, n=N, start="square")["refused"].startswith("no run of this law from the square start")
        asked = films.ask(repo, law=law, n=N, start="empty", stages=10)
        assert asked["asked"] and asked["status"] == films.SUBMITTED and asked["price"]["fits"]
        assert asked["price"]["replay_seconds"] == 0.25, "the seconds of the one start's whole run that is replayed, not those of its last stretch"
        waits = films.making(repo)[0]
        assert waits["expected"] is None and waits["waits"]["said"] == films.NOT_TIMED, "no film made here yet: no time is said"
        assert films.ask(repo, law=law, n=N, start="empty", stages=10)["asked"] is False, "asked once, queued once"

        blobs = BlobStore(tmp_path / "blobs")
        first = films.claim(repo, "executor-1-1")
        assert first is not None and first["status"] == films.RUNNING
        assert films.claim(repo, "executor-2-1") is None, "a film is one slot's"
        films.give_back(repo, first["auxiliary_attempt_id"], "executor-1-1")

        beats = []
        monkeypatch.setattr(repo, "heartbeat", lambda owner, detail=None, **_kw: beats.append((owner, detail)) or True)
        detail = {"slot": 3, "role": "simulation"}
        assert X._film_once(repo, blobs, Log(tmp_path / "var", "executor-3-1"), "executor-3-1", detail)
        made = films.films_of(repo, law)[0]
        assert made["status"] == films.DONE and detail["tried"]["what"] == "a film: done", made.get("error")
        assert blobs.exists(made["film"]["artifact"]) and blobs.stat(made["film"]["artifact"]).st_size > 0
        kept = json.loads(blobs.get_bytes(made["json"]["artifact"]))
        assert kept["end"]["edges"] == made["end"]["edges"] and kept["stages"] == made["stages"]
        assert kept["course"]["sweeps"][0] == 0 and kept["course"]["sweeps"][-1] == SWEEPS and kept["end_said"] == made["end_said"], "its last stage is its run's last move"
        assert made["film"]["file"] == F.file_name(law_code.name(law), N, "empty", SEED) and made["film"]["file"].startswith(f"C0_{law[:4]}~") and set(made["seconds"]) == {"replay", "layout", "frames"}
        assert made["peak_bytes"] > 0 and made["film"]["bytes"] == blobs.stat(made["film"]["artifact"]).st_size, "what it held and weighs"
        assert made["film"]["video"] is None, "a slot given no video folder keeps the film in the blob store alone"
        assert beats and all(detail["role"] == "film" for _owner, detail in beats), "the slot says it works on a film"
        assert _counts(repo) == before, "a film runs no job, writes no chain, reading or attempt: a study's tables stay as they were"
        later = films.ask(repo, law=law, n=N, start="given", stages=10)
        waits = films.making(repo)[0]
        assert waits["attempt"] == later["attempt"] and waits["expected"]["timed_by"]["measured"] and waits["waits"]["left_seconds"] > 0, (
            "once one is made here, the next is timed from it")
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


def _more_films(repo, campaign, law, seeds):
    from graph_scale_dynamics.operations import films
    out = []
    for seed in seeds:
        _another_seed(repo, campaign, law, seed, SWEEPS)
        asked = films.ask(repo, law=law, n=N, start="empty", seed=seed, stages=10)
        assert asked["asked"]
        out.append(asked["attempt"])
        repo.conn.execute("UPDATE auxiliary_attempts SET submitted_utc=? WHERE auxiliary_attempt_id=?",
                          (f"2026-12-21T15:00:{len(out):02d}Z", asked["attempt"]))
    return out


def test_every_free_slot_takes_a_film_in_the_order_asked_while_its_memory_fits(isolated_postgres_schema):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.scheduling import memory
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        asked = _more_films(repo, campaign, law, range(20, 24))
        room = (100 * films.GIB, False)
        taken = [films.claim(repo, f"executor-{slot}-1", free=lambda _repo: room)["auxiliary_attempt_id"] for slot in range(3)]
        assert taken == asked[:3], "three slots make three films at once, the first asked first"
        assert films.claim(repo, "executor-9-1", free=lambda _repo: (1024, True)) is None, "a film that does not fit beside them waits"
        held = memory.lease_memory_observations(repo.conn)
        assert {row["id"] for row in held if row["kind"] == films.WORK_KIND} == set(taken) and all(row["reserved_bytes"] > 0 for row in held), (
            "the memory of a film being made is held against every other claim, a seed's too")
        assert films.claim(repo, "executor-9-1", free=lambda _repo: room)["auxiliary_attempt_id"] == asked[3]
        assert films.claim(repo, "executor-9-2", free=lambda _repo: room) is None
    finally:
        repo.close()


def test_a_film_that_can_never_fit_is_refused_and_does_not_hold_the_queue(isolated_postgres_schema):
    from graph_scale_dynamics.operations import films
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        asked = _more_films(repo, campaign, law, (24,))
        assert films.claim(repo, "executor-1-1", free=lambda _repo: (1024, True)) is None and films.waiting(repo), "seeds run: room may come"
        assert films.claim(repo, "executor-1-1", free=lambda _repo: (1024, False)) is None and not films.waiting(repo)
        held = films.row_of(repo, asked[0])
        assert held["status"] == films.REFUSED and "free with no seed and no other film running" in held["error"]
    finally:
        repo.close()


def test_the_blind_draw_starts_nothing_while_a_film_waits(isolated_postgres_schema):
    from graph_scale_dynamics.operations import films, modes
    from graph_scale_dynamics.services.worker import main as W
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        repo.conn.execute("DELETE FROM jobs")
        assert campaign in modes.drawn_blind(repo)
        repo.set_flag(modes.FLAG, json.dumps({"mode": modes.BLIND, "campaigns": [campaign], "laws": [], "why": "nothing else waits"}))
        repo.insert_job(job_id="drawn-64", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=N, seed=41, spec={}, priority=0)
        asked = _more_films(repo, campaign, law, (25,))[0]
        why: dict = {}
        assert W.claim_simulation_for_owner(repo, "executor-1-1", why) is None
        assert why["claim"] == "nothing: the blind draw waits until no film does"
        repo.conn.execute("UPDATE auxiliary_attempts SET status=? WHERE auxiliary_attempt_id=?", (films.RUNNING, asked))
        assert repo.slots_at_work() == {"simulation": 0, "film": 1, "limits": 0}, "a slot making a film is a slot at work"
        taken = W.claim_simulation_for_owner(repo, "executor-1-1", why)
        assert taken is not None and taken["job_id"] == "drawn-64", "the last film taken, the slots left over draw again"
        assert repo.slots_at_work() == {"simulation": 1, "film": 1, "limits": 0}
    finally:
        repo.close()


def test_the_newest_film_gives_its_slot_to_a_seed_pressed_for_only_when_no_slot_is_free(isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.scheduling import pressed
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        repo.conn.execute("UPDATE jobs SET status='done' WHERE status IN ('queued','leased')")
        asked = _more_films(repo, campaign, law, (30, 31))
        for slot in range(2):
            films.claim(repo, f"executor-{slot}-1", free=lambda _repo: (100 * films.GIB, False))
        for slot, attempt in enumerate(asked):
            repo.conn.execute("UPDATE auxiliary_attempts SET started_utc=? WHERE auxiliary_attempt_id=?", (f"2026-12-21T15:01:0{slot}Z", attempt))
        monkeypatch.setattr(films, "slots", lambda _repo: 2)
        assert not any(films.gives_way(repo, attempt) for attempt in asked), "no seed pressed for: both go on"
        repo.insert_job(job_id="pressed-30", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=N,
                        seed=40, spec={}, priority=0, requested_by=pressed.BY, start="given")
        repo.conn.execute("UPDATE jobs SET created_utc='2026-12-21T10:24:12Z' WHERE job_id='pressed-30'")
        assert [films.gives_way(repo, attempt) for attempt in asked] == [False, True], "the newest film alone gives way"
        monkeypatch.setattr(films, "slots", lambda _repo: 3)
        assert not any(films.gives_way(repo, attempt) for attempt in asked), "a third slot is free: the seed takes that one"
    finally:
        repo.close()


def test_a_slot_the_split_leaves_idle_takes_a_pressed_seed_then_a_film_and_a_slot_beyond_the_fleet_none(monkeypatch):
    from graph_scale_dynamics.services.executor import main as X
    order = []
    monkeypatch.setattr(X, "_run_simulation_once", lambda *_a, claim=None, **_kw: order.append(claim.__name__) or False)
    monkeypatch.setattr(X, "_film_once", lambda *_a, **_kw: order.append("film") or True)
    assert X._asked_for_once(None, None, None, "executor-1-1", {}) and order == ["claim_pressed_for_owner", "film"]
    resting = {"total_slots": 4, "simulation_slots": 0, "analysis_slots": 0, "paused": False}
    assert X._role(resting, 3) is None and X._takes_what_is_asked(resting, 3)
    assert not X._takes_what_is_asked(resting, 4), "a slot beyond the fleet's count takes nothing"
    assert not X._takes_what_is_asked(dict(resting, paused=True), 0)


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
    from graph_scale_dynamics.operations import films, focus, law_code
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
        both = focus.act(repo, {"do": "film", "law": law, "n": N, "every_start": True})
        assert sorted(both["asked"]) == ["empty", "given"] and both["said"] == f"2 seeds queued to be visualized at N={N:,}", "one press films every start of a size"
        with pytest.raises(ValueError, match="every seed of this law at N=64 is visualized or being visualized"):
            focus.act(repo, {"do": "film", "law": law, "n": N, "every_start": True})
        repo.conn.execute("DELETE FROM auxiliary_attempts WHERE work_kind=?", (films.WORK_KIND,))
        said = focus.act(repo, {"do": "film", "law": law, "n": N, "start": "empty"})
        assert said["ok"] and said["did"] == "film" and said["asked"] and said["status"] == films.SUBMITTED
        assert focus.act(repo, {"do": "film", "law": law, "n": N, "start": "empty"})["asked"] is False
        waiting = films.making(repo)
        assert [(f["attempt"], f["status"], f.get("left")) for f in waiting] == [(said["attempt"], films.SUBMITTED, None)]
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
        assert answer.download == F.file_name(law_code.name(law), N, "empty", SEED), "a download named for the law, its size, its start and its seed"
        focus_route.film(answer, repo, {"attempt": [said["attempt"]], "part": ["json"]})
        assert answer.sent[1].startswith("application/json") and json.loads(answer.sent[0].read_text())["n"] == N
        assert answer.download == F.file_name(law_code.name(law), N, "empty", SEED)[:-4] + ".json"
        with pytest.raises(ValueError, match="a film's part is film or json"):
            focus_route.film(answer, repo, {"attempt": [said["attempt"]], "part": ["graph"]})
        listed = films.offers(repo, law)
        assert listed["films"][0]["status"] == films.DONE and listed["films"][0]["film"]["file"] == F.file_name(law_code.name(law), N, "empty", SEED)
        assert {(o["start"], o["status"]) for o in listed["offers"]} == {("empty", films.DONE), ("given", None)}
        assert films.making(repo) == [], "a film made is no work any more"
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
        assert all(X._takes_what_is_asked(snapshot, slot) for slot in range(16)), (
            "a film asked while the mode offers only an empty campaign is work for every slot that rests (195, 2026-12-21: two films "
            "asked at 10:24Z waited with all 16 slots resting, the mode the blind ladder on campaign 1 alone)")
        repo.conn.execute("UPDATE auxiliary_attempts SET status='done' WHERE auxiliary_attempt_id=?", (asked["attempt"],))
        snapshot, roles = slots()
        assert snapshot["simulation_slots"] == 0

        repo.insert_job(job_id="pressed-64", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=N,
                        seed=18, spec={}, priority=0, requested_by=pressed.BY, start="given")
        repo.conn.execute("UPDATE jobs SET created_utc='2026-12-21T10:24:12Z' WHERE job_id='pressed-64'")
        snapshot, roles = slots()
        assert all(X._takes_what_is_asked(snapshot, slot) for slot in range(16)), (
            "a seed pressed for in a campaign the mode does not offer is work for a slot: it runs before any other, whatever mode")
        taken = W.claim_pressed_for_owner(repo, "executor-0-1", {})
        assert taken is not None and taken["job_id"] == "pressed-64"
        assert W.claim_pressed_for_owner(repo, "executor-1-1", {}) is None
    finally:
        repo.close()


def _another_seed(repo, campaign, law, seed, sweeps):
    chains = [{"start": "empty", "init": "empty", "termination": "certified", "seconds": 0.2, "accepted_moves": 90,
               "final": {"edge_count": 50, "peak_edge_count": 52, "max_degree": 5}, "parts": {"moves": sweeps * N}}]
    repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,execution_key,"
                      "result_artifact,chains_json,created_utc) VALUES(?,?,?,?,?,'empty',0,1,'k','r2',?,'2026-12-20T20:00:00Z')",
                      (f"film-test-{law[:8]}-{seed}", campaign, law, N, seed, json.dumps(chains)))


def test_a_made_film_is_kept_in_the_folder_s_video_and_its_cell_then_offers_it_or_a_new_one_of_another_seed(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.observability.log import Log
    from graph_scale_dynamics.operations import film_thumbnails as T
    from graph_scale_dynamics.operations import films, law_code
    from graph_scale_dynamics.research import film as F
    from graph_scale_dynamics.services.executor import main as X
    T.thumbnails_folder().mkdir(parents=True)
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
        name = F.file_name(law_code.name(law), N, "empty", SEED)
        made = films.row_of(repo, asked["attempt"])
        kept = (tmp_path / "video" / name)
        assert made["status"] == films.DONE and made["film"]["file"] == name and made["film"]["video"] == f"video/{name}"
        assert "artifact" not in made["film"] and made["film"]["bytes"] == kept.stat().st_size, "the file in video/ is the film: no other copy is kept"
        assert not [path for path in (tmp_path / "blobs").rglob("*") if path.is_file() and path.read_bytes()[4:8] == b"ftyp"]
        assert not [p for p in kept.parent.iterdir() if p.name.endswith(".part")], "written whole, never half"
        assert T.is_shown(kept) and "thumbnail_error" not in made["film"], "the desktop's store holds its last frame from the moment it is there"

        cell = {(o["start"], o["n"]): o for o in films.offers(repo, law)["offers"]}[("empty", N)]
        assert cell["status"] == films.DONE and cell["made"] == [
            {"attempt": asked["attempt"], "seed": SEED, "file": name, "video": f"video/{name}", "bytes": made["film"]["bytes"],
             "drawn_as_now": True}]
        assert cell["seed"] == 6 and cell["seeds"] == [{"seed": 6, "moves": SWEEPS // 2 * N}] and cell["refused"] is None, (
            "a new film is offered on the longest run with no film yet")
        again = films.ask(repo, law=law, n=N, start="empty", seed=6, stages=10)
        assert again["asked"] and again["attempt"] != asked["attempt"]
        cell = {(o["start"], o["n"]): o for o in films.offers(repo, law)["offers"]}[("empty", N)]
        assert [m["seed"] for m in cell["made"]] == [SEED] and cell["making"] == [
            {"attempt": again["attempt"], "seed": 6, "status": films.SUBMITTED}]
        assert cell["seed"] is None and cell["seeds"] == [] and cell["refused"] == "every seed of this start at this size is visualized"

        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=replace(metadata_json,?,'gsd-film-2') WHERE auxiliary_attempt_id=?",
                          (F.CONTRACT, asked["attempt"]))
        cell = {(o["start"], o["n"]): o for o in films.offers(repo, law)["offers"]}[("empty", N)]
        assert cell["made"][0]["drawn_as_now"] is False and [s["seed"] for s in cell["seeds"]] == [SEED], "a film drawn as before can be made again"
        held = dict(repo.conn.execute("SELECT status,metadata_json FROM auxiliary_attempts WHERE auxiliary_attempt_id=?", (asked["attempt"],)).fetchone())
        assert films.ask(repo, law=law, n=N, start="empty", seed=SEED, stages=10)["asked"], "and asking its seed makes it again"
        repo.conn.execute("UPDATE auxiliary_attempts SET status=?,metadata_json=replace(?,'gsd-film-2',?) WHERE auxiliary_attempt_id=?",
                          (held["status"], held["metadata_json"], F.CONTRACT, asked["attempt"]))

        (tmp_path / "before.mp4").write_bytes(kept.read_bytes())
        artifact, _size = blobs.commit_file(tmp_path / "before.mp4")
        kept.unlink()
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=(jsonb_set(metadata_json::jsonb #- '{film,video}', '{film,artifact}', "
                          "to_jsonb(?::text)))::text WHERE auxiliary_attempt_id=?", (artifact, asked["attempt"]))
        assert films.row_of(repo, asked["attempt"])["film"].get("video") is None
        assert X._films_kept(repo, blobs, Log(tmp_path / "var", "executor-9-2"), films.video_of(tmp_path / "var")) == [f"video/{name}"], (
            "a film made before its folder kept films in video/ is put there when a slot starts")
        assert kept.is_file() and films.row_of(repo, asked["attempt"])["film"]["video"] == f"video/{name}"
        assert "artifact" not in films.row_of(repo, asked["attempt"])["film"] and not blobs.exists(artifact), "once in video/, its copy in the store goes"
        assert films.keep_every_film(repo, blobs, films.video_of(tmp_path / "var")) == [], "a film kept is not written again"

        long_name = f"{law}_N{N}_empty_seed{SEED}.mp4"
        kept.rename(kept.with_name(long_name))
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=(jsonb_set(metadata_json::jsonb, '{film,video}', to_jsonb(?::text)))::text "
                          "WHERE auxiliary_attempt_id=?", (f"video/{long_name}", asked["attempt"]))
        assert films.keep_every_film(repo, blobs, films.video_of(tmp_path / "var")) == [f"video/{name}"]
        assert [p.name for p in kept.parent.iterdir()] == [name], "a film kept under 1121's long name takes the short one, never both"

        unclassed = name.removeprefix("C0_")
        kept.rename(kept.with_name(unclassed))
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=(jsonb_set(metadata_json::jsonb, '{film,video}', to_jsonb(?::text)))::text "
                          "WHERE auxiliary_attempt_id=?", (f"video/{unclassed}", asked["attempt"]))
        assert films.keep_every_film(repo, blobs, films.video_of(tmp_path / "var")) == [f"video/{name}"]
        assert [p.name for p in kept.parent.iterdir()] == [name], "a film kept under its law's id alone takes its class in front, never both"

        renamed = kept.with_name(f"knot_d2.013_{name}")
        kept.rename(renamed)
        assert films.keep_every_film(repo, blobs, films.video_of(tmp_path / "var")) == [f"video/{renamed.name}"]
        assert [p.name for p in renamed.parent.iterdir()] == [renamed.name], "a film the operator renamed is there: no second copy is put beside it"
        assert T.is_shown(renamed), "and its thumbnail follows its new name when a slot starts"
        assert films.keep_every_film(repo, blobs, films.video_of(tmp_path / "var")) == []

        with monkeypatch.context() as broken:
            broken.setattr(T, "is_shown", lambda _film: False)
            broken.setattr(T, "keep", lambda *_a: (_ for _ in ()).throw(OSError("the disk is full")))
            films.keep_every_film(repo, blobs, films.video_of(tmp_path / "var"))
        assert films.row_of(repo, asked["attempt"])["film"]["thumbnail_error"] == "OSError: the disk is full" and renamed.is_file()
        films.keep_every_film(repo, blobs, films.video_of(tmp_path / "var"))
        assert "thumbnail_error" not in films.row_of(repo, asked["attempt"])["film"] and T.is_shown(renamed), "said while it lasts, then gone"
        assert films.keep_every_film(repo, blobs, films.video_of(tmp_path / "var")) == []

        cover = films.row_of(repo, asked["attempt"])["cover"]
        assert blobs.get_bytes(cover["artifact"])[:3] == b"\xff\xd8\xff" and F.has_cover(renamed)
        shown = {"video": tmp_path / "video", "blobs": blobs}
        assert films.served(repo, asked["attempt"], "cover", **shown) == (blobs.path_of(cover["artifact"]), "image/jpeg", name[:-4] + ".jpg")
        assert films.served(repo, asked["attempt"], "film", **shown) == (renamed, "video/mp4", name), "what the page plays is the file in video/"
        assert films.of_laws(repo, [law, "0" * 64]) == [{"attempt": asked["attempt"], "law": law, "start": "empty", "n": N, "seed": SEED, "cover": True,
                                                        "stands": made["end"]}]
        assert films.of_laws(repo, ["0" * 64]) == []
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=(metadata_json::jsonb - 'cover')::text WHERE auxiliary_attempt_id=?", (asked["attempt"],))
        F._ffmpeg("-i", renamed, "-map", "0:v:0", "-c", "copy", tmp_path / "bare.mp4")
        (tmp_path / "bare.mp4").replace(renamed)
        assert not F.has_cover(renamed)
        with open(blobs.staging_root / "films_kept.lock", "w") as other:
            fcntl.flock(other, fcntl.LOCK_EX)
            assert films.keep_every_film_once(repo, blobs, films.video_of(tmp_path / "var")) == [], "one slot at a time does it"
        assert films.keep_every_film_once(repo, blobs, films.video_of(tmp_path / "var")) == [f"video/{renamed.name}"]
        again = films.row_of(repo, asked["attempt"])
        assert F.has_cover(renamed) and again["cover"]["bytes"] > 0, "a film made before 1126 gets its cover when a slot starts"
        assert T.is_shown(renamed)

        renamed.unlink()
        with pytest.raises(FileNotFoundError, match="the film was deleted, and can be asked for again"):
            films.served(repo, asked["attempt"], "film", **shown)
        json_of = films.row_of(repo, asked["attempt"])["json"]["artifact"]
        assert films.removed(repo, tmp_path / "elsewhere", blobs) == [], "a folder that is not there says nothing of its films"
        assert films.removed(repo, tmp_path / "video", blobs) == [f"video/{renamed.name}"]
        gone = films.row_of(repo, asked["attempt"])
        assert gone["status"] == films.REMOVED and gone["film"] is gone["cover"] is gone["json"] is None and not blobs.exists(json_of)
        assert films.keep_every_film(repo, blobs, tmp_path / "video") == [] and list((tmp_path / "video").iterdir()) == [], "nothing puts it back"
        cell = {(o["start"], o["n"]): o for o in films.offers(repo, law)["offers"]}[("empty", N)]
        assert cell["made"] == [] and SEED in [seed["seed"] for seed in cell["seeds"]], "its cell offers the film again"
        assert films.ask(repo, law=law, n=N, start="empty", seed=SEED, stages=10)["asked"]
    finally:
        repo.close()


def test_a_seed_whose_run_has_not_settled_goes_on_first_and_is_drawn_from_that_run(isolated_postgres_schema):
    from graph_scale_dynamics.operations import films, focus, to_the_end
    from graph_scale_dynamics.scheduling import one_run, pressed
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        focus.step(repo, force=True)
        repo.conn.execute("UPDATE seed_chains SET chains_json=replace(chains_json::jsonb::text, '\"termination\": \"certified\"', '\"certified\":false,\"run_ended\":\"budget\"') WHERE job_id=?", (job,))
        assert films.unsettled(repo, law) == {("empty", N, SEED)}
        [seed] = {(o["start"], o["n"]): o for o in films.offers(repo, law)["offers"]}[("empty", N)]["each"]
        assert seed == {"seed": SEED, "status": None, "attempt": None, "file": None, "ended": False, "refused": None}
        asked = films.ask(repo, law=law, n=N, start="empty", seed=SEED, stages=10)
        assert asked["asked"] and asked[films.FIRST_ENDS] and films.row_of(repo, asked["attempt"])[films.FIRST_ENDS]
        [run] = [dict(row) for row in repo.conn.execute("SELECT * FROM jobs WHERE requested_by=?", (to_the_end.BY_PRESS,)).fetchall()]
        one_shot = json.loads(run["spec_json"])["execution"]["one_shot"]
        assert (run["n"], run["start"], run["seed"], run["status"]) == (N, "empty", SEED, "queued") and pressed.is_pressed(run) and one_shot["work_budget"] == one_run.NO_LIMIT
        assert to_the_end.finish(repo, law=law, n=N, start="empty", seed=SEED) == 0, "asked for once"
        assert not films.waiting(repo) and films.claim(repo, "executor-1-1") is None and films.due(repo) == [], "no worker waits on it, and no other work waits behind it"
        repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,execution_key,result_artifact,chains_json,created_utc) "
                          "SELECT 'its-end',campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,'k2','r-end',"
                          "replace(replace(chains_json,'\"certified\":false','\"certified\":true'),?,?),created_utc FROM seed_chains WHERE job_id=?",
                          (f'"moves": {SWEEPS * N}', f'"moves": {4 * SWEEPS * N}', job))
        assert films.due(repo) == [asked["attempt"]] and films.waiting(repo)
        ready = films.row_of(repo, asked["attempt"])
        row = json.loads(repo.conn.execute("SELECT metadata_json FROM auxiliary_attempts WHERE auxiliary_attempt_id=?", (asked["attempt"],)).fetchone()["metadata_json"])
        assert not ready[films.FIRST_ENDS] and row["job_id"] == "its-end" and row["record"]["moves"] == 4 * SWEEPS * N and row["record"]["certified"] is True
        assert films.due(repo) == [] and films.claim(repo, "executor-1-1")["auxiliary_attempt_id"] == asked["attempt"]
    finally:
        repo.close()


def test_one_press_visualizes_a_seed_of_every_start_that_has_one_left(isolated_postgres_schema):
    from graph_scale_dynamics.operations import films
    repo, campaign, law, job = _folder(isolated_postgres_schema.dsn)
    try:
        _another_seed(repo, campaign, law, 6, SWEEPS)
        films.ask(repo, law=law, n=N, start="empty", seed=SEED, stages=10)
        assert films.of_every_start(repo, law, N)["asked"] == ["empty", "given"], "a start with one seed visualized still has another"
        assert sorted((film["start"], film["seed"]) for film in films.films_of(repo, law)) == [("empty", SEED), ("empty", 6), ("given", SEED)]
        with pytest.raises(ValueError, match="every seed of this law"):
            films.of_every_start(repo, law, N)
    finally:
        repo.close()


def _pressed(repo, campaign, law, job, n, seed=40):
    from graph_scale_dynamics.scheduling import pressed
    repo.insert_job(job_id=job, campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=n, seed=seed,
                    spec={"execution": {"one_shot": {"run_length_floor_from": N}}}, priority=0, requested_by=pressed.BY, start="given")
    repo.conn.execute("UPDATE jobs SET created_utc='2026-12-21T10:24:12Z' WHERE job_id=?", (job,))


def test_a_film_gives_way_only_to_a_seed_that_can_run_now_and_once_until_one_has_started(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.operations import films
    repo, campaign, law, _job = _folder(isolated_postgres_schema.dsn)
    try:
        attempt, blobs = films.ask(repo, law=law, n=N, start="empty", stages=10)["attempt"], BlobStore(tmp_path / "blobs")
        monkeypatch.setattr(films, "slots", lambda _repo: 1)
        _pressed(repo, campaign, law, "small", N)
        _pressed(repo, campaign, law, "large", 256)
        repo.conn.execute("UPDATE jobs SET status='leased' WHERE job_id='small'")
        row = films.claim(repo, "executor-1-1")
        assert not films.gives_way(repo, attempt), "the larger seed waits for its own smaller size: 199's videos went round for hours for sixteen such seeds"
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id='small'")
        assert films.gives_way(repo, attempt), "now a worker can take it"
        assert films.make(repo, blobs, "executor-1-1", row) == {"status": films.SUBMITTED, "given_back": True}
        assert films.row_of(repo, attempt)["gave_way"]["times"] == 1
        row = films.claim(repo, "executor-1-1")
        assert row is not None and not films.gives_way(repo, attempt), "nothing took its place, so it does not give it again"
        repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,started_utc) VALUES('a-small','small',1,'2099-01-01T00:00:00Z')")
        assert films.gives_way(repo, attempt), "a seed pressed for has started since: the next may have the place too"
        repo.conn.execute("DELETE FROM attempts WHERE attempt_id='a-small'")
        made = films.make(repo, blobs, "executor-1-1", row)
        assert made["status"] == films.DONE, "with the seed still waiting it is made"
        assert not list((tmp_path / "blobs").rglob("*.npz")), "what it kept of its half-made run is gone"
    finally:
        repo.close()


def test_a_film_on_its_way_is_cancelled_whether_it_waits_or_is_being_made_and_can_be_asked_again(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.operations import films, focus
    repo, _campaign, law, _job = _folder(isolated_postgres_schema.dsn)
    try:
        blobs = BlobStore(tmp_path / "blobs")
        first, second = (films.ask(repo, law=law, n=N, start=start, stages=10)["attempt"] for start in ("empty", "given"))
        said = focus.act(repo, {"do": "film", "cancel": second})
        assert said["cancelled"] == 1 and films.row_of(repo, second)["status"] == films.CANCELLED
        with pytest.raises(ValueError, match="no such video is on its way"):
            films.pressed(repo, {"cancel": second})
        row = films.claim(repo, "executor-1-1")
        assert row["auxiliary_attempt_id"] == first
        monkeypatch.setattr(films, "TOLD_EVERY_SECONDS", 0.0)
        beats = []

        def heartbeat(said):
            beats.append(said)
            if len(beats) == 3:
                assert films.pressed(repo, {"cancel": True, "law": law, "n": N})["cancelled"] == 1
        assert films.make(repo, blobs, "executor-1-1", row, heartbeat=heartbeat) == {"status": films.CANCELLED}
        assert len(beats) == 3 and films.row_of(repo, first)["status"] == films.CANCELLED, "it ends at its next word"
        assert not [path for path in (tmp_path / "blobs").rglob("*") if path.suffix in (".mp4", ".npz", ".jpg")]
        assert films.claim(repo, "executor-1-1") is None
        assert films.ask(repo, law=law, n=N, start="empty", stages=10)["asked"], "it can be asked for again"
    finally:
        repo.close()


def test_a_film_whose_program_dies_three_times_at_one_place_is_failed_and_not_begun_for_ever(isolated_postgres_schema):
    from graph_scale_dynamics.operations import films
    repo, _campaign, law, _job = _folder(isolated_postgres_schema.dsn)
    try:
        attempt = films.ask(repo, law=law, n=N, start="empty", stages=10)["attempt"]
        for done in (5, 9, 9, 9):
            assert films.claim(repo, "executor-1-1") is not None
            films.tell(repo, attempt, "executor-1-1", "replay", done, 60)
            films.recover(repo, alive=lambda _pid: False)
        row = films.row_of(repo, attempt)
        assert row["status"] == films.FAILED and "3 times without a word at the same place, replay" in row["error"], "the first death was earlier in its run: it had got further since"
        assert films.claim(repo, "executor-1-1") is None
    finally:
        repo.close()


def test_the_even_laws_of_the_dex_get_a_film_from_every_start_by_themselves_and_no_other_law_does(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.operations import dex, films, own_films as O, push_ladder
    repo, campaign, law, _job = _folder(isolated_postgres_schema.dsn)
    try:
        repo.conn.execute("DELETE FROM seed_chains")

        def ran(start, seed, *, links=4, edges=None, moved=100, certified=True, n=N):
            chain = {"start": start, "init": "empty" if start == "empty" else "family_x", "certified": certified, "accepted_moves": moved, "seconds": 0.2,
                     "final": {"edge_count": links * n // 2 if edges is None else edges, "peak_edge_count": 200, "max_degree": links}, "parts": {"moves": SWEEPS * n}}
            repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,execution_key,result_artifact,chains_json,created_utc) "
                              "VALUES(?,?,?,?,?,?,0,1,'k',?,?,'2026-12-24T01:00:00Z')", (f"{law[:6]}-{start}-{seed}-{n}", campaign, law, n, seed, start, f"r-{start}-{seed}-{n}", json.dumps([chain], separators=(",", ":"))))
        monkeypatch.setattr(O, "in_one_piece", lambda _repo, _blobs, job, start: "torn" not in job)
        monkeypatch.setattr(O, "_SEEN", {})
        monkeypatch.setattr(push_ladder, "workers", lambda _repo: 16)
        tick = iter(range(0, 100_000, 100))
        go = lambda: O.tick(repo, None, clock=lambda: next(tick))  # noqa: E731
        ran("square", 0, moved=0)
        assert go() == {"asked": 0, "laws": 0, "even": 0}, "one start that never moved says nothing"
        ran("fcc", 0)
        ran("empty", 0, edges=140, links=7)
        ran("cubic", 0, certified=False)
        assert go()["asked"] == 0 and O.document(repo)["laws"] == [], "even from two starts, but not a law of the dex"
        repo.set_flag(dex.FLAG, json.dumps({"laws": [law[:dex.KEPT_ID]], "members": []}))
        assert go()["asked"] == 0, "a law of the dex's archive is not one of the dex"
        repo.set_flag(dex.FLAG, json.dumps({"laws": [law[:dex.KEPT_ID]], "members": [law[:dex.KEPT_ID]]}))
        assert go() == {"asked": 3, "laws": 1, "even": 1}
        [found] = O.reading(repo)["laws"]
        assert (found["links"], found["starts"], found["settled"], found["on_the_way"], found["videos"]) == (4, ["fcc", "square"], ["empty", "fcc", "square"], 3, 0), "the start that ended otherwise is drawn too"
        assert all(film[films.OWN] for film in films.films_of(repo)) and go()["asked"] == 0
        ran("cubic", 1)
        assert go()["asked"] == 1, "a start that settles later gets its own then"
        assert O.at_once(repo) == 2 and not films.waiting(repo), "they hold no other work back"
        big = lambda _repo: (10 ** 12, False)  # noqa: E731
        taken = [films.claim(repo, f"executor-{slot}-1", alive=lambda _pid: True, free=big) for slot in range(3)]
        assert [row is not None for row in taken] == [True, True, False], "one worker in eight at most"
        waits = next(film for film in films.films_of(repo) if film["status"] == films.SUBMITTED)
        assert films.ask(repo, law=law, n=N, start=waits["start"], seed=waits["seed"])["asked"] and films.waiting(repo), "pressed for, it goes with the others asked for"
        assert films.claim(repo, "executor-3-1", alive=lambda _pid: True, free=big)["auxiliary_attempt_id"] == waits["attempt"]
        ran("tesseract", 0)
        assert go()["asked"] == 1
        repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=jsonb_set(metadata_json::jsonb,'{price,replay_seconds}','100')::text WHERE status=?", (films.SUBMITTED,))
        assert films.shorter_waits(repo, {"replay_seconds": 300.0}) and not films.shorter_waits(repo, {"replay_seconds": 299.0}), "a long one makes way for one a third as long"
        off = O.press(repo, 0.0)
        assert off["let_go"] == 2 and off["at_once"] == 0 and go()["asked"] == 0
        with pytest.raises(ValueError, match="from 0 to 1"):
            O.press(repo, 2)
    finally:
        repo.close()
