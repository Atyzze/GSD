from __future__ import annotations

from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.operations import law_code
from graph_scale_dynamics.operations import names as N

LAW = "5e86ff156c3a4b2d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d"
OTHER = "6f364db7b709" + "0" * 52


def _read(words: dict[str, str]) -> dict:
    return {"starts": {name: {"state": words.get(name, "kept")} for name in C.ORDER}}


def test_a_name_is_the_class_number_then_the_first_4_the_middle_8_and_the_last_4_of_the_id():
    assert law_code.short(LAW) == "5e86~3e2f1a0b~7c6d" and len(LAW) == 64
    assert law_code.name(LAW) == "C0 5e86~3e2f1a0b~7c6d", "C0 where the dex has not classed it"
    assert law_code.name(LAW, 4) == "C4 5e86~3e2f1a0b~7c6d"
    assert law_code.named(" c4  5E86~3e2f1a0b~7c6d ") == {"class": 4, "head": "5e86", "middle": "3e2f1a0b",
                                                          "tail": "7c6d"}
    assert law_code.named("C0 5e86~3e2f1a0b~7c6d")["class"] is None
    assert law_code.names_law("C9 5e86~3e2f1a0b~7c6d", LAW), "the class is a label: any number names the same law"
    assert not law_code.names_law("C4 5e86~3e2f1a0b~7c6e", LAW) and law_code.named("S188-C4-G1090") is None


def test_a_class_keeps_the_number_the_dex_first_gave_it_whatever_else_is_read():
    registry = N.empty()
    alike = {"square": "another", "cubic": "another"}
    first = N.numbered_laws(registry, {LAW: _read(alike), OTHER: _read(alike)})
    assert first == {LAW: 1, OTHER: 1}, "two laws of the same eight settled words share one class number"
    later = N.numbered_laws(registry, {"a" * 64: _read({"empty": "empty"}), LAW: _read(alike)})
    assert later == {"a" * 64: 2, LAW: 1}, "a class new to the dex takes the next number; the first keeps its own"
    assert N.numbered_laws(registry, {"b" * 64: {"starts": {"empty": {"state": "kept"}}}}) == {}, (
        "a law not read from all eight starts has no class: C0")
    for word in ("refused", "unread"):
        assert N.numbered_laws(registry, {"b" * 64: _read({"tesseract": word})}) == {}, "a start that was not read makes no class of its own"
    other = N.empty()
    N.numbered_laws(other, {"c" * 64: _read({"fcc": "dark"}), "a" * 64: _read({"empty": "empty"})})
    held = N.merged(registry, other)[N.NUMBERED]
    assert sorted(held.values()) == [1, 2, 3], "a registry read in numbers its new classes after the ones held"


def test_the_study_codes_in_the_focus_are_the_laws_they_stand_for():
    state = {"current": {"law": LAW, "label": "S188-C4-G1090", "stage": "neighbourhood"},
             "contenders": {OTHER: {"label": "S188-C1-G7", "deepest": 16384}},
             "names": {"d" * 64: "S188-C2-G9"},
             "campaigns": {"N": "5"}, "lists": {"focus": [{"law": "e" * 64, "label": "C8-G2983"}]},
             "zones": [{"code": "Z6", "central": {"law": "f" * 64, "label": "S187-C3-G12"}}]}
    assert law_code.codes_in(state) == {"S188-C4-G1090": LAW, "S188-C1-G7": OTHER, "S188-C2-G9": "d" * 64,
                                        "C8-G2983": "e" * 64, "S187-C3-G12": "f" * 64}, (
        "every code the focus writes in its sentences is drawn as its law's name on the pages")


def test_every_law_run_in_the_folder_has_its_study_code_served_beside_its_name(monkeypatch):
    class Repo:
        def all_campaigns(self):
            return [{"campaign_id": "4"}, {"campaign_id": "7"}]

    graphs = {"4": {LAW: 1090}, "7": {OTHER: 10}}
    monkeypatch.setattr(law_code, "graphs", lambda repo, campaign_id: graphs[str(campaign_id)])
    monkeypatch.setattr(law_code, "study_of", lambda repo, campaign_id, known=None: "189" if campaign_id == "4" else None)
    assert law_code.codes_of(Repo()) == {"S189-C4-G1090": LAW, "C7-G10": OTHER}, (
        "a sentence the folder wrote names a law by its code: every code it can write is served with the law it is")
