from __future__ import annotations

from graph_scale_dynamics.observability import score_board
from graph_scale_dynamics.operations import push_ladder as P


class _Rows(list):
    def fetchall(self):
        return list(self)


class _Conn:
    def __init__(self, repo):
        self.repo = repo

    def execute(self, sql, params):
        assert "GROUP BY candidate_id" in sql
        campaign = params[0]
        found = {}
        for (law, where), rows in self.repo.rows.items():
            if where == campaign and rows:
                found[law] = {"candidate_id": law, "seeds": len(rows), "top": max(r["n"] for r in rows)}
        return _Rows(found.values())


class _Repo:
    def __init__(self):
        self.conn, self.flags = _Conn(self), {}
        self.rows = {("a1", "2"): [{"n": n, "seed": s} for n in (64, 256, 1024, 4096) for s in (1, 2, 3)],
                     ("a1", "8"): [{"n": n, "seed": s} for n in (4096, 16384) for s in (7, 8, 9)],
                     ("c3", "8"): [{"n": 64, "seed": 1}]}

    def measurements(self, law, _version, campaign):
        return list(self.rows.get((law, campaign), []))

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value


class _Store:
    def __init__(self, given):
        self.given = given

    def law_score(self, campaign_id, law, *, rows=None):
        self.given.append((campaign_id, law, sorted({(r["n"], r["seed"]) for r in rows})))
        return {"score": 1, "by": "d_s", "chain": "empty", "to_n": max(r["n"] for r in rows),
                "top_n": max(r["n"] for r in rows), "points": 3}


def test_a_pushed_law_is_scored_on_its_home_board_over_every_size_it_ran(monkeypatch):
    repo, given = _Repo(), []
    monkeypatch.setattr(P, "_store", lambda _repo, _campaign: _Store(given))
    monkeypatch.setattr(P, "_SCORED_AT", {})
    state = {"study": "192", "campaigns": {P.PUSH: "8"}, "pushed": [{"law": "a1", "of": "2"}],
             "pushed_done": [{"law": "c3", "of": "8"}]}
    assert P.score_pushed(repo, state, now=0.0) == 1
    campaign, law, seeds = given[-1]
    assert (campaign, law) == ("2", "a1")
    assert {n for n, _ in seeds} == {64, 256, 1024, 4096, 16384}
    assert {s for n, s in seeds if n == 4096} == {1, 2, 3}, "a size the law ran at home is read at home"
    assert score_board.board(repo, "2")["scores"]["a1"]["top_n"] == 16384
    assert state[P.SCORED] == {"a1": [6, 16384]}
    assert P.score_pushed(repo, state, now=30.0) == 0, "once a minute"
    assert P.score_pushed(repo, state, now=61.0) == 0, "nothing new: nothing scored again"
    score_board.keep(repo, "2", {"a1": {"score": 1, "top_n": 4096}})
    assert P.score_pushed(repo, state, now=122.0) == 1, "the engine pass wrote the home score alone: scored again"
    assert score_board.board(repo, "2")["scores"]["a1"]["top_n"] == 16384
    repo.rows[("a1", "8")].append({"n": 65536, "seed": 7})
    assert P.score_pushed(repo, state, now=183.0) == 1 and state[P.SCORED]["a1"] == [7, 65536]
    assert all(law != "c3" for _, law, _ in given), "a law whose home is the push itself has no other board"


def test_no_push_campaign_scores_nothing(monkeypatch):
    monkeypatch.setattr(P, "_SCORED_AT", {})
    assert P.score_pushed(_Repo(), {"study": "192", "campaigns": {}, "pushed": [{"law": "a1", "of": "2"}]}) == 0
