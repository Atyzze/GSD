from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.dsl.dsl import fingerprint
from graph_scale_dynamics.scaleflow import certified
from graph_scale_dynamics.scaleflow import equilibration as eq
from graph_scale_dynamics.scaleflow import one_shot as O
from graph_scale_dynamics.scaleflow.engine_door import simulate_of
from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
from tests.support.engines import require_rust_engine

ROOT = Path(__file__).resolve().parents[2]
LAW = json.loads((ROOT / "graph_scale_dynamics/resources/configs/candidate_sparse_anchor.json").read_text())
VOLATILE = {"timing", "wall_seconds", "wall_seconds_so_far", "elapsed_seconds", "seconds", "resource_usage",
            "resumed"}


def _spec() -> dict:
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    path = "tests/fixtures/a_design_of_four_starts.json"
    raw = (ROOT / path).read_bytes()
    made = dict(json.loads(raw), path=path, sha256=hashlib.sha256(raw).hexdigest())
    made.pop("starts_reading")
    return SD.campaign_spec(made, control.shipped_spec(), made["campaigns"][0], 0)


SPEC = _spec()


def _policy(n: int, **more) -> dict:
    return dict(one_shot_policy(SPEC, n, fingerprint(LAW), LAW), max_sweeps_multiplier=16, **more)


def _stable(value):
    if isinstance(value, dict):
        return {k: _stable(v) for k, v in value.items() if k not in VOLATILE}
    if isinstance(value, (list, tuple)):
        return [_stable(v) for v in value]
    return value


def _weights(policy: dict) -> list:
    weights = O.work_weights(policy)
    return [weights[name] for name in O.WORK_PARTS]


def _run(n: int, policy: dict, engine: str = "rust", **more) -> dict:
    if engine == "rust":
        require_rust_engine()
    return O.run_one_shot(LAW, n, 0, one_shot=policy, record_points=40, simulate=simulate_of(engine), **more)


def _cutting(monkeypatch, name: str, after_multiplier: int = 4):
    real = O.rooms_of_the_chunk

    def rooms(budget, envelope, before, weights_in_order):
        found = real(budget, envelope, before, weights_in_order)
        if int(envelope["sweeps_multiplier"]) == after_multiplier and name in found:
            now = O.chain_units(envelope["sampling_checkpoint"], weights_in_order)
            found[name] = now[name] + (now[name] - int((before or {}).get(name, 0))) // 2
        return found
    monkeypatch.setattr(O, "rooms_of_the_chunk", rooms)


def _envelope(chains: dict, units: dict, ended: dict | None = None) -> dict:
    accounting = {name: {"parts": {"moves": units[name]}} for name in chains}
    return {"chains": [{"start": name, "skipped": False} for name in chains],
            "sampling_checkpoint": {"chains": [{"start": name, "accounting": accounting[name],
                                                **({"ended": ended[name]} if name in (ended or {}) else {})}
                                               for name in chains]}}


def test_each_running_start_s_room_is_its_share_of_what_the_budget_has_left_priced_by_its_own_last_chunk():
    weights = [1, 0, 0, 0, 0, 0]
    envelope = _envelope({"empty": 1, "given": 1, "square": 1}, {"empty": 300, "given": 500, "square": 1200})
    before = {"empty": 100, "given": 300, "square": 400}
    rooms = O.rooms_of_the_chunk(10_000, envelope, before, weights)
    left = 10_000 - 2_000
    assert rooms == {"empty": 300 + left * 200 // 1200, "given": 500 + left * 200 // 1200,
                     "square": 1200 + left - 2 * (left * 200 // 1200)}
    assert sum(rooms.values()) == 10_000, "the rooms share what the budget has left, to the unit"


def test_a_start_that_has_ended_takes_no_room_and_its_spending_stays_counted():
    weights = [1, 0, 0, 0, 0, 0]
    envelope = _envelope({"empty": 1, "given": 1, "square": 1}, {"empty": 300, "given": 500, "square": 1200},
                         ended={"square": {"reason": "mean_degree_cap"}})
    rooms = O.rooms_of_the_chunk(10_000, envelope, {"empty": 100, "given": 300}, weights)
    assert set(rooms) == {"empty", "given"}
    assert sum(rooms.values()) == 10_000 - 1200, "what the ended start spent is the budget's still"


def test_a_start_whose_last_chunk_cost_nothing_shares_alike():
    weights = [1, 0, 0, 0, 0, 0]
    envelope = _envelope({"empty": 1, "given": 1}, {"empty": 100, "given": 100})
    assert O.rooms_of_the_chunk(1_000, envelope, {"empty": 100, "given": 100}, weights) == {
        "empty": 100 + 400, "given": 100 + 400}


def test_a_budget_that_never_binds_runs_every_start_to_the_bit_as_one_room_did(monkeypatch):
    with_rooms = _run(256, _policy(256))
    monkeypatch.setattr(O, "rooms_of_the_chunk", lambda *args, **kwargs: {})
    one_room = _run(256, _policy(256))
    assert "cut_alone" not in with_rooms["rung_terminal"]["work"]
    assert json.dumps(_stable(with_rooms), sort_keys=True, default=str) == json.dumps(
        _stable(one_room), sort_keys=True, default=str)


def test_one_start_s_cut_leaves_the_others_certified(monkeypatch):
    _cutting(monkeypatch, "square")
    envelope = _run(256, _policy(256))
    terminal = envelope["rung_terminal"]
    assert terminal["reason"] == "completed", terminal["failures"]
    cut = terminal["work"]["cut_alone"]
    assert list(cut) == ["square"] and cut["square"]["reason"] == "work_budget"
    assert cut["square"]["units"] >= cut["square"]["room"], "it ended where it had spent its room"
    assert CL.block(envelope, "square")["ended"] == cut["square"]
    assert eq.deciding_chains(envelope)["left_out"] == {"square": eq.ENDED_AT_ITS_ROOM}
    assert eq.deciding_chains(envelope)["meet"] == ["empty", "given"], "the twins still meet"
    metrics, _ = O.analyze_one_shot_envelope(envelope, seed=0)
    assert metrics["ended_at_its_room"] == ["square"] and "ended_at_cap" not in metrics
    assert certified.seed(metrics)["certified"]
    assert not certified.chain(metrics, "square")
    assert certified.chain_alone(metrics, "square") == {
        "certified": False, "refused": certified.BUDGET, "why": [certified.at_its_room(metrics, "square")]}
    for name in ("empty", CL.GIVEN, "cubic", "tesseract"):
        assert certified.chain(metrics, name) and certified.chain_alone(metrics, name)["certified"], name
    given = {row["name"]: row for row in terminal["given_chains"]}
    assert given["square"]["ended_at_its_room"] and not given["square"]["ended_at_cap"]


def test_a_start_cut_alone_ran_no_move_past_its_cut_in_the_chunks_after(monkeypatch):
    _cutting(monkeypatch, "square")
    envelope = _run(256, _policy(256))
    ended = CL.block(envelope, "square")["ended"]
    record = CL.record(envelope, "square")
    assert record["ended"] == ended and record["termination"] == ended
    assert int(ended["at_move"]) < int(envelope["sampling_checkpoint"]["cumulative_moves"])
    rows = envelope["sampling_checkpoints"]
    assert [row.get("cut_alone") for row in rows].count(["square"]) == 1
    assert all("square" not in (row["certificate"].get("decide") or []) for row in rows[2:])


def test_the_chain_from_empty_cut_alone_refuses_the_seed_s_own_reading_and_the_rest_run_on(monkeypatch):
    _cutting(monkeypatch, "empty")
    envelope = _run(256, _policy(256))
    terminal = envelope["rung_terminal"]
    assert terminal["reason"] == "budget" and list(terminal["work"]["cut_alone"]) == ["empty"]
    metrics, _ = O.analyze_one_shot_envelope(envelope, seed=0)
    assert certified.seed(metrics)["refused"] == certified.BUDGET
    assert not certified.chain_alone(metrics, "empty")["certified"]
    rows = envelope["sampling_checkpoints"]
    assert len(rows) > 2, "the other starts ran on past the chunk the chain from empty was cut in"
    alone = {name: certified.chain_alone(metrics, name)["certified"] for name in ("given", "square", "cubic")}
    assert all(alone.values()), alone


def test_a_twin_cut_alone_leaves_the_other_to_decide_without_a_meeting(monkeypatch):
    _cutting(monkeypatch, CL.GIVEN)
    envelope = _run(256, _policy(256))
    chosen = eq.deciding_chains(envelope)
    assert chosen["left_out"] == {CL.GIVEN: eq.ENDED_AT_ITS_ROOM} and chosen["meet"] == []
    assert "empty" in chosen["decide"]
    assert all(not ((row["certificate"].get("pairs")) or {}) for row in envelope["sampling_checkpoints"][2:])
    metrics, _ = O.analyze_one_shot_envelope(envelope, seed=0)
    assert certified.seed(metrics)["certified"] and not certified.chain(metrics, CL.GIVEN)


def test_a_chunk_that_cuts_every_start_ends_the_seed_on_its_last_whole_chunk(monkeypatch):
    whole = _run(256, _policy(256))
    rows = whole["sampling_checkpoints"]
    real = O.rooms_of_the_chunk

    def none_left(budget, envelope, before, weights_in_order):
        return {name: units + 1 for name, units in O.chain_units(envelope["sampling_checkpoint"],
                                                                 weights_in_order).items()
                if name in real(budget, envelope, before, weights_in_order)}
    monkeypatch.setattr(O, "rooms_of_the_chunk", none_left)
    ended = _run(256, _policy(256))
    terminal = ended["rung_terminal"]
    assert (terminal["reason"], terminal["chunks"]) == ("budget", 1)
    inside = terminal["work"]["cut_inside_a_chunk"]
    assert inside["chains"] == sorted(CL.ran_names(whole)) and inside["multiplier"] == rows[1]["multiplier"]
    assert terminal["work"]["units"] == rows[0]["work_units"], "what it reads is its last whole chunk"
    assert "cut_alone" not in terminal["work"]


def test_both_engines_cut_a_start_at_the_same_move_and_the_same_work(monkeypatch):
    require_rust_engine()
    _cutting(monkeypatch, "square", after_multiplier=3)
    python = _run(64, _policy(64), engine="python")["rung_terminal"]["work"]["cut_alone"]
    rust = _run(64, _policy(64))["rung_terminal"]["work"]["cut_alone"]
    assert python == rust and list(rust) == ["square"]


def test_a_seed_saved_before_a_chunk_resumes_with_the_rooms_it_was_given(monkeypatch):
    require_rust_engine()
    _cutting(monkeypatch, "square")
    whole = _run(256, _policy(256))
    states, calls = [], [0]

    class Stop(Exception):
        pass

    run = simulate_of("rust")

    def stopping(*args, **kwargs):
        calls[0] += 1
        if calls[0] > 2:
            raise Stop()
        return run(*args, **kwargs)
    with pytest.raises(Stop):
        O.run_one_shot(LAW, 256, 0, one_shot=_policy(256), record_points=40, simulate=stopping,
                       on_chunk=states.append)
    state = json.loads(json.dumps(states[-1]))
    assert state["rooms"]["square"] < max(state["rooms"].values()), "the saved seed carries the room it was given"
    monkeypatch.setattr(O, "rooms_of_the_chunk", lambda *args, **kwargs: {})
    resumed = _run(256, _policy(256), resume=state)
    assert resumed["rung_terminal"]["work"]["cut_alone"] == whole["rung_terminal"]["work"]["cut_alone"]
    for name in CL.ran_names(whole):
        assert CL.sorted_edges(resumed, name) == CL.sorted_edges(whole, name), name
