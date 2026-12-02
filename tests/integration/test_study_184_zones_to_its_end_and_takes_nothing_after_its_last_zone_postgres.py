from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]
CURVED = dict(T.KEEPS, terms=[{"coeff": {"c0": 1.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 6}},
                              {"coeff": {"c0": -0.0208333333333, "scale": "one"}, "op": "ollivier_curvature", "params": {}}])


class _Quiet:
    def write(self, *_a, **_k):
        return None


def test_the_zoning_of_study_184_ends_with_a_law_it_cannot_run_and_the_push_and_the_blind_draw_follow(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import score_board
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import (dex_check, dex_groups, focus, modes, step_parts, study, study_seed,
                                                 zone_choice, zone_search, zoning)
    from graph_scale_dynamics.research import perturb as P
    from graph_scale_dynamics.services.controller import engine_campaign
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "184" / "main" / "var"
    k1, k1_spec = T._law(T.KEEPS, 0.188203)
    c1, c1_spec = T._law(T.CHANGES, 0.2)
    curved, curved_spec = T._law(CURVED, 4.0)
    laws = [("S176-C12-G1", k1, k1_spec, 27), ("S176-C11-G7", c1, c1_spec, 1), ("S176-C15-G7", curved, curved_spec, 1)]
    dropped = T._dex(tmp_path / "work", study.make_import_folder(var), laws)
    classed = {k1: T._conditions(empty="empty", bcc="kept", tesseract="dark"),
               c1: T._conditions(empty="empty", bcc="kept", tesseract="another")}
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: T._print() if law in classed else None)
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: json.loads(json.dumps(classed.get(law))))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="184", log=lambda *_a: None)
        recorded = D.read_part(dropped)["chains"]
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            dict(row, source="study 184's folder") for row in recorded if row["law"] in wanted and row["law"] != curved])
        above = {c1: {"n": 16384, "read": True, "seeds": 1, "states": {"empty": "empty", "bcc": "kept", "tesseract": "another"}}}
        monkeypatch.setattr(dex_groups, "above_of", lambda _repo, _campaign, law, _plan: above.get(law))
        dex_check.keep(repo, var.parent, blobs=None, force=True)
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        assert dex_check.zones_only(state), "study 184's own plan: its focus takes zones and nothing else"
        assert checked["chosen"] == "S176-C11-G7", checked
        said = dex_check.cannot(state)
        assert list(said) == [curved] and "ollivier_curvature" in said[curved], "named before the first zone is taken"
        synced = dex_groups.sync(repo, state)
        first = synced["phases"][0]
        assert first["cannot"] == 1 and [x["law"] for x in first["cannot_laws"]] == [curved]
        assert first["run_here"] == 2 and all(row["seeds"] == 2 * synced["seeds"] for row in first["by_n"]), (
            "on study 184 the check owed the seeds of the law it cannot run and said they were left for ever")
        assert sum(row["by_record"] for row in first["by_n"]) == 0 and "run_here_laws" not in first
        assert [phase["key"] for phase in synced["timeline"]] == [key for key, _name in dex_groups.PHASES]
        assert synced["now"] == "zone" and synced["timeline"][1]["state"] == "done", synced["timeline"]
        dex_campaign = str(study_seed.campaign_of(state))
        engine_campaign._stop(DecisionStore(repo, _Quiet(), repo.campaign(dex_campaign)), dex_campaign, curved,
                              "invalid_spec", said[curved], {"problems": [said[curved]]})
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
            if state.get("zones"):
                break
        assert [z["stage"] for z in state["zones"]] == [focus.MAPPED], [z.get("why") for z in state["zones"]]
        central = state["zones"][0]["central"]
        assert central["label"] == "S184-Z1-G0"
        monkeypatch.setattr(score_board, "board", lambda repo, campaign_id: {
            "scores": {central["law"]: {"score": 9}} if str(campaign_id) == str(state["campaigns"][focus.NEIGHBOURS]) else {}})
        for _ in range(3):
            assert focus.step(repo, force=True) is not None, (
                "on study 183 this step raised: the one free law was the law the engine had stopped with no size")
        state = focus.load(repo)
        assert state["current"] is None and not state.get("aside") and state["lists"][focus.FOCUS_LIST] == []
        assert focus.failing(repo) is None and not step_parts.failing(state) and not step_parts.ever_failed(state)
        found = state["zoning"]
        assert found["done"] and found["done_utc"], found["said"]
        assert found["by"][zoning.CANNOT] == 1 and found["by"][zoning.UNREAD] == 0 and found["by"][zoning.MAPPED] == 1
        assert found["said"] == "the zoning is done: every law is 1 parked, 1 mapped, 1 cannot run here"
        assert [e["zoning"] for e in state["events"] if e.get("zoning")] == ["done"]
        assert modes.zone_work(state) is None, "the zone search has no work left to hold the fleet with"
        mode = modes.compute(repo, state)
        assert mode["mode"] == modes.PUSH and mode["beside"] == modes.BLIND and mode["laws"] == [central["law"]], mode
        blind = [str(c["campaign_id"]) for c in repo.all_campaigns() if modes.kind_of(c.get("spec")) == modes.BLIND]
        assert blind and set(blind) <= set(mode["campaigns"]), (
            "the zones' central law is pushed and the blind draw runs beside it: on study 183 its 591 runs waited behind "
            "a zone that never ended")
