from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.artifact_store.resume_state import load_resume_state, save_resume_state
from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.operations import films, run_films
from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.research import motion as M
from graph_scale_dynamics.scaleflow.one_shot import RESUME_CONTRACT
from graph_scale_dynamics.services.worker import camera
from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import quiet_phase as P
from graph_scale_dynamics.services.worker.camera import CAMERA

N, SEED = 32, 5
BABE = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}}, {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                                                                    {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
                      "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}})
NEAR = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 6}, "coeff": {"c0": 2.0, "scale": "one"}}, {"op": "triangle_count", "params": {}, "coeff": {"c0": -1.0, "scale": "one"}}],
                      "dynamics": {"kind": "equilibrium", "beta": 1.0, "sweeps": 200, "locality": 0.3, "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}}})
SQUARE = {"start": "square", "label": "family_periodic_square_lattice", "n": 64}


@pytest.fixture(autouse=True)
def put_away():
    CAMERA.cut()
    yield
    CAMERA.cut()


def _chain(spec, engine, contract, n=N, start="empty", label=None) -> F.Chain:
    return F.Chain(spec, n, SEED, start, label, films.made_by(engine, {} if contract is None else {P.KEY: contract}))


def _run(spec, engine, contract, ends, *, filmed: bool, n=N, start="empty", label=None, checkpoint=None, **more):
    plain = P.simulate_of(engine, {} if contract is None else {P.KEY: contract}, R.simulate_of(engine))
    simulate = camera.simulate_of(engine) if filmed and contract is None else plain
    given = {**_chain(spec, engine, contract, n, start, label).given, **more}
    if filmed and checkpoint is None:
        CAMERA.roll(spec, n)
    out = []
    for end in ends:
        out.append(simulate(spec, n, SEED, target_sweeps=end, resume_checkpoint=checkpoint, record_points=240, **given))
        checkpoint = out[-1]["sampling_checkpoint"]
        if out[-1]["termination"]["reason"] != "completed":
            break
    return out


def _without_the_clock(value):
    if isinstance(value, dict):
        return {key: _without_the_clock(held) for key, held in value.items() if key not in ("seconds", "wall_seconds")}
    return [_without_the_clock(held) for held in value] if isinstance(value, (list, tuple)) else value


def _said(envelopes) -> str:
    return json.dumps(_without_the_clock(envelopes), sort_keys=True)


WAYS = {"every move, in python": (BABE, "python", None, [250], {}), "every move, in rust": (BABE, "rust", None, [250, 500], {}), "near moves": (NEAR, "rust", None, [200, 400], {}), "quiet": (BABE, "rust", "gsd-quiet-phase-1", [250, 500, 1000, 2000, 4000], {}),
        "drawn": (BABE, "rust", "gsd-quiet-phase-3", [250, 500, 1000, 2000], {"n": 256}), "drawn from the first move": (BABE, "rust", "gsd-quiet-phase-4", [250, 500, 1000, 2000], {}), "from a square grid": (BABE, "rust", "gsd-quiet-phase-3", [250, 500], SQUARE)}


@pytest.mark.parametrize("way", WAYS)
def test_its_record_is_the_same_with_the_camera_and_without_and_every_frame_is_the_run_at_that_move(way):
    spec, engine, contract, ends, more = WAYS[way]
    n, start = more.get("n", N), more.get("start", "empty")
    plain, filmed = _run(spec, engine, contract, ends, filmed=False, **more), _run(spec, engine, contract, ends, filmed=True, **more)
    assert _said(plain) == _said(filmed)
    frames = M.split(CAMERA.whole(filmed[-1]))[1]
    at = [round(M.sweeps_of(frame) * n) for frame in frames]
    assert at[0] == 0 and at == sorted(set(at)) and len(frames) >= 60, "one graph after the other, from the first"
    apart = [later / earlier for earlier, later in zip(at, at[1:]) if earlier >= 2 * n]
    assert max(apart) < 1.45, f"no gap in it: {max(apart)}"
    again, held = _chain(spec, engine, contract, n, start, more.get("label")), set()
    for move, frame in zip(at, frames, strict=True):
        came, went = M.changes_of(frame)
        assert not held & set(came) and set(went) <= held
        held = held - set(went) | set(came)
        if move:
            stage = again.to(move // n) if move % n == 0 else again.until(move)
            assert M.pairs_of(stage["edges"]) == held and M.FRAME.unpack_from(frame)[1] == pytest.approx(stage["energy"] / n, abs=1e-4), f"at move {move}"
    assert held == M.pairs_of(filmed[-1]["sampling_checkpoint"]["chains"][0]["edge_list"]), "and it ends on the last graph"


@pytest.mark.parametrize("limit", [{"work_budget": 3_000}, {"work_budget": 70_000}, {"work_budget": 400_000}, {"work_budget": 2_500_000}, {"mean_degree_cap": 1.0}, {"mean_degree_cap": 3.9}], ids=str)
@pytest.mark.parametrize("contract", [None, "gsd-quiet-phase-3", "gsd-quiet-phase-4"])
def test_a_run_that_its_limits_end_ends_at_the_same_move(limit, contract):
    plain, filmed = (_run(BABE, "rust", contract, [250, 500], filmed=on, **limit) for on in (False, True))
    assert plain[-1]["termination"]["reason"] == ("work_budget" if "work_budget" in limit else "mean_degree_cap")
    assert _said(plain) == _said(filmed)
    assert M.graph_after(M.split(CAMERA.whole(filmed[-1]))[1]) == M.pairs_of(filmed[-1]["sampling_checkpoint"]["chains"][0]["edge_list"])


@pytest.mark.parametrize("contract", [None, "gsd-quiet-phase-1", "gsd-quiet-phase-4"])
def test_stopped_in_the_middle_and_taken_up_by_another_worker_it_is_the_same_run_and_the_same_film(contract, tmp_path, monkeypatch):
    ends = [250, 500, 1000, 2000]
    never = _run(BABE, "rust", contract, ends, filmed=True)
    whole, stop, at = CAMERA.whole(never[-1]), tmp_path / "stop", M.moves_at(N, 105)
    shot = camera.Camera.shot

    def and_stop(self, moves, edges, energy):
        shot(self, moves, edges, energy)
        if moves >= at:
            stop.touch()
    with monkeypatch.context() as then:
        then.setattr(camera.Camera, "shot", and_stop)
        cut = _run(BABE, "rust", contract, ends, filmed=True, stop_file=str(stop))
    assert cut[-1]["termination"]["reason"] == "stop_requested"
    state = {"checkpoint": cut[-1]["sampling_checkpoint"]}
    kept = CAMERA.kept(state)
    before = M.split(camera.unpacked(kept[camera.KEY]))[1]
    assert 0 < len(before) < len(M.split(whole)[1]) and round(M.sweeps_of(before[-1]) * N) <= camera.moves_of(state)
    save_resume_state(tmp_path / "state.json.gz", {"contract": RESUME_CONTRACT, **state, **kept, "history": [], "seconds_spent": 1.0}, execution_spec_hash="h")
    CAMERA.cut()
    found, why = load_resume_state(tmp_path / "state.json.gz", execution_spec_hash="h")
    assert found is not None, why
    CAMERA.roll(BABE, N, found)
    later = _run(BABE, "rust", contract, [end for end in ends if end * N > camera.moves_of(state)], filmed=True, checkpoint=found["checkpoint"])
    assert _said(later[-1]["sampling_checkpoint"]) == _said(json.loads(json.dumps(never[-1]["sampling_checkpoint"])))
    assert CAMERA.whole(later[-1]) == whole


def test_a_fault_in_the_camera_ends_the_film_and_not_the_run(monkeypatch):
    from graph_scale_dynamics.research import shape_so_far
    plain, read, times = _run(BABE, "rust", "gsd-quiet-phase-3", [250, 500], filmed=False), shape_so_far.read, []

    def fails(*given):
        times.append(1)
        if len(times) > 20:
            raise OSError("no room")
        return read(*given)
    monkeypatch.setattr(shape_so_far, "read", fails)
    filmed = _run(BABE, "rust", "gsd-quiet-phase-3", [250, 500], filmed=True)
    assert _said(plain) == _said(filmed) and len(times) == 21 and CAMERA.fault == "OSError: no room"
    assert CAMERA.kept({"checkpoint": filmed[-1]["sampling_checkpoint"]}) == {} and CAMERA.whole(filmed[-1]) is None


def test_which_runs_are_filmed():
    state = {"checkpoint": {"cumulative_moves": 8000}}
    for given, wanted in (((BABE, M.LARGEST), True), ((BABE, M.LARGEST + 1), False), ((BABE, N, dict(state)), False), ((BABE, N, dict(state, film="broken")), False)):
        CAMERA.roll(*given)
        assert CAMERA.on is wanted, given[1:]
    CAMERA.roll(BABE, N)
    CAMERA.shot(0, [], 160.0)
    kept = CAMERA.kept(state)
    CAMERA.roll(BABE, 2 * N, {**state, **kept})
    assert not CAMERA.on, "the film of another run"
    CAMERA.roll(BABE, N, {**state, **kept})
    assert CAMERA.on and CAMERA.last == 0 and CAMERA.next == M.moves_at(N, 0)


@pytest.mark.parametrize("begin, start, total, points", [(0, 0, 8000, 240), (0, 1300, 8000, 240), (8000, 8000, 16000, 240), (8000, 9001, 16000, 30), (0, 0, 64, 240), (640, 640, 700, 240)])
def test_a_stretch_in_parts_records_where_the_whole_does_and_looks_at_its_budget_at_the_same_moves(begin, start, total, points):
    every, check = max(1, (total - begin) // points), E.WORK_CHECK_MOVES
    marks = [mark for mark in range(start + 1, total) if mark % 37 == 5 or mark == start + 1]
    at, recorded, looked = start, [], []
    for end, from_, count in camera.parts_of(begin, start, total, points, marks):
        assert at < end and from_ <= max(at, begin)
        step = max(1, (end - from_) // max(1, count))
        recorded += [move for move in range(at, end) if (move - from_) % step == 0 or move == end - 1]
        looked += [move for move in range(at, end) if (move - from_) % check == check - 1]
        at = end
    regular = [move for move in range(start, total) if (move - begin) % every == 0 or move == total - 1]
    assert at == total and [move for move in recorded if move in set(regular)] == regular
    assert looked == [move for move in range(start, total) if (move - begin) % check == check - 1]


def test_the_films_of_ended_runs_are_kept_until_they_take_too_much_room(tmp_path):
    import os
    blobs = tmp_path / "var" / "blobs"
    film = M.HEAD.pack(M.MARK, N, 2) + os.urandom(3000)
    for at in range(4):
        size = run_films.put(blobs, f"{at}{'a' * 63}", film)
        os.utime(run_films.file_of(blobs, f"{at}{'a' * 63}"), (1000 + at, 1000 + at))
    assert run_films.film_of(blobs, "1" + "a" * 63) == film and run_films.film_of(blobs, "9" * 64) is None
    assert run_films.tidied(blobs, most=2 * size) == {"examined": 4, "removed": 2, "bytes_removed": 2 * size}
    assert [run_films.film_of(blobs, f"{at}{'a' * 63}") is not None for at in range(4)] == [False, False, True, True], "the oldest go first"
    (tmp_path / "full").write_text("a file, not a folder")
    assert run_films.put_quietly(tmp_path / "full" / "blobs", "a" * 64, film) is None, "a disk that takes no file does not end the run"
