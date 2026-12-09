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
    assert part("16", CENTRE) == "the centre, read again at N=16,384", "its edges are read again where its steps are"
    assert part("16", OUT) == "its edge, beta up: the outside point (1.25%), read again at N=16,384"
    stepping = _state(_search(stage=zone_search.STEPPING))
    assert zone_live.part_of(stepping, zone_live.ZONE, "16", CENTRE) == "the centre, read where its steps are, to N=4,096"
    assert part("16", STEP) == "a step, beta up 1.25%, read to N=4,096"
    assert part("16", OFF) == "square_count off, read to N=4,096"
    assert part("11", CENTRAL) == "its central law"
    assert part("11", "z" * 64) == "an earlier law's zone", "a law the search never made is still an earlier law's"


def test_the_focus_line_names_the_zone_and_keeps_its_reason_for_the_map_page():
    current = {"chosen_by": focus.BY_ZONE, "zone": {"code": "P1", "why": "P1, the lattice control, before any law"}}
    assert focus.chosen_words(current) == " (the centre of zone P1, the lattice law of known answer)", "a zone of 903"
    current["zone"]["why"] = "P1, the lattice law of known answer, before any other law read in"
    assert focus.chosen_words(current) == " (the centre of zone P1, the lattice law of known answer)"
    current["zone"] = {"code": "S176-C11-G133", "why": "shaped on paper (...)"}
    assert focus.chosen_words(current) == " (the centre of zone S176-C11-G133)"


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


def _line(prior):
    return {"param": "beta", "sign": 1, "steps": {}, "lo": 0.0, "hi": None, "halvings": 0, "done": False,
            "prior": prior}


def test_a_recorded_edge_that_still_holds_is_read_in_two_steps():
    line = _line({"lo": 0.05, "hi": 0.1})
    assert zone_search.next_at(line) == 0.05
    zone_search._take(line, 0.05, zone_search.ALIKE)
    assert zone_search.next_at(line) == 0.1
    zone_search._take(line, 0.1, zone_search.OTHER)
    assert line["done"] and (line["lo"], line["hi"]) == (0.05, 0.1) and "as recorded" in line["why"]


def test_a_recorded_edge_that_moved_is_stepped_and_halved_from_there():
    shrank = _line({"lo": 0.4, "hi": 0.8})
    zone_search._take(shrank, 0.4, zone_search.OTHER)
    assert (shrank["lo"], shrank["hi"], shrank["done"]) == (0.0, 0.4, False) and zone_search.next_at(shrank) == 0.2
    grew = _line({"lo": 0.05, "hi": 0.1})
    zone_search._take(grew, 0.05, zone_search.ALIKE)
    grew["steps"] = {"0.05": {"at": 0.05, "verdict": "alike"}, "0.1": {"at": 0.1, "verdict": "alike"}}
    zone_search._take(grew, 0.1, zone_search.ALIKE)
    assert (grew["lo"], grew["hi"], grew["done"]) == (0.1, None, False) and zone_search.next_at(grew) == 0.2
    open_side = _line({"lo": 1.6, "hi": None})
    zone_search._take(open_side, 1.6, zone_search.ALIKE)
    assert open_side["done"] and "as recorded: no edge this side" in open_side["why"]


def test_an_imported_zone_is_a_question_never_a_shortcut():
    recorded = {"stage": "mapped", "centre": CENTRE, "label": "S178-C15-G2302", "ended_utc": "t", "region": "Z1",
                "box": {"term 1 c0": {"path": ["terms", 0, "c0"], "from": 5.0, "up": 0.8, "down": 0.95}},
                "edges": {"term 1 c0 +": {"lo": 0.8, "hi": 0.9, "held": True}}}
    state = {"regions": [{"name": "Z1", "seeded_from": {"study": "178", "bundle": "dex"}, "zones": [recorded]}],
             "zones": []}
    assert zone_search.zones(state) == [], "a zone read in passes no law over until this study maps it again"
    assert [z["centre"] for z in zone_search.imported(state)] == [CENTRE]
    assert zone_search.prior_of(recorded) == {"term 1 c0 +": {"lo": 0.8, "hi": 0.9},
                                              "term 1 c0 -": {"lo": 0.95, "hi": None}}


def test_the_centre_of_an_imported_zone_is_chosen_once_its_law_is_verified():
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import dex_check
    spec = dsl.normalize({"dsl_version": 1, "init": "empty",
                          "dynamics": {"beta": 2.0, "kind": "equilibrium", "locality": 0.0,
                                       "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}, "sweeps": 30},
                          "terms": [{"coeff": {"c0": 5.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 4}}]})
    recorded = {"stage": "mapped", "centre": CENTRE, "label": "S178-C15-G2302", "ended_utc": "t", "region": "Z1",
                "box": {"term 1 c0": {"path": ["terms", 0, "c0"], "from": 5.0, "up": 0.8, "down": 0.95}},
                "edges": {"term 1 c0 +": {"lo": 0.8, "hi": 0.9, "held": True}}}
    state = {"regions": [{"name": "Z1", "seeded_from": {"study": "178"}, "zones": [recorded]}], "zones": []}
    laws = {CENTRE: {"spec": spec, "verdict": "confirmed", "code": "S179-C11-G4"}}
    chosen = dex_check.imported_first(state, set(), laws)
    assert chosen["centre"] == CENTRE and chosen["prior"]["term 1 c0 +"] == {"lo": 0.8, "hi": 0.9}
    assert chosen["imported"] == {"study": "178", "region": "Z1", "label": "S178-C15-G2302", "edges": 1}
    assert "searched again from what the dex recorded" in chosen["why"]
    assert dex_check.imported_first(state, {CENTRE}, laws) is None, "searched once"
    assert dex_check.imported_first(state, set(), {CENTRE: dict(laws[CENTRE], verdict="denied")}) is None, (
        "a centre whose chains did not reproduce is not searched as recorded")



def _two_terms(zero_temperature: bool):
    from graph_scale_dynamics.dsl import dsl
    return dsl.normalize({"dsl_version": 1, "init": "empty",
                          "dynamics": {"beta": 2.0, "kind": "equilibrium", "locality": 0.5,
                                       "zero_temperature": zero_temperature,
                                       "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}, "sweeps": 30},
                          "terms": [{"coeff": {"c0": 5.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 4}},
                                    {"coeff": {"c0": 0.5, "scale": "one"}, "op": "edge_count", "params": {}}]})


def test_each_term_is_switched_off_before_any_line_and_a_term_that_changes_nothing_is_not_stepped(monkeypatch):
    spec = _two_terms(zero_temperature=True)
    state = {"study": "179", "campaigns": {"N": "11", "S": "12", "E": "16"}, "events": [], "complexity_budget": 12,
             "whitelist": None, "zone_chosen": {"chosen": {"members": []}},
             "plan": {"neighbourhood": {"read_n": 16384, "confirm_radius": 0.1, "confirm_share": 0.667}}}
    current = {"law": CENTRE, "of": "12", "label": "S179-C12-G1"}
    state["current"] = current
    zone_search.begin(None, state, current, spec)
    inserted = []
    off_law = {}

    def insert(repo, campaign, child):
        law = f"{len(inserted):064d}"
        inserted.append((campaign, child))
        if child["terms"] != spec["terms"] or child["dynamics"] != spec["dynamics"]:
            off_law[law] = child
        return law

    def reading(repo, campaign, law, n):
        child = off_law.get(law)
        if child is not None and len(child["terms"]) == 1 and child["terms"][0]["op"] == "degree_anchor":
            return {"kind": "still", "curves": {}}
        if child is not None:
            return {"kind": "rewired", "curves": {}}
        return {"kind": "still", "curves": {}}

    monkeypatch.setattr(zone_search, "reading", reading)
    monkeypatch.setattr(zone_search, "edges_campaign", lambda repo, state: "16")
    monkeypatch.setattr(zone_search, "free_runs", lambda repo: 0)
    monkeypatch.setattr(focus, "_spec_of", lambda repo, campaign, law: spec)
    monkeypatch.setattr(zone_search, "bought", lambda repo, campaign, child, n: insert(repo, campaign, child))
    zone_search.advance(None, state, current)
    search = current["search"]
    assert set(search["off"]) == {"degree_anchor k=4", "edge_count", "locality", "swap"}, (
        "every term and, at zero temperature, the move mix and locality switched off first")
    assert search["off"]["edge_count"]["verdict"] == "alike" and search["off"]["degree_anchor k=4"]["verdict"] == "other"
    assert search["stage"] == zone_search.MEMBERS and not any(line["steps"] for line in search["lines"].values()), (
        "1004: the terms switched off before the zone's rings and its lines")
    assert search["knockouts"]["load_bearing"] == ["degree_anchor k=4", "locality", "swap"]
    assert search["knockouts"]["null"] == ["edge_count"] and not zone_search.trivial(search["knockouts"])
    zone_search.advance(None, state, current)
    lines = search["lines"]
    assert lines["term 2 c0 +"]["inessential"] and lines["term 2 c0 -"]["done"] and not lines["term 2 c0 +"]["steps"], (
        "edge_count switched off reads alike: no part of the core, never stepped")
    assert "0.1" in lines["term 1 c0 +"]["steps"], "the anchor, which the law cannot do without, is stepped"
    assert zone_search.box(search)["term 2 c0"]["inessential"] is True



def test_a_law_whose_every_term_switched_off_reads_alike_is_parked_before_its_rings(monkeypatch):
    spec = _two_terms(zero_temperature=False)
    state = {"study": "179", "campaigns": {"N": "11", "S": "12", "E": "16"}, "events": [], "complexity_budget": 12,
             "whitelist": None, "zone_chosen": {"chosen": {"members": ["a" * 64], "near_laws": ["a" * 64]}},
             "plan": {"neighbourhood": {"read_n": 16384, "confirm_radius": 0.1, "confirm_share": 0.667}}}
    current = {"law": CENTRE, "of": "12", "label": "S179-C12-G1"}
    state["current"] = current
    monkeypatch.setattr(focus, "_spec_of", lambda repo, campaign, law: spec)
    zone_search.begin(None, state, current, spec)
    assert current["search"]["stage"] == zone_search.KNOCKOUTS
    bought = iter(f"{i:064d}" for i in range(1, 99))
    monkeypatch.setattr(zone_search, "reading", lambda repo, campaign, law, n: {"kind": "frozen", "curves": {}})
    monkeypatch.setattr(zone_search, "edges_campaign", lambda repo, state: "16")
    monkeypatch.setattr(zone_search, "free_runs", lambda repo: 0)
    monkeypatch.setattr(zone_search, "bought", lambda repo, campaign, child, n: next(bought))
    zone_search.advance(None, state, current)
    search = current["search"]
    assert search["knockouts"] == {"terms": 2, "read": 2, "at_n": 4096, "load_bearing": [],
                                   "null": ["degree_anchor k=4", "edge_count"], "refused": [], "unread": []}
    assert current["stage"] == focus.PARKED and search["trivial"] and "not mapped ring by ring" in current["why"], (
        "189's Z1 read alike to 0.8 ring after ring with no boundary: a class that rests on no term is not mapped")
    assert all(member["verdict"] is None for member in search["members"].values()), "no ring was read"
    zone = {"centre": CENTRE, "label": "Z1", "stage": "parked", "trivial": True, "near": ["a" * 64]}
    assert zone_search.passed_over([zone], {})["a" * 64] == "near Z1, whose class does not rest on its terms"
    assert not zone_search.trivial(dict(search["knockouts"], refused=["edge_count"], read=1)), (
        "a term that could not be switched off says nothing: the zone is mapped")


def test_a_frozen_centre_is_parked_after_its_terms_name_what_holds_it(monkeypatch):
    spec = _two_terms(zero_temperature=True)
    state = {"study": "179", "campaigns": {"N": "11", "S": "12", "E": "16"}, "events": [], "complexity_budget": 12,
             "whitelist": None, "zone_chosen": {"chosen": {"members": []}},
             "plan": {"neighbourhood": {"read_n": 16384, "confirm_radius": 0.1, "confirm_share": 0.667}}}
    current = {"law": CENTRE, "of": "12", "label": "S189-C3-G118"}
    state["current"] = current
    monkeypatch.setattr(focus, "_spec_of", lambda repo, campaign, law: spec)
    zone_search.begin(None, state, current, spec)
    bought = {}

    def buy(repo, campaign, child, n):
        bought[f"{len(bought) + 1:064d}"] = child
        return f"{len(bought):064d}"

    def reading(repo, campaign, law, n):
        return {"kind": "frozen" if law == CENTRE else "moved", "curves": {}}

    monkeypatch.setattr(zone_search, "reading", reading)
    monkeypatch.setattr(zone_search, "edges_campaign", lambda repo, state: "16")
    monkeypatch.setattr(zone_search, "free_runs", lambda repo: 0)
    monkeypatch.setattr(zone_search, "bought", buy)
    zone_search.advance(None, state, current)
    search = current["search"]
    assert current["stage"] == focus.PARKED and search["trivial"], "189's Z1, frozen, stops after its knockouts"
    assert search["knockouts"]["load_bearing"] == ["degree_anchor k=4", "edge_count", "locality", "swap"]
    assert current["why"].startswith("frozen at N=4,096: nothing moves") and "edge_count" in current["why"]
    state["plan"]["search"] = {"trivial_kinds": []}
    current = {"law": CENTRE, "of": "12", "label": "S189-C3-G118"}
    state["current"] = current
    zone_search.begin(None, state, current, spec)
    zone_search.advance(None, state, current)
    assert current["search"]["stage"] == zone_search.MEMBERS, "a design may map a frozen class ring by ring"

def test_a_law_waits_for_its_terms_switched_off_before_it_steps_a_line(monkeypatch):
    spec = _two_terms(zero_temperature=False)
    state = {"study": "179", "campaigns": {"N": "11", "S": "12", "E": "16"}, "events": [], "complexity_budget": 12,
             "whitelist": None, "zone_chosen": {"chosen": {"members": []}},
             "plan": {"neighbourhood": {"read_n": 16384, "confirm_radius": 0.1, "confirm_share": 0.667}}}
    current = {"law": CENTRE, "of": "12", "label": "S179-C12-G1"}
    zone_search.begin(None, state, current, spec)
    centre_law = {}
    monkeypatch.setattr(zone_search, "reading",
                        lambda repo, campaign, law, n: {"kind": "still", "curves": {}} if law == CENTRE else None)
    monkeypatch.setattr(zone_search, "edges_campaign", lambda repo, state: "16")
    monkeypatch.setattr(zone_search, "free_runs", lambda repo: 0)
    monkeypatch.setattr(focus, "_spec_of", lambda repo, campaign, law: spec)
    monkeypatch.setattr(zone_search, "bought",
                        lambda repo, campaign, child, n: centre_law.setdefault(len(centre_law), "o" * 64))
    zone_search.advance(None, state, current)
    search = current["search"]
    assert set(search["off"]) == {"degree_anchor k=4", "edge_count"}, "at rest how the chain moves is checked, not off"
    assert all(not line["steps"] for line in search["lines"].values()), "no line steps before every term reads off"


def test_the_pace_of_a_search_is_the_time_from_buying_a_point_to_reading_it():
    from graph_scale_dynamics.operations import zone_search
    step = lambda put, read: {"put_utc": put, **({"read_utc": read} if read else {})}
    search = {"lines": {"a": {"steps": {"1": step("2026-11-28T21:00:00Z", "2026-11-28T21:02:00Z"),
                                        "2": step("2026-11-28T21:02:10Z", "2026-11-28T21:03:10Z"),
                                        "3": step("2026-11-28T21:03:20Z", None)}},
                        "b": {"steps": {"1": step("2026-11-28T21:00:00Z", "2026-11-28T21:04:00Z")}}},
              "off": {"t": step("2026-11-28T21:00:00Z", "2026-11-28T21:01:30Z")},
              "edges": {"a": step("2026-11-28T21:10:00Z", "2026-11-28T21:16:00Z"), "b": {"held": None}}}
    found = zone_search.pace(search)
    assert found["steps"] == {"read": 3, "median_seconds": 120.0, "longest_seconds": 240.0}, "a step not read yet is not timed"
    assert found["off"]["median_seconds"] == 90.0 and found["edges"] == {"read": 1, "median_seconds": 360.0,
                                                                         "longest_seconds": 360.0}
    assert zone_search.pace({})["steps"] == {"read": 0, "median_seconds": None, "longest_seconds": None}
