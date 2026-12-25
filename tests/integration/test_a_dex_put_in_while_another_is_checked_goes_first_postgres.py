from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

import pytest

from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T
from tests.integration import test_a_dex_without_verdicts_is_read_in_as_unverified_prior_postgres as P
from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as R
from tests.support.moved_fleet import Fleet, MovedClock

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema")]
ROOT = Path(__file__).resolve().parents[2]


def _dex(work: Path, place: Path, names: tuple[str, str], betas: tuple[float, float], study: str) -> tuple[Path, set[str]]:
    from graph_scale_dynamics.operations import register
    laws = [T._law(T.KEEPS, betas[0]), T._law(T.CHANGES, betas[1])]
    classed = {law: T._conditions(empty="empty", bcc="kept", tesseract="dark") for law, _spec in laws}
    made = P._prior_dex(work, place, [(name, law, spec, 27) for name, (law, spec) in zip(names, laws, strict=True)], classed, register.host_here())
    return made, {law for law, _spec in laws}


def test_the_second_dex_is_read_in_at_once_its_laws_run_first_and_the_first_one_s_go_on_after_them(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, focus, imports, study, study_seed
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.scheduling import memory as M
    from graph_scale_dynamics.services.worker import main as worker
    monkeypatch.setattr(M, "memory_pressure_snapshot", lambda: {"available": False})
    monkeypatch.setattr(M, "system_memory", lambda: M.MemorySnapshot(total=98746621952, available=60 * 10 ** 9))
    monkeypatch.setattr(worker, "predicted_claim_peak_bytes", lambda conn, **kw: 10 ** 8)
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "191" / "main" / "var"
    folder = study.make_import_folder(var)
    first, of_first = _dex(tmp_path / "a", tmp_path / "made_a", ("S190-Z1-G0", "S190-Z1-G1"), (0.188203, 0.2), "190")
    time.sleep(1.1)
    second, of_second = _dex(tmp_path / "b", tmp_path / "made_b", ("S187-Z13-G0", "S187-Z13-G1"), (0.31, 0.41), "187")
    assert first.name != second.name
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="183", log=lambda *_a: None)
        clock = MovedClock(monkeypatch)
        monkeypatch.setattr(study_seed, "utc_now", clock.stamp)
        shutil.copy(first, folder / first.name)
        settle = lambda: imports.settle(repo, folder, steady=imports.stamps_of(folder))
        assert [one["bundle"] for one in settle()] == [D.name_of(first)]
        home = study_seed.campaign_of(focus.load(repo))
        R._controller_pass(repo, home)
        law_of = {str(row["job_id"]): str(row["candidate_id"]) for row in repo.conn.execute("SELECT job_id, candidate_id FROM jobs").fetchall()}
        assert set(law_of.values()) == of_first, law_of
        fleet = Fleet(repo, clock, 4, monkeypatch)
        clock.on(5)
        fleet.settles()
        assert {law_of[job] for job in fleet.runs()} <= of_first and len(fleet.runs()) == 4
        assert dex_check.in_hand(repo, focus.load(repo))["bundle"] == D.name_of(first)
        clock.on(600)
        shutil.copy(second, folder / second.name)
        assert [one["bundle"] for one in settle()] == [D.name_of(second)], "it does not wait for the check of the one before it"
        held = dex_check.in_hand(repo, focus.load(repo))
        assert held["bundle"] == D.name_of(second) and dex_check.NEXT_DEX in held["why"]
        R._controller_pass(repo, home)
        law_of = {str(row["job_id"]): str(row["candidate_id"]) for row in repo.conn.execute("SELECT job_id, candidate_id FROM jobs").fetchall()}
        clock.on(5)
        moved = fleet.settles()
        assert {law_of[job] for job in fleet.runs()} <= of_second and {law_of[one["gave"]] for one in moved} <= of_first and len(moved) == 4
        ended = 0
        while {law_of[job] for job in fleet.runs()} & of_second:
            for job in fleet.runs():
                if law_of[job] in of_second:
                    fleet.ends(job)
                    ended += 1
            clock.on(61)
            fleet.settles()
        assert ended == sum(law in of_second for law in law_of.values()) and {law_of[job] for job in fleet.runs()} <= of_first
        assert {one["gave"] for one in moved} <= set(fleet.runs()), "what gave way goes on first"
        assert [file["name"] for file in pressed.files(repo)] == [D.name_of(second), D.name_of(first)]
        state = focus.load(repo)
        assert set(dex_check.owed(repo, state)) == of_first | of_second and not state.get(dex_check.ZONE), "the first zone is chosen once both are checked"
        state.setdefault(dex_check.STATE, {}).setdefault("laws", {}).update({law: {"verdict": "read", "at": clock.stamp()} for law in of_second})
        focus.save(repo, state)
        assert dex_check.in_hand(repo, focus.load(repo))["bundle"] == D.name_of(first), "with the later dex judged, the page names the one that goes on"
