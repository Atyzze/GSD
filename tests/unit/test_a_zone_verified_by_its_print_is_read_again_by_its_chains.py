from __future__ import annotations

from graph_scale_dynamics.operations import dex_check, register, zone_live

SCIENCE = "f5c045e195fd"
LAW = "28f1bec6" * 8


def _row(seed: int, chain: str, source: str, **more) -> dict:
    return dict({"law": LAW, "n": 4096, "seed": seed, "replicate": 0, "chain": chain, "init": chain, "moves": 7864320,
                 "ran": True, "science": SCIENCE, "source": source, "accepted_moves": 5000, "final_edges": 9000,
                 "peak_edges": 9100, "max_degree": 12, "work_units": 10 ** 9, "termination": None}, **more)


def _state(how: str = register.WITHIN_TOLERANCE) -> dict:
    return {"study": "184", "register": {"mode": register.AS_RECORDED, "verified": {
        LAW: {"how": how, "here": True, "campaign": "10", "n": 4096, "agree": 0, "differ": 0, "where": []}}}}


def _wire(monkeypatch, recorded: list[dict], own: list[dict]) -> None:
    monkeypatch.setattr(dex_check, "records", lambda state: [{"bundle": "dex_183"}])
    monkeypatch.setattr(dex_check, "path_of", lambda folder, name: "dex_183.tar.zst")
    monkeypatch.setattr(dex_check, "recorded", lambda path: {LAW: recorded})
    monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign, blobs, laws, **_k: own if campaign == "10" else [])


def test_a_recorded_centre_judged_by_its_print_alone_is_judged_again_by_its_chains_and_found_to_the_bit(monkeypatch):
    starts = ("empty", "given", "square", "bcc")
    recorded = [_row(seed, start, "study_176_2026-11-26T10-21-40Z") for seed in (0, 1, 2) for start in starts]
    _wire(monkeypatch, recorded, [dict(row, source="study 184's folder") for row in recorded])
    state = _state()
    assert dex_check.read_behind(None, state, None, None, SCIENCE) == 1
    found = state["register"]["verified"][LAW]
    assert found["how"] == register.TO_THE_BIT and found["agree"] == 12 and found["differ"] == 0, (
        "study 184's Dex page said 0 to the bit for four zones whose chains the dex it wrote held the same to the bit")
    assert found["chains_read"] and dex_check.read_behind(None, state, None, None, SCIENCE) == 0, "read once"
    assert register.reading(state)["verified"][register.TO_THE_BIT] == 1


def test_a_chain_that_differs_makes_the_zone_read_otherwise_and_says_where(monkeypatch):
    recorded = [_row(0, "empty", "study 181's folder"), _row(0, "bcc", "study 181's folder")]
    own = [dict(recorded[0], source="study 184's folder"), dict(recorded[1], source="study 184's folder", final_edges=9001)]
    _wire(monkeypatch, recorded, own)
    state = _state()
    assert dex_check.read_behind(None, state, None, None, SCIENCE) == 1
    found = state["register"]["verified"][LAW]
    assert found["how"] == register.OTHERWISE and (found["agree"], found["differ"]) == (1, 1)
    assert found["where"][-1]["read"] == "1 of 2 differ"


def test_a_zone_with_no_chain_here_or_already_to_the_bit_is_left_as_it_is(monkeypatch):
    _wire(monkeypatch, [_row(0, "empty", "study 181's folder")], [])
    state = _state()
    assert dex_check.read_behind(None, state, None, None, SCIENCE) == 0
    assert "chains_read" not in state["register"]["verified"][LAW], "no chain here yet: asked again at the next pass"
    done = _state(register.TO_THE_BIT)
    assert dex_check.read_behind(None, done, None, None, SCIENCE) == 0


def test_the_runs_that_read_a_class_again_at_16384_are_named_so_and_planned_as_one_seed_to_that_size():
    law = "ab" * 32
    state = {"campaigns": {"E": "10"}, "dex_groups": {"second": {"n": 16384, "seeds": 1, "bought": {law: "2026-12-02T06:10:14Z"}}}}
    assert zone_live.classing(state, "10", law) and not zone_live.classing(state, "8", law)
    assert not zone_live.classing(state, "10", "cd" * 32), "a zone's own step in the same campaign stays a zone's"
    assert zone_live.part_of(state, zone_live.CLASSING, "10", law) == "its class read again at N=16,384, 1 seed"
    spec = {"ladder": [64, 256, 1024, 4096, 16384, 65536], "default_seeds": 3}
    assert zone_live.planned_of(spec, zone_live.CLASSING, zone_live.second_of(state)) == ([64, 256, 1024, 4096, 16384], 2), (
        "one seed is one run from empty and one from the random start")
    finished = {"campaigns": {"E": "10"}, "dex_groups": {"second": dict(state["dex_groups"]["second"], done_utc="x")}}
    assert not zone_live.classing(finished, "10", law), "once the second size is read, a run there is the zone's"
    assert zone_live.ROLES.index(zone_live.CLASSING) < zone_live.ROLES.index(zone_live.ZONE)
