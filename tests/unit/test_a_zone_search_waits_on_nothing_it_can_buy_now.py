from __future__ import annotations

import pytest

from graph_scale_dynamics.operations import focus, modes, push
from graph_scale_dynamics.operations import zone_search as Z


def _line(steps: dict, *, sign: int = 1, lo: float = 0.0, hi=None, halvings: int = 0, param: str = "beta") -> dict:
    return {"param": param, "path": ["dynamics", "beta"], "sign": sign, "from": 0.19, "lo": lo, "hi": hi,
            "halvings": halvings, "done": False, "why": None,
            "steps": {Z._key(at): {"at": at, "law": law, "verdict": verdict, "why": None, **extra}
                      for at, (law, verdict, *more) in steps.items() for extra in [more[0] if more else {}]}}


def test_a_line_names_the_points_it_may_need_two_and_three_verdicts_on():
    one = _line({0.1: ("a", None)})
    assert Z.ahead(one) == Z.ahead(one, 1) == [0.2, 0.05], "one verdict on, as since 906"
    two = _line({0.1: ("a", None), 0.2: ("b", None, {"ahead": True}), 0.05: ("c", None, {"ahead": True})})
    assert Z.ahead(two, 1) == [], "both points one verdict on are bought: nothing more at that depth"
    assert Z.ahead(two, 2) == [0.4, 0.15, 0.075, 0.025], (
        "two verdicts on: out again, or halfway between, for each way the first step may read")
    three = _line({0.1: ("a", None), 0.2: ("b", None), 0.4: ("c", None), 0.15: ("d", None)})
    assert 0.8 in Z.ahead(three, 3) and 0.3 in Z.ahead(three, 3), "three on, the points after 0.4"
    assert Z.ahead(_line({0.1: ("a", Z.ALIKE)}, lo=0.1), 3) == [], "nothing under way: the line steps as before"
    assert Z.ahead_depth({"plan": {"search": {"ahead_depth": 2}}}) == 2 and Z.ahead_depth({}) == Z.AHEAD_DEPTH == 3
    assert Z.ahead_depth({"plan": {"search": {"ahead_depth": 0}}}) == 1, "never less than the one of 906"


def test_free_workers_buy_a_line_deeper_before_they_stand_idle(monkeypatch):
    put = []

    def buy(repo, state, current, line, at, campaign, **extra):
        put.append((line["param"], at))
        line["steps"][Z._key(at)] = {"at": at, "law": f"{line['param']}{at}", "verdict": None, **extra}

    monkeypatch.setattr(Z, "_put", buy)
    monkeypatch.setattr(Z, "free_runs", lambda repo: 30)
    search = {"lines": {"a +": _line({0.1: ("a", None)}, param="a"), "b +": _line({0.1: ("b", None)}, param="b")}}
    assert Z._look_ahead(None, {}, {}, search, "16") == 10, "30 free seeds are ten points, three seeds a point"
    assert put[:4] == [("a", 0.2), ("a", 0.05), ("b", 0.2), ("b", 0.05)], "every line one verdict on first"
    assert put[4:8] == [("a", 0.4), ("a", 0.15), ("a", 0.075), ("a", 0.025)], "then two on, line by line"
    assert all(step.get("ahead") for line in search["lines"].values() for at, step in line["steps"].items()
               if at != Z._key(0.1))
    put.clear()
    monkeypatch.setattr(Z, "free_runs", lambda repo: 2)
    assert Z._look_ahead(None, {}, {}, search, "16") == 0 and put == [], "no three seeds free: nothing is bought"


def test_a_line_s_first_step_is_bought_while_its_term_switched_off_is_still_read(monkeypatch):
    put = []

    def buy(repo, state, current, line, at, campaign, **extra):
        put.append((line["param"], line["sign"], at, extra))
        line["steps"][Z._key(at)] = {"at": at, "law": "x", "verdict": None, **extra}

    monkeypatch.setattr(Z, "_put", buy)
    monkeypatch.setattr(Z, "free_runs", lambda repo: 6)
    search = {"lines": {"a +": _line({}, param="a"), "a -": _line({}, sign=-1, param="a"), "b +": _line({}, param="b"),
                        "c +": dict(_line({}, param="c"), done=True)}}
    assert [line["param"] for line in Z.first_steps(search)] == ["a", "a", "b"], "a line done has no first step"
    assert Z._first_ahead(None, {}, {}, search, "16") == 2, "six free seeds: two first steps"
    assert put == [("a", 1, 0.1, {"ahead": True}), ("a", -1, 0.1, {"ahead": True})]
    assert Z._first_ahead(None, {}, {}, search, "16") == 1 and put[-1][:3] == ("b", 1, 0.1), "then the next"
    assert Z._first_ahead(None, {}, {}, search, "16") == 0, "a first step bought is not bought twice"


def test_a_term_that_reads_alike_switched_off_closes_its_line_though_a_step_was_bought_ahead():
    spec = {"terms": [{"op": "edge_count", "coeff": {"c0": 1.0}}, {"op": "triangle_count", "coeff": {"c0": -1.0}}]}
    ahead = dict(_line({0.1: ("a", None, {"ahead": True})}), path=["terms", 0, "c0"])
    judged = dict(_line({0.1: ("b", Z.ALIKE, {"ahead": True})}, lo=0.1), path=["terms", 0, "c0"])
    bought = dict(_line({0.1: ("c", None)}), path=["terms", 0, "c0"])
    search = {"lines": {"ahead": ahead, "judged": judged, "bought": bought},
              "off": {Z.off_key(spec, ["terms", 0, "c0"]): {"verdict": Z.ALIKE}}}
    Z.essential(search, spec)
    assert ahead["done"] and ahead["inessential"], "its only step was bought ahead and never read: the line closes"
    assert not judged["done"] and not bought["done"], "a line with a step read, or bought in its turn, steps on"


def test_a_search_steps_aside_once_every_run_of_its_confirm_is_bought():
    search = {"stage": Z.CONFIRMING, "confirm_n": 16384, "centre_at_confirm_in": "16",
              "lines": {"a +": dict(_line({}), hi=0.2), "a -": _line({}), "b +": dict(_line({}), hi=0.5, kinetic=True)},
              "edges": {"a +": {"held": None}}, "members": {}}
    current = {"law": "L", "label": "S1-C1-G1", "search": search}
    assert Z.may_step_aside({}, current)
    assert not Z.may_step_aside({}, dict(current, search=dict(search, stage=Z.STEPPING))), "not while it steps"
    assert not Z.may_step_aside({}, dict(current, search=dict(search, edges={}))), "an edge not bought yet"
    assert not Z.may_step_aside({}, dict(current, search=dict(search, centre_at_confirm_in=None)))
    assert not Z.may_step_aside({}, dict(current, stepped_aside_utc="2026-11-29T12:00:00Z")), "aside already"
    two = {Z.ASIDE: [{"search": {}, "law": "A"}, {"search": {"stage": Z.CONFIRMING}, "law": "B"},
                     {"search": {"stage": Z.CONFIRMING}, "law": "C"}]}
    assert len(Z.aside(two)) == 2 and not Z.may_step_aside(two, current), "two aside is the plan's side_by_side"
    assert Z.may_step_aside(dict(two, plan={"search": {"side_by_side": 3}}), current)
    assert not Z.may_step_aside({"plan": {"search": {"side_by_side": 0}}}, current), "0: one zone at a time, as 913"
    assert (Z.side_by_side({}), Z.confirm_to({}), Z.confirm_to({"plan": {"search": {"confirm_to": 262144}}})) == (
        2, 65536, 262144)


def test_what_a_search_waits_on_is_listed_stage_by_stage():
    state = {"campaigns": {Z.EDGES: "16"}}
    search = {"stage": Z.MEMBERS, "centre": None, "confirm_n": 16384, "off": {}, "edges": {}, "lines": {},
              "members": {"m1": {"campaign": "8", "near": True, "verdict": None},
                          "m2": {"campaign": "8", "near": False, "verdict": None},
                          "m3": {"campaign": "8", "near": True, "verdict": Z.ALIKE}}}
    current = {"law": "L", "of": "8", "search": search}
    assert Z.awaited(state, current) == [("8", "L", 4096, "its own reading"), ("8", "m1", 4096, "a law of its zone")]
    search.update(stage=Z.STEPPING, centre={"read_in": None}, members={},
                  off={"t": {"law": "o1", "verdict": None}, "u": {"law": None, "verdict": "refused"}},
                  lines={"a +": _line({0.1: ("s1", None), 0.2: ("s2", Z.ALIKE)}),
                         "b +": dict(_line({0.1: ("s3", None)}), done=True)})
    assert [what for *_x, what in Z.awaited(state, current)] == ["its centre beside its steps", "a term switched off",
                                                                 "a step"], "a line done waits on nothing"
    search.update(stage=Z.CONFIRMING, centre={"read_in": "16"},
                  edges={"a +": {"held": None, "lo_law": "e1", "hi_law": "e2"}, "b +": {"held": True, "lo_law": "e3"}})
    assert Z.awaited(state, current) == [("16", "L", 16384, "its centre at the confirm size"),
                                         ("16", "e1", 16384, "an edge"), ("16", "e2", 16384, "an edge")]

    class Repo:
        conn = None

        def __init__(self, rows):
            self.conn, self.rows = self, rows

        def execute(self, sql, params=()):
            rows = self.rows.get(params[1], [])

            class Found:
                def fetchall(self):
                    return rows
            return Found()

    found = Z.waits_on(Repo({"e1": [{"status": "leased", "c": 3}], "e2": [{"status": "queued", "c": 3}]}), state, current)
    assert (found["laws"], found["running"], found["queued"], found["to_n"]) == (3, 3, 3, 16384)
    assert found["words"] == "1 its centre at the confirm size, 2 an edges, to N=16,384: 3 seeds running, 3 queued"
    quiet = Z.waits_on(Repo({}), state, current)
    assert quiet["words"].endswith("every seed has run and its probes are being read")
    search.update(edges={}, centre_at_confirm={"kind": "made"})
    assert Z.waits_on(Repo({}), state, current)["words"].startswith("nothing: its next stage begins")


def test_the_focus_steps_every_five_seconds_while_any_zone_is_searched_or_waits_to_begin():
    assert focus.SEARCHING_INTERVAL_SECONDS == 5.0 and focus.INTERVAL_SECONDS == 60.0
    searching = {"current": {"stage": focus.NEIGHBOURHOOD, "search": {"stage": Z.MEMBERS}}}
    assert focus.interval_of(searching) == 5.0, "from its first stage on: 913 waited a minute to check its laws"
    assert focus.interval_of({"current": {"stage": focus.NEIGHBOURHOOD}}) == 60.0, "the ring method, as before"
    assert focus.interval_of({"current": None, "aside": [{"search": {"stage": Z.CONFIRMING}}]}) == 5.0
    chosen = {"dex_first": True, "zone_chosen": {"chosen": {"centre": "L"}}}
    assert focus.interval_of(chosen) == 5.0, "a zone chosen and not taken begins within seconds"
    assert focus.interval_of(dict(chosen, zone_chosen={"chosen": {"centre": "L"}, "taken_utc": "x"})) == 60.0
    assert focus.interval_of(None) == focus.interval_of({}) == 60.0
    ended = {"current": {"stage": focus.MAPPED, "search": {"stage": Z.DONE}}}
    assert focus.interval_of(ended) == 60.0


def test_a_slow_step_rests_longer_so_the_focus_takes_at_most_a_fifth_of_the_controller(monkeypatch):
    state = {"study": "182", "current": {"stage": focus.NEIGHBOURHOOD, "search": {"stage": Z.MEMBERS}}}
    monkeypatch.setattr(focus, "_TOOK", {})
    assert focus.rest_of(state) == 5.0, "a step never timed rests the interval"
    monkeypatch.setattr(focus, "_TOOK", {"182": 0.4})
    assert focus.rest_of(state) == 5.0, "a step of 0.4 s would rest 2 s: the interval is longer"
    monkeypatch.setattr(focus, "_TOOK", {"182": 3.0})
    assert focus.rest_of(state) == 15.0, "a step of 3 s rests 15: a fifth of the time at most"
    assert focus.rest_of({"study": "182"}) == 60.0 and focus.STEP_SHARE == 0.2


def test_the_fleet_s_wait_is_said_in_words_for_the_page():
    row = {"label": "S182-C8-G94", "where": "in focus", "on": {"words": "4 a steps, to N=4,096: 9 seeds running, 3 queued"}}
    said = focus.waits_words({}, [row], {"label": "S182-C5-G1", "to": 65536})
    assert said == ("S182-C8-G94 (in focus): 4 a steps, to N=4,096: 9 seeds running, 3 queued; "
                    "S182-C5-G1 is pushed to N=65,536")
    assert focus.waits_words({}, [], None) == "no zone has work: the blind draw has every worker"
    assert "begins at the focus's next step" in focus.waits_words(
        {"dex_first": True, "zone_chosen": {"chosen": {"centre": "L"}}}, [], None)
    ring = {"laws": 8, "alike": 8, "other": 0, "waiting": 0, "read": 8}
    held = {"plan": {"neighbourhood": {"read_n": 16384, "confirm_radius": 0.1, "confirm_share": 0.67,
                                       "lines_from_radius": 0.2}},
            "current": {"law": "f5d7dd9e", "label": "S188-C4-G1090", "stage": focus.NEIGHBOURHOOD, "kind": "frozen",
                        "tally": {"0.1": ring, "0.8": dict(ring, alike=7, waiting=1, read=7)},
                        "depth": {"holds_to": 16384}, "seeds": {"reproduced": True, "other": [], "of": 3},
                        "terms": {}, "points": {}}}
    assert modes.zone_work(held) == "S188-C4-G1090 is in focus"
    assert focus.waits_words(held, [], None) == (
        "S188-C4-G1090 is in focus, waiting on every ring (15 of 16 neighbours judged); the blind draw runs on every "
        "worker the zone leaves free"), "188 said \"no zone has work\" while the mode held every worker for this zone"
    state = {"current": None, "aside": [{"law": "A", "label": "S182-C8-G55", "stage": focus.NEIGHBOURHOOD, "search": {}}]}
    assert modes.zone_work(state) == "S182-C8-G55 has its edges read", "a search aside keeps the fleet on the zones"
    assert focus.place_of(state, "A") == {"region": None, "how": "its edges being read, beside the zone in focus"}


def test_a_central_law_is_pushed_to_the_plan_s_size_and_the_operator_s_button_goes_where_it_says():
    state: dict = {"events": []}
    assert push.add(state, "c1", "5", "S182-C5-G1", by="zone S182-C8-G94", until=65536)
    assert push.add(state, "o1", "8", "S182-C8-G7")
    assert push.ceiling_of(state, "c1") == 65536, "a zone's central law stops where the plan says"
    assert push.ceiling_of(state, "o1") == push.CEILING == 1_048_576, "a law the operator pushed goes to the ceiling"
    state["pushed"][0]["to"] = 4_194_304
    assert push.ceiling_of(state, "c1") == 4_194_304, "pushed past its ceiling, the larger number rules"
    assert push.LADDER == (16_384, 65_536, 262_144, 1_048_576, 4_194_304)
    assert push.RUNGS == push.BASE + push.LADDER and push.BASE == (64, 256, 1_024, 4_096)


def test_a_push_is_priced_size_by_size_from_the_law_s_own_runs():
    found = [{"n": 4096, "seconds": 10.0, "peak_bytes": 100_000_000}, {"n": 16384, "seconds": 80.0,
                                                                         "peak_bytes": 300_000_000}]
    cost = push.cost(None, "law", found=found)
    priced = [row for row in cost["sizes"] if not row["run"]]
    assert cost["read_to"] == 16384 and [row["n"] for row in cost["sizes"] if row["run"]] == [4096, 16384]
    assert [row["n"] for row in priced] == [65536, 262144, 1048576, 4194304]
    first = priced[0]
    assert first["growth"] == pytest.approx(1.5) and first["seconds"] == pytest.approx(640.0), (
        "eight times the time for four times the size: N to the 1.5, so 65,536 is eight times 16,384")
    assert first["peak_bytes"] == 1_200_000_000, "memory grew less than linearly: priced linearly, the least"
    assert first["core_hours"] == pytest.approx(0.53) and first["hours"] == pytest.approx(0.18), "three seeds side by side"
    assert priced[1]["seconds"] == pytest.approx(5120.0), "each size priced on the one before"
    assert priced[1]["core_hours_from_here"] == pytest.approx(0.53 + 4.27)
    assert push.bytes_at([{"n": 4096, "peak_bytes": 10}, {"n": 16384, "peak_bytes": 1000}], 65536) == 16000, (
        "memory growing faster than the square is priced at the square")
    run = push.cost(None, "law", found=found + [{"n": 65536, "seconds": 700.0, "peak_bytes": 1_000_000_000}])
    deep = {row["n"]: row for row in run["sizes"]}
    assert {key: deep[65536][key] for key in ("n", "run", "seconds", "peak_bytes")} == {
        "n": 65536, "run": True, "seconds": 700.0, "peak_bytes": 1_000_000_000}
    assert deep[262144]["run"] is False and deep[262144]["growth"] == pytest.approx(1.565, abs=0.01)
    assert [row for row in push.cost(None, "law", found=[])["sizes"] if not row["automatic"]] == [], (
        "a law never run here has no price above the base block")
