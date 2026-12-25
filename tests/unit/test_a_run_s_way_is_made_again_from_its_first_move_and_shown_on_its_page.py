from __future__ import annotations

import base64
import gzip
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import films, run_motion
from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.research import motion as M

SPEC = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}}, {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                                                                    {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
                      "dynamics": {"kind": "equilibrium", "beta": 4.0, "sweeps": 250, "locality": 0.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}})
N, SEED = 32, 5
ROOT = Path(__file__).resolve().parents[2]
node = shutil.which("node")


def _chain(start: str = "empty", label: str | None = None, rules: dict | None = None, n: int = N) -> F.Chain:
    return F.Chain(SPEC, n, SEED, start, label, films.made_by("python", rules or {}))


def _goal(sweeps: int, odd: int = 0, **which) -> dict:
    chain = _chain(**which)
    chain.to(sweeps)
    end = M.stands_at(chain, sweeps * chain.n + odd)
    return {"moves": sweeps * chain.n + odd, "graph": F.graph_digest(end["edges"]), "edges": M.pairs_of(end["edges"])}


def _frames(reel: M.Reel) -> list[bytes]:
    return M.split(reel.path.read_bytes())[1]


def test_the_times_a_graph_is_looked_at_are_spaced_evenly_by_powers_of_ten_and_do_not_depend_on_where_the_run_stands():
    found = M.marks(256, 1e6)
    assert found[0] == 0.05 and found == sorted(set(found)) and set(M.marks(256, 1e4)) < set(found) and sum(1e4 < mark <= 1e5 for mark in found) == M.A_DECADE
    assert all(mark == int(mark) for mark in found if mark >= 64) and sum(1e4 < mark <= 1e5 for mark in M.marks(4096, 1e6)) == M.A_DECADE_LARGER


@pytest.mark.parametrize("which", [{}, {"start": "square", "label": "family_periodic_square_lattice", "n": 64}, {"rules": {"quiet_phase": "gsd-quiet-phase-3"}}, {"rules": {"quiet_phase": "gsd-quiet-phase-4"}}], ids=["empty", "square", "phase 3", "phase 4"])
def test_the_frames_are_the_run_s_own_graphs_from_the_start_to_the_last_one_saved(tmp_path, which):
    n = which.get("n", N)
    goal, reel = _goal(1300, 11, **which), M.Reel(tmp_path / "a.reel", n, 4)
    M.follow(_chain(**which), reel, goal)
    frames = _frames(reel)
    at = [M.sweeps_of(frame) for frame in frames]
    assert at[0] == 0.0 and at == sorted(set(at)) and at[-1] == M.marks(n, 1300)[-1]
    assert M.graph_after(frames[:1]) == (set() if which.get("start") is None else M.pairs_of(F.film_pace.opening(SPEC, n, SEED, _chain(**which).given, 1)[0]["edges"]))
    whole = [int(sweeps) for sweeps in at if sweeps and sweeps == int(sweeps)]
    assert 64 in whole
    for sweeps in (*(sweeps for sweeps in whole if sweeps <= 64), whole[-20], whole[-1]):
        chain = _chain(**which)
        assert M.graph_after(frames[:at.index(sweeps) + 1]) == M.pairs_of(chain.to(sweeps)["edges"]), f"at sweep {sweeps}"


def test_a_film_left_halfway_goes_on_and_is_the_film_made_in_one_go(tmp_path, monkeypatch):
    goal, further = _goal(700, 3), _goal(3000)
    whole = M.Reel(tmp_path / "whole.reel", N, 4)
    M.follow(_chain(), whole, further)
    looks, parts = iter([True] * 12 + [False]), M.Reel(tmp_path / "parts.reel", N, 4)
    with pytest.raises(M.LookedAway):
        M.follow(_chain(), parts, goal, watched=lambda: next(looks))
    left = len(_frames(parts))
    assert 0 < left < len(_frames(whole))
    with open(parts.path, "ab") as out:
        out.write(b"a frame cut short")
    monkeypatch.setattr(M, "opening", lambda *_given: pytest.fail("it is not begun again"))
    again = M.Reel(parts.path, N, 4)
    M.follow(_chain(), again, goal)
    assert left < len(_frames(again)) < len(_frames(whole))
    M.follow(_chain(), M.Reel(parts.path, N, 4), further)
    assert parts.path.read_bytes() == whole.path.read_bytes()


def test_a_run_made_again_that_does_not_stand_on_the_saved_graph_is_not_shown(tmp_path):
    goal = _goal(200)
    with pytest.raises(M.NotTheRun, match="link for link"):
        M.follow(_chain(), M.Reel(tmp_path / "a.reel", N, 4), dict(goal, graph="of another run"))
    record = {"final_edges": len(goal["edges"]), "max_degree": F.end_of(F.np.array(sorted(goal["edges"])), N)["max_degree"]}
    reel = M.Reel(tmp_path / "b.reel", N, 4)
    M.follow(_chain(), reel, {"moves": 200 * N, "record": record})
    assert M.graph_after(_frames(reel)) == goal["edges"], "the film of a run that is over ends on its last graph"
    with pytest.raises(M.NotTheRun):
        M.follow(_chain(), M.Reel(tmp_path / "c.reel", N, 4), {"moves": 200 * N, "record": dict(record, final_edges=1)})


def _ask(sweeps: int = 400, **more) -> dict:
    goal = _goal(sweeps)
    return {"spec": SPEC, "n": N, "seed": SEED, "start": "empty", "label": None, "engine": "python", "rules": {}, "goal": {key: goal[key] for key in ("moves", "graph")}, **more}


class _Program:
    def __init__(self, ask: Path, *, does=run_motion.made):
        self.ask, self.does, self.code = ask, does, None

    def ends(self) -> None:
        self.code = self.does(self.ask)

    def poll(self):
        return self.code


@pytest.fixture
def programs(monkeypatch):
    monkeypatch.setattr(run_motion, "_MAKERS", {})
    monkeypatch.setattr(run_motion, "_BEGAN", {})
    begun: list[_Program] = []
    yield begun, lambda ask: begun.append(_Program(ask)) or begun[-1]


def test_the_page_is_given_what_it_does_not_have_yet(tmp_path, programs):
    begun, begin = programs
    ask = _ask()
    first = run_motion.reading(tmp_path, ask, begin=begin)
    assert (first["state"], first["count"], first["frames"], first["goal"]) == ("making", 0, "", 400.0) and len(begun) == 1
    assert run_motion.reading(tmp_path, ask, begin=begin)["state"] == "making" and len(begun) == 1, "it is asked for once"
    begun[0].ends()
    told = run_motion.reading(tmp_path, ask, held=first["reel"], begin=begin)
    assert (told["state"], told["from"], told["reached"]) == ("whole", 0, M.marks(N, 400)[-1]) and len(begun) == 1 and told["count"] > 60
    raw = base64.b64decode(told["frames"])
    assert M.split(M.HEAD.pack(M.MARK, N, 2) + raw)[1] == _frames(M.Reel(tmp_path / run_motion.FOLDER / f"{told['reel']}.reel", N, 4))
    rest = run_motion.reading(tmp_path, ask, held=told["reel"], after=told["count"] - 2, begin=begin)
    assert rest["from"] == told["count"] - 2 and raw.endswith(base64.b64decode(rest["frames"])) and run_motion.reading(tmp_path, ask, held="another", after=9, begin=begin)["from"] == 0
    further = run_motion.reading(tmp_path, _ask(600), held=told["reel"], after=told["count"], begin=begin)
    assert further["state"] == "making" and further["reel"] == told["reel"] and further["from"] == told["count"], "once the run has saved itself again the film goes on"
    begun[1].ends()
    assert run_motion.reading(tmp_path, _ask(600), begin=begin)["count"] > told["count"]
    assert run_motion.reading(tmp_path, _ask(400), begin=begin)["reached"] <= 400, "nothing past the graph that is shown"


def test_two_are_made_at_a_time_and_one_that_dies_without_a_word_is_given_up(tmp_path, programs):
    begun, begin = programs
    asks = [_ask(100, seed=seed) for seed in (1, 2, 3)]
    assert [run_motion.reading(tmp_path, ask, begin=begin)["state"] for ask in asks] == ["making", "making", "waits"]
    for tries in range(run_motion.TRIES):
        assert run_motion.reading(tmp_path, asks[0], begin=begin)["state"] == "making", tries
        next(program for program in begun if program.poll() is None and program.ask.stem == run_motion.named(asks[0])).code = -9
    found = run_motion.reading(tmp_path, asks[0], begin=begin)
    assert (found["state"], found["why"]) == ("refused", run_motion.GAVE_OUT) and run_motion.reading(tmp_path, asks[2], begin=begin)["state"] == "making"


def test_what_cannot_be_made_again_says_so_until_another_build_tries(tmp_path, programs, monkeypatch):
    from graph_scale_dynamics.domain import version
    begun, begin = programs
    ask = _ask(100)
    ask["goal"]["graph"] = "of another run"
    run_motion.reading(tmp_path, ask, begin=begin)
    begun[0].ends()
    found = run_motion.reading(tmp_path, ask, begin=begin)
    assert (found["state"], found["why"], found["count"]) == ("refused", M.NOT_THE_RUN, 0) and len(begun) == 1
    monkeypatch.setattr(version, "BUILD_NUMBER", -1)
    assert run_motion.reading(tmp_path, ask, begin=begin)["state"] == "making"


def test_a_state_that_cannot_be_gone_on_from_is_begun_anew(tmp_path, programs):
    begun, begin = programs
    ask = _ask(100)
    place, reel = tmp_path / run_motion.FOLDER, run_motion.named(ask)
    run_motion.reading(tmp_path, ask, begin=begin)
    begun[0].ends()
    with gzip.open(place / f"{reel}{M.KEPT_AT}", "rt") as found:
        kept = json.load(found)
    with gzip.open(place / f"{reel}{M.KEPT_AT}", "wt") as out:
        json.dump(dict(kept, checkpoint={"contract": "of another build"}), out)
    further = _ask(200)
    run_motion.reading(tmp_path, further, begin=begin)
    begun[1].ends()
    assert run_motion.reading(tmp_path, further, begin=begin)["state"] == "whole"


def test_it_is_made_by_a_program_of_its_own_that_stops_when_nobody_looks(tmp_path, programs, monkeypatch):
    ask = _ask(400)
    assert run_motion.reading(tmp_path, ask)["state"] == "making"
    [program] = run_motion._MAKERS.values()
    assert program.wait(timeout=120) == 0 and run_motion.reading(tmp_path, ask)["state"] == "whole"
    place, further = tmp_path / run_motion.FOLDER, _ask(800)
    reel = run_motion.named(further)
    (place / f"{reel}.ask").write_text(json.dumps(further))
    monkeypatch.setattr(run_motion, "LOOKED_AT_SECONDS", -1.0)
    before = (place / f"{reel}.reel").stat().st_size
    assert run_motion.made(place / f"{reel}.ask") == 0 and json.loads((place / f"{reel}.whole").read_text())["moves"] == 400 * N
    assert (place / f"{reel}.reel").stat().st_size - before < 2000, "it stops at the next look, and what it has is kept"


def test_the_oldest_films_go(tmp_path, monkeypatch):
    monkeypatch.setattr(run_motion, "KEPT", 3)
    for at in range(5):
        for kind in (".reel", M.KEPT_AT, ".whole"):
            (tmp_path / f"r{at}{kind}").write_bytes(b"x")
        os.utime(tmp_path / f"r{at}.reel", (1000 + at, 1000 + at))
    assert run_motion.tidied(tmp_path, "r0") == ["r1"] and sorted({path.name.split(".")[0] for path in tmp_path.iterdir()}) == ["r0", "r2", "r3", "r4"]


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_the_page_plays_it_over_and_over_turning_and_it_can_be_turned_by_hand(tmp_path):
    from graph_scale_dynamics.research import shape_so_far
    n, ways, ends = 64, [], []
    chain = F.Chain(SPEC, n, SEED, "empty", None, films.made_by("python", {"quiet_phase": "gsd-quiet-phase-3"}))
    for name, sweeps in (("one", 3000), ("two", 400_000)):
        end = chain.to(sweeps)
        edges = sorted(M.pairs_of(end["edges"]))
        reel = M.Reel(tmp_path / "film.reel", n, 4)
        M.follow(F.Chain(SPEC, n, SEED, "empty", None, films.made_by("python", {"quiet_phase": "gsd-quiet-phase-3"})), reel, {"moves": sweeps * n, "graph": F.graph_digest(edges)})
        frames = _frames(reel)
        ways.append({"reel": "film", "n": n, "count": len(frames), "goal": sweeps, "parts": [base64.b64encode(b"".join(frames[at:])).decode() for at in range(len(frames) + 1)]})
        ends.append({"drawn": name, "sweeps": sweeps, "energy": float(end["energy"]) / n, "edges": edges, **shape_so_far.read(n, edges, 4)})
    assert ends[1]["looks"] != shape_so_far.OPEN
    given = tmp_path / "ways.json"
    given.write_text(json.dumps({"n": n, "ways": ways, "ends": ends}))
    result = subprocess.run([node, str(ROOT / "tests" / "ui" / "run_motion_check.js"), str(ROOT / "graph_scale_dynamics" / "resources" / "ui"), str(given)], capture_output=True, text=True, timeout=300)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip().endswith("OK"), result.stdout[-4000:] + result.stderr[-2000:]
