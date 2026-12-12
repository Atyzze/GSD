from __future__ import annotations

import json

from graph_scale_dynamics.db import decision_store
from graph_scale_dynamics.operations import first_chunks

SPEC = {"engine": {"policy": {"work_budgets": [[64, 400], [256, 400], [1024, 400], [4096, 1600], [16384, 8000]]}}}


class _NoJobs:
    def execute(self, *_args):
        return self

    def fetchall(self):
        return []


class Repo:
    def __init__(self):
        self.flags: dict[str, str] = {}
        self.conn = _NoJobs()

    def campaign(self, campaign_id):
        return {"campaign_id": str(campaign_id), "spec": SPEC}

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value

    def candidate(self, law, campaign_id):
        return None


def _rows(units_a_move: float, moves: int = 100) -> dict:
    seed = {"first_chunk_units": int(units_a_move * moves), "first_chunk_moves": moves, "first_multiplier": 1}
    return {4096: [dict(seed), dict(seed), dict(seed)]}


def test_a_first_chunk_is_priced_from_the_law_s_seeds_one_size_below_as_the_engine_prices_a_rung(monkeypatch):
    repo = Repo()
    monkeypatch.setattr(decision_store.DecisionStore, "seed_rows", lambda self, campaign, law: _rows(4.0))
    found = first_chunks.priced(repo, "11", "law-a", 16384)
    assert found["from_n"] == 4096 and found["predicted"] == 4 * 100 * 4 and found["budget"] == 8000 and found["fits"]
    assert first_chunks.checked(repo, "11", "law-a", 16384, by="the zone search") is None and not repo.flags
    monkeypatch.setattr(decision_store.DecisionStore, "seed_rows", lambda self, campaign, law: _rows(40.0))
    refused = first_chunks.checked(repo, "11", "law-a", 16384, by="the zone search")
    assert refused["predicted"] == 16000 and refused["budget"] == 8000 and refused["by"] == "the zone search"
    assert first_chunks.refused_sizes(repo, "11", "law-a") == {16384} and first_chunks.refused_sizes(repo, "12", "law-a") == set()
    assert first_chunks.checked(repo, "11", "law-a", 16384, by="again")["by"] == "the zone search", "listed once"
    assert first_chunks.words(refused) == ("N=16,384: its first chunk priced at 16,000 from N=4,096, more than the "
                                           "size's budget of 8,000: not started")
    held = first_chunks.for_the_bundle(repo)
    assert held["count"] == 1 and held["refused"][0]["law"] == "law-a" and "not started" in held["said"]
    assert json.loads(repo.flags[first_chunks.FLAG])[0]["n"] == 16384


def test_a_first_rung_has_nothing_below_to_price_from_and_is_started_as_the_engine_starts_one(monkeypatch):
    repo = Repo()
    monkeypatch.setattr(decision_store.DecisionStore, "seed_rows", lambda self, campaign, law: {})
    assert first_chunks.priced(repo, "11", "law-b", 64) is None
    assert first_chunks.checked(repo, "11", "law-b", 64, by="the push's ladder") is None and not repo.flags


def test_the_push_s_ladder_ends_a_law_at_the_size_below_a_first_chunk_priced_over_its_budget(monkeypatch):
    from graph_scale_dynamics.operations import focus, push, push_ladder
    repo, queued = Repo(), []
    state = {"contenders": {"law-p": {"of": "5", "label": "S184-Z9-G0"}}, "events": []}
    done = {"queued": 0, "leased": 0, "done": 3, "failed": 0, "seeds": 3}
    monkeypatch.setattr(push_ladder, "campaign", lambda _repo, _state: "17")
    monkeypatch.setattr(push_ladder, "_held", lambda *_a, **_k: None)
    monkeypatch.setattr(push_ladder, "trim", lambda *_a, **_k: 0)
    monkeypatch.setattr(push_ladder, "rungs", lambda *_a, **_k: {4096: dict(done), 16384: dict(done)})
    monkeypatch.setattr(push_ladder, "read_at", lambda *_a, **_k: {"state": push_ladder.READ})
    monkeypatch.setattr(push_ladder, "_ladder", lambda *_a: [64, 256, 1024, 4096, 16384, 65536])
    monkeypatch.setattr(push, "ceiling_of", lambda *_a: 1_048_576)
    monkeypatch.setattr(push_ladder, "room_of", lambda *_a: 64 * 1024 ** 3)
    monkeypatch.setattr(push_ladder, "price", lambda *_a: {"at_once": 3, "needs_bytes": 1})
    monkeypatch.setattr(push_ladder, "_plan_of", lambda *_a: {"fits": True, "seeds": 3})
    monkeypatch.setattr(push_ladder, "workers", lambda *_a: 16)
    monkeypatch.setattr(push_ladder, "_queue", lambda *a: queued.append(a) or 3)
    monkeypatch.setattr(focus, "_spec_of", lambda *_a: {})
    ended = []
    monkeypatch.setattr(push, "ended", lambda _state, law, how: ended.append((law, how)))
    monkeypatch.setattr(first_chunks, "priced", lambda _repo, campaign, law, n: {
        "from_n": 16384, "seeds": 3, "units_a_move": 1.0, "multiplier": 1, "predicted": 30_000, "budget": 24_000,
        "fits": False})
    found = push_ladder._step_law(repo, state, "law-p", True)
    assert queued == [], "a rung whose first chunk is priced over its budget is not started"
    assert found["ended"].startswith("N=65,536: its first chunk priced at 30,000 from N=16,384")
    assert ended == [("law-p", dict(ended[0][1], rule=first_chunks.RULE, at_n=16384))]
    assert state["events"][-1]["push_ended"] == "S184-Z9-G0" and state["events"][-1]["at_n"] == 16384
    assert first_chunks.refused_all(repo)[0]["by"] == "the push's ladder"
    monkeypatch.setattr(first_chunks, "priced", lambda *_a: dict(fits=True, predicted=1, budget=2))
    push_ladder._step_law(repo, dict(state, contenders=state["contenders"]), "law-p", True)
    assert [a[3] for a in queued] == [65536], "one priced under its budget is started as before"


def test_the_push_s_ladder_ends_a_law_below_a_size_where_a_seed_ran_past_its_budget(monkeypatch):
    from graph_scale_dynamics.operations import focus, push, push_ladder
    repo, queued, ended = Repo(), [], []
    state = {"contenders": {"law-p": {"of": "5", "label": "S184-Z9-G0"}}, "events": []}
    done = {"queued": 0, "leased": 0, "done": 3, "failed": 0, "seeds": 3}
    monkeypatch.setattr(push_ladder, "campaign", lambda _repo, _state: "17")
    monkeypatch.setattr(push_ladder, "_held", lambda *_a, **_k: None)
    monkeypatch.setattr(push_ladder, "trim", lambda *_a, **_k: 0)
    monkeypatch.setattr(push_ladder, "rungs", lambda *_a, **_k: {4096: dict(done), 16384: dict(done, done=2, failed=1)})
    monkeypatch.setattr(push_ladder, "_ladder", lambda *_a: [64, 256, 1024, 4096, 16384, 65536])
    monkeypatch.setattr(push, "ceiling_of", lambda *_a: 1_048_576)
    monkeypatch.setattr(push_ladder, "_queue", lambda *a: queued.append(a) or 3)
    monkeypatch.setattr(focus, "_spec_of", lambda *_a: {})
    monkeypatch.setattr(push, "ended", lambda _state, law, how: ended.append((law, how)))
    monkeypatch.setattr(first_chunks, "past_sizes", lambda _repo, campaign, law: {16384: 1})
    found = push_ladder._step_law(repo, state, "law-p", True)
    assert queued == [] and found["ended"] == first_chunks.past_words(16384, 1), "943: no size above is bought"
    assert ended == [("law-p", dict(ended[0][1], rule=first_chunks.RULE, at_n=4096))], "it ends at the size below"
