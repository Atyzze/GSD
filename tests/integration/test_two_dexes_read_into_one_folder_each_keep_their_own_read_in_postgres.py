from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T
from tests.integration import test_a_dex_without_verdicts_is_read_in_as_unverified_prior_postgres as P
from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as R

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]


def _two(tmp_path, folder):
    from graph_scale_dynamics.operations import register
    k1, k1_spec = T._law(T.KEEPS, 0.188203)
    c1, c1_spec = T._law(T.CHANGES, 0.2)
    recorded = [("S190-C1-G1", k1, k1_spec, 27), ("S190-C2-G7", c1, c1_spec, 1)]
    classed = {k1: T._conditions(empty="empty", bcc="kept", tesseract="dark"),
               c1: T._conditions(empty="empty", bcc="kept", tesseract="another")}
    first = R._register(tmp_path / "work_a", folder, recorded, classed, hosts=[register.host_here()])
    k2, k2_spec = T._law(T.KEEPS, 0.31)
    c2, c2_spec = T._law(T.CHANGES, 0.41)
    prior = [("S187-Z13-G0", k2, k2_spec, 27), ("S187-Z13-G1", c2, c2_spec, 3)]
    second = P._prior_dex(tmp_path / "work_b", folder, prior,
                          {k2: T._conditions(empty="empty", bcc="kept", tesseract="dark"),
                           c2: T._conditions(empty="empty", bcc="kept", tesseract="another")}, register.host_here())
    return (k1, c1), (k2, c2), first, second


def test_a_dex_read_in_after_another_keeps_its_own_mode_and_neither_is_judged_by_the_other_s(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, dex_groups, focus, register, study, study_seed, zone_choice
    from graph_scale_dynamics.services.api import focus_route
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "191" / "main" / "var"
    folder = study.make_import_folder(var)
    work = tmp_path / "made"
    work.mkdir()
    (a1, a2), (b1, b2), first, second = _two(tmp_path, work)
    monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: T._print())
    monkeypatch.setattr(dex_groups, "conditions_of", lambda _repo, _campaign, law, at_n=4096, chains=None:
                        T._conditions(empty="empty", bcc="kept", tesseract="dark"))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="183", log=lambda *_a: None)
        shutil.copy(first, folder / first.name)
        assert focus_route.note_upload(repo, {"name": first.name, "bytes": first.stat().st_size, "kind": "dex"})
        assert [one["bundle"] for one in D.absorb(repo, folder)] == [D.name_of(first)]
        state = focus.load(repo)
        assert register.modes(state) == {D.name_of(first): register.AS_RECORDED} and register.sample_owed(state)
        assert any(event.get("uploaded") == first.name for event in state["events"]), "the upload is in the trail"
        state[dex_check.ZONE] = {"chosen": None, "why": "no zone to choose yet", "at": "2026-12-09T09:00:00Z"}
        focus.save(repo, state)
        shutil.copy(second, folder / second.name)
        from graph_scale_dynamics.operations import imports
        listed = {b["name"]: b for b in imports.listing(folder)["bundles"]}
        assert (listed[first.name]["recorded"], listed[second.name]["recorded"]) == (2, 0), (
            "the list says how many of a dex's laws carry their reading, so its price can say how it is read")
        held = dex_check.in_hand(repo, focus.load(repo))
        assert held is not None and held["bundle"] == D.name_of(first) and dex_check.NEXT_DEX in held["why"]
        assert D.absorb(repo, folder) == [], "a dex put into the folder while another is in hand waits there"
        assert D.name_of(second) not in {str(r["bundle"]) for r in study_seed.records(focus.load(repo))}
        state = focus.load(repo)
        state.setdefault(dex_check.STATE, {}).setdefault("laws", {}).update(
            {law: {"verdict": zone_choice.CARRIED, "at": "2026-12-09T09:30:00Z"} for law in (a1, a2)})
        state[register.KEY].pop("sample", None)
        focus.save(repo, state)
        assert dex_check.in_hand(repo, focus.load(repo)) is None, "the first dex's check has ended"
        assert [one["bundle"] for one in D.absorb(repo, folder)] == [D.name_of(second)]
        state = focus.load(repo)
        assert register.modes(state) == {D.name_of(first): register.AS_RECORDED, D.name_of(second): register.PRIOR}, (
            "the second dex read in leaves the first's mode as it was")
        shown = register.reading(state)
        assert [(read["bundle"], read["mode"], read["held"]) for read in shown["reads"]] == [
            (D.name_of(first), register.AS_RECORDED, 2), (D.name_of(second), register.PRIOR, 0)]
        assert shown["mode"] is None and shown["modes"] == sorted([register.AS_RECORDED, register.PRIOR])
        assert dex_check.prior_laws(state) == {b1, b2}, "only the dex made before verdicts is prior"
        assert register.sampled(state) and "as recorded" in register.sample_why(state)
        assert D.name_of(first) in register.sample_why(state) and D.name_of(second) not in register.sample_why(state)
        assert dex_check.taken_words(register.modes(state)) == (
            f"the dexes read in: {D.name_of(first)} as recorded; {D.name_of(second)} as unverified prior")
        home = study_seed.campaign_of(state)
        R._controller_pass(repo, home)
        ran = {(str(row["candidate_id"]), int(row["n"])): sorted(int(r["seed"]) for r in repo.conn.execute(
            "SELECT seed FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=?",
            (str(home), str(row["candidate_id"]), int(row["n"]))).fetchall())
            for row in repo.conn.execute("SELECT DISTINCT candidate_id, n FROM jobs WHERE campaign_id=?",
                                         (str(home),)).fetchall()}
        assert ran.get((b1, 64)) == [3, 4, 5] and ran.get((b2, 64)) == [3, 4, 5], (
            f"a law of a dex runs again on the seeds its record ran it on, not the campaign's 0 to 2: {ran}")
        assert not [key for key in ran if key[0] in (a1, a2)], "a law held as recorded runs nothing in the dex campaign"
        recorded = D.read_part(second)["chains"]
        longer = [dict(row, source="study 191's folder", moves=int(row["moves"]) * 4, certified=True,
                       certified_under="gsd-certified-3") for row in recorded]
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            row for row in longer if row["law"] in wanted])
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        judged = state["dex_check"]["laws"]
        assert checked is not None and checked["checked"] == 2, (
            "a dex read in after the check chose a zone is judged all the same")
        assert {law: (judged[law]["verdict"], bool(judged[law].get("prior"))) for law in (a1, a2, b1, b2)} == {
            a1: (zone_choice.CARRIED, False), a2: (zone_choice.CARRIED, False),
            b1: (zone_choice.READ, True), b2: (zone_choice.READ, True)}, (
            "the first dex's laws stay as recorded; only the second's are read beside their prior record")
        progress = {read["bundle"]: read["progress"] for read in register.reading(state)["reads"]}
        assert progress[D.name_of(second)]["judged"] == 2 and progress[D.name_of(second)]["laws"] == 2
        full = D.of_folder(repo, blobs=None, import_folder=folder)
        decided = {entry["law"]: entry["trail"].get("read_again") for entry in full["laws"]}
        assert {law: decided[law]["prior"] for law in (a1, a2, b1, b2)} == {a1: False, a2: False, b1: True, b2: True}, (
            "each law's trail says whether its own record was prior, not whether the last dex read in was")
