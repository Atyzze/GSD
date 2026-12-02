from __future__ import annotations

from graph_scale_dynamics.operations import class_pushes, push


def _state(done: bool = True) -> dict:
    def zone(centre, law, label):
        return {"centre": centre, "stage": "mapped", "central": {"law": law, "of": "14", "label": label}}
    return {"events": [], "zoning": {"done": done},
            "dex_groups": {"zones": [{"number": 4, "laws": ["c4"]}, {"number": 7, "laws": ["c7"]},
                                     {"number": 9, "laws": ["c9"]}, {"number": 12, "laws": ["c12"]}],
                           "found": {"zone_class": {"4": "Kbb", "7": "Kaa", "9": "Kaa", "12": "Kcc"},
                                     "classes": [{"name": "Kaa"}, {"name": "Kbb"}, {"name": "Kcc"}]}},
            "zones": [zone("c4", "g4", "S185-Z4-G0"), zone("c7", "g7", "S185-Z7-G0"), zone("c9", "g9", "S185-Z9-G0"),
                      dict(zone("c12", "g12", "S185-Z12-G0"), stage="unconfirmed")],
            push.KEY: [{"law": "g9", "of": "14", "label": "S185-Z9-G0", "until": 65536, "by": "zone S185-C3-G1"}],
            "pushed_done": [{"law": "g7", "of": "14", "label": "S185-Z7-G0", "until": 65536, "at_n": 65536},
                            {"law": "g4", "of": "14", "label": "S185-Z4-G0", "until": 65536, "at_n": 16384}]}


def test_each_class_s_deepest_central_law_goes_to_the_n_limit_in_the_classes_order_once():
    state = _state()
    chosen = class_pushes.chosen(state)
    assert [(entry["class"], entry["law"]) for entry in chosen] == [("Kaa", "g7"), ("Kbb", "g4")], (
        "one a class, in the classes' order; of Kaa's two the one read deepest; an unconfirmed zone has no central law")
    assert class_pushes.keep(state) == 2
    listed = {entry["law"]: entry for entry in push.entries(state)}
    assert list(listed) == ["g9", "g7", "g4"] and "until" not in listed["g7"] and listed["g7"]["by"] == "class Kaa: its central law, to the N limit"
    assert listed["g9"]["until"] == 65536, "a central law that is not its class's stays at its size"
    assert push.ceiling_of(state, "g7") == push.CEILING and push.ceiling_of(state, "g9") == 65536
    assert [done["law"] for done in state["pushed_done"]] == [], "a push taken up again leaves the list of those done"
    assert sorted(state[class_pushes.KEY]["classes"]) == ["Kaa", "Kbb"] and state["events"][-1]["class_pushes"] == 2
    assert class_pushes.keep(state) == 0, "a class is pushed once"


def test_nothing_is_pushed_by_class_before_the_zoning_is_done():
    state = _state(done=False)
    assert class_pushes.keep(state) == 0 and class_pushes.KEY not in state and push.laws(state) == ["g9"]
