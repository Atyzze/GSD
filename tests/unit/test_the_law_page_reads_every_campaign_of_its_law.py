from __future__ import annotations

import json

from tests.unit.test_the_page_reads_every_chain import five_chains

__all__ = ["five_chains"]


def _repo(spec, by_campaign, rungs_by_campaign=None):
    from tests.unit.test_a_designed_study_runs_its_starts import LAW

    class Repo:
        def measurements(self, law, version, campaign_id):
            return [dict(r) for r in by_campaign.get(str(campaign_id), [])]

        def rung_summaries(self, law, version, campaign_id):
            return [dict(r) for r in (rungs_by_campaign or {}).get(str(campaign_id), [])]

        def candidate_campaign_ids(self, law):
            return sorted(by_campaign, key=int)

        def candidate(self, candidate_id, campaign_id):
            return {"spec": LAW}

        def campaign(self, campaign_id):
            return {"spec": spec}

        def engine_decisions(self, campaign_id, law):
            return []
    return Repo()


def test_the_sizes_a_law_read_in_another_campaign_are_drawn_on_its_page_and_its_score_stays_its_own(five_chains, monkeypatch):
    from graph_scale_dynamics.services.api import readings_route
    spec, rows = five_chains
    deeper = [dict(r, n=256) for r in rows]
    alone = readings_route.structure(_repo(spec, {"1": rows}), "1", "law")
    both = readings_route.structure(_repo(spec, {"1": rows, "2": rows[:1] + deeper[:1], "3": deeper}), "1", "law")
    assert alone["read_elsewhere"] == [] and [r["n"] for r in alone["chains"]["rungs"]] == [64]
    assert both["read_elsewhere"] == [{"n": 256, "campaigns": ["2", "3"], "rows": 3, "joined": True}], (
        "944: a size missing here is joined from every campaign that ran the same chains, each seed once")
    assert [r["n"] for r in both["chains"]["rungs"]] == [64, 256], "its curves reach the deeper size"
    assert json.dumps(both["starts_reading"], sort_keys=True) == json.dumps(alone["starts_reading"], sort_keys=True), (
        "the starts' reading the score is made from stays this campaign's own")
    assert alone["starts_reading_every"] == alone["starts_reading"], "with nothing read elsewhere there is one reading"
    read_from, real = [], readings_route.starts_reading
    monkeypatch.setattr(readings_route, "starts_reading", lambda chains, starts, structure=None: (
        read_from.append([r["n"] for r in chains["rungs"]]), real(chains, starts, structure=structure))[1])
    readings_route.structure(_repo(spec, {"1": rows, "2": rows[:1] + deeper[:1], "3": deeper}), "1", "law")
    assert read_from == [[64], [64, 256]], (
        "922: what the plots draw of the starts, how much of its start each chain keeps, is read over every size the "
        "page draws; the reading the score is made from is read first, from this campaign alone")
    assert json.dumps(both["score"], sort_keys=True) == json.dumps(alone["score"], sort_keys=True), (
        "the score on the page reads this campaign's own sizes")
    json.dumps(both, allow_nan=False)


def test_the_rung_table_takes_each_missing_size_from_the_campaign_with_the_most_seeds():
    from graph_scale_dynamics.services.api import law_elsewhere

    def rung(n, seeds):
        return {"n": n, "summary": {"seeds": seeds}, "summary_json": "{}"}
    repo = _repo({}, {"15": [], "13": [], "17": []},
                 {"13": [rung(16384, 3), rung(65536, 3)], "17": [rung(65536, 16), rung(262144, 3)]})
    found = law_elsewhere.rungs(repo, "law", "15", {64, 16384})
    assert [(r["n"], r["read_in"], r["summary"]["seeds"]) for r in found] == [(65536, "17", 16), (262144, "17", 3)]
    assert all("summary_json" not in r for r in found) and found[0]["compute"]["read_in"] == "17"
    assert law_elsewhere.rungs(repo, "law", "15", {16384, 65536, 262144}) == [], "nothing this campaign already holds"


def test_a_size_read_on_more_seeds_in_another_campaign_is_drawn_from_there(five_chains):
    from graph_scale_dynamics.services.api import readings_route
    spec, rows = five_chains
    pushed = rows + [dict(r, seed=int(r["seed"]) + 3) for r in rows]
    alone = readings_route.structure(_repo(spec, {"15": rows[:1]}), "15", "law")
    both = readings_route.structure(_repo(spec, {"15": rows[:1], "17": pushed}), "15", "law")
    assert both["read_elsewhere"] == [{"n": 64, "campaigns": ["17"], "rows": 6, "joined": True}], (
        "the push's seeds at 64 joined to the one read here, each seed once: the page draws the six")
    assert json.dumps(both["score"], sort_keys=True) == json.dumps(alone["score"], sort_keys=True)
    same = readings_route.structure(_repo(spec, {"15": rows, "17": rows[:2]}), "15", "law")
    assert same["read_elsewhere"] == [], "fewer seeds elsewhere: its own readings stay"


def test_the_rung_table_takes_a_size_from_the_campaign_with_more_seeds_than_here():
    from graph_scale_dynamics.services.api import law_elsewhere

    def rung(n, seeds):
        return {"n": n, "summary": {"seeds": seeds}, "summary_json": "{}"}
    repo = _repo({}, {"15": [], "17": []}, {"17": [rung(16384, 16), rung(64, 2)]})
    own = [dict(rung(64, 3), channels=[]), dict(rung(16384, 3), channels=[])]
    found = law_elsewhere.richer(repo, "law", "15", own)
    assert [(r["n"], r.get("read_in"), r["summary"]["seeds"]) for r in found] == [(64, None, 3), (16384, "17", 16)]


def test_a_size_read_on_other_chains_in_another_campaign_is_drawn_from_there_alone_when_it_has_more_seeds(five_chains):
    from graph_scale_dynamics.services.api import readings_route
    spec, rows = five_chains
    other = dict(spec, policy=dict(spec.get("policy") or {}, initial_sweeps_multiplier=16))
    pushed = rows + [dict(r, seed=int(r["seed"]) + 3) for r in rows]
    repo = _repo(spec, {"15": rows[:1], "17": pushed})
    repo.campaign = lambda campaign_id: {"spec": other if str(campaign_id) == "17" else spec}
    both = readings_route.structure(repo, "15", "law")
    assert both["read_elsewhere"] == [{"n": 64, "campaign": "17", "rows": 6, "here": 1}], (
        "chains run longer from the start are other chains: never joined, drawn from there only on more seeds")
