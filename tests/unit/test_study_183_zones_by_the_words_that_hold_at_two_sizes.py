from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.observability import schemes as S
from graph_scale_dynamics.operations import dex_groups, focus, push, push_ladder, scouts, universality, zoning
from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.operations import zone_search as Z
from tools import study_183_reading as R

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
NAMES = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def _found(above=None, **states):
    found = {"n": 4096, "starts": {name: {"state": states.get(name, "dark"), "did": "x", "reads": "x", "flags": []}
                                   for name in NAMES}}
    if above is not None:
        found["above"] = {"n": 16384, "read": True, "states": above}
    return found


def test_study_183_is_182_s_draw_on_new_seeds_with_its_own_plan_and_its_reader_beside_it():
    design, before = SD.design_for(ROOT, "183"), SD.design_for(ROOT, "182")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other != "183":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    for same in ("ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits"):
        assert design[same] == before[same], same
    assert "the words that hold at both sizes" in design["name"] and "one seed" in design["decided"]["dex"]
    assert "a second verification is not skipped" in design["decided"]["dex"], "what the design does not do is said"
    plan = focus.plan_for(ROOT, "183")["search"]
    assert (plan["scheme"], plan["second_n"], plan["second_seeds"], plan["wait_hours"]) == ("916", 16384, 1, 2.0)
    assert (plan["confirm_to"], plan["surprise_to"], plan["push_side_to"], plan["hit_to"]) == (65536, 262144, 65536, 262144)
    assert focus.plan_for(ROOT, "182")["search"]["scheme"] == "915", "a design that names no plan keeps the file's"
    assert "second_n" not in focus.plan(ROOT)["search"]
    criterion = json.loads((READINGS / "study_183_criterion.json").read_text(encoding="utf-8"))
    raw = (READINGS / "study_183_design.json").read_bytes()
    assert criterion["design_sha256"] == hashlib.sha256(raw).hexdigest()
    assert tuple(criterion["predictions"]) == R.PREDICTED
    assert "a bundle's own files only" in criterion["read_on"] and "tools/study_183_reading.py" in criterion["read_on"]
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    listed = next(entry for entry in studies if entry["id"] == "183")
    assert listed["criterion"].endswith("study_183_criterion.json")


def test_the_reader_s_bands_are_the_criterion_s():
    said = json.loads((READINGS / "study_183_criterion.json").read_text(encoding="utf-8"))["predictions"]
    assert f"at least {R.READ_SHARE:.0%} are read at N=16,384" in said["P1"]
    assert said["P2"].startswith(f"{R.OFFERED_FROM} to {R.OFFERED_TO} zones are offered")
    assert f"{R.UNSETTLED_FROM:.0%} to {R.UNSETTLED_TO:.0%} change their word" in said["P3"]
    assert f"at least {R.HELD_SHARE:.0%} of the edges" in said["P4"] and "judged from ten edges" in said["P4"]
    assert R.EDGES_AT_LEAST == 10 and f"within {R.ZONING_HOURS:g} hours" in said["P5"]
    assert f"at most {R.GAVE_UP_AT_MOST} searches gave a wait up" in said["P5"]
    assert f"at least {R.SIDE_BY_SIDE} laws were pushed side by side" in said["P6"]
    assert "five or more central laws" in said["P7"] and R.CENTRALS_AT_LEAST == 5
    assert "lucky hit and pushed one size deeper" in said["P8"]


def _focus_183():
    edge = {"held": True}
    moved = {"held": False, "at_confirm": {"n": 16384, "lo": 0.3, "hi": 0.4, "why": "it moved outward"}}
    return {"study": "183",
            "dex_groups": {"offered": 22, "offered_first": 49, "parked": {"laws": 200},
                           "second": {"n": 16384, "wanted": 120, "read": 116, "waiting": 0, "gave_up": {"x": "why"},
                                      "since_utc": "2026-12-02T10:00:00Z", "done_utc": "2026-12-02T13:00:00Z",
                                      "starts_read": 900, "starts_unsettled": 150}},
            "dex_check": {"done_utc": "2026-12-02T13:00:00Z"},
            "zones": [{"edges": {str(k): dict(edge) for k in range(6)}}, {"edges": {str(k): dict(moved) for k in range(5)}}],
            "done": [{"search": {"gave_up": {"why": "not read"}}}, {"search": {}}],
            "zoning": {"done": True, "done_utc": "2026-12-02T21:30:00Z", "said": "the zoning is done"},
            "scouts": {"looked": 40}, "push_most": 2,
            "universality": {"laws": 9, "classes": [{"term_sets": ["a", "b"]}, {"term_sets": ["c"]}]},
            "hits": [{"label": "S183-Z3-G7", "n": 16384, "by": "a law a zone search ran", "pushed_to": 65536}]}


def test_the_reader_judges_each_prediction_from_the_focus_s_own_state():
    found = _focus_183()
    study = {"campaigns": [{"study_design": {"kind": "blind"}, "graphs": 480}]}
    judged = {"P1": R.p1(found), "P2": R.p2(found), "P3": R.p3(found), "P4": R.p4(found),
              "P5": R.p5(found, "2026-12-03T00:00:00Z"), "P6": R.p6(found, study), "P7": R.p7(found), "P8": R.p8(found)}
    assert all(entry["holds"] is True for entry in judged.values()), {k: v["read"] for k, v in judged.items() if not v["holds"]}
    assert "116 of 120" in judged["P1"]["read"] and "97%" in judged["P1"]["read"]
    assert "6 of 11 edges" in judged["P4"]["read"] and "5 say where they are" in judged["P4"]["read"]
    assert "11.5 hours" in judged["P5"]["read"] and "1 searches gave a wait up" in judged["P5"]["read"]
    waiting = dict(found, dex_groups=dict(found["dex_groups"], second=dict(found["dex_groups"]["second"], waiting=3)))
    assert R.p1(waiting)["holds"] is None, "a law still waited for: not judged yet"
    many = dict(found, dex_groups=dict(found["dex_groups"], offered=49))
    assert R.p2(many)["holds"] is False, "as many zones as the words of 4,096 gave: the class reduced nothing"
    silent = dict(found, zones=[{"edges": {str(k): {"held": False} for k in range(12)}}])
    assert R.p4(silent)["holds"] is False and "12 say nothing" in R.p4(silent)["read"]
    late = dict(found, zoning={"done": False, "said": "3 zones left"})
    assert R.p5(late, "2026-12-03T02:00:00Z")["holds"] is False and R.p5(late, "2026-12-02T12:00:00Z")["holds"] is None
    assert R.p6(dict(found, push_most=1), study)["holds"] is False and R.p6(late, study)["holds"] is None
    assert R.p7(dict(found, universality={"laws": 3, "classes": []}))["holds"] is None
    assert R.p8(dict(found, hits=[]))["holds"] is False and R.p8(dict(late, hits=[]))["holds"] is None


def test_a_class_is_only_the_words_that_hold_at_the_size_above():
    plain = _found(bcc="kept", cubic="another", square="another")
    assert S.class_of("916", plain) == [C.CHANGES, [], ["bcc"], ["another"]]
    assert S.named("916", plain) == "keeps bcc; the rest another dimension" and S.unsettled(plain) == []
    one = _found(above={"bcc": "kept", "cubic": "kept", "square": "another"}, bcc="kept", cubic="another", square="another")
    assert S.unsettled(one) == ["cubic"] and S.named("916", one) == "keeps bcc; the rest another dimension", (
        "cubic read another at 4,096 and kept at 16,384: it names nothing, neither kept nor another")
    assert S.settled(one)["starts"]["cubic"] == dict(plain["starts"]["cubic"], state=S.UNSETTLED, was="another", then="kept")
    keeper = _found(above={"bcc": "kept", "cubic": "kept"}, bcc="kept", cubic="another")
    assert S.class_of("916", keeper)[0] == C.KEEPS and S.named("916", keeper) == "keeps bcc"
    gone = _found(above={"cubic": "dark"}, cubic="another")
    assert S.class_of("916", gone)[0] == C.NO_START_READS and S.named("916", gone) == "nothing holds at both sizes"
    made = _found(empty="a line", given="another", triangular="kept", fcc="a line")
    assert S.named("916", made) == ("makes more than a line from empty or random; keeps triangular; the rest a line")
    assert S.class_of("916", made)[0] == C.GROWS
    assert S.named("915", plain) == C.class_name(C.class_of(plain)), "915's classes are as they were"
    zoned = S.zoned("916", {"a": plain, "b": one, "c": keeper, "d": made, "e": gone},
                    {"a": "t1", "b": "t1", "c": "t1", "d": "t2", "e": "t2"}, {"a": 1})
    assert [(z["name"], z["laws"], z["parked"] is None) for z in zoned["zones"]] == [
        ("makes more than a line from empty or random; keeps triangular; the rest a line", ["d"], True),
        ("keeps bcc; the rest another dimension", ["a", "b"], True), ("keeps bcc", ["c"], False),
        ("nothing holds at both sizes", ["e"], False)]
    assert zoned["offered"] == 2, "one zone a settled class a term set; a class that only keeps or holds nothing is parked"


class _Flags:
    def __init__(self, **flags):
        self.flags = dict(flags)
        self.conn = self

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value

    def execute(self, sql, params=()):
        return self

    def fetchall(self):
        return []

    def fetchone(self):
        return None

    def campaign(self, key):
        return {"spec": {"ladder": [64, 256, 1024, 4096, 16384]}, "status": "active"}


def _second_state():
    return {"study": "183", "plan": {"search": {"scheme": "916", "second_wait_hours": 6.0, "second_at_once": 2}},
            "dex_groups": {"zones": []}, "campaigns": {"E": "10"}}


def test_every_law_not_parked_is_read_at_the_second_size_on_three_seeds_and_the_keepers_after(monkeypatch):
    conds = {"change": _found(bcc="kept", cubic="another"), "line": _found(given="a line"),
             "keep1": _found(bcc="kept"), "keep2": _found(square="kept"), "keep3": _found(fcc="kept")}
    repo = _Flags(dex_conditions=json.dumps(conds))
    bought, read = [], {}
    monkeypatch.setattr(Z, "edges_campaign", lambda repo, state, tree=None: "10")
    monkeypatch.setattr(Z, "bought", lambda repo, campaign, spec, n, seeds=None: bought.append((spec, n, seeds)) or spec)
    monkeypatch.setattr(focus, "_spec_of", lambda repo, campaign, law: law)
    monkeypatch.setattr(dex_groups, "above_of", lambda repo, campaign, law, plan: read.get(law))
    from graph_scale_dynamics.operations import study_seed
    monkeypatch.setattr(study_seed, "campaign_of", lambda state: "8")
    state = _second_state()
    assert dex_groups.second_size(repo, dict(state, plan={"search": {"scheme": "915"}})) is None, "915 has no second size"
    first = dex_groups.second_size(repo, state)
    assert bought == [("change", 16384, 3), ("line", 16384, 3)], (
        "the laws not parked by their words at 4,096, three seeds (1071: no reading on fewer than three)")
    assert (first["wanted"], first["read"], first["waiting"], first["changed"]) == (2, 0, 2, 0)
    read["change"] = {"n": 16384, "read": True, "states": {"bcc": "kept", "cubic": "kept"}}
    second = dex_groups.second_size(repo, state)
    assert (second["read"], second["waiting"], second["changed"]) == (1, 1, 1)
    held = json.loads(repo.flags["dex_conditions"])
    assert held["change"]["above"]["states"]["cubic"] == "kept" and "above" not in held["line"]
    assert S.named("916", held["change"]) == "keeps bcc", "a law that changed a lattice at 4,096 only keeps at 16,384"
    monkeypatch.setattr(dex_groups, "hours_since", lambda utc: 7.0)
    third = dex_groups.second_size(repo, state)
    held = json.loads(repo.flags["dex_conditions"])
    assert third["waiting"] == 0 and held["line"]["above"]["read"] is False, "not read in six hours: given up"
    assert held["line"]["above"]["why"].startswith("not read within 6 h: no run of N=64 was queued for it")
    assert S.named("916", held["line"]) == "makes a line from empty or random", "it keeps its words of 4,096"
    said = state["dex_groups"]["second"]
    assert said["done_utc"] and said["gave_up"] == {"line": held["line"]["above"]["why"]}
    assert (said["starts_read"], said["starts_unsettled"]) == (2, 1)
    assert "1 of 2 laws not parked read at N=16,384 on 3 seeds" in said["said"] and "1 not read in time" in said["said"]
    assert len(bought) == 2, "no keeper is bought before the zoning has begun"
    monkeypatch.setattr(dex_groups, "hours_since", lambda utc: 0.1)
    dex_groups.second_size(repo, state, keepers=True)
    assert [b[0] for b in bought[2:]] == ["keep1", "keep2"], "the keepers after, second_at_once at a time"
    read["keep1"] = {"n": 16384, "read": True, "states": {"bcc": "another"}}
    later = dex_groups.second_size(repo, state, keepers=True)
    assert later["changed"] == 1 and len(bought) == 4
    dex_groups.second_size(repo, state, keepers=True)
    assert [b[0] for b in bought[4:]] == ["keep3"], "the next keeper is bought as one is read"
    assert S.named("916", json.loads(repo.flags["dex_conditions"])["keep1"]) == "nothing holds at both sizes"


def _search(stage, **more):
    return dict({"stage": stage, "confirm_n": 16384, "members": {}, "off": {}, "lines": {}, "edges": {},
                 "centre": {"kind": "ring", "curves": [], "read_in": "10"}}, **more)


def test_a_wait_on_nothing_queued_and_nothing_running_is_named_and_given_up_after_its_hours(monkeypatch):
    repo = _Flags()
    state = {"study": "183", "plan": {"search": {"wait_hours": 2.0}}, "campaigns": {"E": "10"}, "events": []}
    edge = {"param": "a", "sign": 1, "lo": 0.3, "hi": 0.35, "lo_law": "in", "hi_law": "out", "held": None}
    read = {"param": "b", "sign": 1, "lo": 0.1, "hi": 0.2, "lo_law": "x", "hi_law": "y", "held": True}
    current = {"law": "L", "of": "8", "label": "S183-C8-G5", "stage": "neighbourhood",
               "search": _search(Z.CONFIRMING, edges={"a +": edge, "b +": read}, centre_at_confirm={"kind": "ring"})}
    assert Z.give_up(repo, state, current) == 0 and current["search"]["stalled_utc"], "the wait is timed from now"
    waits = Z.waits_on(repo, state, current)
    assert "no run of N=64 was queued for it" in waits["words"] and "given up after 2 h" in waits["words"], (
        "what it waits on is said by name, with when it will be given up")
    monkeypatch.setattr(dex_groups, "hours_since", lambda utc: 2.5)
    assert Z.give_up(repo, state, current) == 1
    assert edge["held"] is False and edge["unread"] and edge["why"].startswith("not read within 2 h of its last run's end")
    assert read["held"] is True and current["search"]["gave_up"]["of"] == 1 and "stalled_utc" not in current["search"]
    assert state["events"][-1]["search"] == "a wait given up" and Z.followed(current["search"])
    assert all(e["held"] is not None for e in current["search"]["edges"].values()), "the search can end with what it has"
    stepping = {"law": "L", "of": "8", "label": "S183-C8-G5", "stage": "neighbourhood", "search": _search(
        Z.STEPPING, off={"t1": {"law": "o", "verdict": None}},
        lines={"a +": {"param": "a", "sign": 1, "steps": {"0.1": {"at": 0.1, "law": "s1", "verdict": Z.ALIKE},
                                                          "0.2": {"at": 0.2, "law": "s2", "verdict": None}}}})}
    assert Z.give_up(repo, state, stepping) == 2
    line = stepping["search"]["lines"]["a +"]
    assert line["done"] and line["gave_up"] and line["steps"]["0.2"]["verdict"] == Z.NOT_READ
    assert stepping["search"]["off"]["t1"]["verdict"] == Z.OTHER and Z.judges(stepping["search"])["steps"] == 1
    assert Z.give_up(None, state, current) == 0, "with no repository nothing is given up"


def test_a_law_born_in_a_zone_carries_the_zone_in_its_name_and_the_central_law_g0(monkeypatch):
    monkeypatch.setattr(dex_groups, "zone_of", lambda state: {"L": 7})
    state = {"study": "183"}
    search = _search(Z.STEPPING, off={"t1": {"law": "off1"}},
                     lines={"a +": {"steps": {"0.2": {"at": 0.2, "law": "s2"}, "0.1": {"at": 0.1, "law": "s1"}}}},
                     edges={"a +": {"lo_law": "s1", "hi_law": "e2", "follow": {"law": "f1"}}})
    current = {"law": "L", "search": search}
    assert Z.named(state, current) == 5
    assert state["names"] == {"off1": "S183-Z7-G1", "s1": "S183-Z7-G2", "s2": "S183-Z7-G3", "e2": "S183-Z7-G4",
                              "f1": "S183-Z7-G5"}
    search["central"] = {"law": "s2"}
    assert Z.named(state, current) == 1 and state["names"]["s2"] == "S183-Z7-G0", "the central law is G0"
    assert Z.named(state, current) == 0 and "L" not in state["names"], "the centre keeps the code it came with"
    held = {"pushed": [{"law": "s2", "label": "S183-C5-51a39c03"}], "names": state["names"]}
    assert focus.recoded(None, held) == 1 and held["pushed"][0]["label"] == "S183-Z7-G0", "no hex where a name is known"
    assert Z.named({"study": "183"}, {"law": "unknown", "search": search}) == 0, "no zone, no name"


def test_the_push_runs_as_many_laws_side_by_side_as_half_the_workers_hold(monkeypatch):
    state = {"plan": {"search": {}}, "pushed": [{"law": law, "of": "5", "label": law} for law in "abcdef"],
             "contenders": {law: {"of": "5", "label": law} for law in "abcdef"}}
    monkeypatch.setattr(push_ladder, "workers", lambda repo: 16)
    monkeypatch.setattr(push_ladder, "others_have_work", lambda repo, state: True)
    assert push_ladder.at_once(None, state) == 2 and push_ladder.beside(None, state) == ["a", "b"], (
        "half of sixteen workers, three seeds a law: two laws")
    monkeypatch.setattr(push_ladder, "others_have_work", lambda repo, state: False)
    assert push_ladder.beside(None, state) == ["a", "b", "c", "d", "e"], "with no other work every worker pushes"
    assert push_ladder.side_to(state) == 65536 and push_ladder.side_to({"plan": {"search": {"push_side_to": 16384}}}) == 16384
    stepped = []
    monkeypatch.setattr(push_ladder, "_step_law", lambda repo, state, law, lead: stepped.append((law, lead)) or {"law": law})
    assert push_ladder.step(None, state) == {"law": "a"} and stepped[0] == ("a", True) and stepped[1] == ("b", False)
    assert state["push_side"] == ["b", "c", "d", "e"] and state["push_most"] == 5
    from graph_scale_dynamics.operations import modes
    monkeypatch.setattr(push_ladder, "campaign", lambda repo, state: "11")

    class Repo(_Flags):
        def all_campaigns(self):
            return [{"campaign_id": "11", "status": "active", "spec": {"study_design": {"kind": "focus", "focus": {"part": "P"}}}}]

    mode = modes.compute(Repo(), dict(state, events=[]))
    assert mode["laws"] == ["a", "b", "c", "d", "e"] and mode["side_to"] == 65536
    assert push.laws({"pushed": []}) == [] and push_ladder.step(None, {"pushed": [], "contenders": {}}) is None


def test_a_law_that_makes_more_than_a_line_from_empty_or_random_is_listed_and_pushed_one_size_deeper():
    found = {"n": 16384, "starts": {"empty": {"state": "another", "d": 1.514, "degree": 7.0, "giant": 0.23},
                                    "given": {"state": "a line", "d": 1.02}, "bcc": {"state": "another", "d": 3.1}}}
    assert scouts.hit_of(found) == [{"start": "empty", "d": 1.514, "degree": 7.0, "giant": 0.23}]
    assert scouts.hit_of({"starts": {"empty": {"state": "a line"}, "bcc": {"state": "another"}}}) == []
    assert (scouts.deeper_than(16384, 262144), scouts.deeper_than(262144, 262144)) == (65536, None)
    state = {"study": "183", "names": {"law1": "S183-Z3-G7"}, "contenders": {}, "events": []}
    plan = {"hit_to": 262144}
    assert scouts.note_hit(None, state, "law1", "10", 16384, found, plan, "a law a zone search ran")
    hit = state["hits"][0]
    assert (hit["label"], hit["n"], hit["pushed_to"]) == ("S183-Z3-G7", 16384, 65536)
    assert push.laws(state) == ["law1"] and push.ceiling_of(state, "law1") == 65536
    assert state["pushed"][0]["by"] == "a lucky hit: empty reads 1.514 at N=16,384"
    assert state["events"][-1]["lucky_hit"] == "S183-Z3-G7"
    assert not scouts.note_hit(None, state, "law1", "10", 16384, found, plan, "again"), "listed once at a size"
    assert not scouts.note_hit(None, state, "law1", "10", 65536, {"starts": {"empty": {"state": "a line"}}}, plan, "x")
    search = {"confirm_n": 16384, "off": {"t": {"law": "o1", "verdict": "other"}},
              "lines": {"a +": {"steps": {"1": {"law": "s1", "verdict": "alike"}, "2": {"law": "s2", "verdict": None}}}},
              "edges": {"a +": {"lo_law": "s1", "hi_law": "e1", "held": False}, "b +": {"lo_law": "u", "hi_law": "v", "held": None}}}
    assert scouts.search_laws({"current": {"search": search}, "done": [{"search": None}]}) == [
        ("o1", 4096), ("s1", 4096), ("s1", 16384), ("e1", 16384)], "every law a search has read, at the size it was read"
    assert scouts.plan_of({"plan": {"search": {"scheme": "915"}}}) is None, "no scouts under an older scheme"
    assert scouts.plan_of({"plan": {"search": {"scheme": "916"}}})["deep_n"] == 65536


def _card(label, zone, terms, **starts):
    cells = {}
    for name in NAMES:
        state, d_s, d_V, d_w = starts.get(name, ("dark", None, None, None))
        cells[name] = {"state": state, "exponents": {"d_s": [d_s, 0.01 if d_s else None], "d_V": [d_V, None],
                                                     "d_w": [d_w, None]}}
    return {"n": 65536, "starts": cells, "label": label, "zone": zone, "terms": terms}


def test_central_laws_are_grouped_by_their_states_and_their_three_exponents_with_no_run():
    ring = _card("S183-Z1-G0", "Z47", "t1", empty=("a line", 1.0, 1.0, 2.0), bcc=("kept", 3.0, 3.0, 2.0))
    same = _card("S183-Z2-G0", "Z48", "t2", empty=("a line", 1.04, 1.06, 2.03), bcc=("kept", 2.98, 3.02, 2.0))
    thick = _card("S183-Z3-G0", "Z49", "t3", empty=("a line", 1.0, 1.4, 2.0), bcc=("kept", 3.0, 3.0, 2.0))
    other = _card("S183-Z4-G0", "Z50", "t1", empty=("a line", 1.0, 1.0, 2.0), bcc=("another", 3.0, 3.0, 2.0))
    assert universality.alike(ring, same)[0], "the same states, the exponents within a tenth"
    assert universality.alike(ring, thick) == (False, "empty d_V 1.0 against 1.4")
    assert universality.alike(ring, other) == (False, "bcc kept on one, another on the other")
    classes = universality.grouped([ring, same, thick, other])
    assert [(c["name"], c["laws"], c["term_sets"]) for c in classes] == [
        ("U1", ["S183-Z1-G0", "S183-Z2-G0"], ["t1", "t2"]), ("U2", ["S183-Z3-G0"], ["t3"]), ("U3", ["S183-Z4-G0"], ["t1"])]
    assert classes[0]["said"] == "empty a line (1, 1, 2); bcc kept (3, 3, 2)", "a class is named by what reads a dimension"
    assert not universality.apart([1.0, 0.2], [1.5, 0.2]), "inside three standard errors: not apart"
    assert universality.apart([None, None], [1.0, None]) and not universality.apart([None, None], [None, None])
    chains = {"rungs": [{"n": 65536, "empty": {"d_s": {"mean": 1.0, "se": 0.01}, "d_V": {"mean": 1.1}, "d_w": {"mean": 2.0}},
                         "more_given": {"bcc": {"d_s": {"mean": 3.0}}}}]}
    card = universality.card_of(chains, {"n": 65536, "starts": {"empty": {"state": "a line"}, "bcc": {"state": "kept"}}}, 65536)
    assert card["starts"]["empty"]["exponents"] == {"d_s": [1.0, 0.01], "d_V": [1.1, None], "d_w": [2.0, None]}
    assert card["starts"]["bcc"]["exponents"]["d_V"] == [None, None] and universality.card_of(chains, None, 65536) is None


def test_a_zone_the_choice_passed_over_does_not_hold_the_zoning_open():
    zones = [{"number": 1, "class": 1, "name": "c1", "laws": ["a"], "codes": {}, "parked": None},
             {"number": 2, "class": 2, "name": "c2", "laws": ["b"], "codes": {}, "parked": None},
             {"number": 3, "class": 3, "name": "c3", "laws": ["k"], "codes": {}, "parked": "a lattice kept"}]
    laws = {law: {"verdict": "confirmed", "sizes": [4096]} for law in "abk"}
    state = {"study": "183", "dex_first": True, "seeded": [{"bundle": "dex_182", "selected": True}], "events": [],
             "dex_check": {"laws": laws, "done_utc": "2026-12-02T11:00:00Z"}, "dex_groups": {"zones": zones, "classes": []},
             "zones": [{"centre": "a", "stage": "mapped", "members": []}], "current": None, "aside": [],
             "zone_chosen": {"chosen": "b", "code": "x"}}
    assert zoning.reading(state)["zones"]["left"] == 1 and not zoning.reading(state)["done"]
    inside = dict(state, passed_over={"b": "inside zone 1's box"})
    found = zoning.reading(inside)
    assert found["done"] and found["by"]["passed over"] == 1 and found["zones"]["passed_over"] == 1
    assert zoning.of_laws(inside)["b"] == zoning.PASSED
    nothing = dict(state, zone_chosen={"chosen": None, "why": "no zone to choose"})
    assert zoning.reading(nothing)["done"], "the choice has nothing to choose and no search runs: the zoning is done"
    busy = dict(nothing, aside=[{"law": "z", "search": {"stage": "confirming"}}])
    assert not zoning.reading(busy)["done"], "a search aside still holds it open"
