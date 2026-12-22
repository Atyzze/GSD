from __future__ import annotations

import json

import pytest

from tests.integration.test_the_folder_reads_its_central_laws_for_what_the_register_asks_postgres import (  # noqa: F401
    NEED, RING, _central_jobs, _ran, folder)

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

FOUR = dict(NEED, seeds=4)


def _four(monkeypatch):
    from graph_scale_dynamics.observability import central_held as CH
    monkeypatch.setattr(CH, "required", lambda register=None: [dict(FOUR)])


def test_a_central_law_short_of_its_own_seeds_is_pushed_once_and_counted_as_waiting_not_held(folder, monkeypatch):
    from graph_scale_dynamics.operations import central_work as W
    from graph_scale_dynamics.operations import focus, push, push_ladder
    repo, blind, law, blobs = folder
    _four(monkeypatch)
    _ran(repo, blind, law, 64)
    found = W.tick(repo, blobs, force=True)
    assert found["owed"] == 3, "the three seeds it ran at 64 are read while it waits for its fourth"
    assert [(one["n"], one["have"], one["why"]) for one in found["waiting"]] == [
        (64, 3, W.SHORT.format(have=3, seeds=4, start="empty")), (256, 0, W.WAITS)]
    assert found["held_laws"] == {NEED["name"]: 0}, (
        "1082: a law with fewer seeds than the register asks is not held: on 1081 the strip said 49 of 79 where 13 held")
    state = focus.load(repo)
    entry = next(e for e in push.entries(state) if e["law"] == law)
    assert entry["by"] == W.HEAL_BY.format(n=256) and entry["until"] == 256 and entry["of"] == blind
    assert law in push_ladder.central_laws(state), "on the push list it is a central law: six seeds from the design's size"
    assert found["pushed_now"] == 1 and found["pushed"] == 1
    again = W.tick(repo, blobs, force=True)
    assert again["pushed_now"] == 0 and len([e for e in push.entries(focus.load(repo)) if e["law"] == law]) == 1


def test_a_replay_that_failed_and_a_push_that_ended_short_settle_the_law_so_the_step_ends(folder, monkeypatch):
    from graph_scale_dynamics.artifact_store import central_store as CS
    from graph_scale_dynamics.operations import central_work as W
    from graph_scale_dynamics.operations import dex_strip, focus, push
    repo, blind, law, blobs = folder
    _four(monkeypatch)
    _ran(repo, blind, law, 64)
    W.tick(repo, blobs, force=True)
    camp = str(focus.load(repo)["campaigns"][W.PART])
    jobs = _central_jobs(repo, camp)
    assert [j["seed"] for j in jobs] == [12, 13, 14]
    store = CS.CentralStore(CS.root_of(blobs))
    for seed in (12, 13):
        store.put(NEED["name"], NEED["version"], law, 64, seed, "empty", [])
    repo.conn.execute("UPDATE jobs SET status='done' WHERE campaign_id=? AND seed IN (12, 13)", (camp,))
    repo.conn.execute("UPDATE jobs SET status='failed', error='exception:ValueError' WHERE campaign_id=? AND seed=14",
                      (camp,))
    found = W.tick(repo, blobs, force=True)
    assert found["owed"] == 0 and found["cannot"] == 1
    assert found["cannot_said"][0]["seed"] == 14 and found["cannot_said"][0]["why"] == W.FAILED.format(
        error="exception:ValueError"), "a replay that failed for good is named with its error and not asked again"
    assert len(_central_jobs(repo, camp)) == 3
    assert found["settled_laws"] == {NEED["name"]: 0}, "while it waits for its own seeds it is not settled"

    state = focus.load(repo)
    push.ended(state, law, {"action": "settled", "rule": "ceiling", "at_n": 256, "ended_utc": "2026-12-15T12:00:00Z"})
    focus.save(repo, state)
    ended = W.tick(repo, blobs, force=True)
    assert ended["waits"] == 0 and ended["cannot"] == 3
    assert {one["why"] for one in ended["cannot_said"] if one.get("seed") is None} == {
        W.ENDED_SHORT.format(rule="ceiling", have=3, seeds=4), W.ENDED_SHORT.format(rule="ceiling", have=0, seeds=4)}
    assert ended["held_laws"] == {NEED["name"]: 0} and ended["settled_laws"] == {NEED["name"]: 1}
    step = dex_strip._central_step({"step": "heal", "entry": NEED["name"]}, ended, {})
    assert step["state"] == dex_strip.DONE and step["done"] == 1 and step["held"] == 0 and step["settled"] == 1, (
        "the heal step ends when every central law holds it or is settled, each reason named")
    assert len(step["cannot"]) == 3 and W.tick(repo, blobs, force=True)["pushed_now"] == 0, "and the law is not pushed again"


def test_a_law_the_dex_holds_back_is_pushed_to_be_run_here_and_one_no_campaign_holds_is_named(folder):
    from graph_scale_dynamics.operations import central_work as W
    from graph_scale_dynamics.operations import dex, focus, push, study_map
    repo, blind, law, blobs = folder
    other = study_map._insert(repo, blind, dict(RING, dynamics=dict(RING["dynamics"], beta=0.61)))
    nowhere = "f" * 64
    written = json.loads(repo.get_flag(dex.FLAG, "{}"))
    written["held_back"] = {"laws": 2, "held": [{"law": other, "code": "S191-C2-G5449"}, {"law": nowhere, "code": "X"}]}
    repo.set_flag(dex.FLAG, json.dumps(written))
    W.tick(repo, blobs, force=True)
    state = focus.load(repo)
    entry = next(e for e in push.entries(state) if e["law"] == other)
    assert entry["by"] == W.HELD_BACK_BY.format(n=256) and entry["until"] == 256
    assert state[W.PUSHED][nowhere]["cannot"] == W.NOT_HERE and nowhere not in push.laws(state)
