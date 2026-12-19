from __future__ import annotations

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import dex, dex_export, dex_law, register, retired
from graph_scale_dynamics.research import behaviours

N = 4096
STARTS = behaviours.order()
LAW_SPEC = dsl.normalize({"dsl_version": 1, "init": "empty", "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": 1.5, "scale": "one"}}],
                          "dynamics": {"kind": "equilibrium", "beta": 1.0, "move_mix": {"add": 0.25, "delete": 0.25, "swap": 0.5}, "sweeps": 30}})
LAW = dsl.fingerprint(LAW_SPEC)
EMPTY = {"mean_degree": [0.0, 0.0], "giant_fraction": [1.0 / N, 0.0]}
PIECES = {"mean_degree": [25.0, 0.2], "giant_fraction": [0.19, 0.02], "reach": [4.0, 0.1]}
DARK = dict(PIECES, giant_fraction=[1.0, 0.0])
LINE = {"mean_degree": [2.0, 0.001], "giant_fraction": [1.0, 0.0], "reach": [900.0, 5.0], "d_s": [1.01, 0.01], "d_V": [1.02, 0.01]}
LEFT, MOVING, CEILING = {"refused": "NOT_RECORDED"}, {"refused": "NOT_AT_REST"}, {"refused": "AT_CEILING"}


def _row(ends: dict, study: str = "194", n: int = N, seeds: int = 3, **more) -> dict:
    return {"law": LAW, "n": n, "source": f"study {study}'s folder", "campaign_id": "4", "folder": study, "study": study, "seeds": seeds,
            "seed_list": list(range(1, seeds + 1)), "per_start": ends, **more}


def _run(start: str, study: str = "194", n: int = N, moves: int = 1920, seed: int = 1, capped: bool = False) -> dict:
    return {"law": LAW, "n": n, "seed": seed, "replicate": 0, "chain": start, "init": start, "moves": moves * n, "ran": True,
            "ended_at_cap": capped, "source": f"study {study}'s folder", "campaign_id": "4", "folder": study, "study": study}


def _judged(rows: list[dict], runs: list[dict] = (), **entry) -> dict | None:
    return retired.of_rows({LAW: {"law": LAW, "spec": LAW_SPEC, **entry}}, list(rows), list(runs)).get(LAW)


def _all(end: dict, **others) -> dict:
    return {**{start: end for start in STARTS}, **others}


def test_a_law_whose_every_start_ends_empty_full_or_in_pieces_is_a_record_only():
    ends = {start: DARK for start in STARTS if start not in ("empty", "bcc", "tesseract")} | {"empty": PIECES}
    runs = [_run(start, capped=start != "empty", seed=seed) for start in ends for seed in (1, 2, 3)]
    found = _judged([_row(ends, refused_starts={"bcc": LEFT, "tesseract": LEFT})], runs)
    assert found["starts"] == {"empty": "in pieces", **{start: "full" for start in sorted(ends) if start != "empty"}}
    assert found["why"] == "nothing left to read: at N=4,096 every start that came so far ended full or in pieces"
    assert _judged([_row(_all(EMPTY))])["why"].endswith("every start that came so far ended empty")


@pytest.mark.parametrize("ends, more", [
    (_all(EMPTY, fcc=LINE), {}), (_all(EMPTY, given=DARK), {}),
    ({start: EMPTY for start in STARTS if start != "bcc"}, {"refused_starts": {"bcc": MOVING}}),
    ({start: EMPTY for start in STARTS if start != "bcc"}, {"refused_starts": {"bcc": CEILING}}),
    ({start: EMPTY for start in STARTS if start != "bcc"}, {}), (_all(EMPTY), {"seeds": 2})])
def test_a_law_stays_in_while_a_start_shows_something_still_moves_or_was_not_read(ends, more):
    assert _judged([_row(ends, **more)]) is None


def test_what_any_study_or_a_larger_size_has_read_keeps_a_law_in_and_an_older_start_still_moving_does_not():
    nothing = _row(_all(EMPTY))
    assert _judged([nothing, _row(_all(EMPTY, bcc=LINE), study="191")]) is None
    assert _judged([nothing, _row(_all(EMPTY, given=DARK), n=16384)]) is None
    moving = _row({"empty": EMPTY}, study="191", refused_starts={start: MOVING for start in STARTS if start != "empty"})
    assert _judged([moving]) is None and _judged([moving, nothing])["readings"] == 2


def test_a_short_run_does_not_speak_for_a_long_one():
    short, long = _row(_all(EMPTY, bcc=LINE), study="150"), _row(_all(EMPTY))
    runs = [_run(start, study, moves=moves) for start in STARTS for study, moves in (("150", 480), ("194", 1920))]
    assert _judged([short, long], runs) is not None
    other = [_run(start, study, moves=moves) for start in STARTS for study, moves in (("150", 1920), ("194", 480))]
    assert _judged([short, long], other) is None


def test_a_law_brought_back_runs_until_it_has_been_read_again():
    nothing, again = _row(_all(EMPTY)), {retired.BACK: {"at": "2026-12-17T17:00:00Z", "readings": 1}}
    assert _judged([nothing], **again) is None
    assert _judged([nothing, _row(_all(EMPTY), study="195")], **again)["readings"] == 2
    assert _judged([nothing, _row(_all(EMPTY, fcc=LINE), study="195")], **again) is None


def _part(rows: list[dict], **more) -> dict:
    return {"name": "dex_194", "kind": dex.DEX, "laws": {LAW: dict(dex._entry(LAW, LAW_SPEC), **more)}, "rungs": rows, "chains": [],
            "regions": [], "lucky": [], "sources": [], "science": {"sha256": "s"}, "study": "194"}


def test_the_mark_is_made_where_a_dex_is_written_and_read_in_and_stays_with_the_law():
    part = _part([_row(_all(EMPTY))])
    made = dex.merge([part], science={"sha256": "s"}, made_by={"study": "195"})
    assert set(retired.mark(made, None)) == {LAW} and made["laws"][0][retired.KEY]["why"].startswith("nothing left to read")
    assert set(dex.seeding(part)["retired"]) == {LAW} and "retired" in register.LAW_KEPT and retired.BACK in register.LAW_KEPT
    assert retired.words({LAW: {}}, [part]) == ["1 law kept as a record only, nothing left to read at N=4,096: a study that reads this dex does not run them"]
    asked = {retired.STATE: {retired.BACK: {LAW: {"at": "now", "readings": 1}}}}
    assert retired.mark(made, asked) == {} and retired.KEY not in made["laws"][0] and made["laws"][0][retired.BACK]["readings"] == 1
    on = dex.merge([_part([_row(_all(EMPTY))], **{retired.BACK: {"at": "now", "readings": 1}})], science={"sha256": "s"}, made_by={})
    assert on["laws"][0][retired.BACK] == {"at": "now", "readings": 1} and retired.mark(on, None) == {}
    assert retired.of_part(dict(part, hand_fed=True)) == {}


def test_the_law_is_written_into_the_next_dex_though_it_did_not_run_there():
    full = dex.merge([_part([_row(_all(EMPTY))])], science={"sha256": "s"}, made_by={"study": "195", "folder": "study 195's folder"})
    assert LAW not in dex_export.verified_laws(full, {}, {})
    state = {}
    retired.note(state, {LAW: {"why": "nothing"}}, "dex_194")
    assert LAW in dex_export.verified_laws(full, state, {}) and retired.here(state)[LAW]["bundle"] == "dex_194"


def test_the_newest_dex_says_whether_a_law_is_a_record_only_and_a_press_is_shown_until_it_is_read():
    marked = {"why": "nothing", "readings": 1}
    old, new = {"laws": {LAW: {"retired": marked}}}, {"laws": {LAW: {"retired": None}}}
    assert set(retired.marks(None, [old])) == {LAW} and retired.marks(new, [old]) == {}
    state = {retired.STATE: {"laws": {}, retired.BACK: {LAW: {"at": "2026-12-17T17:00:00Z", "readings": 1}}}}
    assert retired.shown(state, {LAW: marked})[LAW]["again"] == "2026-12-17T17:00:00Z"
    assert retired.shown(state, {LAW: dict(marked, readings=2)})[LAW]["again"] is None
    assert dex_law._laws_of({"zones": [{"zone": 1, "laws": {LAW: {"spec": LAW_SPEC, "retired": marked}}}]})[LAW]["retired"] == marked


def test_a_law_no_space_probe_reads_at_4096_or_above_goes_to_the_archive_and_is_not_run():
    shown = _row(_all(EMPTY, fcc=LINE))
    assert retired.unread({LAW: {}}, [shown]) == {}, "a probe read from one start keeps a law in the dex"
    assert retired.unread({LAW: {}}, [_row(_all(EMPTY, fcc=LINE), n=1024)]) == {}, "a law not read at 4,096 yet is not judged: it runs"
    assert retired.unread({LAW: {}}, [_row(_all(EMPTY, given=DARK), n=1024), _row(_all(EMPTY, fcc=LINE), n=1024)]) == {}
    dark = _row(_all(EMPTY, given=DARK))
    found = retired.kept_apart({LAW: {}}, [dark], [])
    assert found[LAW]["kind"] == retired.ARCHIVE and found[LAW]["why"] == retired.UNREAD.format(n=retired.AT_N)
    assert retired.kept_apart({LAW: {}}, [_row(_all(EMPTY))], [])[LAW]["why"].startswith("nothing left to read"), (
        "a law with nothing left to read keeps that reason")
    again = {retired.BACK: {"at": "2026-12-19T01:00:00Z", "readings": 1}}
    assert retired.unread({LAW: again}, [dark]) == {}, "a law pressed to run again runs until it is read again"
    assert retired.unread({LAW: {}}, []) == {} and retired.space_read([]) is False, "a law with no reading is not judged"
    thin = dict(dark, seeds=2)
    assert retired.unread({LAW: {}}, [thin]) == {} and not retired.judged([thin]), "a reading on fewer than three seeds judges nothing"
    assert retired.unread({LAW: {}}, [dict(dark, n=16384)])[LAW]["kind"] == retired.ARCHIVE, "read above 4,096 and nothing read: archived"
    part = _part([dark])
    assert set(dex.seeding(part)["retired"]) == {LAW}, "a dex read in holds it: it is not run"
    made = dex.merge([part], science={"sha256": "s"}, made_by={"study": "195"})
    assert set(retired.mark(made, None)) == {LAW} and retired.archived(made["laws"][0])
    assert retired.words(retired.mark(made, None), [part]) == [
        "1 law in the dex's archive, not in the dex: no space probe read them at N=4,096 or above, 0 of them with nothing left to "
        "read too: kept as a record only and not run"]
    nothing = retired.kept_apart({LAW: {}}, [_row(_all(EMPTY))], [])[LAW]
    assert nothing["read"] is False and retired.archived({retired.KEY: nothing}), "nothing left to read and nothing read: archived"
    assert not retired.archived({retired.KEY: dict(nothing, read=True)}) and retired.runs(dict(nothing, read=True)), (
        "a law a probe read stays in the dex, and runs (1106)")
    assert not retired.runs(nothing) and not retired.runs({"why": "nothing left"}), "a mark of before 1104 keeps its law a record only"
    assert retired.words({LAW: dict(nothing, read=True)}, []) == [
        "1 law with nothing left to read at N=4,096 that a space probe read above it: in the dex, and run as its other laws are"]


def test_the_import_says_how_many_laws_its_archive_holds_by_both_reasons():
    from graph_scale_dynamics.operations import retired as R
    unread, left = {"kind": R.ARCHIVE}, {"read": False}
    assert R.beside({}) == ""
    assert R.beside({"a": unread, "b": unread, "c": left}) == (
        "; 2 laws no space probe read at N=4,096 or above and 1 law with nothing left to read there are in the dex's archive, kept as a "
        "record only and not run")
    assert R.beside({"c": left}).startswith("; 1 law with nothing left to read there is in the dex's archive")
