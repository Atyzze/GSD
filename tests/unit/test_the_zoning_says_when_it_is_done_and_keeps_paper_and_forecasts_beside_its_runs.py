from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.observability import schemes as S
from graph_scale_dynamics.operations import focus, paper_shadow, push, push_ladder, zoning
from graph_scale_dynamics.operations import zone_search as Z


def _zone(number, laws, parked=None, **more):
    return dict({"number": number, "class": number, "name": f"class {number}", "laws": laws, "codes": {},
                 "parked": parked}, **more)


def _state(zones, done=(), current=None, aside=(), check_done="2026-11-29T11:02:17Z"):
    laws = {law: {"verdict": "confirmed", "sizes": [4096]} for zone in zones for law in zone["laws"]}
    laws["denied"] = {"verdict": "denied", "sizes": []}
    return {"study": "183", "dex_first": True, "seeded": [{"bundle": "dex_182", "selected": True}], "events": [],
            "dex_check": {"laws": laws, "done_utc": check_done}, "dex_groups": {"zones": zones, "classes": []},
            "zones": list(done), "current": current, "aside": list(aside)}


def test_every_law_is_parked_mapped_alone_or_left_and_the_zoning_is_done_when_none_is_left():
    zones = [_zone(1, ["a", "b"]), _zone(2, ["c"]), _zone(3, ["d"]), _zone(4, ["k1", "k2"], parked="a lattice kept")]
    state = _state(zones, done=[{"centre": "a", "stage": "mapped", "members": ["b"], "region": "Z1"},
                                {"centre": "c", "stage": "unconfirmed", "members": []}])
    assert zoning.of_laws(state) == {"a": "mapped", "b": "mapped", "c": "alone", "d": "left", "k1": "parked",
                                     "k2": "parked", "denied": "not read"}
    found = zoning.reading(state)
    assert found["contract"] == "gsd-zoning-1" and found["by"] == {"parked": 2, "mapped": 2, "alone": 1, "on paper": 0,
                                                                   "passed over": 0, "left": 1, "not read": 1}
    assert found["zones"] == {"offered": 3, "searched": 2, "mapped": 1, "left": 1, "passed_over": 0, "searching": 0,
                              "waiting": 1}
    assert sum(found["by"].values()) == found["laws"] == 7, "every law under one word: the ledger sums to the dex"
    assert found["zones"]["searched"] + found["zones"]["passed_over"] + found["zones"]["left"] == found["zones"]["offered"]
    assert found["done"] is False
    assert found["left"] == [{"zone": 3, "class": "class 3", "laws": 1, "status": "waiting"}]
    assert found["said"].startswith("the zoning: 2 parked, 2 mapped, 1 alone; 1 laws in 1 zone left")
    assert found["zones_an_hour"] is not None and found["hours_left"] is not None, "the pace so far prices what is left"
    assert zoning.keep(state)["done_utc"] is None and not state["events"]
    state["zones"].append({"centre": "d", "stage": "mapped", "members": []})
    done = zoning.keep(state)
    assert done["done"] and done["done_utc"] and done["by"]["left"] == 0, "a law the check denied does not hold it open"
    assert done["said"] == "the zoning is done: every law is 2 parked, 3 mapped, 1 alone"
    assert [event["zoning"] for event in state["events"]] == ["done"]
    first = done["done_utc"]
    assert zoning.keep(state)["done_utc"] == first and len(state["events"]) == 1, "said once, and its hour kept"


def test_a_search_under_way_or_aside_and_a_check_not_ended_keep_the_zoning_open():
    zones = [_zone(1, ["a"]), _zone(2, ["k"], parked="a lattice kept")]
    searching = _state(zones, current={"law": "a", "stage": "neighbourhood", "search": {"stage": "edges"}})
    assert zoning.reading(searching)["left"][0]["status"] == "searching" and not zoning.reading(searching)["done"]
    mapped = [{"centre": "a", "stage": "mapped", "members": []}]
    aside = _state(zones, done=mapped, aside=[{"law": "z", "label": "S183-C8-G9", "search": {"stage": "confirming"}}])
    assert not zoning.reading(aside)["done"], "a search aside is still read"
    assert not zoning.reading(_state(zones, done=mapped, check_done=None))["done"], "the check has not ended"
    assert zoning.reading(_state(zones, done=mapped))["done"]
    assert zoning.reading({"study": "183"}) is None, "a folder with no dex read in has no zoning"
    paper = dict(_state(zones), zone_chosen={"paper": [{"centre": "a", "members": ["a"]}]})
    assert zoning.of_laws(dict(paper, dex_groups={"zones": []}))["a"] == "on paper"


def _term(op, c0, **params):
    return {"op": op, "params": params, "coeff": {"c0": c0, "scale": "one"}}


def _law(terms, swap: float = 0.0, zero: bool = True) -> dict:
    rest = (1.0 - swap) / 2.0
    return dsl.normalize({"dsl_version": 1, "init": "empty", "terms": terms,
                          "dynamics": {"kind": "equilibrium", "beta": 1.0, "zero_temperature": zero, "sweeps": 6,
                                       "move_mix": {"add": rest, "delete": rest, "swap": swap}}})


class _Flags:
    def __init__(self):
        self.flags = {}

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value


def test_paper_says_which_lattice_a_law_leaves_untouched_with_no_run():
    four = _law([_term("degree_anchor", 1.0, k=4)])
    assert paper_shadow.read(four, "square", 256) is True, "every node at degree 4: each single move raises the energy"
    assert paper_shadow.read(four, "triangular", 256) is False, "degree 6 where 4 is wanted: a delete is taken"
    assert paper_shadow.read(_law([_term("degree_anchor", 1.0, k=4)], zero=False), "square", 256) is None, (
        "at a finite temperature the paper has no word")
    assert paper_shadow.lattices() == ("square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def test_the_paper_is_read_a_little_each_pass_and_kept(monkeypatch):
    read = []
    monkeypatch.setattr(paper_shadow, "read", lambda spec, name, n=1024: read.append((spec["id"], name)) or name == "bcc")
    ticks = iter(range(100))
    repo = _Flags()
    laws = {"a": {"id": "a"}, "b": {"id": "b"}}
    assert paper_shadow.step(repo, laws, budget=3.0, clock=lambda: float(next(ticks))) == 3, (
        "a reading a second in this clock: three fit a budget of three, and one is always read")
    assert read == [("a", "square"), ("a", "triangular"), ("a", "cubic")]
    assert paper_shadow.owed(["a", "b"], paper_shadow.kept(repo))[0] == ("a", "bcc")
    while paper_shadow.step(repo, laws, budget=100.0):
        pass
    held = paper_shadow.kept(repo)
    assert held["a"]["bcc"] is True and held["b"]["tesseract"] is False and len(read) == 12, "each start read once"
    assert paper_shadow.step(repo, laws) == 0 and paper_shadow.owed(["a", "b"], held) == []
    monkeypatch.setattr(paper_shadow, "read", lambda spec, name, n=1024: 1 / 0)
    assert paper_shadow.step(repo, {"c": {"id": "c"}}, budget=100.0) == 6
    assert paper_shadow.kept(repo)["c"]["square"] == "not read: ZeroDivisionError", "a law the paper cannot read says so"


def _conditions(**did):
    names = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
    return {"n": 4096, "starts": {name: {"state": "kept" if did.get(name) == "untouched" else "dark",
                                         "did": did.get(name, "thinned")} for name in names}}


def test_the_paper_is_compared_with_what_the_runs_did_and_nothing_acts_on_it():
    conditions = {"a": _conditions(bcc="untouched", square="untouched"), "b": _conditions(bcc="untouched"),
                  "hot": _conditions(bcc="untouched")}
    held = {"a": {"square": True, "triangular": False, "cubic": False, "bcc": True, "fcc": False, "tesseract": False},
            "b": {"square": True, "triangular": False, "cubic": False, "bcc": False, "fcc": False, "tesseract": False},
            "hot": dict.fromkeys(paper_shadow.lattices()), "gone": {"square": True}}
    found = paper_shadow.compared(conditions, held, {"b": "S182-C8-G94"})
    assert (found["laws"], found["starts"], found["agree"], found["differ"]) == (2, 12, 10, 2)
    assert found["paper_only"] == [["S182-C8-G94", "square"]], "untouched on paper, moved in the run"
    assert found["run_only"] == [["S182-C8-G94", "bcc"]], "moved on paper, untouched in the run"
    assert found["not_at_zero_temperature"] == 1
    assert found["said"] == ("paper beside the runs, in shadow: on 10 of 12 lattice starts of 2 laws at zero "
                             "temperature the paper and the run agree on untouched or moved; 1 laws at a finite "
                             "temperature are not read on paper; nothing acts on it")
    assert paper_shadow.compared({}, {})["said"] == "paper beside the runs: no lattice start read on paper yet"


def _reading(n, numbers=None, **states):
    names = ("empty", "given", "square", "bcc")
    return {"conditions": {"n": n, "starts": {name: {"state": states.get(name, "dark")} for name in names},
                           "numbers": numbers or {}}}


def test_what_the_smaller_size_foretold_of_an_edge_s_laws_is_written_before_the_run_and_compared_after():
    before = Z.told_before(_reading(4096, {"square": {"mean_degree": [4.5, None], "giant_fraction": [0.99, None]},
                                           "given": {"mean_degree": [0.05, None], "giant_fraction": [0.0, None]}},
                                    square="another", given="empty", bcc="kept"))
    assert before == {"n": 4096, "states": {"empty": "dark", "given": "empty", "square": "another", "bcc": "kept"},
                      "numbers": {"square": {"mean_degree": [4.5, None], "giant_fraction": [0.99, None]},
                                  "given": {"mean_degree": [0.05, None], "giant_fraction": [0.0, None]}}}
    assert Z.told_before({"kind": "moved", "curves": {}}) is None, "a reading with no condition foretells nothing"
    after = _reading(16384, {"square": {"mean_degree": [2.0, None], "giant_fraction": [0.3, None]},
                             "given": {"mean_degree": [0.052, None], "giant_fraction": [0.0, None]}},
                     square="dark", given="dark", bcc="kept")
    told = Z.told_after({"lo": before, "hi": None}, {"lo": after, "hi": None}, 16384)
    assert (told["from_n"], told["at_n"], told["starts"], told["right"]) == (4096, 16384, 4, 2)
    assert told["late"] == [["lo", "square", "another", "dark"]], "the state changed and its numbers with it: late"
    assert told["in_word_only"] == [["lo", "given", "empty", "dark"]], "0.050 to 0.052 across the empty line: a word"
    assert Z.told_after(None, {}, 16384) is None
    search = {"edges": {"a +": {"told": told}, "a -": {"told": None}, "b +": {"told": dict(told, starts=8, right=8, late=[],
                                                                                         in_word_only=[])}}}
    assert Z.forecasts(search) == {"edges": 2, "starts": 12, "right": 10, "late": 1, "in_word_only": 1}


def test_an_edge_that_is_not_where_it_was_at_the_larger_size_is_followed_along_the_steps_its_line_ran(monkeypatch):
    bought = []
    monkeypatch.setattr(Z, "bought", lambda repo, campaign, child, n: bought.append((child, n)) or f"law at {child}")
    monkeypatch.setattr(Z, "stepped", lambda spec, path, sign, at: at)
    monkeypatch.setattr(focus, "_spec_of", lambda repo, campaign, law: {"terms": []})
    steps = {Z._key(at): {"at": at, "law": f"s{at}", "verdict": verdict} for at, verdict in
             ((0.1, Z.ALIKE), (0.2, Z.ALIKE), (0.4, Z.OTHER), (0.8, Z.OTHER), (0.3, Z.ALIKE), (0.35, Z.OTHER))}
    search = {"lines": {"a +": {"param": "a", "sign": 1, "path": ["terms", 0, "c0"], "steps": steps}}}
    current = {"law": "L", "of": "8"}
    edge = {"param": "a", "sign": 1, "lo": 0.3, "hi": 0.35}
    assert Z._follow(None, current, search, edge, Z.ALIKE, Z.ALIKE, "16", 16384) == 1, "both sides alike: look outward"
    assert bought == [(0.4, 16384)] and edge["follow"]["way"] == Z.OUTWARD and edge["follow"]["verdict"] is None
    assert not Z.followed({"edges": {"a +": edge}}), "the search waits for the step it follows to be read"
    assert Z._follow(None, current, search, edge, Z.ALIKE, Z.ALIKE, "16", 16384) == 0, "followed once"
    out = Z.moved_to(edge, dict(edge["follow"], verdict=Z.OTHER), 16384)
    assert out == {"n": 16384, "lo": 0.35, "hi": 0.4, "why": "it moved outward with N: between 0.35 and 0.4 at N=16,384"}
    assert Z.moved_to(edge, dict(edge["follow"], verdict=Z.ALIKE), 16384)["why"] == (
        "alike to 0.4 at N=16,384: no edge found to there")
    inward = {"param": "a", "sign": 1, "lo": 0.3, "hi": 0.35}
    assert Z._follow(None, current, search, inward, Z.OTHER, Z.OTHER, "16", 16384) == 1, "the inside other: look inward"
    assert bought[-1] == (0.2, 16384) and inward["follow"]["way"] == Z.INWARD, "the nearest step inside that read alike"
    assert Z.moved_to(inward, dict(inward["follow"], verdict=Z.ALIKE), 16384)["why"] == (
        "it moved inward with N: between 0.2 and 0.3 at N=16,384")
    assert Z.moved_to(inward, dict(inward["follow"], verdict=Z.OTHER), 16384)["hi"] == 0.2
    last = {"param": "a", "sign": 1, "lo": 0.4, "hi": 0.8}
    assert Z._follow(None, current, search, last, Z.ALIKE, Z.ALIKE, "16", 16384) == 0, "no step beyond the last"
    assert last["follow"]["verdict"] == "no step" and last["at_confirm"]["hi"] is None and Z.followed({"edges": {"a": last}})
    assert "no edge found" in last["at_confirm"]["why"]
    held = {"param": "a", "sign": 1, "lo": 0.3, "hi": 0.35}
    assert Z._follow(None, current, search, held, Z.ALIKE, None, "16", 16384) == 0 and "follow" not in held, "not read yet"
    assert [step["at"] for step in Z.steps_run(search["lines"]["a +"])] == [0.1, 0.2, 0.3, 0.35, 0.4, 0.8]
    assert (Z.surprise_to({}), Z.surprise_to({"plan": {"search": {"surprise_to": 1048576}}})) == (262144, 1048576)


def _side(degree, giant, d=None):
    return {"mean_degree": {"mean": degree, "se": 0.01}, "giant_fraction": {"mean": giant}, "kappa": {"mean": 0.0},
            **({"d_s": {"mean": d}, "d_V": {"mean": d}, "d_B": {"mean": d}} if d else {}),
            "moved": {"median": 0.5, "values": [0.5] * 3, "seeds": 3, "of": 3}, "ended_at_cap": {"seeds": 0, "of": 3}}


def test_a_central_law_goes_one_size_deeper_only_where_its_last_size_was_not_what_the_one_below_told(monkeypatch):
    from graph_scale_dynamics.operations import dex_groups
    steady = {"rungs": [{"n": 16384, "empty": _side(0.0, 0.0), "more_given": {"bcc": _side(8.0, 1.0, 3.0)}},
                        {"n": 65536, "empty": _side(0.0, 0.0), "more_given": {"bcc": _side(8.0, 1.0, 3.02)}}]}
    broken = {"rungs": [steady["rungs"][0],
                        {"n": 65536, "empty": _side(0.0, 0.0), "more_given": {"bcc": _side(3.0, 0.2)}}]}
    chains = {"calm": steady, "wild": broken}
    monkeypatch.setattr(dex_groups, "chains_of", lambda repo, campaign, law: chains.get(law))
    monkeypatch.setattr(dex_groups, "wanted_of", lambda repo, campaign, law: None)
    calm = push_ladder.surprise(_Flags(), "11", "calm", 65536)
    assert calm["as_told"] and (calm["from_n"], calm["at_n"]) == (16384, 65536)
    wild = push_ladder.surprise(_Flags(), "11", "wild", 65536)
    assert not wild["as_told"] and wild["why"].startswith("bcc kept to dark (mean_degree 8 against 3")
    assert push_ladder.surprise(_Flags(), "11", "calm", 262144) is None, "not read at that size: nothing to say"
    ladder = [64, 256, 1024, 4096, 16384, 65536, 262144, 1048576]
    state = {"events": [], "pushed": [], "pushed_done": [{"law": "wild", "at_n": 65536, "rule": "ceiling"},
                                                         {"law": "calm", "at_n": 65536, "rule": "ceiling"}]}
    listed = {"law": "calm", "of": "5", "label": "S183-C5-G1", "until": 65536}
    assert push_ladder.deeper_where_surprised(_Flags(), state, "11", "calm", listed, 65536, ladder)["as_told"]
    assert push.laws(state) == [] and state["pushed_done"][1]["forecast"]["as_told"], "as told: it rests at 65,536"
    found = push_ladder.deeper_where_surprised(_Flags(), state, "11", "wild", dict(listed, law="wild", label="S183-C5-G2"),
                                               65536, ladder)
    assert found["pushed_to"] == 262144 and push.laws(state) == ["wild"] and push.ceiling_of(state, "wild") == 262144
    assert state["pushed"][0]["by"] == "N=65,536 was not what N=16,384 told: one size deeper"
    assert state["events"][-1]["pushed_deeper"] == "S183-C5-G2" and state["pushed_done"][0]["forecast"]["as_told"] is False
    state["pushed"] = []
    again = push_ladder.deeper_where_surprised(_Flags(), dict(state, plan={"search": {"surprise_to": 65536}}), "11",
                                               "wild", dict(listed, law="wild"), 65536, ladder)
    assert "pushed_to" not in again, "the plan's surprise_to is as deep as it goes by itself"


def test_a_law_named_by_its_hex_takes_its_g_number_once_it_has_run(monkeypatch):
    graphs = {("5", "51a39c037afe"): 1}
    monkeypatch.setattr(focus, "graph_number", lambda repo, campaign, law: graphs.get((campaign, law[:12])))
    law, other = "51a39c037afe" + "0" * 52, "6f9e3d360000" + "0" * 52
    state = {"pushed": [{"law": law, "of": "5", "label": "S182-C5-51a39c03"}, {"law": other, "of": "5",
                                                                              "label": "S182-C5-6f9e3d36"}],
             "pushed_done": [], "contenders": {law: {"of": "5", "label": "S182-C5-51a39c03"}},
             "depths": {law: {"label": "S182-C5-51a39c03"}}, "depth_now": {"law": law, "label": "S182-C5-51a39c03",
                                                                           "campaign": "11"},
             "zones": [{"central": {"law": law, "of": "5", "label": "S182-C5-51a39c03"}}],
             "done": [{"search": {"central": {"law": law, "label": "S182-C5-51a39c03"}}}, {"search": None}],
             "current": None, "regions": [{"zones": [{"central": {"law": law, "label": "S182-C5-51a39c03"}}]}]}

    class Repo:
        def campaign(self, key):
            return {"spec": {"study_design": {"study": "182"}}}

    assert focus.recoded(Repo(), state) == 7, "the push list, the contenders, the depths, the push now and the zones"
    assert state["pushed"][0]["label"] == "S182-C5-G1" == state["depth_now"]["label"] == state["zones"][0]["central"]["label"]
    assert state["pushed"][1]["label"] == "S182-C5-6f9e3d36", "a law that has not run yet keeps its hex"
    assert state["done"][0]["search"]["central"]["label"] == "S182-C5-G1"
    assert focus.recoded(Repo(), state) == 0, "a G code is not asked for again"
    assert json.dumps(state)


def test_the_plan_carries_the_numbers_of_916():
    assert push.TOP == 10, "the Top page lists the ten deepest laws, not a hundred"
    assert push.BY_THE_OPERATOR == "the operator"
    assert Z.SURPRISE_TO == 262144 and Z.CONTRACT == "gsd-zone-search-9"
    assert S.scheme("915")["forecaster"] == "persist" and S.scheme("916")["classer"] == "settled"
    with pytest.raises(ValueError):
        S.scheme("999")
