from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T
from tests.support.starts import EVERY

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]


def test_the_laws_not_parked_are_read_at_16_384_on_one_seed_and_the_zones_are_drawn_from_what_holds(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import (dex_check, dex_groups, focus, modes, push_ladder, scouts, study, universality,
                                                 zone_choice, zone_search, zoning)
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "183" / "main" / "var"
    k1, k1_spec = T._law(T.KEEPS, 0.188203)
    c1, c1_spec = T._law(T.CHANGES, 0.2)
    c2, c2_spec = T._law(T.CHANGES, 0.21)
    laws = [("S176-C12-G1", k1, k1_spec, 27), ("S176-C11-G7", c1, c1_spec, 1), ("S176-C11-G8", c2, c2_spec, 1)]
    dropped = T._dex(tmp_path / "work", study.make_import_folder(var), laws)
    changer = T._conditions(empty="empty", bcc="kept", tesseract="another")
    classed = {k1: T._conditions(empty="empty", bcc="kept", tesseract="dark"), c1: changer, c2: dict(changer)}
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: T._print())
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: json.loads(json.dumps(classed.get(law))))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="183", log=lambda *_a: None)
        recorded = D.read_part(dropped)["chains"]
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            dict(row, source="study 183's folder") for row in recorded if row["law"] in wanted])
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert S.in_force(state) == "916" and state["plan"]["search"]["second_n"] == 16384, "the design's own plan"
        assert checked["chosen"] is None and state.get("zone_chosen") is None, (
            "no zone is chosen before the laws that are not parked are read at the second size")
        second = state["dex_groups"]["second"]
        assert (second["wanted"], second["read"], second["waiting"]) == (2, 0, 2) and sorted(second["bought"]) == sorted([c1, c2])
        assert "before a zone is chosen" in dex_check.words(state) and "0 of 2 read" in dex_check.words(state)
        edges = str(state["campaigns"]["E"])
        seeds = {int(row["n"]): int(row["c"]) for row in repo.conn.execute(
            "SELECT n, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' GROUP BY n",
            (edges, c1)).fetchall()}
        assert seeds == dict.fromkeys((64, 256, 1024, 4096, 16384), len(EVERY)), "one seed of each start at every size up to 16,384"
        assert not repo.conn.execute("SELECT 1 FROM jobs WHERE campaign_id=? AND candidate_id=?", (edges, k1)).fetchall(), (
            "a law parked by its words at 4,096 is not bought before the zoning")
        assert zone_search.run_whole(repo, edges, c1, 16384) is None
        assert zone_search.why_not_whole(repo, edges, c1, 16384) == "N=64: 0 seed(s) running, 8 queued"
        assert dex_groups.above_of(repo, edges, c1, dex_groups.second_plan(state)) is None, "not read while a seed is queued"
        assert scouts.decided(repo, edges, 4096) == [] and scouts.blind_campaigns(repo), "the scouts' queries run here"
        assert scouts.tick(repo, force=True) is None and universality.keep(repo, state) is None
        assert push_ladder.others_have_work(repo, state) and modes.compute(repo, state)["mode"] == modes.ZONE
        above = {c1: {"n": 16384, "read": True, "seeds": 1, "states": {"empty": "empty", "bcc": "kept", "tesseract": "another"}},
                 c2: {"n": 16384, "read": True, "seeds": 1, "states": {"empty": "empty", "bcc": "kept", "tesseract": "kept"}}}
        monkeypatch.setattr(dex_groups, "above_of", lambda _repo, _campaign, law, _plan: above.get(law))
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        groups = state["dex_groups"]
        assert checked["chosen"] == "S176-C11-G7" and state["zone_chosen"]["chosen"]["members"] == [c1], (
            "c2's tesseract reads another at 4,096 and kept at 16,384: nothing of it holds but what it keeps, and it is parked")
        assert groups["offered"] == 1 and groups["parked"]["laws"] == 2 and groups["offered_first"] == 1
        assert groups["unsettled"] == {c2: ["tesseract"]} and groups["above"] == 2
        assert (groups["second"]["read"], groups["second"]["waiting"]) == (2, 0) and groups["second"]["done_utc"]
        assert (groups["second"]["starts_read"], groups["second"]["starts_unsettled"]) == (6, 1)
        names = sorted((zone["name"], zone["laws"], zone["parked"] is None) for zone in groups["zones"])
        assert names == sorted([("keeps bcc; the rest another dimension", [c1], True), ("keeps bcc", [k1], False),
                                ("keeps bcc", [c2], False)]), "one zone a settled class a term set"
        assert state["dex_check"]["done_utc"] and state["passed_over"] is not None
        assert not zoning.reading(state)["done"] and zoning.reading(state)["zones"]["left"] == 1
        later = dex_groups.keep(repo, var.parent, force=True)
        state = focus.load(repo)
        assert k1 in state["dex_groups"]["second"]["bought"], "once the zoning has begun the keepers are read too"
        assert later is None or later["laws"] == 3
        from graph_scale_dynamics.research import perturb as P
        centre = {"spec": None}

        def reading(_repo, campaign, law, n):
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
            return {"kind": "moved", "curves": {}, "conditions": T._conditions(n, empty="empty", bcc="kept", tesseract="another")}

        monkeypatch.setattr(zone_search, "reading", reading)
        focus.step(repo, force=True)
        current = focus.load(repo)["current"]
        centre["spec"] = focus._spec_of(repo, current["of"], current["law"])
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
        assert search["class"]["name"] == "keeps bcc; the rest another dimension", "the search carries its settled class"
        central = search["central"]
        assert central["label"] == "S183-Z1-G0" and state["names"][central["law"]] == "S183-Z1-G0", (
            "the central law of zone 1 is named for its zone, never by a hex")
        named = sorted(name for name in state["names"].values() if name != "S183-Z1-G0")
        assert named and all(name.startswith("S183-Z1-G") for name in named) and len(set(named)) == len(named)
        assert [entry["label"] for entry in state["pushed"]] == ["S183-Z1-G0"] and "until" not in state["pushed"][0], (
            "933: the zoning is done, so its class's central law goes on past 65,536 to the N limit")
        assert state["pushed"][0]["by"].startswith("class K") and len(state["class_pushes"]["classes"]) == 1
        assert all(edge.get("held") is not None for edge in search["edges"].values())
        assert scouts.search_laws(state), "the laws the search ran are there for the scouts to look at"
        assert scouts.tick(repo, force=True) is not None, "they are looked at; none has a reading here, none is a hit"
        assert not focus.load(repo).get("hits")
        found = zoning.keep(focus.load(repo))
        assert found["done"] and found["by"]["mapped"] == 1 and found["by"]["parked"] == 2, found["said"]
