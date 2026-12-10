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


def _prior_dex(work: Path, folder: Path, laws, classed: dict, host: str) -> Path:
    from graph_scale_dynamics.operations import dex as D
    bundle = work / "study_187_2026-12-06T21-35-43Z"
    (bundle / "tables").mkdir(parents=True)
    (bundle / "study.json").write_text(json.dumps({"study_id": "187", "built_utc": "2026-12-06T21:35:43Z",
                                                   "build_number": 969, "science": T._science()}))
    with gzip.open(bundle / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for i, (code, law, spec, score) in enumerate(laws):
            handle.write(json.dumps({"campaign_id": "8", "candidate_id": law, "code": code, "spec": spec,
                                     "law_score": {"score": score}, "graph": i + 1}) + "\n")
    (bundle / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": [
        {"name": "R13", "number": 13, "kind": "kept", "laws": [law for _c, law, _s, _score in laws], "labels": [],
         "members": len(laws), "ranges": {}}]}))
    part = D.read_part(bundle)
    part["chains"] = [{"law": law, "n": 64, "seed": seed, "replicate": 0, "chain": "empty", "init": "empty",
                       "moves": 64 * 30, "ran": True, "accepted_moves": 9, "final_edges": 9, "peak_edges": 9,
                       "max_degree": 3, "work_units": 9, "termination": None, "science": T._science()["sha256"],
                       "source": part["name"], "study": "187", "host": host}
                      for _c, law, _s, _score in laws for seed in (3, 4, 5)]
    for _code, law, _spec, _score in laws:
        part["laws"][law]["fingerprint"] = T._print()
        part["laws"][law]["conditions"] = dict(json.loads(json.dumps(classed[law])), scheme="916", numbers={
            start: {"mean_degree": [7.0, 0.1]} for start in classed[law]["starts"]})
    part["hosts"] = {host: {"contract": "gsd-host-1", "cpu": "a test host"}}
    made = D.merge([part], science=T._science(), made_by={"study": "187", "build": 969,
                                                          "folder": "study 187's folder"})
    return D.write(made, folder, "187")


def test_a_dex_whose_runs_carry_no_verdict_is_read_in_as_unverified_prior_and_none_of_it_is_written_out(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, dex_groups, focus, register, study, study_seed, zone_choice
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "185" / "main" / "var"
    k1, k1_spec = T._law(T.KEEPS, 0.188203)
    c1, c1_spec = T._law(T.CHANGES, 0.2)
    laws = [("S187-Z13-G0", k1, k1_spec, 27), ("S187-Z13-G1", c1, c1_spec, 3)]
    classed = {k1: T._conditions(empty="empty", bcc="kept", tesseract="dark"),
               c1: T._conditions(empty="empty", bcc="kept", tesseract="another")}
    dropped = _prior_dex(tmp_path / "work", study.make_import_folder(var), laws, classed, register.host_here())
    here = {k1: T._conditions(empty="empty", bcc="kept", tesseract="another"),
            c1: T._conditions(empty="empty", bcc="dark", tesseract="another")}
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: T._print())
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: json.loads(json.dumps(here.get(law))))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="185", log=lambda *_a: None)
        state = focus.load(repo)
        home = study_seed.campaign_of(state)
        taken = register.latest(state)
        assert taken["mode"] == register.PRIOR and taken["held"] == 0 and taken["bundle"] == D.name_of(dropped)
        assert "2 laws with readings are unverified prior data" in taken["why"]
        rows = {str(row["candidate_id"]): str(row["state"]) for row in repo.conn.execute(
            "SELECT candidate_id,state FROM campaign_candidates WHERE campaign_id=?", (str(home),)).fetchall()}
        assert sorted(rows) == sorted([k1, c1]) and register.HELD_STATE not in rows.values(), (
            "every law of the record is run here again, none held as recorded")
        assert not [region for region in state.get("regions") or [] if region.get("seeded_from")], (
            "a zone of the record is not taken as mapped")
        assert not [done for done in state.get("done") or [] if done.get("seeded")]
        record = next(r for r in study_seed.records(state) if r["bundle"] == D.name_of(dropped))
        assert record["prior"]["laws"] == 2 and record["laws"] == {}, "no prior score is carried as a score"
        recorded = D.read_part(dropped)["chains"]
        longer = [dict(row, source="study 185's folder", moves=int(row["moves"]) * 4, certified=True,
                       certified_under="gsd-certified-3") for row in recorded]
        monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            row for row in longer if row["law"] in wanted])
        dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        judged = state["dex_check"]["laws"]
        assert {law: entry["verdict"] for law, entry in judged.items()} == {k1: zone_choice.READ, c1: zone_choice.READ}
        assert all(entry["prior"] for entry in judged.values()) and state["dex_check"]["counts"]["denied"] == 0, (
            "a law whose run here goes on past its prior record's end is read, never denied")
        assert not (state["dex_check"].get(dex_check.LONGER) or {}), "no longer chain is bought to match a prior run"
        assert "read here beside an unverified prior record" in dex_check.words(state)
        groups = state["dex_groups"]
        assert groups["laws"] == 2 and groups["as_recorded"] == 0
        held = dex_groups.conditions(repo)
        assert held[k1]["starts"]["tesseract"]["state"] == "another" and held[c1]["starts"]["bcc"]["state"] == "dark", (
            "each law is classed by its reading here, not the record's")
        assert all(held[law].get(dex_groups.TAKEN) is None for law in (k1, c1))
        sync = dex_groups.sync(repo, state)
        assert sync["phases"][0]["title"].startswith("read in as unverified prior")
        assert sync["phases"][0]["counts"]["read"] == 2
        full, written = D.of_folder_and_export(repo, blobs=None, import_folder=dropped.parent)
        assert not [row for row in full["chains"] if row.get("source") == D.name_of(dropped)], (
            "no run of the record crosses into what the folder holds")
        assert written["held_back"]["prior"]["laws"] == 2 and written["held_back"]["prior"]["chains"] == 6
        assert any(line.startswith("2 laws read in as unverified prior") for line in written["changes"]["words"])
        sighted = {str(entry["law"]): entry for entry in full["laws"]}
        assert all(one.get("score") is None for law in (k1, c1) for one in sighted[law]["seen"]
                   if one.get("source") == D.name_of(dropped)), "the record's score is never written as a score"
        healed = written["heals"]
        assert [log["record"] for log in healed] == [D.name_of(dropped)] and full["heals"] == healed, (
            "the record read in as prior is healed at every write of the folder's dex")
        assert sum(row["unread"] for row in healed[0]["by_size"].values()) == healed[0]["seeds"] == 6
        unread = healed[0]["unread"]
        from graph_scale_dynamics.operations import dex_check as DCK
        from graph_scale_dynamics.operations import study_seed as SS
        level = DCK.level_of(repo.campaign(SS.campaign_of(state))["spec"])[1]
        assert unread["level"] == level and unread["seeds"] == 3 and sum(unread["reasons"].values()) == 6, (
            "each unread seed says why, against the read-in's own size and seeds")
        assert any(line.startswith(f"{D.name_of(dropped)} healed at this write: 6 seeds") for line in
                   written["changes"]["words"])
        from graph_scale_dynamics.operations import heal
        monkeypatch.setattr(heal, "at_write", lambda record, own, **_bounds: {
            "record": record.get("name"), "seeds": 6, "by_size": {}, "denied": [k1]})
        full, written = D.of_folder_and_export(repo, blobs=None, import_folder=dropped.parent)
        assert k1 in {str(entry["law"]) for entry in full["laws"]}
        assert k1 not in {str(entry["law"]) for entry in written["laws"]} and written["held_back"]["differ_count"] >= 1, (
            "a law with a seed of the record that differs here is held back until it is read again")
