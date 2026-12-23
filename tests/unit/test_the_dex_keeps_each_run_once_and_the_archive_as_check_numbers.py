from __future__ import annotations

import json

from graph_scale_dynamics.infrastructure import archives
from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import dex3 as X
from graph_scale_dynamics.operations import dex_contracts as DC
from graph_scale_dynamics.operations import dex_small as S
from graph_scale_dynamics.operations import retired
from tests.unit.test_a_law_with_nothing_left_to_read_is_kept_as_a_record_and_not_run_again import EMPTY, LAW, LINE, N, _all, _row, _run

SCIENCE = "s" * 64


def _chain(study: str, moves: int, *, seed: int = 1, n: int = N, start: str = "empty", certified: bool = True, **more) -> dict:
    return dict(_run(start, study, n, moves, seed), science=SCIENCE, certified=certified, work_parts={"moves": moves * n}, seconds=1.23456789, census={"edges": 3}, **more)


def test_the_longest_run_of_a_seed_is_kept_and_the_longest_at_rest_where_that_one_was_not():
    short, long, moving = _chain("190", 30), _chain("194", 240), _chain("195", 480, certified=False)
    kept, gone = S.runs_of([short, long, moving])
    assert kept == [moving, long] and gone == [short]
    assert S.runs_of([short, dict(short, seed=2)])[1] == [], "two seeds are two runs"
    assert S.runs_of([short, dict(short, science="t" * 64)])[1] == [], "and so are two sciences"
    twins = [long, dict(long, final_edges=9)]
    assert S.runs_of(twins) == (twins, []), "two that ran as long and ended apart are both kept: that is a finding"


def test_a_reading_goes_with_its_runs_unless_it_alone_says_a_space_probe_read_the_law():
    old, new = _chain("190", 30), _chain("194", 240)
    rows = [_row(_all(EMPTY), study="190", seeds=1), _row(_all(EMPTY), study="194", seeds=1)]
    kept, gone = S.runs_of([old, new])
    stay, leave, again = S.readings_of(rows, kept, gone)
    assert [row["study"] for row in stay] == ["194"] and [row["study"] for row in leave] == ["190"] and again == []
    read = [_row(_all(LINE), study="190", seeds=1), rows[1]]
    stay, leave, again = S.readings_of(read, kept, gone)
    assert {row["study"] for row in stay} == {"190", "194"} and leave == [] and again == [old], "or the law would go to the archive for having been tidied"
    unseen = _row(_all(EMPTY), study="188", seeds=1)
    assert S.readings_of([unseen], kept, gone)[0] == [unseen], "a reading whose runs the dex never held stays"


def test_a_law_of_the_archive_keeps_its_check_numbers_and_what_was_read_from_4096_up():
    chains = [_chain("194", 240, work_units=77, accepted_moves=5), _chain("194", 240, n=64)]
    rows = [_row(_all(EMPTY), over_run={"to": 3}), _row(_all(EMPTY), n=64)]
    whole, thin = S.small(chains, rows, set()), S.small(chains, rows, {LAW})
    assert all("census" in row and "work_parts" not in row and row["seconds"] == 1.235 for row in whole["chains"]) and len(whole["readings"]) == 2
    assert all(set(row) <= set(S.CHECKED) for row in thin["chains"]) and {row["n"] for row in thin["chains"]} == {64, N}
    assert all(set(D.RUN_AGAIN) & set(row) for row in thin["chains"]), "enough to say whether a run again is the same"
    assert [row["n"] for row in thin["readings"]] == [N] and "over_run" not in thin["readings"][0]
    assert thin["said"]["archived_laws"] == 1 and thin["said"]["archived_chains"] == 2


def test_the_check_numbers_still_carry_the_verdict_a_study_asks_of_every_run():
    from graph_scale_dynamics.operations import prior
    ran = _chain("194", 240, certified_under="gsd-certified-3")
    kept = S.small([ran], [], {LAW})["chains"]
    assert prior.verdict(ran) == prior.CERTIFIED == prior.verdict(kept[0])
    part = {"laws": {LAW: {"law": LAW, "spec": {}, "codes": [], "seen": []}}, "chains": kept, "rungs": [_row(_all(EMPTY))]}
    assert prior.kept_apart(part)["prior_laws"] == [], "or every law of the archive would be read in as never proven, and run again"


def test_an_archived_law_keeps_the_reason_it_was_archived_for_until_it_is_read_again():
    was = {"contract": retired.CONTRACT, "n": N, "starts": {"empty": "empty"}, "readings": 2, "why": "nothing left to read", "read": False}
    fallen = {"contract": retired.CONTRACT, "n": N, "kind": retired.ARCHIVE, "readings": 2, "why": "no space probe"}
    assert retired.as_it_was({retired.KEY: was}, fallen) == was
    assert retired.as_it_was({retired.KEY: was}, dict(fallen, readings=3)) == dict(fallen, readings=3), "a new reading is judged anew"
    assert retired.as_it_was({}, fallen) == fallen and retired.as_it_was({retired.KEY: was}, dict(was, why="other")) == dict(was, why="other")


def test_a_law_with_a_note_is_kept_whole_wherever_it_is():
    mark = {"contract": retired.CONTRACT, "read": False}
    assert S.archived_of([{"law": "a", "retired": mark}, {"law": "b", "retired": mark, "notes": [{"kind": "odd"}]}, {"law": "c"}]) == {"a"}


def test_a_dex_written_small_reads_back_as_one_a_folder_reads_in(tmp_path):
    from tests.unit.test_a_dex_carries_its_calibration_table_and_reads_as_before import _second
    found = _second()
    chains = [dict(_chain("194", 240, seed=seed), run="k", again=[{"run": "k2"}]) for seed in (1, 2)]
    packed = X.pack(dict(found, **{D.CHAINS: chains, D.READINGS: []}), None, contract=DC.SMALL)
    manifest = json.loads(packed[X.MANIFEST])
    assert manifest["contract"] == "gsd-dex-5" and {entry["layout"] for entry in manifest["tables"].values()} == {"leaves"}
    assert manifest["root_sha256"] == X.manifest_hash(manifest) and D.WRITTEN_AS == DC.SMALL == DC.written_as("5")
    path = archives.write(tmp_path / "dex_9_2026-12-22T00-00-00Z.zip", [(f"dex_9/{name}", raw) for name, raw in packed.items()])
    plain, parsed = D.files(path), D.files(path, parsed=True)
    assert list(D._rows(plain[D.CHAINS])) == list(D._rows(parsed[D.CHAINS])) == chains and json.loads(plain[D.NAME]) == parsed[D.NAME] == json.loads(found[D.NAME])
    assert D.read_part(path)["contract"] == D.CONTRACT and S.runs_named(chains) == {"k", "k2"}
