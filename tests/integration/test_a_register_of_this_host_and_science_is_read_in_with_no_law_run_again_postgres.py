from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]
ELSEWHERE = "ffffffffffff"


def _recorded(found: dict) -> dict:
    return dict(json.loads(json.dumps(found)), scheme="916",
                numbers={start: {"mean_degree": [7.0, 0.1]} for start in found["starts"]})


def _register(work: Path, folder: Path, laws, classed: dict, *, hosts: list[str], one_seed=()) -> Path:
    from graph_scale_dynamics.operations import dex as D
    bundle = work / "study_182_2026-12-01T10-15-43Z"
    (bundle / "tables").mkdir(parents=True)
    (bundle / "study.json").write_text(json.dumps({"study_id": "182", "built_utc": "2026-12-01T10:15:43Z",
                                                   "build_number": 914, "science": T._science()}))
    with gzip.open(bundle / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for i, (code, law, spec, score) in enumerate(laws):
            handle.write(json.dumps({"campaign_id": "8", "candidate_id": law, "code": code, "spec": spec,
                                     "law_score": {"score": score}, "graph": i + 1}) + "\n")
    (bundle / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": []}))
    part = D.read_part(bundle)
    part["chains"] = [{"law": law, "n": 64, "seed": 0, "replicate": 0, "chain": 0, "init": "empty", "moves": 64000,
                       "ran": True, "accepted_moves": 9, "final_edges": 9, "peak_edges": 9, "max_degree": 3,
                       "work_units": 9, "termination": "certified", "science": T._science()["sha256"],
                       "source": part["name"], "study": "182", "host": hosts[0]} for _c, law, _s, _score in laws]
    for _code, law, _spec, _score in laws:
        part["laws"][law]["fingerprint"] = T._print()
        part["laws"][law]["conditions"] = _recorded(classed[law])
        if law in one_seed:
            part["laws"][law]["conditions"]["numbers"] = {
                start: {"mean_degree": [7.0, None], "d_s": [2.0, None]} for start in classed[law]["starts"]}
    part["hosts"] = {host: {"contract": "gsd-host-1", "cpu": "a test host"} for host in hosts}
    made = D.merge([part], science=T._science(), made_by={"study": "182", "build": 918, "folder": "study 182's folder"})
    return D.write(made, folder, "182")


def _three(tmp_path, var, hosts, one_seed=()):
    from graph_scale_dynamics.operations import study
    k1, k1_spec = T._law(T.KEEPS, 0.188203)
    c1, c1_spec = T._law(T.CHANGES, 0.2)
    c2, c2_spec = T._law(T.CHANGES, 0.21)
    laws = [("S176-C12-G1", k1, k1_spec, 27), ("S176-C11-G7", c1, c1_spec, 1), ("S176-C11-G8", c2, c2_spec, 1)]
    changer = T._conditions(empty="empty", bcc="kept", tesseract="another")
    classed = {k1: T._conditions(empty="empty", bcc="kept", tesseract="dark"), c1: changer, c2: dict(changer)}
    dropped = _register(tmp_path / "work", study.make_import_folder(var), laws, classed, hosts=hosts,
                        one_seed={law for code, law, _s, _score in laws if code in one_seed})
    return k1, c1, c2, classed, dropped


class Log:
    def write(self, *_a, **_k) -> None:
        return None


def _controller_pass(repo, campaign) -> dict:
    from graph_scale_dynamics.services.controller.engine_campaign import run_engine_campaign
    row = repo.campaign(str(campaign))
    return run_engine_campaign(repo, Log(), {"campaign_id": str(campaign), "spec": row["spec"]})


def _states(repo, campaign) -> dict[str, tuple[str, str]]:
    return {str(row["candidate_id"]): (str(row["state"]), str(row["state_reason"] or "")) for row in repo.conn.execute(
        "SELECT candidate_id,state,state_reason FROM campaign_candidates WHERE campaign_id=?", (str(campaign),)).fetchall()}


def _jobs(repo, campaign, law=None) -> int:
    if law is None:
        return int(repo.conn.execute("SELECT COUNT(*) AS c FROM jobs WHERE campaign_id=?", (str(campaign),)).fetchone()["c"])
    return int(repo.conn.execute("SELECT COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=?",
                                 (str(campaign), str(law))).fetchone()["c"])


def test_no_law_is_run_again_the_classes_come_from_the_record_and_a_zone_s_centre_runs_when_it_is_chosen(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import (dex_check, dex_groups, focus, modes, register, study, study_seed,
                                                 zone_choice, zone_search)
    from graph_scale_dynamics.research import perturb as P
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "183" / "main" / "var"
    k1, c1, c2, classed, dropped = _three(tmp_path, var, [register.host_here()])
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: T._print())
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: json.loads(json.dumps(classed.get(law))))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="183", log=lambda *_a: None)
        state = focus.load(repo)
        home = study_seed.campaign_of(state)
        taken = state["register"]
        assert taken["mode"] == register.AS_RECORDED and taken["held"] == 3 and taken["bundle"] == D.name_of(dropped)
        assert "no law run again" in taken["why"] and register.host_here() in taken["why"]
        assert _states(repo, home) == {law: (register.HELD_STATE, "") for law in (k1, c1, c2)}, (
            "every law the register holds a reading of is held in the dex's campaign, none proposed to the fleet")
        assert all(register.is_held(repo, state, home, law) for law in (k1, c1, c2))
        assert {entry["verdict"] for entry in state["dex_check"]["laws"].values()} == {zone_choice.CARRIED}
        passed = _controller_pass(repo, home)
        assert passed["admitted"] == 0 and not any(passed["decisions"].values()) and _jobs(repo, home) == 0, (
            "the controller's own pass admits none of them and queues nothing")
        monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked["checked"] == 0 and checked["owed"] == 0 and _jobs(repo, home) == 0, (
            "the check has nothing to judge and has queued nothing")
        assert state["dex_check"]["counts"]["carried"] == 3 and state["dex_check"]["counts"]["confirmed"] == 0
        groups = state["dex_groups"]
        assert groups["laws"] == 3 and groups["as_recorded"] == 3 and groups["compared"] == 0 and not groups["differs"]
        held = dex_groups.conditions(repo)
        assert all(held[law][dex_groups.TAKEN] == register.AS_RECORDED and held[law]["numbers"] for law in (k1, c1, c2)), (
            "the reading of each law's starts is the record's, marked as taken from it")
        assert sorted(groups["second"]["bought"]) == sorted([c1, c2]) and checked["chosen"] is None, (
            "the record holds no reading one size up: that one is bought, on one seed, as a new reading")
        edges = str(state["campaigns"]["E"])
        assert _jobs(repo, edges, c1) == 5 and _jobs(repo, home) == 0
        assert "read in as recorded and not run again" in dex_check.words(state)
        sync = dex_groups.sync(repo, state)
        assert sync["register"]["mode"] == register.AS_RECORDED and sync["phases"][0]["run_here"] == 0
        assert sync["phases"][0]["counts"]["carried"] == 3 and sync["phases"][0]["by_n"][0]["seeds"] == 0
        assert sync["phases"][0]["title"].startswith("read in as recorded")
        above = {c1: {"n": 16384, "read": True, "seeds": 1, "states": {"empty": "empty", "bcc": "kept", "tesseract": "another"}},
                 c2: {"n": 16384, "read": True, "seeds": 1, "states": {"empty": "empty", "bcc": "kept", "tesseract": "kept"}}}
        monkeypatch.setattr(dex_groups, "above_of", lambda _repo, _campaign, law, _plan: above.get(law))
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked["chosen"] == "S176-C11-G7" and state["zone_chosen"]["chosen"]["members"] == [c1]
        centre = {"spec": None}

        def reading(_repo, campaign, law, n):
            if str(campaign) == str(home):
                return None
            spec = (repo.candidate(law, campaign) or {}).get("spec") or {}
            if centre["spec"] is None or len(spec.get("terms") or []) != len(centre["spec"]["terms"]):
                return {"kind": "moved", "curves": {}, "conditions": T._conditions(n, empty="empty", bcc="dark", tesseract="dark")}
            for path in P.parameters(centre["spec"]):
                if path[0] != "terms":
                    continue
                was, now = P.value_of(centre["spec"], path), P.value_of(spec, path)
                if not -T.DOWN < (now - was) / was < T.UP:
                    return {"kind": "moved", "curves": {},
                            "conditions": T._conditions(n, empty="empty", bcc="kept", tesseract="dark")}
            return {"kind": "moved", "curves": {}, "print": T._print(),
                    "conditions": T._conditions(n, empty="empty", bcc="kept", tesseract="another")}

        monkeypatch.setattr(zone_search, "reading", reading)
        focus.step(repo, force=True)
        current = focus.load(repo)["current"]
        assert current["law"] == c1 and str(current["of"]) == str(home)
        centre["spec"] = focus._spec_of(repo, current["of"], current["law"])
        assert zone_search.as_recorded(repo, focus.load(repo), current)["kind"] == zone_search.RECORDED_KIND
        for _ in range(60):
            focus.step(repo, force=True)
            state = focus.load(repo)
            if state.get("current") is None or state["current"].get("stage") in focus.ENDED:
                focus.step(repo, force=True)
                state = focus.load(repo)
                break
        done = state["done"][-1]
        assert done["stage"] == focus.MAPPED, done.get("why")
        search = done["search"]
        assert search["centre"]["read_in"] == edges and search["centre"]["kind"] == "moved", (
            "the centre is read where its steps run, not taken from the record")
        assert _jobs(repo, edges, c1) > 5 and _jobs(repo, home) == 0, (
            "a zone's centre is run when its zone is chosen, in the campaign its steps run in; the dex's campaign "
            "has still run nothing")
        assert search["verified"]["how"] == register.WITHIN_TOLERANCE and search["verified"]["here"]
        assert state["register"]["verified"][c1]["how"] == register.WITHIN_TOLERANCE
        assert state["zones"][-1]["verified"]["here"] and state["zones"][-1]["confirm_n"] == 16384

        asked = register.verify_again(repo, state)
        focus.save(repo, state)
        assert asked["released"] == 2 and sorted(asked["laws"]) == sorted([k1, c2]), (
            "one reading of every zone not yet read here; the zone whose centre was just read is left alone")
        assert all(register.is_held(repo, state, home, law) for law in (k1, c1, c2)), (
            "no law's state is moved: the dex's campaign holds each as the record brought it")
        passed = _controller_pass(repo, home)
        assert passed["admitted"] == 0 and _jobs(repo, home) == 0
        assert _jobs(repo, edges, k1) == 4 * 3 and {a["campaign"] for a in register.verifying(state).values()} == {edges}, (
            "a law read again is bought whole, every size to the check's on every seed, where the zones' steps run")
        whole_before = zone_search.run_whole(repo, edges, k1, 4096)
        assert whole_before is None, "its run is not whole while a seed is queued"
        dex_check.keep(repo, var.parent, blobs=None, force=True)
        assert sorted(register.verifying(focus.load(repo))) == sorted([k1, c2]), "nothing is judged before its run is whole"
        state = focus.load(repo)
        assert sorted(register.verifying(state)) == sorted([k1, c2])
        assert modes.zone_work(state) == "2 zones of the register read again here"
        assert state["dex_check"]["laws"][k1]["verdict"] == zone_choice.CARRIED, "its recorded reading stands meanwhile"
        recorded = D.read_part(dropped)["chains"]
        monkeypatch.setattr(zone_search, "run_whole", lambda *_a: {4096: {"done": 3}})
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            dict(row, source="study 183's folder") for row in recorded if row["law"] in wanted])
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked["checked"] == 2 and not register.verifying(state)
        assert state["dex_check"]["laws"][k1]["verdict"] == zone_choice.CONFIRMED
        assert state["dex_check"]["laws"][k1]["read_in"] == edges
        assert state["register"]["verified"][k1]["how"] == register.TO_THE_BIT and state["register"]["verified"][k1]["here"]
        assert dex_groups.conditions(repo)[k1].get(dex_groups.TAKEN) is None and dex_groups.conditions(repo)[k1][dex_groups.WHOLE], (
            "a law run here is read here, from its whole reading")
        shown = register.reading(state)
        assert shown["verified"] == {register.TO_THE_BIT: 2, register.WITHIN_TOLERANCE: 1, register.OTHERWISE: 0}
        assert register.verify_again(repo, state)["released"] == 0, "nothing is left to read again"

        made = D.of_folder(repo, blobs=None, import_folder=var.parent / "import", build=918)
        document = D.document(made)
        assert document["check"]["mode"] == register.AS_RECORDED and document["made_by"]["host"] == register.host_here()
        mapped = [zone for zone in document["zones"] if zone["status"] == register.MAPPED]
        assert [zone["centre"] for zone in mapped] == [c1] and mapped[0]["verified"]["here"]
        assert all(zone["verified"]["here"] for zone in document["zones"] if set(zone["laws"]) & {k1, c1, c2})
        rows = D.registered(made)["readings"]
        assert rows and all(row["here"] is False and row["via"] == D.name_of(dropped) for row in rows), (
            "a reading the register brought is marked imported, with the file it came from")
        assert document["counts"]["here"] == 0 and document["counts"]["imported"] == len(rows)
        from graph_scale_dynamics.operations import zone_live
        from graph_scale_dynamics.services.api import focus_route
        assert register.top_of(repo) is None
        D.write_folder(repo, var.parent, blobs=None, build=919)
        shown = focus_route.top(repo)["register"]
        assert shown["home"] == home and shown["of"] == len(document["zones"]) and shown["counts"]["zones"] == shown["of"]
        mapped_row = next(zone for zone in shown["zones"] if zone["status"] == register.MAPPED)
        assert mapped_row["verified"]["here"] and [term["op"] for term in mapped_row["terms"]], (
            "the Top page reads the register the dex was written from: a zone, whether a run here verified it, its terms")
        assert all(term["coeff"]["c0"] is not None for term in mapped_row["terms"])
        live = zone_live.reading(repo, state)
        assert all(isinstance(row.get("terms"), list) for row in live["running"] + live["laws"]), (
            "every row of the work list carries its law's terms, so a term named by its number can be drawn")


def test_a_register_of_another_host_has_one_reading_a_zone_run_here_before_any_zone_is_chosen(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, dex_groups, focus, register, study, study_seed, zone_choice
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "183" / "main" / "var"
    k1, c1, c2, classed, dropped = _three(tmp_path, var, [ELSEWHERE])
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: T._print())
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: json.loads(json.dumps(classed.get(law))))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="183", log=lambda *_a: None)
        state = focus.load(repo)
        home = study_seed.campaign_of(state)
        assert state["register"]["mode"] == register.ONE_A_ZONE and ELSEWHERE in state["register"]["why"]
        assert all(register.is_held(repo, state, home, law) for law in (k1, c1, c2))
        monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked["owed"] == 2 and checked["chosen"] is None and state.get("zone_chosen") is None
        assert sorted(register.verifying(state)) == sorted([k1, c1]), (
            "the two changers are one zone: one of them is run, the other stays as recorded")
        edges = str(state["campaigns"]["E"])
        assert _jobs(repo, edges, c1) == 4 * 3 and _jobs(repo, edges, k1) == 4 * 3 and _jobs(repo, edges, c2) == 0
        assert _jobs(repo, home) == 0 and all(register.is_held(repo, state, home, law) for law in (k1, c1, c2))
        assert (state["dex_groups"].get("second") or {}).get("bought") in (None, {}), (
            "nothing is bought one size up before the zones' readings are back")
        assert sorted(dex_check.to_judge(repo, state)) == sorted([k1, c1]) == sorted(dex_check.owed(repo, state))
        recorded = D.read_part(dropped)["chains"]
        from graph_scale_dynamics.operations import zone_search
        monkeypatch.setattr(zone_search, "run_whole", lambda *_a: {4096: {"done": 3}})
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            dict(row, source="study 183's folder") for row in recorded if row["law"] in wanted])
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked["checked"] == 2 and not register.verifying(state)
        assert {law: entry["verdict"] for law, entry in state["dex_check"]["laws"].items()} == {
            k1: zone_choice.CONFIRMED, c1: zone_choice.CONFIRMED, c2: zone_choice.CARRIED}
        assert {law: entry["how"] for law, entry in state["register"]["verified"].items()} == {
            k1: register.TO_THE_BIT, c1: register.TO_THE_BIT}
        assert sorted(state["dex_groups"]["second"]["bought"]) == sorted([c1, c2]), "then the zoning goes on as before"


def test_an_older_dex_is_read_in_as_before_every_law_run_again(isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, register, study, study_seed
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "183" / "main" / "var"
    k1, k1_spec = T._law(T.KEEPS, 0.188203)
    c1, c1_spec = T._law(T.CHANGES, 0.2)
    T._dex(tmp_path / "work", study.make_import_folder(var), [("S176-C12-G1", k1, k1_spec, 27),
                                                             ("S176-C11-G7", c1, c1_spec, 1)])
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="183", log=lambda *_a: None)
        state = focus.load(repo)
        home = study_seed.campaign_of(state)
        assert state["register"]["mode"] == register.EVERY_LAW and "an older dex" in state["register"]["why"]
        assert {found[0] for found in _states(repo, home).values()} == {"PROPOSED"}, "every law is proposed to the fleet"
        assert not (state.get("dex_check") or {}).get("laws"), "no law is judged before it has run"
        assert register.central_laws(state) == set()


def test_a_reading_the_record_made_from_one_seed_is_run_again_here_and_no_zone_is_chosen_before_it_reads(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, dex_groups, focus, register, study, study_seed, zone_choice
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "183" / "main" / "var"
    k1, c1, c2, classed, dropped = _three(tmp_path, var, [register.host_here()], one_seed=("S176-C11-G8",))
    seeded = D.seeding(D.read_part(dropped))
    assert seeded["one_seed"] == [c2] and sorted(seeded["recorded"]) == sorted([k1, c1, c2])
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: T._print())
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: json.loads(json.dumps(classed.get(law))))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="183", log=lambda *_a: None)
        state = focus.load(repo)
        home = study_seed.campaign_of(state)
        taken = state["register"]
        assert taken["mode"] == register.AS_RECORDED and taken["one_seed"] == [c2] and taken["held"] == 2
        assert "1 law the record read from one seed is run again here and read whole" in taken["why"]
        assert _states(repo, home) == {k1: (register.HELD_STATE, ""), c1: (register.HELD_STATE, ""), c2: ("PROPOSED", "")}
        assert sorted(state["dex_check"]["laws"]) == sorted([k1, c1]), "the law run again has no verdict before it ran"
        assert _controller_pass(repo, home)["admitted"] == 1 and _jobs(repo, home, c2) > 0 and _jobs(repo, home, k1) == 0
        monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked["owed"] == 1 and checked["chosen"] is None and state.get("zone_chosen") is None
        assert "1 law the record holds no whole reading of is run here first" in dex_check.words(state)
        recorded = D.read_part(dropped)["chains"]
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            dict(row, source="study 183's folder") for row in recorded if row["law"] in wanted])
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert checked["checked"] == 1 and checked["owed"] == 0
        assert {law: entry["verdict"] for law, entry in state["dex_check"]["laws"].items()} == {
            k1: zone_choice.CARRIED, c1: zone_choice.CARRIED, c2: zone_choice.CONFIRMED}
        held = dex_groups.conditions(repo)
        assert held[c2].get(dex_groups.TAKEN) is None and held[c2][dex_groups.WHOLE], "read here, from its whole reading"
        assert held[c1][dex_groups.TAKEN] == register.AS_RECORDED
