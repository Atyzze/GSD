from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import hand_fed as H
from graph_scale_dynamics.operations import imports, register, standing_controls, study_seed


def _five() -> list[str]:
    return [law["candidate_id"] for law in standing_controls.laws(standing_controls.load_criterion())]


def test_the_shipped_file_holds_the_five_laws_of_known_answer_in_the_criterion_s_order():
    found = json.loads(H.KNOWN_ANSWERS.read_text(encoding="utf-8"))
    assert found["contract"] == H.CONTRACT and [law["label"] for law in found["laws"]] == ["P1", "P2", "N1", "N2", "C1"]
    assert [H.law_of(spec)["law"] for spec in H.specs_of(found)] == _five(), (
        "the file is the criterion's laws, so the two never say different things")
    assert found["laws"] == H.known_answers()


def test_a_list_of_laws_in_the_import_folder_is_read_in_as_a_dex_of_laws_alone_its_origin_hand_fed(tmp_path):
    folder = tmp_path / "import"
    folder.mkdir()
    dropped = folder / "known_answers.json"
    dropped.write_bytes(H.KNOWN_ANSWERS.read_bytes())
    assert D.is_dex_path(dropped) and imports.is_bundle(dropped), "the controller's dex pass and the Dex page see it"
    assert not D.is_dex_path(folder / ".hidden.json") and not H.is_file(folder / "absent.json")
    part = D.read_part(dropped)
    assert part["kind"] == D.DEX and part["contract"] == D.LAWS_FIRST and part["hand_fed"] is True
    assert sorted(part["laws"]) == sorted(_five()) and part["chains"] == [] and part["rungs"] == []
    assert part["sources"][-1]["hand_fed"] is True and part["sources"][-1]["name"] == "known_answers.json"
    seeding = study_seed.read(dropped)
    assert seeding["hand_fed"] is True and seeding["scoring"] == [] and sorted(seeding["laws_only"]) == sorted(_five())
    assert seeding["recorded"] == [], "no reading to carry: every law is run here"
    listed = imports.read_one(dropped)
    assert listed["readable"] and listed["part"] == "hand fed" and listed["laws"] == 5 and listed["laws_only"] == 5


def test_every_shape_of_a_hand_fed_list_reads_the_same_laws(tmp_path):
    specs = [law["spec"] for law in H.known_answers()][:2]
    read = []
    for name, body in (("bare.json", specs), ("laws.json", {"laws": specs}),
                       ("entries.json", {"laws": [{"spec": spec, "label": "mine"} for spec in specs]}),
                       ("twice.json", specs + specs)):
        path = tmp_path / name
        path.write_text(json.dumps(body), encoding="utf-8")
        read.append([entry["law"] for entry in json.loads(D.files(path)[D.NAME])["laws"]])
    assert read == [_five()[:2]] * 4, "a law fed twice is one law"
    as_dex = tmp_path / "dex_document.json"
    as_dex.write_text(json.dumps({"contract": D.LAWS_FIRST, "laws": []}), encoding="utf-8")
    assert json.loads(D.files(as_dex)[D.NAME]) == {"contract": D.LAWS_FIRST, "laws": []}, "a dex.json passes as it is"
    assert D.files(as_dex, (D.CHAINS,)) == {}


@pytest.mark.parametrize("body, said", [({"laws": []}, "a hand-fed file is a list of laws"),
                                        ([{"terms": "none"}], "not a law's spec"),
                                        ([{"dsl_version": 1, "terms": [{"op": "no_such_term"}]}], "not a valid law")])
def test_what_is_no_list_of_laws_is_refused_by_name(tmp_path, body, said):
    path = tmp_path / "wrong.json"
    path.write_text(json.dumps(body), encoding="utf-8")
    with pytest.raises(ValueError, match=said):
        D.files(path)
    assert imports.read_one(path)["readable"] is False
    (tmp_path / "broken.json").write_text("{", encoding="utf-8")
    with pytest.raises(ValueError, match="not JSON"):
        D.files(tmp_path / "broken.json")


def test_a_hand_fed_law_with_no_reading_is_run_here_whatever_science_or_host():
    taken = register.mode_for(same_science=True, hosts=[], recorded=0, here="h", hand_fed=True)
    assert taken["mode"] == register.EVERY_LAW and taken["why"].startswith("hand fed: laws with no reading")
    older = register.mode_for(same_science=True, hosts=[], recorded=0, here="h")
    assert older["mode"] == register.EVERY_LAW and older["why"].startswith("an older dex"), "a dex keeps its words"


def test_the_seed_records_say_which_laws_were_hand_fed():
    state = {"seeded": [{"bundle": "known_answers.json", "selected": True, "hand_fed": True, "laws": {},
                         "laws_only": {"a": None, "b": None}},
                        {"bundle": "dex_188", "selected": True, "laws": {"c": {"score": 1}}, "laws_only": {}},
                        {"bundle": "old.json", "selected": False, "hand_fed": True, "laws": {}, "laws_only": {"d": None}}]}
    assert study_seed.hand_fed(state) == {"a", "b"} and study_seed.hand_fed(None) == set()
