from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.artifact_store import central_store as CS
from graph_scale_dynamics.observability import central_held as CH
from graph_scale_dynamics.observability import measurement_register as R
from graph_scale_dynamics.research import own_space_healing as H

LAW, OTHER = "ab" * 32, "cd" * 32
NEED = {"name": "healing", "sizes": [64, 256], "seeds": 2, "version": "v2"}
PROBED = ("half_volume_radius", "d_s", "d_V", "d_B", "d_w")


def _register(**need) -> dict:
    found = dict(NEED, said="graph_scale_dynamics/research/own_space_screen.py::summary_of", **need)
    entry = {"name": found.pop("name"), "of_central_laws": found}
    return {"entries": [entry, {"name": "no ask", "of_central_laws": None}]}


def _document(*laws) -> dict:
    return {"classes": {"table": {"classes": [{"number": i + 1, "name": f"C{i + 1}", "centre": law, "members": [law]}
                                              for i, law in enumerate(laws)]}}}


def _cell(probed: bool, d_s: float = 2.0) -> dict:
    return {key: (d_s if key == "d_s" else 1.0) for key in H.READOUTS if probed or key not in PROBED}


def _record(law: str, n: int, seed: int, start: str, hurt: float) -> dict:
    j = seed * 0.01
    arms = {H.AT_START: _cell(False), "250": _cell(False), "2500": _cell(True, 2.0 + j)}
    hurt_arm = {"removed": 3, H.AT_START: _cell(False), "250": _cell(False), "2500": _cell(True, hurt + j),
                "unchanged": {"250": False, "2500": False}}
    return {"contract": H.CONTRACT, "law": law, "n": n, "seed": seed, "start": start, "probes_at": H.LONG,
            "whole": arms, "damages": {name: dict(hurt_arm) for name in ("scattered_16",)}}


def test_a_store_keeps_each_reading_once_by_its_requirement_version_law_size_and_seed(tmp_path):
    store = CS.CentralStore(tmp_path / "central")
    assert store.put("healing", "v2", LAW, 64, 1, "empty", [{"start": "empty"}], source="here")
    assert not store.put("healing", "v2", LAW, 64, 1, "empty", [{"start": "other"}]), "written once"
    assert store.put("healing", "v2", LAW, 64, 1, "bcc", []), "a start's reading is its own"
    store.put("healing", "v1", LAW, 256, 3, "empty", [])
    assert store.held("healing", LAW) == {"v1": {256: {"empty": [3]}}, "v2": {64: {"bcc": [1], "empty": [1]}}}
    assert store.get("healing", "v2", LAW, 64, 1, "empty")["records"] == [{"start": "empty"}]
    assert store.readings("healing", "v2", LAW, 256) == [] and store.held("healing", OTHER) == {}
    assert store.count()["readings"] == 3
    with pytest.raises(CS.StoreError):
        store.path("healing", "v2", "../etc", 64, 1, "empty")
    assert CS.slug("gsd-own-space-healing-1+own_space_healing_criterion_3") == (
        "gsd_own_space_healing_1_own_space_healing_criterion_3")
    assert CS.root_of(tmp_path / "blobs") == tmp_path / CS.FOLDER


@pytest.mark.parametrize("held, word, sizes", [
    ({"v2": {64: {"empty": [1, 2]}, 256: {"empty": [1, 2], "bcc": [4, 5]}}}, CH.HELD, [CH.HELD, CH.HELD]),
    ({"v2": {64: {"empty": [1, 2]}, 256: {"empty": [1, 2], "bcc": [1]}}}, CH.PARTIAL, [CH.HELD, CH.PARTIAL]),
    ({"v2": {64: {"empty": [1, 2]}}, "v1": {256: {"empty": [1, 2, 3]}}}, CH.PARTIAL, [CH.HELD, CH.OUTDATED]),
    ({"v1": {64: {"empty": [1, 2]}, 256: {"empty": [1, 2]}}}, CH.OUTDATED, [CH.OUTDATED, CH.OUTDATED]),
    ({}, CH.MISSING, [CH.MISSING, CH.MISSING])])
def test_a_requirement_is_held_partial_outdated_or_missing_size_by_size(held, word, sizes):
    found = CH.status_of(NEED, held)
    assert found["status"] == word and [cell["status"] for cell in found["sizes"].values()] == sizes
    assert [one["n"] for one in found["owed"]] == [n for n, s in zip(NEED["sizes"], sizes, strict=True) if s != CH.HELD]


def test_a_version_changed_turns_every_held_reading_outdated_and_owes_it_again():
    held = {"v2": {64: {"empty": [1, 2]}, 256: {"empty": [1, 2]}}}
    assert CH.status_of(NEED, held)["status"] == CH.HELD
    again = CH.status_of(dict(NEED, version="v3"), held)
    assert again["status"] == CH.OUTDATED and [one["outdated"] for one in again["owed"]] == [[1, 2], [1, 2]]


def test_the_dex_says_each_central_law_s_readings_and_the_words_of_what_it_holds(tmp_path):
    store = CS.CentralStore(tmp_path / "central")
    for seed in (1, 2):
        store.put("healing", "v2", LAW, 64, seed, "empty", [_record(LAW, 64, seed, "empty", 9.0)])
        store.put("healing", "v2", LAW, 64, seed, "cubic", [{"law": LAW, "n": 64, "seed": seed, "start": "cubic",
                                                             "left": "no accepted move"}])
    found = CH.of_dex(_document(LAW, OTHER), store=store, register=_register())
    assert [row["held"]["healing"]["status"] for row in found["laws"]] == [CH.PARTIAL, CH.MISSING]
    assert found["counts"]["healing"] == {CH.HELD: 0, CH.PARTIAL: 1, CH.OUTDATED: 0, CH.MISSING: 1}
    [reading] = found["readings"]
    assert (reading["law"], reading["n"], reading["seeds"], reading["version"]) == (LAW, 64, [1, 2], "v2")
    said = {row["start"]: row for row in reading["said"]}
    assert said["empty"]["words"]["scattered_16"] == [H.RESTORES, H.SPREADS] and said["cubic"] == {
        "start": "cubic", "left": "no accepted move"}
    owed = CH.owed(found)
    assert [(one["law"], one["n"]) for one in owed] == [(OTHER, 64), (LAW, 256), (OTHER, 256)], "smallest size first"
    assert CH.by_law(found)[LAW]["healing"] == {"status": CH.PARTIAL, "sizes": {"64": CH.HELD, "256": CH.MISSING}}


def test_a_dex_read_in_carries_its_central_readings_and_they_count_where_their_version_is_in_force(tmp_path):
    store = CS.CentralStore(tmp_path / "central")
    for seed in (1, 2):
        store.put("healing", "v2", LAW, 64, seed, "empty", [_record(LAW, 64, seed, "empty", 2.0)])
    written = CH.of_dex(_document(LAW), store=store, register=_register())
    read_in = {"central": written}
    found = CH.of_dex(_document(LAW), carried=CH.carried_by(read_in), carried_rows=written["readings"],
                      register=_register())
    assert found["laws"][0]["held"]["healing"]["sizes"]["64"]["status"] == CH.HELD and found["readings"] == written[
        "readings"], "no store here: the dex read in holds it"
    later = CH.of_dex(_document(LAW), carried=CH.carried_by(read_in), register=_register(version="v3"))
    assert later["laws"][0]["held"]["healing"]["sizes"]["64"]["status"] == CH.OUTDATED


def test_the_register_asks_healing_of_every_central_law_at_the_version_in_force():
    register = R.load()
    need, longer = CH.required(register)
    assert need["name"] == "healing of the law's own space" and need["version"] == H.VERSION
    assert longer["name"] == "healing of the law's own space, ten times longer" and longer["version"] == H.VERSION + "+25000"
    assert need["sizes"] == sorted(need["sizes"]) and need["seeds"] == 6
    assert H.CRITERION == H.THIRD_CRITERION, "criterion 3 is in force"
    assert CH.function_of(need["reads"]) and CH.function_of(need["said"])
    assert "## What every class's central law must hold" in R.page(register)
    assert all("of_central_laws" in entry for entry in register["entries"])


def test_the_class_table_of_the_dex_page_says_what_each_centre_holds():
    from graph_scale_dynamics.operations import dex as D
    document = _document(LAW, OTHER)
    document["classes"]["table"]["classes"][0].update(words={"empty": "dark"}, laws=1)
    document["central"] = CH.of_dex(document, register=_register())
    rows = D.class_rows(document)
    assert rows["required"] == [{"name": "healing", "sizes": [64, 256], "seeds": 2, "version": "v2"}]
    assert rows["classes"][0]["held"]["healing"]["status"] == CH.MISSING
    assert rows["held_counts"]["healing"][CH.MISSING] == 2 and rows["held_error"] is None
    assert json.dumps(rows)


def test_a_store_that_cannot_be_read_is_said_and_never_stops_the_dex(tmp_path):
    from graph_scale_dynamics.operations import dex as D
    blobs = tmp_path / "blobs"
    (tmp_path / CS.FOLDER).write_text("not a folder")
    found = D.central_of(_document(LAW), blobs)
    assert found["contract"] == CH.CONTRACT and (found.get("error") is not None or found["laws"])
