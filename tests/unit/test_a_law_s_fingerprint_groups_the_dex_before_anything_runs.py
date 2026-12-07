from __future__ import annotations

from graph_scale_dynamics.observability import fingerprint as F

TOL = F.tolerance("d_s")


def _block(value, seeds=3, of=3):
    return {"mean": value, "seeds": seeds if value is not None else 0, "of": of}


def _side(degree, *, moved=0.4, capped=0, d_s=None, d_V=None, d_B=None, d_w=None):
    return {"mean_degree": _block(degree), "moved": {"median": moved}, "ended_at_cap": {"seeds": capped, "of": 3},
            "d_s": _block(d_s), "d_V": _block(d_V), "d_B": _block(d_B), "d_w": _block(d_w)}


def _rung(n, square, *, empty=None, given=None):
    return {"n": n, "empty": empty or _side(0.0, moved=None), "given": given or _side(5.0),
            "more_given": {"square": square}}


def _law(d_s, *, moved=0.0, degree=4.0, given=None, sizes=(64, 256, 1024, 4096), **more):
    values = list(d_s) if isinstance(d_s, (list, tuple)) else [d_s] * len(sizes)
    return {"rungs": [_rung(n, _side(degree, moved=moved, d_s=value, **more), given=given)
                      for n, value in zip(sizes, values, strict=True)]}


def test_a_trend_is_read_over_the_three_highest_sizes():
    assert F.trend_of([2.0, 2.0 * (1 + 0.5 * TOL), 2.0], TOL) == {"trend": F.STEADY, "at": 2.0, "points": 3}
    assert F.trend_of([2.0, 2.3, 2.6], TOL)["trend"] == F.RISING and F.trend_of([2.0, 2.0, 2.4], TOL)["trend"] == F.RISING
    assert F.trend_of([3.0, 2.6, 2.6], TOL)["trend"] == F.FALLING
    assert F.trend_of([2.0, 2.6, 2.1], TOL)["trend"] == F.TURNING
    assert F.trend_of([2.0, None, 2.0], TOL) == {"trend": F.APPEARS, "at": 2.0, "points": 1}, (
        "read at the largest size alone: not yet a trend")
    assert F.trend_of([None, 2.0, 2.0], TOL) == {"trend": F.APPEARS, "at": 2.0, "points": 2}, (
        "two sizes are not a trend: it is named on three readings")
    assert F.trend_of([None, 2.0, 2.6], TOL)["trend"] == F.APPEARS and F.trend_of([2.0, 2.0], TOL)["trend"] == F.APPEARS
    assert F.trend_of([2.0, 2.0, None], TOL) == {"trend": F.LOST, "at": None, "points": 0}
    assert F.trend_of([None, None, None], TOL)["trend"] == F.NONE
    assert F.steady_from([64, 256, 1024, 4096], [1.0, 2.0, 2.0, 2.0], TOL) == 256, "where it stopped moving"
    assert F.steady_from([64, 256, 1024, 4096], [2.0, 2.0, 2.0, 2.0], TOL) == 64
    assert F.steady_from([64, 256, 1024, 4096], [2.0, 2.0, 2.0, None], TOL) is None


def test_a_fingerprint_is_each_start_s_end_and_each_probe_s_trend_over_its_three_highest_sizes():
    found = F.of_chains(_law([1.2, 2.0, 2.0, 2.004], d_V=2.0))
    assert found["n"] == 4096 and found["sizes"] == [256, 1024, 4096]
    assert sorted(found["starts"]) == ["empty", "given", "square"], "every start, the random one among them"
    square = found["starts"]["square"]
    assert square["state"] == F.UNMOVED and square["degree"] == 4.0
    assert square["probes"]["d_s"] == {"trend": F.STEADY, "at": 2.004, "points": 3, "values": [2.0, 2.0, 2.004],
                                       "since": 256}
    assert square["probes"]["d_B"] == {"trend": F.NONE, "at": None, "points": 0, "values": [None, None, None],
                                       "since": None}
    assert found["starts"]["empty"]["state"] == F.EMPTY and found["starts"]["given"]["state"] == F.MOVED
    assert F.of_chains(_law(2.0, sizes=(64, 256, 1024))) is None, "not read at 4,096: no fingerprint"
    assert F.of_chains(_law(2.0, sizes=(1024, 4096)))["sizes"] == [1024, 4096]
    deeper = F.of_chains(_law(2.0, sizes=(1024, 4096, 16384, 65536)), 65536)
    assert deeper["sizes"] == [4096, 16384, 65536] and deeper["starts"]["square"]["probes"]["d_s"]["since"] == 1024
    assert F.of_chains(_law(2.0, sizes=(1024, 4096, 16384)), 4096)["sizes"] == [1024, 4096], "nothing above the size asked"
    capped = F.of_chains({"rungs": [_rung(4096, _side(31.0, capped=3))]})
    assert capped["starts"]["square"]["state"] == F.CAP
    half = F.of_chains({"rungs": [_rung(4096, {**_side(4.0), "d_s": _block(2.0, seeds=1)})]})
    assert half["starts"]["square"]["probes"]["d_s"]["trend"] == F.NONE, "one seed of three is not a reading"


def test_two_laws_are_alike_when_every_start_ends_alike_and_every_probe_keeps_one_trend_and_level():
    a = F.of_chains(_law(2.0))
    near = F.of_chains(_law(2.0 * (1 + 0.9 * TOL)))
    far = F.of_chains(_law(2.0 * (1 + 1.5 * TOL)))
    rising = F.of_chains(_law([1.0, 1.5, 1.7, 2.0]))
    lost = F.of_chains(_law([2.0, 2.0, 2.0, None]))
    moved = F.of_chains(_law(2.0, moved=0.3))
    assert F.alike(a, near) == (True, "every probe of every start keeps one trend and one level over N=256, 1,024, 4,096")
    assert F.alike(a, far) == (False, f"d_s on the square start reads 2.00 and {2.0 * (1 + 1.5 * TOL):.2f}, more than "
                                      f"{TOL:.0%} apart")
    assert F.alike(a, rising) == (False, "d_s on the square start is steady on one and rising on the other"), (
        "the same level at the largest size, reached by another trend: not the same light")
    assert F.alike(a, lost) == (False, "d_s on the square start is steady on one and lost on the other")
    assert F.alike(a, moved) == (False, "the square start ends unmoved on one and moved on the other")
    other_random = F.of_chains(_law(2.0, given=_side(29.0, capped=3)))
    assert F.alike(a, other_random) == (False, "the given start ends moved on one and cap on the other"), (
        "the random start is a start like the others: compared")
    emptied = F.of_chains({"rungs": [_rung(4096, _side(0.0, moved=None))]})
    capped = F.of_chains({"rungs": [_rung(4096, _side(31.0, capped=3))]})
    assert F.alike(emptied, capped)[0] is False, "no reading on both, for two reasons: not the same light"
    deeper = F.of_chains(_law(2.0, sizes=(1024, 4096, 16384)), 16384)
    assert F.alike(a, deeper) == (None, "read to N=4,096 and to N=16,384: not compared")
    assert F.alike(a, None)[0] is None


def test_the_dex_is_gathered_into_candidate_zones_inside_a_term_set_and_classes_over_all():
    lattice, empty = _law(2.0), {"rungs": [_rung(4096, _side(0.0, moved=None))]}
    prints = {"a": F.of_chains(lattice), "b": F.of_chains(lattice), "c": F.of_chains(empty), "d": F.of_chains(lattice),
              "e": F.of_chains(empty)}
    found = F.consolidated(prints, {"a": "one", "b": "one", "c": "one", "d": "two", "e": "three"})
    assert found["laws"] == 5 and found["families"] == 3
    zones = {tuple(z["laws"]): z for z in found["zones"]}
    assert set(zones) == {("a", "b"), ("c",), ("d",), ("e",)}, "alike laws of one term set are one candidate zone"
    assert found["zones"][0]["laws"] == ["a", "b"] and found["zones"][0]["number"] == 1, "the largest first"
    assert zones[("a", "b")]["class"] == zones[("d",)]["class"], "alike over term sets: one class"
    assert zones[("c",)]["class"] == zones[("e",)]["class"] != zones[("d",)]["class"]
    assert len(found["classes"]) == 2 and found["classes"][0] == {"number": 1, "laws": 3, "families": 2, "of": "a"}
    assert found["alone"] == 3


def test_a_reading_that_differs_from_the_one_recorded_says_where():
    recorded = F.of_chains(_law(2.0, d_V=2.0))
    assert F.differs(recorded, recorded) == []
    ours = F.of_chains(_law([2.0, 2.0, 2.0, 2.1], moved=0.2))
    assert F.differs(recorded, ours) == [
        {"start": "square", "what": "state", "recorded": "unmoved", "read": "moved"},
        {"start": "square", "what": "d_s", "recorded": 2.0, "read": 2.1},
        {"start": "square", "what": "d_V trend", "recorded": "steady", "read": "none"},
        {"start": "square", "what": "d_V", "recorded": 2.0, "read": None}]
    assert "square: unmoved, d_s steady at 2, d_V steady at 2" in F.words(recorded)
    assert "empty: empty, no probe reads" in F.words(recorded)


def test_a_fingerprint_is_read_from_a_law_s_eight_chains_as_the_fleet_reads_them():
    import importlib.util
    import json
    from pathlib import Path

    from tests.support.engines import require_rust_engine
    require_rust_engine()
    from graph_scale_dynamics.observability import two_chains
    from graph_scale_dynamics.operations import dex_groups
    from graph_scale_dynamics.scaleflow import engine_door
    from graph_scale_dynamics.scaleflow.one_shot import analyze_one_shot_envelope, run_one_shot
    path = Path(__file__).with_name("test_the_eight_starts_run.py")
    module_spec = importlib.util.spec_from_file_location("eight_starts", path)
    eight = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(eight)
    spec = eight._spec()
    policy = dict(eight.one_shot_policy(spec, 64, "5" * 64, eight.LAW), max_sweeps_multiplier=64)
    rows = []
    for seed in (0, 1, 2):
        envelope = run_one_shot(eight.LAW, 64, seed, one_shot=policy, record_points=40,
                                simulate=engine_door.simulate_of("rust"))
        metrics, _ = analyze_one_shot_envelope(envelope, seed=seed)
        rows.append({"n": 64, "seed": seed, "metrics": metrics})
    assert [row["metrics"]["health"]["rung_terminal"]["reason"] for row in rows] == ["completed"] * 3, (
        "since 992 the certificate counts over the late run, and seed 0, at the ceiling before, is certified")
    given = (spec.get("sampling_contract") or {}).get("given_starts")
    health = dict(rows[0]["metrics"]["health"], rung_terminal=dict(rows[0]["metrics"]["health"]["rung_terminal"],
                                                                    reason="ceiling"))
    stopped = [dict(rows[0], metrics=dict(rows[0]["metrics"], health=health)), *rows[1:]]
    refused = F.of_chains(two_chains.chains_per_rung(stopped, given), 64)
    assert {cell["state"] for cell in refused["starts"].values()} == {F.UNREAD}, (
        "a seed at the ceiling refuses its rung: no start is read from it")
    chains = two_chains.chains_per_rung(rows[1:], given)
    found = F.of_chains(chains, 64)
    assert set(found["starts"]) == {"empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract"}
    for cell in found["starts"].values():
        assert cell["state"] in F.STATES and cell["state"] != F.UNREAD, cell
        assert set(cell) == {"state", "degree", "probes", "lit", "readout"} and set(cell["probes"]) == set(F.PROBES)
        assert all(probe["trend"] in F.TRENDS for probe in cell["probes"].values())
    assert json.loads(json.dumps(found)) == found, "kept as plain data"
    assert F.alike(found, found)[0] is True and F.differs(found, found) == []
    assert [row[0] for row in dex_groups.strip(found)] == list(dex_groups.ORDER), "drawn in one order of starts"
    assert all(len(row) == 6 and all(len(cell) == 2 for cell in row[2:]) for row in dex_groups.strip(found))


def test_a_start_s_light_is_also_kept_by_size_with_one_number_in_quarter_steps():
    assert [F.quarter(v) for v in (3.0, 2.76, 3.25, 3.27, 0.98, 4.49, None)] == ["3", "3", "3", "3-4", "1", "4-5", None]
    found = F.of_chains(_law([None, 2.0, 2.0, 2.004], d_V=2.0))
    assert found["ladder"] == [64, 256, 1024, 4096], "the four highest sizes, drawn as four blocks"
    square = found["starts"]["square"]
    assert square["lit"] == [1, 2, 2, 2], "how many of the four probes read at each of them"
    assert square["readout"] == {"d": 2.002, "step": "2"}, "the middle of d_s, d_V and d_B at the largest size"
    assert found["starts"]["empty"]["lit"] == [0, 0, 0, 0] and found["starts"]["empty"]["readout"] is None
    apart = F.readout({"d_s": {"mean": 2.48, "seeds": 3, "of": 3}, "d_V": {"mean": 3.416, "seeds": 3, "of": 3},
                       "d_w": {"mean": 2.0, "seeds": 3, "of": 3}})
    assert apart == {"d": 2.948, "step": None, "apart": [2.48, 3.416]}, (
        "probes more than a quarter apart name no step; d_w, the walk's own exponent, is never in the number")
    walk_only = F.readout({"d_w": {"mean": 2.0, "seeds": 3, "of": 3}})
    assert walk_only is None
    alike, _why = F.alike(found, dict(found, ladder=[1, 2], starts={k: dict(v, lit=[9], readout=None) for k, v in found["starts"].items()}))
    assert alike is True, "what is drawn by size judges nothing: likeness is the trends and levels, as in 910"
