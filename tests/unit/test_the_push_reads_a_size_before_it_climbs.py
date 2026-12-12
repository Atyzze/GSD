from __future__ import annotations

from graph_scale_dynamics.decisions import gates as G
from graph_scale_dynamics.decisions.engine import Policy, Rung, Seed
from graph_scale_dynamics.operations import push_ladder
from graph_scale_dynamics.scaleflow import certified

POLICY = Policy()
LAW = G.unsalted_law("law-", POLICY.audit_fraction)


def _seed(reason: str, units: int, multiplier: int = 64) -> Seed:
    return Seed(termination=reason, work_units=units, final_multiplier=multiplier, first_chunk_units=units // 16,
                first_chunk_moves=1000, first_multiplier=4, work_budget=POLICY.work_budget(4096))


def _read(n: int) -> Rung:
    return Rung(n=n, mean_degree=2.5, connected_fraction=1.0, probes={"d_s": (1.5, 0.05)}, seeds_measured=3,
                seeds=tuple(_seed("completed", 6_000_000, 8) for _ in range(3)))


def _refused(n: int) -> Rung:
    found = [{"refused": "NOT_AT_REST"}]
    seeds = (_seed("ceiling", POLICY.work_budget(n)),) + tuple(_seed("completed", 6_000_000, 8) for _ in range(2))
    return Rung(n=n, mean_degree=None, seeds_measured=3, seeds=seeds, refused=certified.refused_block(found, 2, 3))


class _Count:
    def __init__(self, done: int):
        self.done = done

    def fetchone(self):
        return {"c": self.done}


class _Repo:
    def __init__(self, done: int):
        self.conn = self
        self.done = done

    def execute(self, _sql, _args):
        return _Count(self.done)


class _Store:
    def __init__(self, rungs):
        self.rungs = list(rungs)
        self.spec = {"study_design": {"kind": "focus", "focus": {"part": "P"}}}

    def rungs_of(self, campaign_id, law):
        return list(self.rungs)

    def rung_of(self, campaign_id, law, n):
        return next((rung for rung in self.rungs if int(rung.n) == int(n)), None)


def test_a_size_is_read_where_its_seeds_ran_and_refused_where_any_of_them_did_not_certify(monkeypatch):
    stores = {"8": _Store([_read(64), _refused(4096)]), "4": _Store([_read(64), _read(4096)])}
    monkeypatch.setattr(push_ladder, "_store", lambda _repo, campaign, **_kw: stores[str(campaign)])
    kept = {4096: [{"campaign": "4", "seed": 0, "job_id": "j", "status": "done"}]}
    assert push_ladder.read_at(_Repo(0), "8", LAW, 4096, kept) == {"state": push_ladder.READ}
    own = push_ladder.read_at(_Repo(2), "8", LAW, 4096, kept)
    assert own["state"] == push_ladder.REFUSED and own["own"] and own["campaign"] == "8"
    assert push_ladder.read_at(_Repo(2), "8", LAW, 1024, {}) == {"state": push_ladder.UNREAD, "campaign": "8"}


def test_at_its_own_refused_size_the_push_orders_the_engine_s_longer_chain(monkeypatch):
    store = _Store([_read(64), _refused(4096)])
    monkeypatch.setattr(push_ladder, "_store", lambda _repo, _campaign, **_kw: store)
    applied = []

    def record(_store, campaign_id, decision, policy, row):
        applied.append((campaign_id, decision, policy, row))
        return {"jobs_created": 3}

    from graph_scale_dynamics.decisions import decider
    monkeypatch.setattr(decider, "_apply_and_record", record)
    state: dict = {}
    found = {64: {"done": 3}, 4096: {"done": 3}}
    reading = {"state": push_ladder.REFUSED, "campaign": "8", "own": True, "words": "refused"}
    out = push_ladder._held_at(None, state, "8", LAW, {"label": "C1"}, found, 4096, reading)
    assert out == {"law": LAW, "longer": 4096, "seeds": 3}
    (campaign_id, decision, policy, row), = applied
    assert (campaign_id, decision.rule, decision.next_n) == ("8", "longer_chain", 4096) and not policy.blind_draw
    assert decision.facts["longer"]["budget_scale"] > 1, "class work runs its longer chain at its own seeds' price"
    assert row["context"] == {"by": "the push"} and state["events"][-1]["longer_chain"] == 4096


def test_a_law_s_base_block_is_read_where_most_of_its_kept_seeds_ran_and_a_seed_still_running_counts_for_none():
    kept = {64: [{"campaign": "3", "seed": 12, "status": "done"}, {"campaign": "6", "seed": 13, "status": "done"},
                 {"campaign": "3", "seed": 14, "status": "done"}],
            256: [{"campaign": "7", "seed": 12, "status": "leased"}, {"campaign": "6", "seed": 13, "status": "done"}],
            1024: [{"campaign": "5", "seed": 12, "status": "queued"}]}
    assert push_ladder.holders(kept) == {64: "3", 256: "6"}
    assert push_ladder.holders(None) == {} and push_ladder.holders({}) == {}
