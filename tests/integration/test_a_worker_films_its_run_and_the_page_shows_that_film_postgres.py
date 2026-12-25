from __future__ import annotations

import base64

import pytest

from graph_scale_dynamics.research import motion as M
from tests.integration.test_the_unfinished_work_goes_on_in_another_folder_postgres import LAW, folders

pytestmark = [pytest.mark.integration, pytest.mark.postgres]
__all__ = ["folders"]


@pytest.fixture
def way(monkeypatch):
    from graph_scale_dynamics.operations import run_motion, run_window
    begun = []
    monkeypatch.setattr(run_motion.reading, "__kwdefaults__", {**run_motion.reading.__kwdefaults__, "begin": lambda ask: begun.append(ask) or type("Never", (), {"poll": lambda self: None})()})
    monkeypatch.setattr(run_motion, "_MAKERS", {})

    def asked(folder, job: str, **more) -> dict:
        return run_window.way_of(folder.repo, job, var=folder.var, blob_root=folder.blobs.root, **more)
    asked.made_again = begun
    return asked


def _frames(found: dict) -> list[bytes]:
    raw = base64.b64decode(found["frames"])
    return M.split(M.HEAD.pack(M.MARK, found["n"], 2) + raw)[1]


def test_a_run_s_page_plays_the_film_its_worker_made_and_nothing_is_computed_again(folders, way):
    from graph_scale_dynamics.operations import run_films, run_window
    folder = folders()
    folder.press(LAW, [64], seeds=1)
    done = folder.run()
    assert done["status"] == "done"
    found = way(folder, done["job_id"])
    frames = _frames(found)
    assert found["state"] == "whole" and found["ended"] and found["count"] == len(frames) >= 60 and not way.made_again
    [chain] = folder.blobs.get_json(done["result_artifact"])["sampling_checkpoint"]["chains"]
    assert M.graph_after(frames) == M.pairs_of(chain["edge_list"]), "it ends on the graph the run ended on"
    assert _frames(way(folder, done["job_id"], held=found["reel"], after=found["count"] - 2)) == frames[-2:], "only what the page lacks is sent"
    assert run_window.reading(folder.repo, done["job_id"], blob_root=folder.blobs.root)["in_motion"]
    run_films.file_of(folder.blobs.root, done["job_id"]).unlink()
    assert way(folder, done["job_id"])["state"] == "making" and len(way.made_again) == 1, "a run without a film is made again for the page, as before"


def test_the_film_stands_in_the_saved_run_goes_along_to_another_folder_and_ends_as_the_one_never_stopped(folders, way):
    from graph_scale_dynamics.operations import blob, run_films, run_window
    whole, old, new = folders(), folders(), folders()
    for folder in (whole, old):
        folder.press(LAW, [256], seeds=1)
    never, begun = whole.run(), old.run(cut=True)
    saved = run_window.saved_of(old.blobs.root, begun["job_id"], 256)
    found = way(old, begun["job_id"])
    assert found["state"] == "whole" and not found["ended"] and found["goal"] == saved["moves"] / 256 and not way.made_again
    assert 0 < M.sweeps_of(_frames(found)[-1]) <= found["goal"]
    made = blob.write(old.repo, old.var, why=blob.AT_A_STOP)
    new.takes(blob.export_folder(old.var) / made["filename"])
    [waits] = new.rows()
    assert _frames(way(new, waits["job_id"])) == _frames(found), "the film came along"
    moved = new.run()
    films = [run_films.film_of(folder.blobs.root, row["job_id"]) for folder, row in ((whole, never), (new, moved))]
    assert films[0] is not None and films[0] == films[1] and whole.ended(never["job_id"]) == new.ended(moved["job_id"])
    assert M.split(films[0])[1][:found["count"]] == _frames(found) and not way.made_again


def test_a_run_that_no_quick_engine_takes_over_is_filmed_too(folders, way, monkeypatch):
    from graph_scale_dynamics.operations import run_films
    from graph_scale_dynamics.services.worker import quiet_phase
    monkeypatch.setattr(quiet_phase, "asked", lambda one_shot: False)
    folder = folders()
    folder.press(LAW, [64], seeds=1)
    done = folder.run()
    frames = M.split(run_films.film_of(folder.blobs.root, done["job_id"]))[1]
    assert done["status"] == "done" and len(frames) >= 60 and way(folder, done["job_id"])["count"] == len(frames) and not way.made_again


def test_a_run_begun_before_there_was_a_camera_is_made_again_for_its_page(folders, way, monkeypatch):
    from graph_scale_dynamics.operations import run_films
    from graph_scale_dynamics.services.worker import camera
    folder = folders()
    folder.press(LAW, [256], seeds=1)
    with monkeypatch.context() as before:
        before.setattr(camera.Camera, "kept", lambda self, state: {})
        begun = folder.run(cut=True)
    assert way(folder, begun["job_id"])["state"] == "making" and len(way.made_again) == 1
    done = folder.run()
    assert done["status"] == "done" and run_films.film_of(folder.blobs.root, done["job_id"]) is None, "half a film is no film"
    assert way(folder, done["job_id"])["state"] in ("making", "waits")


def test_the_worker_s_film_is_the_one_the_page_would_have_made(folders, way, monkeypatch):
    import json

    from graph_scale_dynamics.operations import films, run_films
    from graph_scale_dynamics.research import film
    folder = folders()
    folder.press(LAW, [64], seeds=1)
    done = folder.run()
    frames = M.split(run_films.film_of(folder.blobs.root, done["job_id"]))[1]
    spec = json.loads(folder.repo.conn.execute("SELECT spec_json FROM candidate_specs WHERE candidate_id=?", (done["candidate_id"],)).fetchone()["spec_json"])
    engine, rules = films.maker_on(folder.repo, int(done["seed"]), done["job_id"])
    again, held = film.Chain(spec, 64, int(done["seed"]), "empty", None, films.made_by(engine, rules)), set()
    for frame in frames:
        came, went = M.changes_of(frame)
        held = held - set(went) | set(came)
        move = round(M.sweeps_of(frame) * 64)
        if move:
            stage = again.to(move // 64) if move % 64 == 0 else again.until(move)
            assert M.pairs_of(stage["edges"]) == held, f"at move {move}"
