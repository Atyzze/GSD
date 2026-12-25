from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
SPEC = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 5.0, "kind": "equilibrium", "locality": 0.8, "sweeps": 30, "zero_temperature": True,
                     "move_mix": {"add": 0.1, "delete": 0.1, "swap": 0.8}},
        "terms": [{"coeff": {"c0": 0.35, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}
SWEEPS = 60


@pytest.fixture
def folder(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.services.api import focus_route
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    campaign = sorted((str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
    law, other = (study_map._insert(repo, campaign, dict(json.loads(json.dumps(SPEC)), terms=[
        {"coeff": {"c0": c0, "scale": "one"}, "op": "degree_cube_sum", "params": {}}])) for c0 in (0.35, 0.36))
    repo.conn.execute("DELETE FROM jobs")
    video = tmp_path / "video"
    video.mkdir()
    monkeypatch.setattr(focus_route, "folder_root", lambda: tmp_path)
    yield repo, campaign, law, other, video
    repo.close()


def _ran(repo, campaign, law, start, seed, *, n=64, certified=True, job=None, moves=None, **final):
    chain = {"start": start, "init": "empty" if start == "empty" else "family_x", "certified": certified, "accepted_moves": 90, "seconds": 0.2,
             "final": {"edge_count": 50, "peak_edge_count": 52, "max_degree": 5, **final}, "parts": {"moves": SWEEPS * n if moves is None else moves}}
    repo.conn.execute("INSERT INTO seed_chains(job_id,campaign_id,candidate_id,n,seed,start,replicate,sweeps_multiplier,execution_key,result_artifact,chains_json,created_utc) "
                      "VALUES(?,?,?,?,?,?,0,1,'k',?,?,'2026-12-24T01:00:00Z')", (job or f"{law[:6]}-{start}-{seed}-{n}", campaign, law, n, seed, start, f"r-{law[:6]}-{start}-{seed}-{n}", json.dumps([chain], separators=(",", ":"))))


def _named(law, tail, front="C0_"):
    from graph_scale_dynamics.operations import law_code
    return f"{front}{law_code.short(law)}_{tail}.mp4"


def _way(repo, law):
    from graph_scale_dynamics.operations import films
    return {(film["n"], film["start"], film["seed"]): film["status"] for film in films.films_of(repo, law)}


class _Answer:
    sent = download = json = None
    headers: dict = {}

    def _send_file(self, path, content_type, code=200, *, download=None):
        self.sent, self.download = (Path(path), content_type), download

    def _json(self, payload, code=200):
        self.json = (payload, code)


def test_every_video_of_a_law_in_the_folder_is_listed_by_its_file_whoever_made_it(folder):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.services.api import focus_route
    repo, _campaign, law, other, video = folder
    mine = {_named(law, "N64_empty_seed20"): (64, "empty", 20, None), _named(law, "N64_random_seed3", "knot_C7_"): (64, "given", 3, None), _named(law, "N64_4D_seed0", ""): (64, "tesseract", 0, None),
            _named(law, "N256_empty_seed20_sweep91750400"): (256, "empty", 20, 91750400)}
    for name in (*mine, _named(other, "N64_empty_seed20"), "holiday.mp4", f".{_named(law, 'N64_empty_seed21')}.12.part", f".{_named(law, 'N64_empty_seed22')}", _named(law, "N64_empty_seed23").replace(".mp4", ".jpg")):
        (video / name).write_bytes(b"\x00\x00\x00\x18ftypisom" + name.encode())
    found = focus_route.with_its_videos({"stamp": "s", "films": films.offers(repo, law)}, law)["films"]
    assert {one["file"]: (one["n"], one["start"], one["seed"], one["sweep"]) for one in found["kept"]} == mine, "no row in the database is needed, and nothing else in the folder is the law's"
    renamed = _named(law, "N64_random_seed3", "knot_C7_")
    answer = _Answer()
    focus_route.film(answer, repo, {"law": [law], "file": [renamed]})
    assert answer.sent == (video / renamed, "video/mp4") and answer.download == renamed[len("knot_"):], "played and downloaded from the file itself"
    for asked in ("../var/secret.mp4", "holiday.mp4", _named(other, "N64_empty_seed20"), str(video / renamed), _named(law, "N64_empty_seed99")):
        answer = _Answer()
        focus_route.film(answer, repo, {"law": [law], "file": [asked]})
        assert answer.sent is None and answer.json[1] == 404, f"only a file the list names is sent: {asked}"


def test_the_page_is_read_again_when_a_video_comes_or_goes_in_the_folder(folder):
    from graph_scale_dynamics.services.api import focus_route
    repo, campaign, law, other, video = folder
    now = lambda: focus_route.law_as_it_stands(repo, {"law": [law]})["stamp"]  # noqa: E731
    first = now()
    assert focus_route.law(repo, {"law": [law], "campaign": [campaign]})["stamp"] == first, "the page and what follows it speak of one stamp"
    (video / _named(other, "N64_empty_seed1")).write_bytes(b"x")
    assert now() == first
    (video / _named(law, "N64_empty_seed1")).write_bytes(b"x")
    second = now()
    assert second != first and [one["seed"] for one in focus_route.law(repo, {"law": [law], "campaign": [campaign]})["films"]["kept"]] == [1]
    (video / _named(law, "N64_empty_seed1")).unlink()
    assert now() == first


def test_one_press_asks_for_every_seed_that_has_none_and_a_second_for_nothing(folder):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.services.api import focus_route
    repo, campaign, law, _other, video = folder
    for start, seed in (("empty", 1), ("empty", 2), ("empty", 3), ("given", 1), ("fcc", 7)):
        _ran(repo, campaign, law, start, seed)
    _ran(repo, campaign, law, "empty", 1, n=256)
    _ran(repo, campaign, law, "bcc", 1, moves=61)
    held = {_named(law, "N64_empty_seed1"): b"copied here from another folder", _named(law, "N64_random_seed1"): b"drawn as before", _named(law, "N64_empty_seed2_sweep30"): b"only so far"}
    for name, content in held.items():
        (video / name).write_bytes(content)
    old = films.ask(repo, law=law, n=64, start="given", seed=1)["attempt"]
    repo.conn.execute("UPDATE auxiliary_attempts SET status='done', metadata_json=(metadata_json::jsonb || ?::jsonb)::text WHERE auxiliary_attempt_id=?",
                      (json.dumps({"film": {"video": f"video/{_named(law, 'N64_random_seed1')}", "drawn_as": "gsd-film-2"}}), old))
    lost = films.ask(repo, law=law, n=64, start="fcc", seed=7)["attempt"]
    repo.conn.execute("UPDATE auxiliary_attempts SET status='refused', metadata_json=(metadata_json::jsonb || '{\"error\": \"not its record\"}'::jsonb)::text WHERE auxiliary_attempt_id=?", (lost,))
    press = lambda **more: focus_route.act(repo, {"do": "film", "law": law, "every_seed": True, **more})  # noqa: E731

    large = press(n=256)
    assert large["asked"] == 1 and large["said"] == "1 video asked for at N=256"
    done = press()
    assert done["asked"] == 2 and done["said"] == "2 videos asked for" and done["refused"] == []
    want = {(256, "empty", 1): films.SUBMITTED, (64, "empty", 2): films.SUBMITTED, (64, "empty", 3): films.SUBMITTED, (64, "given", 1): films.DONE, (64, "fcc", 7): films.REFUSED}
    assert _way(repo, law) == want, "a file counts whoever made it and however it was drawn; one that failed is pressed for by itself; one made so far is not the whole"
    twice = press()
    assert twice["asked"] == 0 and twice["said"] == "every seed has its video or one on its way: nothing is asked for" and _way(repo, law) == want
    assert {path.name: path.read_bytes() for path in video.iterdir()} == held, "nothing is deleted or written over"
    seeds = {(seed["n"], seed["start"], seed["seed"]): seed for seed in focus_route.with_its_videos({"stamp": "", "films": films.offers(repo, law)}, law)["films"]["seeds"]}
    assert "not whole sweeps" in seeds[(64, "bcc", 1)]["refused"] and seeds[(64, "fcc", 7)]["failed"] == "not its record"

    assert focus_route.act(repo, {"do": "film", "law": law, "cancel": True})["cancelled"] == 3, "and all that wait are let go at once"
    assert press()["asked"] == 3
    (video / _named(law, "N64_random_seed1")).unlink()
    assert press()["asked"] == 1 and _way(repo, law)[(64, "given", 1)] == films.SUBMITTED, "one deleted from the folder can be asked for again, without waiting for anything to notice"
    with pytest.raises(ValueError, match="no run of this law"):
        focus_route.act(repo, {"do": "film", "law": _other, "every_seed": True})


def test_one_for_each_start_asks_for_one_settled_seed_where_a_start_has_none_and_only_once(folder):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.services.api import focus_route
    repo, campaign, law, _other, video = folder
    for start, seed in (("empty", 1), ("empty", 2), ("given", 4), ("given", 3), ("fcc", 7), ("fcc", 8)):
        _ran(repo, campaign, law, start, seed)
    _ran(repo, campaign, law, "empty", 1, n=256)
    for number, (start, seed) in enumerate((("given", 1), ("square", 5))):
        repo.insert_job(job_id=f"goes-on-{number}", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=64, seed=seed, spec={}, priority=0, start=start)
        repo.conn.execute("UPDATE jobs SET status='leased', lease_generation=1 WHERE job_id=?", (f"goes-on-{number}",))
    (video / _named(law, "N64_fcc_seed8")).write_bytes(b"x")
    press = lambda **more: focus_route.act(repo, {"do": "film", "law": law, "every_seed": True, "each": True, **more})  # noqa: E731
    first = press(n=64)
    asked = {cell for cell, status in _way(repo, law).items() if status == films.SUBMITTED}
    assert first["asked"] == 3 and asked == {(64, "empty", 1), (64, "given", 3), (64, "square", 5)}, "a settled seed before one that runs, the first of them; fcc has a video already; the other size is left alone"
    again = press(n=64)
    assert again["asked"] == 0 and again["said"] == "every start at N=64 has a video or one on its way: nothing is asked for"
    assert focus_route.act(repo, {"do": "film", "law": law, "cancel": True, "n": 64})["cancelled"] == 3 and press()["asked"] == 4, "without a size, one for each start of each size"


def test_two_presses_at_once_leave_a_video_that_is_being_made_alone(folder, monkeypatch):
    from graph_scale_dynamics.operations import films
    repo, campaign, law, _other, _video = folder
    _ran(repo, campaign, law, "empty", 1)
    attempt = films.ask(repo, law=law, n=64, start="empty", seed=1)["attempt"]
    assert films.claim(repo, "executor-1-1")["auxiliary_attempt_id"] == attempt
    monkeypatch.setattr(films, "row_of", lambda _repo, _attempt: None)
    late = films.ask(repo, law=law, n=64, start="empty", seed=1)
    monkeypatch.undo()
    assert late["asked"] is False and films.row_of(repo, attempt)["status"] == films.RUNNING and films.row_of(repo, attempt)["worker"] == "executor-1-1"


def test_a_seed_whose_first_run_still_goes_on_is_listed_and_its_video_waits_for_that_run(folder, monkeypatch):
    from graph_scale_dynamics.operations import films, to_the_end
    from graph_scale_dynamics.services.api import focus_route
    repo, campaign, law, _other, _video = folder
    asked_on = []
    monkeypatch.setattr(to_the_end, "finish", lambda _repo, **run: asked_on.append(run) or 1)
    for seed, (status, taken) in enumerate((("leased", 1), ("queued", 2), ("queued", 0), ("leased", 1))):
        repo.insert_job(job_id=f"run-{seed}", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=64, seed=seed, spec={}, priority=0, start="empty")
        repo.conn.execute("UPDATE jobs SET status=?, lease_generation=? WHERE job_id=?", (status, taken, f"run-{seed}"))
    seeds = {seed["seed"]: seed for seed in films.offers(repo, law)["seeds"]}
    assert set(seeds) == {0, 1, 3} and all(seed["job"] and not seed["settled"] for seed in seeds.values()), "one a worker has had and gave up goes on; one never begun is no run yet"
    assert focus_route.act(repo, {"do": "film", "law": law, "every_seed": True})["asked"] == 3 and asked_on == [], "the run that goes on is left alone"
    assert focus_route.act(repo, {"do": "film", "law": law, "every_seed": True})["asked"] == 0
    assert films.due(repo) == [] and not films.waiting(repo), "no worker waits on them"
    monkeypatch.setattr(films, "expected", lambda *_told: {"total": 60.0})
    said = {film["seed"]: film["waits"] for film in films.timed(repo, films.films_of(repo, law))}
    assert all(said[seed]["left_seconds"] is None and said[seed]["said"] == films.UNSETTLED_YET for seed in (0, 1, 3)), "nobody knows when a run settles, so no time is said"
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id IN ('run-0','run-3')")
    assert films.due(repo) == [], "its record is not in yet"
    _ran(repo, campaign, law, "empty", 0, job="run-0")
    _ran(repo, campaign, law, "empty", 3, job="run-3", certified=False)
    repo.conn.execute("UPDATE jobs SET status='cancelled' WHERE job_id='run-1'")
    way = {film["seed"]: film for film in films.films_of(repo, law)}
    assert films.due(repo) == [way[0]["attempt"]], "the run settled: its video can be made"
    held = films.row_of(repo, way[0]["attempt"])
    assert held["price"]["replay_seconds"] > 0 and not held[films.FIRST_ENDS]
    said = {film["seed"]: film["waits"] for film in films.timed(repo, [film for film in films.films_of(repo, law) if film["status"] == films.SUBMITTED])}
    assert said[0]["left_seconds"] == 60.0 and said[3]["left_seconds"] is None, "a video whose run goes on holds up no other's time"
    gone = films.row_of(repo, way[1]["attempt"])
    assert gone["status"] == films.REFUSED and gone["error"] == films.ENDED_EARLY, "a run ended by hand leaves no video waiting for ever"
    assert asked_on == [{"n": 64, "start": "empty", "seed": 3, "law": law}] and films.row_of(repo, way[3]["attempt"])["status"] == films.SUBMITTED, "one that was stopped before it had settled goes on"
    assert films.due(repo) == [] and len(asked_on) == 1, "and is asked to once"


def test_a_size_that_does_not_fit_is_refused_before_its_run_has_ended(folder, monkeypatch):
    from graph_scale_dynamics.operations import films
    repo, campaign, law, _other, _video = folder
    monkeypatch.setattr(films, "room_bytes", lambda _repo: 40 * 1024 ** 2)
    repo.insert_job(job_id="large", campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=4096, seed=1, spec={}, priority=0, start="empty")
    repo.conn.execute("UPDATE jobs SET status='leased', lease_generation=1")
    [seed] = films.offers(repo, law)["seeds"]
    assert "needs 0.6 GiB" in seed["refused"] and films.ask(repo, law=law, n=4096, start="empty", seed=1)["refused"] == seed["refused"]
    assert films.of_every_seed(repo, law)["asked"] == 0 and films.films_of(repo, law) == []


def test_a_video_whose_worker_was_killed_is_taken_up_by_the_next_free_one_though_nothing_else_waits(folder):
    from graph_scale_dynamics.operations import films
    repo, campaign, law, _other, _video = folder
    _ran(repo, campaign, law, "empty", 1)
    attempt = films.ask(repo, law=law, n=64, start="empty", seed=1)["attempt"]
    big = lambda _repo: (10 ** 12, False)  # noqa: E731
    assert films.claim(repo, "executor-1-1", free=big)["auxiliary_attempt_id"] == attempt and not films.waiting(repo)
    assert films.claim(repo, "executor-2-1", alive=lambda _pid: True, free=big) is None, "it is being made"
    again = films.claim(repo, "executor-2-1", alive=lambda _pid: False, free=big)
    assert again is not None and again["auxiliary_attempt_id"] == attempt and again["worker"] == "executor-2-1"
