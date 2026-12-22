from __future__ import annotations

LAW = "a" * 64


def _ours(sweeps: int) -> list[dict]:
    return [{"candidate_id": LAW, "n": 16384, "seed": 0, "start": start, "sweeps_multiplier": length, "ran": True}
            for start, length in (("empty", sweeps), ("bcc", 64))]


def _theirs(sweeps: int) -> list[dict]:
    return [{"law": LAW, "n": 16384, "seed": seed, "chain": start, "sweeps_multiplier": sweeps, "ran": True}
            for seed in (0, 1, 2) for start in ("empty", "bcc")]


def test_the_second_size_runs_the_record_s_longer_chain_once_on_the_seed_it_ran_before_it_reads(monkeypatch):
    from graph_scale_dynamics.operations import dex_check, dex_groups, rows, zone_search
    whole = {"now": True}
    monkeypatch.setattr(zone_search, "run_whole", lambda *_a: {16384: {"done": 1}} if whole["now"] else None)
    monkeypatch.setattr(rows, "chain_runs", lambda _repo, law=None, campaign=None, n=None: _ours(16))
    record = {"rows": _theirs(64)}
    monkeypatch.setattr(dex_groups, "recorded_chains", lambda _state, _root, _law: list(record["rows"]))
    bought = []

    def buy(_repo, campaign, law, n, owed, *, by):
        bought.append((campaign, law, n, owed, by))
        return 1

    monkeypatch.setattr(dex_check, "buy_longer", buy)
    held = {"bought": {LAW: "2026-12-04T10:00:00Z"}}
    whole["now"] = False
    assert not dex_groups.longer_first(None, {}, held, "11", LAW, 16384, None), "nothing is asked before its run is whole"
    whole["now"] = True
    assert dex_groups.longer_first(None, {}, held, "11", LAW, 16384, None)
    assert bought == [("11", LAW, 16384, {"empty": {"sweeps": 64, "seeds": [0], "here": 16}}, "the second size")], (
        "at the record's length, on the seed both ran, for the one start that ran shorter here")
    assert held["longer"][LAW]["starts"]["empty"]["sweeps"] == 64 and held["bought"][LAW] != "2026-12-04T10:00:00Z", \
        "the wait for its reading starts again from the longer chain"
    assert not dex_groups.longer_first(None, {}, held, "11", LAW, 16384, None) and len(bought) == 1, "once"
    record["rows"] = _theirs(16)
    fresh = {"bought": {LAW: "2026-12-04T10:00:00Z"}}
    assert not dex_groups.longer_first(None, {}, fresh, "11", LAW, 16384, None) and len(bought) == 1, \
        "a record no longer than this run is read at once"
