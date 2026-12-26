from __future__ import annotations

from graph_scale_dynamics.operations import law_notes as L

BABE = "a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe"
NOTED = "323f62ac541cf8ab842e25f3f730056dd62ff4da875c5eea6b42f1aa45b48fbb"


def test_the_tree_s_notes_name_every_outlier_of_the_study_of_dex_195():
    found = L.committed_notes()
    assert len(found) == 220 and sum(map(len, found.values())) == 255
    assert all(note["kind"] and note["seen"] and note["by"] == "the study of dex 195" for notes in found.values() for note in notes)
    assert L.of_entry("no such law", None) == []


def test_a_law_s_page_leaves_out_that_it_was_never_at_rest_and_the_dex_keeps_it():
    moving = {law: notes for law, notes in L.committed_notes().items() if any(note["kind"] == "never at rest" for note in notes)}
    assert len(moving) == 37 and BABE in moving and L.on_its_page(BABE) == []
    assert all(L.on_its_page(law) == [note for note in notes if note["kind"] != "never at rest"] for law, notes in moving.items())
    assert L.on_its_page(NOTED) == L.committed_notes()[NOTED] != []
    assert L.put({"laws": [{"law": BABE}]}, [])["laws"][0]["notes"] == moving[BABE]


def test_a_note_a_dex_carries_is_kept_beside_the_tree_s_and_never_twice():
    own = {"kind": "grows late", "seen": "after 5,000 sweeps", "by": "a reader"}
    dex = L.put({"laws": [{"law": "a"}, {"law": NOTED}]}, [{"laws": {"a": {"notes": [own]}}}, {"laws": {"a": {"notes": [own]}, NOTED: {"notes": L.committed_notes()[NOTED]}}}])
    assert dex["laws"][0]["notes"] == [own] and dex["laws"][1]["notes"] == L.committed_notes()[NOTED] and L.LINES not in dex
    assert L.words(dex) == ["2 laws have notes of what is odd about them, and are kept whole"]


def test_a_law_kept_as_one_line_stays_one_until_the_dex_holds_it_whole():
    lines = {"b": {"spec": {"terms": []}, "class": 11}, "c": {"spec": {"terms": []}, "class": 2}}
    dex = L.put({"laws": [{"law": "b"}]}, [{"laws": {}, "lines": lines}])
    assert dex["lines"] == {"c": lines["c"]} and L.words(dex) == ["1 law is kept as one line: its make-up and class, enough to run it again"]


def test_the_compact_dex_of_the_study_of_dex_195_gives_its_lines_and_notes():
    notes, lines = L.of_document({"compacted": {"contract": "compact-dex-proposal-2", "index": {"a": {"class": 3, "spec": {"terms": []}}, "b": {"class": 4}},
                                                "outliers": {"c": {"builds huge hubs": "largest degree 464"}}}})
    assert lines == {"a": {"spec": {"terms": []}, "class": 3, "by": "compact-dex-proposal-2"}} and notes == {
        "c": [{"kind": "builds huge hubs", "seen": "largest degree 464", "by": "compact-dex-proposal-2"}]}
    assert L.of_document({"lines": {"a": {"spec": {"terms": []}}}})[1] == {"a": {"spec": {"terms": []}}} and L.of_document({}) == ({}, {})
