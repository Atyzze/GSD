from __future__ import annotations

import pytest

from tests.support.starts import asked
from tests.integration.test_the_n_push_reads_every_seed_and_stops_at_a_million_postgres import (  # noqa: F401
    _climb, _finish, _jobs, folder)

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

SIX = {"seeds": 6, "central_from": 1024, "pushed_from": 4096}


def _pushed(repo, focus, camps, laws) -> str:
    from graph_scale_dynamics.operations import push_ladder
    from graph_scale_dynamics.services.api import focus_route
    focus_route.act(repo, {"do": "push", "law": laws["pushed"], "campaign": camps["pushed"]})
    pushed = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    _climb(repo, focus, pushed, laws["pushed"], per_node=1000, until=16384)
    _finish(repo, pushed, laws["pushed"], 16384, per_node=1000)
    return pushed


def _seeds(repo, campaign: str, law: str, n: int) -> list[int]:
    found: dict[int, list[str]] = {}
    for r in repo.conn.execute("SELECT seed, start FROM jobs WHERE campaign_id=? AND candidate_id=? AND n=? AND status<>'cancelled' "
                               "ORDER BY seed, start", (campaign, law, n)).fetchall():
        found.setdefault(int(r["seed"]), []).append(r["start"])
    assert all(starts == sorted(asked(repo, campaign)) for starts in found.values()), "a seed here is a run from each start"
    return sorted(found)


def _asks_six(repo, focus) -> dict:
    state = focus.load(repo)
    state["plan"]["search"]["six"] = dict(SIX)
    focus.save(repo, state)
    return state


def test_a_size_the_push_ran_on_three_is_filled_to_the_design_s_six_with_seeds_it_has_not_run(folder):
    from graph_scale_dynamics.operations import push_ladder
    repo, focus, camps, laws = folder
    pushed = _pushed(repo, focus, camps, laws)
    law = laws["pushed"]
    three = _seeds(repo, pushed, law, 4096)
    assert len(three) == 3 and push_ladder.rungs(repo, pushed, law)[4096].get("kept") is None, (
        "three seeds at N=4,096 and no run of it kept in another campaign")
    state = _asks_six(repo, focus)
    found = push_ladder.rungs(repo, pushed, law)
    assert push_ladder.owed(repo, state, pushed, law, found, 1024) == {}, "a pushed law's six begin at N=4,096"
    named = push_ladder.owed(repo, state, pushed, law, found, 4096)
    assert sorted(named) == sorted(asked(repo, pushed)) and all(
        len(seeds) == 3 and not set(seeds) & set(three) for seeds in named.values()), "each start owes three seeds this size has not run"

    done = push_ladder.step(repo, state)
    assert done == {"law": law, "queued": 4096, "seeds": 24, "kept": 0}, (
        "1081: build 1080 raised KeyError 'kept' here on the host, at every step from 2026-12-14 16:48")
    assert _seeds(repo, pushed, law, 4096) == sorted(three + named["empty"]), "and the seeds are queued, not the three again"
    assert len(_jobs(repo, pushed, law, 4096, "queued")) == 24

    push_ladder.step(repo, focus.load(repo))
    assert len(_seeds(repo, pushed, law, 4096)) == 6, "the next step buys nothing more there"


def test_a_size_whose_six_are_all_taken_is_not_owed_a_seed_that_failed_again(folder):
    from graph_scale_dynamics.operations import push_ladder
    repo, focus, camps, laws = folder
    pushed = _pushed(repo, focus, camps, laws)
    law = laws["pushed"]
    state = _asks_six(repo, focus)
    push_ladder.step(repo, state)
    queued = _jobs(repo, pushed, law, 4096, "queued")
    repo.conn.execute("UPDATE jobs SET status='failed' WHERE job_id=?", (queued[0],))
    for job in queued[1:]:
        repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (job,))
    found = push_ladder.rungs(repo, pushed, law)
    assert found[4096]["done"] == 47 and found[4096]["failed"] == 1
    assert push_ladder.owed(repo, state, pushed, law, found, 4096) == {}, (
        "of one start five read and one failed of the design's six: no seventh seed is bought, and the size does not hold the law")


def test_a_law_whose_push_fails_is_named_and_let_go_and_the_law_beside_it_still_steps(folder, monkeypatch):
    from graph_scale_dynamics.operations import focus_step, push, push_ladder, step_parts
    from graph_scale_dynamics.services.api import focus_route
    repo, focus, camps, laws = folder
    pushed = _pushed(repo, focus, camps, laws)
    focus_route.act(repo, {"do": "push", "law": laws["blind"], "campaign": camps["blind"]})
    state = focus.load(repo)
    lead, side = push.laws(state)
    assert {lead, side} == set(laws.values()) and side == laws["pushed"], "the law pushed last leads"
    sizes = set(push_ladder.rungs(repo, pushed, side))
    monkeypatch.setattr(push_ladder, "beside", lambda repo, state: [law for law in (lead, side) if law in push.laws(state)])
    real = push_ladder._step_law
    stepped: list[str] = []

    def failing(repo, state, law, is_lead):
        stepped.append(law)
        done = real(repo, state, law, is_lead)
        if law == lead:
            raise KeyError("kept")
        return done

    monkeypatch.setattr(push_ladder, "_step_law", failing)
    part = push_ladder.part_of(state, lead)
    for tries in (1, 2):
        stepped.clear()
        push_ladder.step(repo, state)
        assert stepped == [lead, side], "the law beside the failing one is stepped all the same"
        entry = step_parts.failing(state)[part]
        assert entry["times"] == tries and entry["error"] == "KeyError: 'kept'" and lead in push.laws(state)
        assert part in step_parts.words(state), "and the page names the part that fails"
    assert set(push_ladder.rungs(repo, pushed, side)) - sizes == {65536}, (
        "the law beside it buys its next size while the lead fails")

    push_ladder.step(repo, state)
    assert lead not in push.laws(state) and part not in step_parts.failing(state), "let go after three tries"
    gone = state["pushed_done"][-1]
    assert gone["law"] == lead and gone["rule"] == "failed"
    why = next(e["why"] for e in reversed(state["events"]) if e.get("push_ended"))
    assert "let go after 3 tries" in why and "KeyError: 'kept'" in why and "the operator's own push" in why
    assert push_ladder.ended_by_the_push(repo.candidate(lead, pushed), operator=True), (
        "it stands as stopped by the push: the folder's own push leaves it, the operator's asks for it again")

    focus.save(repo, state)
    monkeypatch.setattr(push_ladder, "_step_law", real)
    done = focus_step.run(repo, focus.load(repo))
    assert done is not None and focus.failing(repo) is None, "and the focus's own step passes with a law of the push failing"


def test_owed_seeds_that_cannot_be_queued_are_named_and_the_law_let_go_not_stepped_idle_forever(folder, monkeypatch):
    from graph_scale_dynamics.operations import push, push_ladder, step_parts
    repo, focus, camps, laws = folder
    pushed = _pushed(repo, focus, camps, laws)
    law = laws["pushed"]
    state = _asks_six(repo, focus)
    monkeypatch.setattr(push_ladder, "_queue", lambda *_a, **_k: 0)
    part = push_ladder.part_of(state, law)
    for tries in (1, 2):
        assert push_ladder.step(repo, state) is None
        entry = step_parts.failing(state)[part]
        assert entry["times"] == tries and "could not be queued in campaign" in entry["error"], (
            "1088: on 1081 a size whose owed seeds queued nothing was said to be going at every step, the fleet idle")
    push_ladder.step(repo, state)
    assert law not in push.laws(state) and state["pushed_done"][-1]["rule"] == "failed"
    assert len(_seeds(repo, pushed, law, 4096)) == 3, "nothing was bought while it failed"
