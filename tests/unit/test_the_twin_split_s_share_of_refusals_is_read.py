from __future__ import annotations

import gzip
import json
from pathlib import Path

from tools import twin_split_reading as T

TWIN = "STARTS_DISAGREED"
TWIN_IN_STRUCTURE = "STARTS_STRUCTURAL_DISAGREED"


def _row(job: str, n: int, chain: str, *, certified, held_by=None, ended="ceiling") -> dict:
    return {"job_id": job, "n": n, "campaign_id": "1", "candidate_id": f"law-{job}", "chain": chain,
            "seed_ended": ended, "certified": certified, "held_back": bool(held_by) if certified is False else None,
            "held_by": held_by}


def _bundle(tmp_path: Path, rows: list[dict]) -> Path:
    folder = tmp_path / "study_1_bundle"
    (folder / "tables").mkdir(parents=True)
    (folder / "study.json").write_text(json.dumps({"study_id": "1"}))
    (folder / T.CHAINS).write_bytes(gzip.compress("".join(json.dumps(row) + "\n" for row in rows).encode()))
    return folder


ROWS = [
    _row("a", 64, "empty", certified=True, ended="completed"), _row("a", 64, "given", certified=True,
                                                                    ended="completed"),
    _row("b", 64, "empty", certified=False, held_by=[TWIN]), _row("b", 64, "given", certified=False,
                                                                  held_by=[TWIN, TWIN_IN_STRUCTURE]),
    _row("b", 64, "square", certified=False),
    _row("c", 256, "empty", certified=False, held_by=[TWIN, "EFFECTIVE_SAMPLES_BELOW_TARGET"]),
    _row("c", 256, "given", certified=False, held_by=[TWIN]),
    _row("d", 256, "empty", certified=False, held_by=["STATIONARITY_DRIFT"], ended="budget"),
    _row("d", 256, "given", certified=False),
    _row("e", 256, "empty", certified=False, ended="mean_degree_cap"),
    _row("f", 1024, "empty", certified=None, ended=None),
]


def test_each_refused_seed_is_read_by_what_held_it_back_at_its_last_check(tmp_path):
    found = T.reading(T.rows_of(T.fetch(_bundle(tmp_path, ROWS))))
    assert found["seeds"] == 6 and found["refused"] == 4
    assert found["total"] == {T.CERTIFIED: 1, T.TWIN_ALONE: 1, T.TWIN_AMONG: 1, T.WITHOUT_TWIN: 1,
                              T.NONE_NAMED: 1, T.UNREAD: 1}
    assert found["share_refused_by_the_twin_split_alone"] == 0.25
    assert [row["job_id"] for row in found["twin_split_alone"]] == ["b"]
    assert found["by_size"]["256"][T.TWIN_AMONG] == 1 and found["by_ending"]["budget"][T.WITHOUT_TWIN] == 1


def test_the_reading_is_printed_one_line_a_size(tmp_path, capsys):
    assert T.main([str(_bundle(tmp_path, ROWS))]) == 0
    printed = capsys.readouterr().out.splitlines()
    assert printed[0] == "6 seeds, 4 refused at their last check"
    assert printed[1].startswith("the twin split alone refused 1 of them (25.0%)")
    assert [line.split(" | ")[0] for line in printed[3:]] == ["64", "256", "1024"]


def test_a_bundle_with_no_chains_table_is_refused_by_name(tmp_path):
    folder = tmp_path / "old"
    folder.mkdir()
    (folder / "study.json").write_text("{}")
    try:
        T.fetch(folder)
    except ValueError as refused:
        assert "made before 1010" in str(refused)
    else:
        raise AssertionError("a bundle with no chains table was read")


def test_a_seed_s_compact_record_keeps_the_chains_each_failure_names_and_the_starts_cut_alone():
    from graph_scale_dynamics.artifact_store import retention
    from graph_scale_dynamics.reporting import study_tables
    terminal = {"reason": "ceiling", "failures": [{"code": TWIN, "detail": "apart", "chains": ["empty", "given"]},
                                                  {"code": "STATIONARITY_DRIFT", "chains": ["fcc"]}],
                "work": {"units": 9, "cut_alone": {"square": {"reason": "work_budget", "units": 4, "room": 4}}}}
    kept = retention.kept_terminal(terminal)
    assert kept["failures"] == [{"code": TWIN, "chains": ["empty", "given"]},
                                {"code": "STATIONARITY_DRIFT", "chains": ["fcc"]}]
    assert kept["cut_alone"] == ["square"]
    compact = {"rung_terminal": kept}
    assert study_tables.chain_verdict(compact, "given") == {"held_back": True, "held_by": [TWIN]}
    assert study_tables.chain_verdict(compact, "fcc") == {"held_back": True, "held_by": ["STATIONARITY_DRIFT"]}
    assert study_tables.chain_verdict(compact, "cubic") == {"held_back": False, "held_by": None}


def test_a_bundle_whose_records_name_no_chain_says_so(tmp_path, capsys):
    rows = [_row("a", 64, "empty", certified=False), _row("a", 64, "given", certified=False)]
    assert T.main([str(_bundle(tmp_path, rows))]) == 0
    assert "no refused seed names a chain" in capsys.readouterr().out.splitlines()[1]
