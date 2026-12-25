from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
SPEC = {"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}},
                                                     {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                                                     {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
        "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}
N, SEED, JOB = 32, 5, "run-under-way"


@pytest.fixture
def folder(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.operations import study_map
    from graph_scale_dynamics.services.api import focus_route, readings_route
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "177"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    campaign = sorted((str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
    law = study_map._insert(repo, campaign, json.loads(json.dumps(SPEC)))
    repo.conn.execute("DELETE FROM jobs")
    repo.insert_job(job_id=JOB, campaign_id=campaign, candidate_id=law, kind="simulate", stage="base", n=N, seed=SEED, spec={"execution": {"one_shot": {}}}, priority=0, start="empty")
    repo.conn.execute("UPDATE jobs SET status='leased', lease_generation=1 WHERE job_id=?", (JOB,))
    blobs = BlobStore(tmp_path / "var" / "blobs")
    monkeypatch.setattr(focus_route, "folder_root", lambda: tmp_path)
    monkeypatch.setattr(readings_route, "BLOBS_ROOT", tmp_path / "var" / "blobs")
    yield SimpleNamespace(repo=repo, campaign=campaign, law=law, blobs=blobs, root=tmp_path / "var" / "blobs", video=tmp_path / "video")
    repo.close()




def _saved(folder, moves, *, resume=None):
    from graph_scale_dynamics.artifact_store.resume_state import resume_path, save_resume_state
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.engine import engine as E
    from graph_scale_dynamics.research import film as F
    from graph_scale_dynamics.scaleflow.one_shot import RESUME_CONTRACT
    before = 250 * 2 ** max(0, (moves // N // 250).bit_length() - 1)
    chunk = E.run_simulation(dsl.normalize(json.loads(json.dumps(SPEC))), N, SEED, target_sweeps=before, only="empty")
    stopped = E.run_simulation(dsl.normalize(json.loads(json.dumps(SPEC))), N, SEED, target_sweeps=2 * before, resume_checkpoint=chunk["sampling_checkpoint"], only="empty",
                               chain_runner=F.Until(E.run_chain, moves))
    state = {"contract": RESUME_CONTRACT, "checkpoint": stopped["sampling_checkpoint"], "multiplier": 2 * before // 250, "consecutive": 0, "seconds_spent": 31.5, "attempts": 1, "in_chunk": True, "cap": 1 << 20,
             "history": [{"multiplier": before // 250, "cumulative_sweeps": before, "passed": False, "wall_seconds_so_far": 20.0, "failures": [{"code": "STILL_CHANGING", "detail": "the chain from empty: its energy went by -9.1 over the last doubling, 4.2 of its own errors"}],
                          "certificate": {"settled": {"empty": {"settled": False, "how": None, "moving": ["its energy went by -9.1 over the last doubling, 4.2 of its own errors"]}}}}]}
    path = resume_path(folder.blobs.volatile_root, JOB)
    save_resume_state(path, state, execution_spec_hash="h")
    [chain] = stopped["sampling_checkpoint"]["chains"]
    return path, {(min(u, v), max(u, v)) for u, v in chain["edge_list"]}, float(chain["energy"])


def _read(folder):
    from graph_scale_dynamics.operations import run_window
    return run_window.reading(folder.repo, JOB, blob_root=folder.root, video=folder.video)


def _make(folder, monkeypatch, seen):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.research import film as F
    layouts = F.layouts
    monkeypatch.setattr(F, "layouts", lambda stages, n, **more: seen.append(stages) or layouts(stages, n, **more))
    folder.repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=(metadata_json::jsonb || '{\"stages\": 8}'::jsonb)::text WHERE status='submitted'")
    return films.one_if_asked(folder.repo, folder.blobs, "executor-1-1", video=folder.video)


def test_before_anything_is_saved_the_page_says_so_and_offers_no_video(folder):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.services.api import focus_route
    found = _read(folder)
    assert (found["state"], found["saved"], found["graph"], found["curves"]) == ("running", None, None, None) and found["not_saved"] == films.NOT_SAVED and "20 seconds" in films.NOT_SAVED
    with pytest.raises(ValueError, match="nothing of this run is saved yet"):
        focus_route.act(folder.repo, {"do": "film", "so_far": JOB})
    with pytest.raises(ValueError, match="no run 'another' in this folder"):
        focus_route.act(folder.repo, {"do": "film", "so_far": "another"})


def test_the_page_tells_a_run_as_it_was_last_saved(folder):
    moves = N * 1300 + 11
    _path, edges, energy = _saved(folder, moves)
    found = _read(folder)
    saved = found["saved"]
    assert (saved["moves"], saved["sweeps"], saved["energy"], saved["edges"]) == (moves, 1300, energy, len(edges)) and saved["h"] == energy / N
    assert found["lowest"] == -4.0 and saved["above"] == pytest.approx(energy / N + 4.0) and saved["above"] > 0
    assert {tuple(sorted(edge)) for edge in found["graph"]["edges"]} == edges and (found["graph"]["sweeps"], found["graph"]["energy"]) == (moves / N, energy / N) and found["in_motion"] is True and "place" not in found["graph"]
    assert found["graph"]["sheets"]["whole"] is False and found["graph"]["sheets"]["said"].startswith("no closed sheet yet")
    curves = found["curves"]
    assert curves["sweeps"] == sorted(curves["sweeps"]) and curves["sweeps"][-1] == pytest.approx(moves / N, abs=1e-3) and curves["h"][-1] == pytest.approx(energy / N, abs=1e-6) and curves["mean_degree"][-1] == pytest.approx(saved["mean_degree"], abs=1e-5) and len({len(line) for line in curves.values()}) == 1
    assert found["decisions"]["rows"] == [{"sweeps": 1000, "seconds": 20.0, "settled": False, "running": 0, "why": "its energy fell by 0.28 a node over the last doubling"}]
    coming = found["decisions"]["next"]
    assert (coming["sweeps"], coming["then"], coming["running"]) == (2000, 4000, 0) and coming["left_seconds"] == pytest.approx((2000 - moves / N) / ((moves / N - 1000) / 11.5), abs=0.1)
    assert [(row["engine"], row["name"], row["from"]) for row in found["engines"]["rows"]] == [("study", "rust", 0)] and found["engines"]["recorded"] is False, "a folder that has noted no other engine ran on Rust's"
    assert not any("will" in str(value) for value in (found["decisions"], found["saved"])), "nothing is claimed of the end"


def test_a_video_so_far_ends_on_the_saved_graph_link_for_link_and_leaves_the_run_alone(folder, monkeypatch):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.research import film as F
    from graph_scale_dynamics.services.api import focus_route
    moves = N * 1300 + 11
    path, edges, _energy = _saved(folder, moves)
    before, job = path.read_bytes(), dict(folder.repo.conn.execute("SELECT * FROM jobs WHERE job_id=?", (JOB,)).fetchone())
    asked = focus_route.act(folder.repo, {"do": "film", "so_far": JOB})
    assert asked["asked"] and asked["sweep"] == 1300 and asked["said"] == "a video of the run as far as sweep 1,300 is asked for; the run goes on"
    assert focus_route.act(folder.repo, {"do": "film", "so_far": JOB})["asked"] is False, "the run has saved nothing since"
    assert films.films_of(folder.repo, folder.law) == [] and len(films.films_of(folder.repo, folder.law, so_far=True)) == 1, "it is not the seed's video"
    assert films.of_every_seed(folder.repo, folder.law, video=folder.video)["asked"] == 1, "the whole one can be asked for beside it"
    seen: list = []
    made = _make(folder, monkeypatch, seen)
    assert made["status"] == films.DONE, made
    [stages] = seen
    last = [stage for stage in stages if "rest" not in stage][-1]
    assert {tuple(sorted(edge)) for edge in last["edges"].tolist()} == edges and last["sweeps"] == moves / N, "link for link, at the very move"
    row = next(film for film in films.films_of(folder.repo, folder.law, so_far=True) if film["sweep"] == 1300)
    [file] = [one.name for one in folder.video.iterdir()]
    assert file.endswith(f"_N{N}_empty_seed{SEED}_sweep1300.mp4") and row["film"]["file"] == file
    assert row["ends"] == F.SO_FAR and "not known" in row["end_said"], "it says nothing of whether the run settles"
    assert path.read_bytes() == before and dict(folder.repo.conn.execute("SELECT * FROM jobs WHERE job_id=?", (JOB,)).fetchone()) == job, "the run is as it was"
    [kept] = _read(folder)["videos"]["kept"]
    assert (kept["file"], kept["sweep"], kept["attempt"]) == (file, 1300, asked["attempt"])

    _saved(folder, N * 2100)
    later = focus_route.act(folder.repo, {"do": "film", "so_far": JOB})
    assert later["asked"] and later["sweep"] == 2100
    assert _make(folder, monkeypatch, seen)["status"] == films.DONE and len(list(folder.video.iterdir())) == 2, "a later one stands beside it, also at a whole sweep"
    assert {one["sweep"] for one in _read(folder)["videos"]["kept"]} == {1300, 2100}
    films.keep_every_film(folder.repo, folder.blobs, folder.video)
    assert {one["sweep"] for one in _read(folder)["videos"]["kept"]} == {1300, 2100}, "and neither is filed again under the other's name"


def test_a_video_whose_run_made_again_ends_on_another_graph_is_refused(folder, monkeypatch):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.services.api import focus_route
    _saved(folder, N * 1300 + 11)
    focus_route.act(folder.repo, {"do": "film", "so_far": JOB})
    folder.repo.conn.execute("UPDATE auxiliary_attempts SET metadata_json=jsonb_set(metadata_json::jsonb, '{so_far,moves}', ?::jsonb)::text", (str(N * 1300 + 400),))
    made = _make(folder, monkeypatch, [])
    assert made["status"] == films.REFUSED and "link for link" in made["error"] and not folder.video.exists()


def test_the_page_of_a_run_has_the_one_press_that_fits_what_it_is_doing(folder):
    from graph_scale_dynamics.operations import held_runs
    from graph_scale_dynamics.services.api import focus_route
    now = lambda: (lambda read: (read["state"], read["line"]["press"], read["line"]["first"]))(_read(folder))  # noqa: E731
    press = lambda word: focus_route.act(folder.repo, {"do": "run", "job": JOB, "press": word})["run"]  # noqa: E731
    status = lambda word: folder.repo.conn.execute("UPDATE jobs SET status=?, lease_owner=NULL WHERE job_id=?", (word, JOB))  # noqa: E731
    assert now() == ("running", "stop", False)
    said = press("stop")
    assert said["changed"] and "is stopped: it saves where it stands" in said["said"] and now() == ("saving", "start", False)
    status("queued")
    assert now() == ("paused", "start", False) and not press("stop")["changed"]
    assert press("start")["changed"] and now() == ("waiting", "to_the_front", False), "started, it waits for its turn like any other"
    said = press("to_the_front")
    assert said["changed"] and "first in line" in said["said"] and now() == ("waiting", None, True)
    assert press("stop")["changed"] and now() == ("paused", "start", False)
    held_runs.end(folder.repo, JOB)
    assert now() == ("ended", "start", False) and press("start")["changed"] and now()[0] == "waiting"
    for word in ("pause", "end", "go_on", None):
        with pytest.raises(ValueError, match="a run is told to stop, start, to_the_front, not"):
            press(word)
    status("done")
    assert now() == ("over", None, False)


def test_the_page_is_given_the_way_the_saved_graph_came(folder):
    import base64
    import time

    from graph_scale_dynamics.operations import run_window
    from graph_scale_dynamics.research import motion as M
    way = lambda **more: run_window.way_of(folder.repo, JOB, var=folder.root.parent, blob_root=folder.root, **more)  # noqa: E731
    assert way() == {"contract": "gsd-run-motion-1", "state": None, "count": 0}, "nothing is saved yet, so there is nothing to show"
    moves = N * 1300 + 11
    path, edges, _energy = _saved(folder, moves)
    before = path.read_bytes()
    found, ends = way(), time.monotonic() + 120
    while found["state"] == "making" and time.monotonic() < ends:
        time.sleep(0.5)
        found = way()
    assert (found["state"], found["goal"], found["ended"]) == ("whole", moves / N, False), found["why"]
    n, frames = M.split(M.HEAD.pack(M.MARK, N, 2) + base64.b64decode(found["frames"]))
    assert len(frames) == found["count"] > 60 and M.sweeps_of(frames[0]) == 0.0 and M.sweeps_of(frames[-1]) == M.marks(N, 1300)[-1]
    assert way(held=found["reel"], after=found["count"])["frames"] == "" and path.read_bytes() == before, "and the run is as it was"
    folder.repo.conn.execute("UPDATE jobs SET n=16384 WHERE job_id=?", (JOB,))
    with pytest.raises(ValueError, match="more than 4,096 nodes"):
        way()


def test_the_law_s_page_knows_which_of_its_seeds_run_and_which_have_a_video_so_far(folder, monkeypatch):
    from graph_scale_dynamics.operations import films
    from graph_scale_dynamics.services.api import focus_route
    _saved(folder, N * 1300 + 11)
    focus_route.act(folder.repo, {"do": "film", "so_far": JOB})
    now = focus_route.law_as_it_stands(folder.repo, {"law": [folder.law]})
    assert [(film["sweep"], film["status"]) for film in now["films"]] == [(1300, films.SUBMITTED)]
    page = focus_route.law(folder.repo, {"law": [folder.law], "campaign": [folder.campaign]})["films"]
    assert [(seed["job"], seed["made"], seed["status"]) for seed in page["seeds"]] == [(JOB, False, None)] and page["owed"] == 1
    assert _make(folder, monkeypatch, [])["status"] == films.DONE
    page = focus_route.law(folder.repo, {"law": [folder.law], "campaign": [folder.campaign]})["films"]
    assert [one["sweep"] for one in page["kept"]] == [1300] and page["owed"] == 1, "a video so far is not the seed's own"
