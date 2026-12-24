from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest

from tests.support.starts import EVERY

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema")]

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -0.0113247, "scale": "one"}, "op": "degree_neighbor_gradient", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}
UP, DOWN = 0.57, 0.33


def _science():
    from graph_scale_dynamics.reporting import science_contract
    return science_contract.science()[0]


def _law(beta: float) -> tuple[str, dict]:
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize(dict(H12, dynamics=dict(H12["dynamics"], beta=beta)))
    return dsl.fingerprint(spec), spec


def _dex(work: Path, folder: Path, laws) -> Path:
    from graph_scale_dynamics.operations import dex as D
    bundle = work / "study_177_2026-11-26T19-33-48Z"
    (bundle / "tables").mkdir(parents=True)
    (bundle / "study.json").write_text(json.dumps({"study_id": "177", "built_utc": "2026-11-26T19:33:48Z",
                                                   "build_number": 885, "science": _science()}))
    with gzip.open(bundle / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for i, (code, law, spec) in enumerate(laws):
            handle.write(json.dumps({"campaign_id": "12", "candidate_id": law, "code": code, "spec": spec,
                                     "law_score": {"score": 1}, "graph": i + 1}) + "\n")
    (bundle / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": []}))
    part = D.read_part(bundle)
    part["chains"] = [{"law": law, "n": 64, "seed": 0, "replicate": 0, "chain": 0, "init": "empty", "moves": 64000,
                       "ran": True, "accepted_moves": 9, "final_edges": 9, "peak_edges": 9, "max_degree": 3,
                       "work_units": 9, "termination": "certified",
                       "seed_ended": "completed", "certified": True, "certified_under": "gsd-certified-3",
                       "science": _science()["sha256"],
                       "source": part["name"], "study": "177"} for _c, law, _s in laws]
    return D.write(D.merge([part], science=_science(), made_by={"study": "177", "build": 885}), folder, "177")


def test_the_first_zone_is_searched_by_stepping_and_halving_each_parameter_and_its_central_law_pushed(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, focus, push, study, study_seed, zone_search
    from graph_scale_dynamics.research import perturb as P
    from graph_scale_dynamics.scheduling import work_groups
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "178" / "main" / "var"
    laws = [("S176-C12-G1", *_law(0.188203)), ("S176-C12-G2", *_law(0.19)), ("S176-C12-G3", *_law(0.192))]
    dropped = _dex(tmp_path / "work", study.make_import_folder(var), laws)
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="178", log=lambda *_a: None)
        recorded = D.read_part(dropped)["chains"]
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        from graph_scale_dynamics.operations import zone_choice
        monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            dict(row, source="study 178's folder") for row in recorded if row["law"] in wanted])
        assert dex_check.keep(repo, var.parent, blobs=None, force=True)["chosen"] == "S176-C12-G2"
        held_state = focus.load(repo)
        assert held_state["plan"]["search"] == focus.plan(ROOT)["search"]
        assert (zone_search.confirm_to(held_state), zone_search.side_by_side(held_state),
                zone_search.ahead_depth(held_state)) == (65536, 2, 3), "the plan's three numbers of 914"
        assert zone_search.kinetic_lines(held_state) is False, "the plan steps no line on beta, locality or swap"
        held_state["plan"]["search"]["kinetic_lines"] = True
        focus.save(repo, held_state)
        centre = {}
        hold = {"confirm": True}

        def kind(campaign, law, n):
            if hold["confirm"] and int(n) == 16384:
                return None
            spec = (repo.candidate(law, campaign) or {}).get("spec") or {}
            if not centre or len(spec.get("terms") or []) != len(centre["spec"]["terms"]):
                return {"kind": "moved", "curves": {}}
            for path in P.parameters(centre["spec"]):
                was, now = P.value_of(centre["spec"], path), P.value_of(spec, path)
                change = (now - was) / was
                if not -DOWN < change < UP:
                    return {"kind": "moved", "curves": {}}
            return {"kind": "made", "curves": {}}

        from graph_scale_dynamics.observability import likeness
        held = repo.conn.execute("SELECT campaign_id, candidate_id FROM campaign_candidates LIMIT 1").fetchone()
        assert zone_search.reading(repo, held["campaign_id"], held["candidate_id"], 4096) is None, "unread: no reading"
        assert likeness.rows_of(repo, held["campaign_id"], held["candidate_id"]) == []
        version = repo.campaign_analysis_contract(str(held["campaign_id"]))
        for n in (256, 1024, 4096, 16384):
            repo.conn.execute("INSERT INTO rung_summaries(campaign_id,candidate_id,n,analysis_version,summary_json,"
                              "created_utc) VALUES(?,?,?,?,?,?)",
                              (held["campaign_id"], held["candidate_id"], n, version,
                               json.dumps({"mean_degree": {"mean": 4.0}, "d_s": {"mean": 1.5 * (n / 256) ** 0.25},
                                           "seeds": 3}), "2026-11-27T02:00:00Z"))
        rows = likeness.rows_of(repo, held["campaign_id"], held["candidate_id"])
        assert [row["n"] for row in rows] == [256, 1024, 4096, 16384]
        found = likeness.curves(rows, 4096)
        assert found["mean_degree"]["form"] == "constant" and found["d_s"]["form"] == "power"
        assert found["d_s"]["b"] == pytest.approx(0.25) and found["d_s"]["to_n"] == 4096
        repo.conn.execute("DELETE FROM rung_summaries WHERE campaign_id=? AND candidate_id=?",
                          (held["campaign_id"], held["candidate_id"]))
        monkeypatch.setattr(zone_search, "reading", lambda repo, campaign, law, n: kind(campaign, law, n))
        focus.step(repo, force=True)
        state = focus.load(repo)
        current = state["current"]
        assert current["chosen_by"] == focus.BY_ZONE and current["points"] == {} and "search" in current, (
            "the rule's zone is searched, no ring drawn")
        centre["spec"] = focus._spec_of(repo, current["of"], current["law"])
        for _ in range(60):
            focus.step(repo, force=True)
            state = focus.load(repo)
            if zone_search.aside(state):
                break
        assert [held["law"] for held in zone_search.aside(state)] == [current["law"]] and state["current"] is None, (
            "once its edges are bought at 16,384 the search steps aside: the focus is free for the next zone")
        assert state["zone_chosen"]["passed_over"] == 3 and state["zone_chosen"]["chosen"] is None, (
            "the next zone is chosen when it steps aside; here every law of the dex lies in the zone being read")
        assert focus.searching(state) and focus.interval_of(state) == focus.SEARCHING_INTERVAL_SECONDS == 5.0, (
            "while a search waits, in focus or aside, the focus steps every five seconds, not once a minute")
        waits = state["waits"]["zones"]
        assert [(w["label"], w["where"], w["stage"]) for w in waits] == [(current["label"], "beside it", "confirming")]
        assert waits[0]["on"]["to_n"] == 16384 and waits[0]["on"]["parts"]["an edge"] == 16, (
            "and the page is told what it waits on: two laws an edge, eight edges, to 16,384")
        assert waits[0]["on"]["parts"]["its centre at the confirm size"] == 1 and waits[0]["on"]["laws"] == 17
        assert waits[0]["on"]["queued"] > 0 == waits[0]["on"]["running"] and "queued" in state["waits"]["words"], (
            "with its seeds counted, running and queued: no fleet runs in this test")
        from graph_scale_dynamics.operations import modes
        assert "has its edges read" in modes.zone_work(state), "a search aside is zone work: the fleet stays with it"
        assert focus.place_of(state, current["law"])["how"].startswith("its edges being read")
        hold["confirm"] = False
        for _ in range(20):
            focus.step(repo, force=True)
            state = focus.load(repo)
            if any(entry["law"] == current["law"] for entry in state["done"]):
                break
        done = next(entry for entry in state["done"] if entry["law"] == current["law"])
        assert done["stage"] == focus.MAPPED, done.get("why")
        assert done["stepped_aside_utc"] and not zone_search.aside(state), "it ended where it stood, aside"
        assert sum(1 for z in state["zones_chosen"] if z["centre"] == current["law"]) == 1, (
            "and its zone was closed once: its end chose no zone a second time")
        search = done["search"]
        lines = search["lines"]
        assert (lines["beta +"]["lo"], lines["beta +"]["hi"]) == (0.55, 0.6), (
            "stepped out 10%, 20%, 40%, 80% and halved three times: the edge within an eighth of the step")
        assert (lines["beta -"]["lo"], lines["beta -"]["hi"]) == (0.325, 0.35)
        assert (lines["term 1 c0 +"]["lo"], lines["term 1 c0 -"]["hi"]) == (0.55, 0.35)
        assert lines["swap +"]["hi"] is None and "a share cannot leave 0 to 1" in lines["swap +"]["why"]
        assert lines["swap -"]["kinetic"] and lines["swap -"]["hi"] == 0.5 and "not at rest" in lines["swap -"]["why"], (
            "how the chain moves checked once at 50%: here it changes what the chain reaches")
        zone = state["zones"][-1]
        assert zone["at_rest"] is False and zone["beta"] == pytest.approx(centre["spec"]["dynamics"]["beta"])
        assert set(zone["box"]) == {"term 1 c0", "term 2 c0", "term 3 c0", "beta"} and zone["edges"]["beta +"]["hi_law"]
        assert all(edge["held"] for edge in search["edges"].values()), "every edge held at 16,384"
        assert search["stands"] == {"alike": 2, "of": 2, "share": state["plan"]["neighbourhood"]["confirm_share"]}
        central = search["central"]
        spec = focus._spec_of(repo, central["of"], central["law"])
        assert P.value_of(spec, ("terms", 0, "c0")) == pytest.approx(centre["spec"]["terms"][0]["coeff"]["c0"] * 1.1125)
        assert P.value_of(spec, ("dynamics", "beta")) == pytest.approx(centre["spec"]["dynamics"]["beta"] * 1.1125)
        assert P.value_of(spec, ("dynamics", "swap")) == pytest.approx(centre["spec"]["dynamics"]["move_mix"]["swap"])
        entry = next(e for e in push.entries(state) if e["law"] == central["law"])
        assert entry["until"] == 65536 == push.ceiling_of(state, central["law"]) == central["pushed_to"], (
            "a zone's central law is pushed to the plan's confirm_to, 65,536, and no further by itself")
        assert entry["by"].startswith("zone ") and central["law"] in state["contenders"], (
            "its central law joins the end of the push list, as the operator's own pushes do")
        assert push.laws(state)[-1] == central["law"] and push.laws(state)[0] == state["depth_now"]["law"], (
            "the law the depth worker holds stays first; the central law waits at the end until the operator moves it")
        edges = state["campaigns"][zone_search.EDGES]
        assert search["contract"] == zone_search.CONTRACT and search["centre"]["read_in"] == str(edges), (
            "the centre is judged as read where its steps are, on their seeds and sizes")
        assert repo.candidate(current["law"], edges) is not None
        assert search["centre_at_confirm"]["read_in"] == str(edges), (
            "at 16,384 the centre and its edges are read again where its steps are: no law is run again from 64")
        spec_e = repo.campaign(edges)["spec"]
        assert spec_e["ladder"] == [64, 256, 1024, 4096, 16384] and spec_e["study_design"]["focus"]["part"] == "E"
        assert zone_search.owned(spec_e) and not zone_search.owned(repo.campaign(current["of"])["spec"]), (
            "the search buys its own campaign's runs; no decision is made for them")
        assert work_groups.tier_of({"design_kind": "focus", "focus_part": "E"}) == work_groups.ZONE_TIER

        def sizes_of(law):
            return sorted({int(r["n"]) for r in repo.conn.execute(
                "SELECT n FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate'", (edges, law)).fetchall()})

        def seeds_at(law, n):
            return repo.conn.execute("SELECT COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=? "
                                     "AND kind='simulate'", (edges, law, int(n))).fetchone()["c"]

        edge = search["edges"]["beta +"]
        again = {current["law"]} | {e[side] for e in search["edges"].values() for side in ("lo_law", "hi_law") if e.get(side)}
        step = next(str(r["candidate_id"]) for r in repo.conn.execute(
            "SELECT candidate_id FROM campaign_candidates WHERE campaign_id=? ORDER BY candidate_id", (edges,)).fetchall()
            if str(r["candidate_id"]) not in again)
        assert sizes_of(step) == [64, 256, 1024, 4096] and seeds_at(step, 4096) == 3 * len(EVERY), (
            "a step is bought whole: every size to 4,096 queued at once, three seeds of every start each")
        for law in (current["law"], edge["lo_law"], edge["hi_law"]):
            assert sizes_of(law) == [64, 256, 1024, 4096, 16384] and seeds_at(law, 16384) == 3 * len(EVERY), (
                "an edge's two laws and the centre get 16,384 added to the runs they have")
        assert repo.candidate(step, edges)["state"] == "EXTENDING", "held by the search, never proposed to the engine"
        zone_campaign = str(state["campaigns"][focus.NEIGHBOURS])
        assert repo.candidate(edge["hi_law"], zone_campaign) is None, "no edge law is put into the zone campaign"
        bench = search["benchmark"]
        steps = [step for line in search["lines"].values() for step in line["steps"].values() if step.get("verdict")]
        assert steps and all(step["put_utc"] <= step["read_utc"] for step in steps), "a step says when it was bought and read"
        assert bench["pace"]["steps"]["read"] == len(steps) and bench["pace"]["steps"]["median_seconds"] is not None
        assert bench["pace"]["edges"]["read"] == len([e for e in search["edges"].values() if e.get("read_utc")]) > 0
        assert search["pace"] == bench["pace"], "and the page and the bundle carry the pace"
        rings = sum(count for _r, count in state["plan"]["neighbourhood"]["radii"])
        assert bench["ring_method"]["neighbours"] == rings and bench["ring_method"]["runs"] == rings * 3 * 5
        assert bench["calls"]["held"] == bench["calls"]["edges"] > 0
        assert done.get("region"), "the zone is placed as a region"
        assert study_seed.seeded_campaign(repo, "178") == current["of"]
        from graph_scale_dynamics.operations import law_place
        place = law_place.reading(repo, state, central["law"], central["of"])
        assert place["push"]["listed"] and place["push"]["to"] == 65536, "the law page is told where the push stands"
        assert [(row["n"], row["automatic"], row["run"], row["seconds"]) for row in place["cost"]["sizes"]] == [
            (64, True, False, None), (256, True, False, None), (1024, True, False, None), (4096, True, False, None)], (
            "938: no run of this law here yet: its four automatic rungs stand, and nothing deeper is priced")
        assert [zone["how"] for zone in place["zones"]] == ["its central law"] and place["zones"][0]["edges"] == 8
        from graph_scale_dynamics.operations import push
        assert place["runs"]["contract"] == push.RUNS_CONTRACT and [term["op"] for term in place["terms"]], (
            "920: the law page is told every seed's state at every size, and 919: the law's terms")
        rows = push.run_rows(repo, current["law"])
        assert rows and {"campaign_id", "n", "seed", "status", "tried", "spent", "started", "error"} <= set(rows[0])
        centre_runs = law_place.reading(repo, state, current["law"], current["of"])["runs"]
        assert centre_runs["sizes"] and all(len(size["seeds"]) >= 1 for size in centre_runs["sizes"])
        assert {seed["state"] for size in centre_runs["sizes"] for seed in size["seeds"]} <= set(push.RUN_STATES)
        assert {"probe_status", "probe_wall", "probe_since"} <= set(rows[0]), "939: each seed's probe is read beside its run"
        assert all("probe_seconds" in size and "ends_utc" in size for size in centre_runs["sizes"]), "939: a probe's time and an end"
        deepest = max(rows, key=lambda row: (int(row["n"]), str(row["campaign_id"])))
        ran, home = int(deepest["n"]), str(deepest["campaign_id"])
        seeds_before = {int(row["seed"]) for row in rows if int(row["n"]) == ran and str(row["campaign_id"]) == home}
        waited = sorted(seeds_before)[:3]
        first = focus.act(repo, {"do": "more_seeds", "law": current["law"], "campaign": home, "n": ran})
        assert first["seeds"] == dict.fromkeys(EVERY, waited) and first["put_first"] == first["queued"] == 3 * len(EVERY) and len(waited) == 3, "1146: the seeds that wait already go first, and no other is made"
        more = focus.act(repo, {"do": "more_seeds", "law": current["law"], "campaign": home, "n": ran})
        new = [max(seeds_before) + 1 + i for i in range(3)]
        assert more["did"] == "more_seeds" and more["seeds"] == dict.fromkeys(EVERY, new) and more["queued"] == 3 * len(EVERY), (
            "939: three new seeds of each start of a size the law ran, numbered after its last, once none waits that was not pressed for")
        again = {int(row["seed"]) for row in push.run_rows(repo, current["law"]) if int(row["n"]) == ran
                 and str(row["campaign_id"]) in (home, more["campaign"])}
        assert again >= seeds_before | set(new)
        marked = repo.conn.execute("SELECT DISTINCT requested_by FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=? "
                                   "AND seed>?", (more["campaign"], current["law"], ran, max(seeds_before))).fetchall()
        assert [row["requested_by"] for row in marked] == ["more seeds, on the operator's press"], (
            "944: a press is marked, run before any other work and never given back to the mode")
        one = focus.act(repo, {"do": "more_seeds", "law": current["law"], "campaign": home, "n": ran, "count": 1, "starts": ["cubic"]})
        assert one["seeds"] == {"cubic": [new[-1] + 1]} and one["queued"] == 1, "one more seed of one start, on a press for one"
        for wrong in (0, 4, True, "3"):
            with pytest.raises(ValueError, match="seeds"):
                focus.act(repo, {"do": "more_seeds", "law": current["law"], "campaign": home, "n": ran, "count": wrong})
        with pytest.raises(ValueError, match="of this law yet: a start goes one size past the deepest it ran"):
            focus.act(repo, {"do": "more_seeds", "law": current["law"], "campaign": home, "n": 4194304})
        ranges = {row["param"]: row for row in place["zones"][0]["ranges"]}
        assert set(ranges) == {"term 1 c0", "term 2 c0", "term 3 c0", "beta"}
        assert ranges["beta"]["low"] == pytest.approx(centre["spec"]["dynamics"]["beta"] * 0.675)
        assert ranges["beta"]["high"] == pytest.approx(centre["spec"]["dynamics"]["beta"] * 1.55), (
            "and the zone it lies in, each parameter's range in its own numbers")
        assert (ranges["beta"]["edge_down"], ranges["beta"]["edge_up"]) == (True, True)
        assert law_place.reading(repo, state, current["law"], current["of"])["zones"][0]["how"] == "its centre"
        told = focus.act(repo, {"do": "push_to", "law": central["law"], "campaign": central["of"], "n": 262144})
        assert told["did"] == "push_to" and told["to"] == 262144
        state = focus.load(repo)
        assert push.ceiling_of(state, central["law"]) == 262144, "the law page's button pushes it one size deeper"
        focus.act(repo, {"do": "push_to", "law": central["law"], "campaign": central["of"], "n": 4194304})
        state = focus.load(repo)
        entry = next(e for e in push.entries(state) if e["law"] == central["law"])
        assert entry.get("until") is None and entry["to"] == 4194304 == push.ceiling_of(state, central["law"])
        with pytest.raises(ValueError, match="pushed to one of 16,384, 65,536"):
            focus.act(repo, {"do": "push_to", "law": central["law"], "n": 100000})
