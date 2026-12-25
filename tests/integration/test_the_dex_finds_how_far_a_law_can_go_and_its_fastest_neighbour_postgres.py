from __future__ import annotations

import collections
import json
import math
import random
from pathlib import Path

import pytest

from tests.support.starts import EVERY
from tests.unit.test_the_edges_of_a_law_are_walked_out_to_and_halved import _parts, _spec

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
HOLDS = {"degree_anchor": (1.1, None), "induced_square_count": (4.6, 7.4), "beta": (2.8, None)}


def _started(dsn, var: Path, files: dict[str, dict]):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import study
    (var.parent / "import").mkdir(parents=True)
    for name, spec in files.items():
        (var.parent / "import" / name).write_text(json.dumps(spec))
    init_db(dsn)
    repo = Repo(dsn)
    study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="203", log=lambda *_a: None)
    return repo


def _on_few_seeds(monkeypatch) -> None:
    from graph_scale_dynamics.operations import law_edges as E
    from graph_scale_dynamics.research import edges_of_a_law as W
    monkeypatch.setattr(E, "SEEDS", {64: (1, 2), 256: (1, 1)})
    monkeypatch.setattr(W, "SURE_SEEDS", 2)
    monkeypatch.setattr(W, "ROUNDS", 1)


class Fleet:
    def __init__(self, repo, monkeypatch, *, never=lambda part: False, unlike=lambda part: False, slow=0.0, fails=0.0):
        from graph_scale_dynamics.operations import law_edges as E
        self.E, self.repo, self.never, self.unlike, self.slow, self.fails, self.held, self.clock = E, repo, never, unlike, slow, fails, {}, 0.0
        monkeypatch.setattr(E, "runs_of", self.runs)
        E._LOOKED.clear()

    def _does(self, part: dict, n: int) -> bool:
        return part["a"] > 1.1 and part["c"] > 0 and 4.6 < part["b"] / part["c"] < 7.4 and part["beta"] > (2.8 if n == 64 else 3.3) and part["k"] == 4 and abs(part["in"] - 0.5) < 0.1

    def runs(self, repo, _blobs, mother, *, folder=""):
        from graph_scale_dynamics.research import edges_of_a_law as W
        out = []
        for row in repo.conn.execute("SELECT j.job_id, j.candidate_id, j.n, j.start, j.seed, j.status, c.spec_json FROM jobs j JOIN candidate_specs c ON c.candidate_id=j.candidate_id WHERE j.kind='simulate' AND j.requested_by LIKE ?",
                                     (f"{self.E.BY} {mother[:16]}, law %",)).fetchall():
            one = {"job": str(row["job_id"]), "law": str(row["candidate_id"]), "n": int(row["n"]), "start": str(row["start"]), "seed": int(row["seed"]), "status": str(row["status"])}
            part = _parts(json.loads(row["spec_json"]))
            if one["job"] in self.held:
                out.append(dict(one, **self.held[one["job"]]) if self.held[one["job"]]["status"] != "leased" or one["status"] == "queued" else one)
                continue
            was = dict(one)
            draw = random.Random(f"{one['law']}{one['start']}{one['seed']}")
            turn = draw.random()
            if one["status"] == "queued" and (self.never(part) or part != _parts(_spec()) and turn < self.slow):
                one.update(status="leased", ran=1e6)
            elif one["status"] == "queued" and turn > 1.0 - self.fails:
                one.update(status="failed")
            elif one["status"] == "queued":
                does = self._does(part, one["n"]) and not (self.unlike(part) and draw.random() < 0.4)
                one.update(status="done", word=W.FLAT if does else "ends as a web", seconds=5.0, sweep=0.0 if one["start"] == "square" and does else math.exp(draw.gauss(15, 1.0)) * (1.0 - 0.8 * part["swap"]))
            if one["status"] != was["status"]:
                self.held[one["job"]] = {key: value for key, value in one.items() if was.get(key) != value}
            out.append(one)
        return out

    def tick(self):
        self.clock += 60.0
        return self.E.tick(self.repo, object(), now=lambda: self.clock)

    def to_its_end(self, most: int = 120) -> tuple[dict, list[str]]:
        phases = []
        for _ in range(most):
            told = self.tick()
            if told is None:
                break
            phases += [told["phase"]] if told["n"] == self.E.AT_N else []
        else:
            raise AssertionError("it never came to an end")
        first, *_more = self.E.document(self.repo)["laws"].values()
        return first, list(dict.fromkeys(phases))


def test_a_law_in_the_import_folder_is_mapped_to_its_end_by_ordinary_runs(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.operations import law_edges as E
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.worker import quiet_phase as P
    repo = _started(isolated_postgres_schema.dsn, tmp_path / "203" / "var", {"a.json": _spec()})
    try:
        fleet = Fleet(repo, monkeypatch)
        first = fleet.tick()
        jobs = repo.conn.execute("SELECT candidate_id, start, seed, n, requested_by, spec_json FROM jobs WHERE requested_by LIKE ?", (f"{E.BY}%",)).fetchall()
        assert first["phase"] == E.AS_DRAWN and first["queued"] == len(jobs) == 8 * len(EVERY) and {int(row["n"]) for row in jobs} == {E.AT_N}
        assert not any(pressed.MARK in str(row["requested_by"]) for row in jobs) and all(json.loads(row["spec_json"])["execution"]["one_shot"][P.REPORT_KEY] == P.REPORT_CONTRACT for row in jobs)
        entry, phases = fleet.to_its_end()
        order = [E.EDGES, E.FASTEST, E.SURE, E.AT_LARGER, E.DONE]
        assert phases == [phase for phase in order if phase in phases] and phases[0] == E.EDGES and phases[-1] == E.DONE
        assert entry["phase"] == E.DONE and entry["word"] == "a flat closed sheet" and entry["left_out"] == ["square"] and not entry["given_up"]
        low, high = sorted((abs(entry["edges"]["induced_square_count"]["down"]["held_to"]), abs(entry["edges"]["induced_square_count"]["up"]["held_to"])))
        assert 4.6 < low < 4.9 and 7.1 < high < 7.4 and 2.8 < entry["edges"]["beta"]["down"]["held_to"] < 3.0 and entry["edges"]["degree_anchor"]["up"]["lost_at"] is None
        assert entry["best"] != entry["law"] and entry["told"][entry["best"]]["slow_sweep"] * 2 < entry["told"][entry["law"]]["slow_sweep"] and entry["asked"][entry["best"]]["values"]["swaps"] > 0.5
        assert entry["told"][entry["best"]]["asked"] == entry["told"][entry["law"]]["asked"] == 16 * (len(EVERY) - 1) and set(entry["larger"]) == {entry["best"], entry["law"]}
        larger = E.document(repo)["laws"][E.key_of(entry["law"], E.LARGER)]
        assert larger["phase"] == E.DONE and 3.3 < larger["edges"]["beta"]["down"]["held_to"] < 3.5 and larger["edges"]["square_edge_overlap"]["up"]["held_to"] == pytest.approx(entry["edges"]["square_edge_overlap"]["up"]["held_to"], abs=0.05)
        assert len(larger["asked"]) < 0.7 * len([one for one in entry["asked"].values() if one["why"] in (E.AS_DRAWN, E.EDGES)]) and larger["told"][entry["law"]]["asked"] == E.SEEDS[E.LARGER][1] * (len(EVERY) - 1)
        assert fleet.tick() is None, "nothing is left to do"
        page, again = E.shown(repo)["laws"]
        assert again["n"] == 256 and again["drawn"]["yes"] > 0
        assert page["best"]["values"] == entry["asked"][entry["best"]]["values"] and page["drawn"]["yes"] > 0 and page["laws"] == len(entry["asked"]) < 250
    finally:
        repo.close()


def test_a_stop_in_the_middle_loses_nothing_and_no_run_is_asked_for_twice(isolated_postgres_schema, tmp_path, monkeypatch):
    _on_few_seeds(monkeypatch)
    from graph_scale_dynamics.db.repo import Repo
    repo = _started(isolated_postgres_schema.dsn, tmp_path / "203" / "var", {"a.json": _spec()})
    fleet = Fleet(repo, monkeypatch)
    for _ in range(4):
        fleet.tick()
    repo.close()
    repo = Repo(isolated_postgres_schema.dsn)
    try:
        fleet = Fleet(repo, monkeypatch)
        entry, _phases = fleet.to_its_end()
        asked = collections.Counter((row["candidate_id"], row["n"], row["start"], row["seed"]) for row in repo.conn.execute("SELECT candidate_id, n, start, seed FROM jobs WHERE requested_by LIKE ?", (f"{fleet.E.BY}%",)).fetchall())
        assert entry["phase"] == fleet.E.DONE and max(asked.values()) == 1
    finally:
        repo.close()


def test_a_law_whose_runs_take_far_too_long_is_given_up_its_runs_ended_and_the_edge_says_so(isolated_postgres_schema, tmp_path, monkeypatch):
    _on_few_seeds(monkeypatch)
    repo = _started(isolated_postgres_schema.dsn, tmp_path / "203" / "var", {"a.json": _spec()})
    try:
        fleet = Fleet(repo, monkeypatch, never=lambda part: part["beta"] > 5.0)
        entry, _phases = fleet.to_its_end()
        side = entry["edges"]["beta"]["up"]
        assert entry["phase"] == fleet.E.DONE and entry["given_up"] and 4.6 <= side["held_to"] <= 5.0 < side["lost_at"] <= 5.25
        left = repo.conn.execute("SELECT status, COUNT(*) AS k FROM jobs WHERE candidate_id=ANY(?) AND n=64 GROUP BY status", (list(entry["given_up"]),)).fetchall()
        assert {str(row["status"]) for row in left} == {"cancelled"}
        assert any(one["late"] > 0 for one in entry["given_up"].values()) and all(one["yes"] == 0 or one["late"] > 0 for one in entry["given_up"].values())
    finally:
        repo.close()


def test_a_law_whose_own_seeds_end_too_unlike_is_not_walked(isolated_postgres_schema, tmp_path, monkeypatch):
    repo = _started(isolated_postgres_schema.dsn, tmp_path / "203" / "var", {"a.json": _spec()})
    try:
        fleet = Fleet(repo, monkeypatch, unlike=lambda part: True)
        entry, _phases = fleet.to_its_end()
        assert entry["phase"] == fleet.E.UNSTEADY and len(entry["asked"]) == 1 and 0.4 < entry["share"] < 0.9
    finally:
        repo.close()


def test_no_older_study_asks_for_it(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.operations import law_edges as E
    from graph_scale_dynamics.operations import study_design as SD
    assert [study for study in SD.designed_studies(ROOT) if (SD.design_for(ROOT, study).get("limits") or {}).get(E.KEY)] == ["203"]
    assert E.problems({}) == E.problems({E.KEY: "gsd-law-edges-1"}) == [] and E.problems({E.KEY: "another"})


def test_a_free_worker_takes_its_runs_after_a_press_and_before_the_dex_s_own(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.lane_yield import ENDED_REASON, mode_yield_reason
    from graph_scale_dynamics.operations import hand_crafted, modes
    from graph_scale_dynamics.operations import law_edges as E
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.worker import main as W
    repo = _started(isolated_postgres_schema.dsn, tmp_path / "203" / "var", {"a.json": _spec()})
    try:
        monkeypatch.setattr(E, "runs_of", lambda *_a, **_k: [])
        E._LOOKED.clear()
        assert E.waiting(repo) == [] and E.tick(repo, object())["queued"] == 64
        monkeypatch.setattr(W, "_admitted", lambda *_a: True)
        hand_crafted.press(repo, {"spec": _spec(beta=3.0), "sizes": [64], "starts": ["empty"], "seeds": 1})
        said: dict = {}
        first, second = W.claim_simulation_for_owner(repo, "one", said), W.claim_simulation_for_owner(repo, "two", said)
        assert pressed.MARK in str(first["requested_by"]) and str(second["requested_by"]).startswith(E.BY) and said["claim"] == "a run that looks for how far a law can go"
        taken = {str(second["job_id"])}
        while (job := W.claim_simulation_for_owner(repo, f"w{len(taken)}", said)) is not None and str(job["requested_by"]).startswith(E.BY):
            taken.add(str(job["job_id"]))
        assert len(taken) == 64 and E.waiting(repo) == []
        for mode in (modes.BLIND, modes.ZONE):
            repo.set_flag(modes.FLAG, json.dumps({"mode": mode, "campaigns": ["another"]}))
            assert mode_yield_reason(repo, second) is None, "it does not give its slot to the work of the mode it was taken before"
            assert mode_yield_reason(repo, dict(second, requested_by="decider"))
        repo.set_flag(modes.FLAG, json.dumps({"mode": modes.PUSH, "campaigns": ["another"], "laws": ["x"]}))
        assert mode_yield_reason(repo, second), "but to the operator's push it does"
        repo.set_flag(modes.FLAG, json.dumps({"mode": modes.BLIND, "campaigns": ["another"]}))
        monkeypatch.setattr(modes, "first_campaigns", lambda _mode: ("another",))
        monkeypatch.setattr(pressed, "waiting", lambda *_a, campaigns=None, **_k: [{"job_id": "x", "campaign_id": "another", "candidate_id": "y", "requested_by": "decider"}] * 3 if campaigns else [])
        monkeypatch.setattr(pressed, "free_workers", lambda *_a: 0)
        assert pressed.makes_room(repo) == [], "nor does it make room for the runs of the campaign the fleet turns to first"
        repo.conn.execute("UPDATE jobs SET requested_by='decider' WHERE job_id=?", (str(second["job_id"]),))
        assert [row["job_id"] for row in pressed.makes_room(repo)] == [str(second["job_id"])]
        repo.set_flag(modes.FLAG, "")
        third = next(job for job in taken if job != str(second["job_id"]))
        assert mode_yield_reason(repo, dict(second, job_id=third)) is None and repo.end_runs([third], reason="late") == 1 and repo.end_runs([], reason="late") == 0
        assert mode_yield_reason(repo, dict(second, job_id=third)) == ENDED_REASON and mode_yield_reason(repo, dict(first, job_id=third)) == ENDED_REASON, "a run that was ended frees its worker at the next look, pressed for or not"
    finally:
        repo.close()


def test_the_search_s_runs_are_their_file_s_go_before_its_others_and_give_way_only_to_what_is_newer(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.operations import focus, hand_crafted, held_runs, study_seed
    from graph_scale_dynamics.operations import law_edges as E
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.worker import main as W
    repo = _started(isolated_postgres_schema.dsn, tmp_path / "203" / "var", {"a.json": _spec()})
    try:
        monkeypatch.setattr(E, "runs_of", lambda *_a, **_k: [])
        monkeypatch.setattr(W, "_admitted", lambda *_a: True)
        E._LOOKED.clear()
        assert E.tick(repo, object())["queued"] == 64
        home = str(study_seed.campaign_of(focus.load(repo)))
        [(law, _spec_of_it)] = E.mapped(repo, focus.load(repo))
        pressed.note_files(repo, [{"name": "a.json", "campaign": home, "asked": "2026-12-01T00:00:00Z", "laws": [law]}])
        edge = str(repo.conn.execute("SELECT job_id FROM jobs WHERE requested_by LIKE ? ORDER BY job_id LIMIT 1", (f"{E.BY}%",)).fetchone()["job_id"])
        held_runs.pause(repo, edge)
        said: dict = {}
        taken = [W.claim_simulation_for_owner(repo, f"w{at}", said) for at in range(63)]
        assert all(E.is_its(job) and E.mother_of(job) == law[:16] for job in taken) and edge not in {str(job["job_id"]) for job in taken} and E.waiting(repo) == []
        times = pressed.PressTimes(repo)
        assert {times.asked(row) for row in pressed.running(repo)} == {"2026-12-01T00:00:00Z"}
        monkeypatch.setattr(pressed, "free_workers", lambda *_a: 0)
        monkeypatch.setattr(pressed, "WAIT_SECONDS", -5.0)
        assert [row for row in pressed.makes_room(repo) if E.is_its(row)] == [], "the file's own other runs wait for them"
        hand_crafted.press(repo, {"spec": _spec(beta=3.0), "sizes": [64], "starts": ["empty", "bcc"], "seeds": 1})
        gives = pressed.makes_room(repo)
        assert len(gives) == 2 and all(E.is_its(row) and row["reason"] == pressed.YIELD_REASON for row in gives), "a newer press takes a place of theirs for each of its runs"
        assert E.waiting(repo, laws=[law]) == [] == E.waiting(repo, laws=["0" * 64])
        held_runs.go_on(repo, edge)
        assert E.waiting(repo, laws=[law]) == [edge] and E.waiting(repo, laws=["0" * 64]) == []
    finally:
        repo.close()


def test_a_few_runs_that_come_too_late_fail_or_are_stopped_by_hand_hold_nothing_up(isolated_postgres_schema, tmp_path, monkeypatch):
    _on_few_seeds(monkeypatch)
    repo = _started(isolated_postgres_schema.dsn, tmp_path / "203" / "var", {"a.json": _spec()})
    try:
        fleet = Fleet(repo, monkeypatch, slow=0.06, fails=0.02)
        fleet.tick()
        stopped = [str(row["job_id"]) for row in repo.conn.execute("SELECT job_id FROM jobs WHERE requested_by LIKE ? ORDER BY job_id LIMIT 3", (f"{fleet.E.BY}%",)).fetchall()]
        repo.conn.execute("UPDATE jobs SET status='cancelled' WHERE job_id=ANY(?)", (stopped,))
        entry, _phases = fleet.to_its_end()
        assert entry["phase"] == fleet.E.DONE and entry["cut"] and entry["came_late"] and 2.8 < entry["edges"]["beta"]["down"]["held_to"] < 3.2
        assert sum(count for one in entry["told"].values() for word, count in one["else"] if word == "did not run") > 0
        again = repo.conn.execute("SELECT COUNT(*) AS k FROM jobs WHERE candidate_id=? AND n=64 AND requested_by LIKE ? AND status<>'cancelled'", (entry["law"], f"{fleet.E.BY}%")).fetchone()["k"]
        assert int(again) >= 2 * len(EVERY), "what was stopped by hand is asked for on other seeds"
    finally:
        repo.close()
