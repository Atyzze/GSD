from __future__ import annotations

from graph_scale_dynamics.operations import focus, zone_live, zone_search

CENTRE, STEP, OUT, OFF, CENTRAL = "c" * 64, "s" * 64, "o" * 64, "f" * 64, "m" * 64


def _search(contract=zone_search.CONTRACT, stage=zone_search.CONFIRMING):
    return {"contract": contract, "judge_n": 4096, "confirm_n": 16384, "radius": 0.1, "share": 0.667, "stage": stage,
            "members": {"x" * 64: {"near": True, "verdict": "alike", "why": "w", "campaign": "12"}},
            "lines": {"beta +": {"param": "beta", "sign": 1, "lo": 0.0, "hi": 0.0125, "halvings": 3, "done": True,
                                 "why": "its edge between 0 and 0.0125 of its value", "path": ["dynamics", "beta"],
                                 "steps": {"0.0125": {"at": 0.0125, "law": STEP, "verdict": "other", "why": "reach"},
                                           "0.2": {"at": 0.2, "law": "a" * 64, "verdict": None, "ahead": True}}}},
            "off": {"square_count": {"law": OFF, "verdict": "other", "why": "w"},
                    "degree_cube_sum": {"law": None, "verdict": "refused", "why": "budget"}},
            "edges": {"beta +": {"param": "beta", "sign": 1, "lo": 0.0, "hi": 0.0125, "lo_law": CENTRE, "hi_law": OUT,
                                 "held": None}},
            "centre": {"kind": "still", "curves": ["reach"], "read_in": "16"},
            "centre_at_confirm": {"kind": "rewired", "curves": []}, "central": None}


def _state(search):
    return {"study": "178", "campaigns": {"N": "11", "S": "12", "E": "16"}, "events": [],
            "current": {"law": CENTRE, "of": "12", "label": "S178-C12-G67", "search": search}}


def test_a_search_judged_under_the_earlier_rule_is_judged_again_from_its_runs():
    search = _search(contract="gsd-zone-search-1")
    state = _state(search)
    zone_search.again(state, state["current"], search)
    line = search["lines"]["beta +"]
    assert search["contract"] == zone_search.CONTRACT and search["stage"] == zone_search.MEMBERS
    assert (line["lo"], line["hi"], line["halvings"], line["done"]) == (0.0, None, 0, False)
    assert line["steps"]["0.0125"] == {"at": 0.0125, "law": STEP, "verdict": None, "why": None, "was": "other"}, (
        "the step keeps its law and its runs; only its verdict is taken back")
    assert line["steps"]["0.2"]["ahead"] and "was" not in line["steps"]["0.2"]
    assert search["off"]["square_count"]["verdict"] is None and search["off"]["degree_cube_sum"]["verdict"] == "refused"
    assert search["edges"] == {} and "centre" not in search and "centre_at_confirm" not in search
    assert all(m["verdict"] is None for m in search["members"].values())
    assert state["events"][-1]["search"] == "judged again" and "gsd-zone-search-1" in state["events"][-1]["why"]


def test_the_centre_is_awaited_where_its_steps_are_before_any_step_is_judged():
    search = _search(stage=zone_search.STEPPING)
    search["centre"]["read_in"] = None
    assert zone_search.stage_words(search).startswith("its search reads its centre where its steps are read")
    need = next(n for n in zone_search.needs({}, {"search": search}) if n["what"] == "its centre beside its steps")
    assert need["done"] is False
    search["centre"]["read_in"] = "16"
    assert zone_search.stage_words(search) == "its search steps its lines, 1 of 1 done, each step read to N=4,096"
    assert zone_search.stage_words(_search()) == "its search reads its 1 edges again at N=16,384, 0 read"


def test_the_runs_of_the_search_are_named_by_their_part_not_as_an_earlier_law_s_zone():
    search = _search()
    search["central"] = {"law": CENTRAL}
    state = _state(search)
    part = lambda campaign, law: zone_live.part_of(state, zone_live.ZONE, campaign, law)
    assert part("16", CENTRE) == "the centre, read where its steps are, to N=4,096"
    assert part("11", CENTRE) == "the centre, read again at N=16,384"
    assert part("11", OUT) == "its edge, beta up: the outside point (1.25%), read again at N=16,384"
    assert part("16", STEP) == "a step, beta up 1.25%, read to N=4,096"
    assert part("16", OFF) == "square_count off, read to N=4,096"
    assert part("11", CENTRAL) == "its central law"
    assert part("11", "z" * 64) == "an earlier law's zone", "a law the search never made is still an earlier law's"


def test_the_focus_line_names_the_zone_and_keeps_its_reason_for_the_map_page():
    current = {"chosen_by": focus.BY_ZONE, "zone": {"code": "P1", "why": "P1, the lattice control, before any law"}}
    assert focus.chosen_words(current) == " (the centre of zone P1, the lattice control)"
    current["zone"] = {"code": "S176-C11-G133", "why": "shaped on paper (...)"}
    assert focus.chosen_words(current) == " (the centre of zone S176-C11-G133)"


def test_on_its_next_step_an_old_search_reads_its_centre_beside_its_steps_and_walks_its_lines_again(monkeypatch):
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize({"dsl_version": 1, "init": "empty",
                          "dynamics": {"beta": 2.0, "kind": "equilibrium", "locality": 0.5,
                                       "move_mix": {"add": 0.05, "delete": 0.05, "swap": 0.9}, "sweeps": 30},
                          "terms": [{"coeff": {"c0": 5.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 4}}]})
    search = _search(contract="gsd-zone-search-1")
    state = dict(_state(search), complexity_budget=12, whitelist=None)
    inserted = []
    monkeypatch.setattr(zone_search, "reading", lambda repo, campaign, law, n: {"kind": "still", "curves": {}})
    monkeypatch.setattr(zone_search, "edges_campaign", lambda repo, state: "16")
    monkeypatch.setattr(zone_search, "free_runs", lambda repo: 0)
    monkeypatch.setattr(focus, "_spec_of", lambda repo, campaign, law: spec)
    monkeypatch.setattr(focus, "_insert", lambda repo, campaign, child: inserted.append((campaign, child)) or "n" * 64)
    zone_search.advance(None, state, state["current"])
    lines = search["lines"]
    assert search["contract"] == zone_search.CONTRACT and search["stage"] == zone_search.STEPPING
    assert inserted[0] == ("16", spec) and search["centre"] == {"kind": "still", "curves": [], "read_in": "16"}, (
        "the centre is put where its steps are before any step is judged")
    assert set(lines) == {"term 1 c0 +", "term 1 c0 -", "beta +", "beta -", "locality +", "locality -", "swap +",
                          "swap -"} and "set_aside" not in search, (
        "at rest beta stays a line, every coupling scaled together, the direction a temperature moves")
    kept = lines["beta +"]["steps"]["0.0125"]
    assert kept["was"] == "other" and kept["verdict"] is None and kept["law"] == STEP
    assert "0.1" in lines["term 1 c0 +"]["steps"] and "0.1" in lines["beta +"]["steps"], "each line starts again at 10%"
    assert not lines["beta +"].get("kinetic") and lines["locality +"]["kinetic"]
    assert lines["swap -"]["kinetic"] and "0.5" in lines["swap -"]["steps"]
    assert lines["swap +"]["done"] and "a share cannot leave 0 to 1" in lines["swap +"]["why"]
    assert search["off"]["square_count"]["verdict"] == "alike"


def test_at_rest_how_the_chain_moves_is_checked_once_and_never_an_edge():
    line = {"param": "swap", "sign": -1, "kinetic": True, "steps": {}, "lo": 0.0, "hi": None, "halvings": 0,
            "done": False}
    assert zone_search.next_at(line) == zone_search.KINETIC_STEP
    zone_search._take(line, 0.5, zone_search.ALIKE)
    assert line["done"] and line["hi"] is None and "does not change what it reaches" in line["why"]
    moved = dict(line, done=False, lo=0.0, why=None)
    zone_search._take(moved, 0.5, zone_search.OTHER)
    assert moved["done"] and moved["hi"] == 0.5 and "not at rest at the sizes read" in moved["why"]
    search = {"lines": {"swap -": moved, "term 1 c0 +": {"param": "term 1 c0", "sign": 1, "path": ["terms", 0, "c0"],
                                                        "from": 5.0, "lo": 0.2, "hi": 0.4}}}
    assert set(zone_search.box(search)) == {"term 1 c0"}, "a kinetic check is no part of the zone's box"


def test_a_law_is_inside_a_zone_at_rest_by_beta_times_its_couplings():
    from graph_scale_dynamics.dsl import dsl
    def law(beta, c0):
        return dsl.normalize({"dsl_version": 1, "init": "empty",
                              "dynamics": {"beta": beta, "kind": "equilibrium", "locality": 0.0,
                                           "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}, "sweeps": 30},
                              "terms": [{"coeff": {"c0": c0, "scale": "one"}, "op": "degree_anchor",
                                         "params": {"k": 4}}]})
    zone = {"stage": "mapped", "signature": zone_search.signature_of(law(2.0, 5.0)), "beta": 2.0,
            "box": {"term 1 c0": {"path": ["terms", 0, "c0"], "from": 5.0, "down": 0.2, "up": 0.2},
                    "beta": {"path": ["dynamics", "beta"], "from": 2.0, "down": 0.1, "up": 0.1}}}
    assert zone_search.within(zone, law(2.0, 5.4)) and zone_search.within(zone, law(1.0, 10.0))
    assert not zone_search.within(zone, law(1.0, 5.0)), "half the beta at the same coupling is half the energy"
    assert not zone_search.within(zone, law(2.3, 5.0)), (
        "15% more beta is every coupling 15% stronger: inside its own line's 20%, outside the scale's 10%")


def test_a_finished_zone_s_edges_are_judged_again_where_its_centre_is_read_again(monkeypatch):
    from graph_scale_dynamics.observability import likeness as L
    zone = {"stage": "mapped", "centre": CENTRE, "of": "15", "label": "S178-C15-G2302", "ended_utc": "t",
            "edges": {"term 1 c0 +": {"held": True}, "term 3 c0 +": {"held": True}}}
    state = {"campaigns": {"N": "11"}, "plan": {"neighbourhood": {"read_n": 16384}}, "events": [],
             "zones": [zone], "regions": [{"zones": [dict(zone)]}],
             "done": [{"law": CENTRE, "search": {"edges": {"term 1 c0 +": {"lo_law": "i" * 64, "hi_law": OUT},
                                                           "term 3 c0 +": {"lo_law": "j" * 64, "hi_law": "k" * 64}}}}]}
    inserted = []
    kinds = {CENTRE: "frozen", "i" * 64: "frozen", OUT: "moved", "j" * 64: "frozen", "k" * 64: "frozen"}
    monkeypatch.setattr(zone_search, "reading", lambda repo, campaign, law, n: {"kind": kinds[law], "curves": {}})
    monkeypatch.setattr(focus, "_spec_of", lambda repo, campaign, law: {"terms": []} if law == CENTRE else {})
    monkeypatch.setattr(focus, "_insert", lambda repo, campaign, spec: inserted.append(campaign) or CENTRE)
    assert zone_search.ended_again(None, state) == 1 and inserted == ["11"]
    again = state["zones"][0]["judged_again"]
    assert (again["held"], again["of"], again["by"]) == (1, 2, L.CONTRACT)
    assert again["edges"]["term 3 c0 +"]["held"] is False, "its outside reads its kind at 16,384: no edge there"
    assert state["regions"][0]["zones"][0]["judged_again"] == again, "the region's copy, which the dex carries, too"
    assert zone_search.ended_again(None, state) == 0, "judged once under each rule"
