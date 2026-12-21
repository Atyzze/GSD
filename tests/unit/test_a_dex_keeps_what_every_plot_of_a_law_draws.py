from __future__ import annotations

import json
import math
import os
import shutil

import pytest

from graph_scale_dynamics.observability import rung_run, starts_reading
from graph_scale_dynamics.operations import dex_law, register
from graph_scale_dynamics.reporting import study_tables

LAW = "a" * 64
STARTS = ("empty", "given", "square", "tesseract")


def _checks(sweeps: float, shares: dict[str, float]) -> list[dict]:
    return [{"start": name, "cumulative_sweeps": sweeps, "multiplier": 4, "passed": share <= 0.01, "certificate": {"at_rest": {
        "limit_late_descent_share": 0.01, "chains": {name: {"late_descent_share": share}}}}} for name, share in shares.items()]


def _line(start: float, end: float, sweeps: float) -> dict:
    return {"course": [[0.0, start, 0.0], [sweeps, end, 4.0]]}


def _seed(seed: int, n: int, shares: list[tuple[float, dict]], gap: float) -> dict:
    last = shares[-1][0]
    course = {"contract": "gsd-chains-course-1", "n": n, "fields": {"course": ["sweeps", "energy"]},
              "empty": _line(0.0, -1.0, last), "given": _line(gap, -1.0, last), "square": _line(gap / 2, -1.0, last)}
    return {"n": n, "seed": seed, "metrics": {"chains_course": course, "health": {
        "sampling_checkpoints": [check for at, found in shares for check in _checks(at, found)],
        "starts": {name: {"rung_terminal": {"reason": "ceiling" if name == "square" else "completed"}} for name in shares[0][1]}}}}


def test_a_size_keeps_when_each_start_came_to_rest_its_checks_and_the_widest_gap():
    rows = [_seed(seed, 1024, [(120.0, {"empty": 0.4, "given": 0.005, "square": 0.2}),
                               (240.0, {"empty": 0.009, "given": 0.02, "square": 0.3}),
                               (480.0, {"empty": 0.001, "given": 0.002, "square": 0.05})], gap) for seed, gap in ((3, 8.0), (4, 4.0))]
    seeds, block = rung_run.of_measurements(rows)[1024]
    run = block[rung_run.KEY]
    assert seeds == 2 and block["over_run_contract"] == rung_run.CONTRACT and run["at_rest"] is True and run["limit"] == 0.01
    first = run["seeds"][0]
    assert first["seed"] == 3 and first["last"] == 480.0
    assert first["ended"] == {"empty": "completed", "given": "completed", "square": "ceiling"}, "each run's own ending"
    assert first["at"] == {"empty": 240.0, "given": 480.0, "square": None}, "moved again after a check at rest: from the later one"
    assert first["checks"] == [[120.0, 0.4], [120.0, 0.005], [120.0, 0.2], [240.0, 0.009], [240.0, 0.02], [240.0, 0.3],
                               [480.0, 0.001], [480.0, 0.002], [480.0, 0.05]], "every check of every run"
    gap = run["gap"]
    assert gap["to"] == 480.0 and gap["seeds"] == 2 and len(gap["energy"]) == rung_run.STEPS + 1
    assert gap["energy"][0] == 6.0 and gap["energy"][-1] == 0.0, "the seeds' median of the widest gap to the start from empty"
    half = math.expm1(math.log1p(480.0) / 2)
    assert gap["energy"][18] == pytest.approx(3.0, rel=1e-3), f"halfway on the log axis, {half:.0f} sweeps"
    assert json.loads(json.dumps(block)) == block
    audited = [dict(row, metrics=dict(row["metrics"], health=dict(row["metrics"]["health"], sampler={"sampler_audit": True})))
               for row in rows]
    assert rung_run.of_measurements(audited) == {} and rung_run.of_rows([{"n": 64, "seed": 0, "metrics": {}}]) is None


def test_the_run_rides_with_the_row_the_dex_and_the_bundle_keep():
    run = {"seeds": [{"seed": 0, "ended": {"empty": "completed"}, "last": 480.0, "at": {"empty": 240.0}, "checks": [[240.0, 0.01]]}]}
    row = study_tables.rung_row("1", LAW, 64, "analysis-5.3.0", {"seeds": 1, "over_run_contract": rung_run.CONTRACT, "over_run": run})
    assert row["over_run"] == run
    assert "over_run" not in study_tables.rung_row("1", LAW, 64, "analysis-5.3.0", {"seeds": 1, "over_run": run}), "only as it was written"


def _cells(reach: float, **more) -> dict:
    return {"mean_degree": [4.0, 0.0], "giant_fraction": [1.0, 0.0], "reach": [reach, 0.0], **more}


def _reading(n: int, **fields) -> dict:
    return {"law": LAW, "n": n, "seeds": 3, "seed_list": [0, 1, 2], "chains": 12, "starts": list(STARTS), "zone": 1, "hosts": [],
            "analysis_version": "analysis-5.3.0", "mean_degree": 4.0, "source": "study 193's folder", "campaign_id": "1",
            "folder": "f193", "study": "193", "here": True, "probe_refusals": {}, "summary": True, **fields}


def test_an_imported_reading_takes_the_numbers_it_lacks_from_the_same_reading_made_here_and_keeps_its_own():
    old = _reading(64, here=False, per_start={"empty": {"mean_degree": [4.0, 0.0]}})
    new = _reading(64, source="study 194's folder", folder="f194", per_start={
        "empty": {"mean_degree": [4.0000000001, 0.0], "triangles_per_node": [0.5, 0.1]}, "square": {"squares_per_node": [1.0, 0.0]}},
        over_run={"seeds": []})
    other = _reading(64, here=False, seed_list=[7, 8, 9], per_start={"empty": {"mean_degree": [4.0, 0.0]}})
    assert register.shared([old, new, other]) == 1
    assert old["per_start"] == {"empty": {"mean_degree": [4.0, 0.0], "triangles_per_node": [0.5, 0.1]},
                                "square": {"squares_per_node": [1.0, 0.0]}} and old["over_run"] == {"seeds": []}
    assert "over_run" not in other and register.shared([old, new, other]) == 0, "other seeds take nothing, and nothing is lacking now"


EVERY = {"triangles_per_node": [0.0, 0.0], "squares_per_node": [1.0, 0.0], "kappa": [0.0, 0.0], "energy_per_node": [-2.0, 0.0],
         "d_s": [2.0, 0.1], "d_V": [2.0, 0.1], "d_B": [2.0, 0.1], "d_w": [2.0, 0.1]}
RUN = {"seeds": [{"seed": 0, "ended": {"empty": "completed"}, "last": 480.0, "at": dict.fromkeys(STARTS, 240.0), "checks": [[240.0, 0.01]]}],
       "at_rest": True, "limit": 0.01, "gap": {"to": 480.0, "energy": [1.0] * 37, "seeds": 3}}
DOCUMENT = {"contract": "gsd-dex-2", "made_utc": "2026-12-17T00:00:00Z", "made_by": {"study": "193"}, "science": {},
            "zones": [{"zone": 1, "central": {"law": LAW},
                       "laws": {LAW: {"role": "central", "codes": ["S193-C1-aaaaaaaa"], "spec": {}}}}]}


def _row() -> dict:
    return _reading(1024, per_start={start: _cells(16.0, **EVERY) for start in STARTS}, over_run=RUN)


def _file(folder) -> object:
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex3
    found = {D.NAME: json.dumps(DOCUMENT).encode("utf-8"), D.READINGS: D._gz([_row()])}
    return D.archived(folder / "dex_193_2026-12-17T00-00-00Z.tar.zst",
                      [(f"dex_193/{name}", payload) for name, payload in dex3.pack(found, None).items()])


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")
def test_a_law_read_in_is_drawn_from_the_file_itself_with_every_value_the_sixteen_plots_draw(tmp_path, monkeypatch):
    start = {"reach": {"mean": 16.0}, "mean_degree": {"mean": 4.0}}
    monkeypatch.setattr(starts_reading, "table_references", lambda: {
        starts_reading.NAMED["square"]: {1024: {"start": start, "random_reach": 4.0}}})
    part = dex_law.held(_file(tmp_path))
    found = dex_law.of_law(dex_law.joined(None, [part], LAW), LAW)
    assert (found["imported"], found["here"], found["zone"], found["to_n"]) == (1, 0, 1, 1024)
    source, = found["sources"]
    assert source["here"] is False and source["via"] == "dex_193_2026-12-17T00-00-00Z.tar.zst", "ran there, not here"
    drawn = source["rows"][0]
    assert set(drawn["per_start"]["square"]) == {"mean_degree", "giant_fraction", "triangles_per_node", "squares_per_node", "d_s", "d_V",
                                                "d_B", "d_w", "reach", "kappa", "energy_per_node", "kept"}
    assert drawn["per_start"]["square"]["kept"] == [1.0, None] and "kept" not in drawn["per_start"]["empty"]
    assert drawn["over_run"]["seeds"][0]["at"]["square"] == 240.0 and drawn["over_run"]["gap"]["to"] == 480.0
    assert dex_law.of_law(dex_law.joined(None, [part], LAW[:12]), LAW[:12])["law"] == LAW


def test_a_reading_this_folder_wrote_stands_before_the_file_it_was_read_in_from():
    rows = [_row()]
    own = {"name": "dex_194", "made_utc": None, "laws": dex_law._laws_of(DOCUMENT), "readings": {LAW: [
        _reading(1024, source="study 194's folder", folder="f194"), dict(rows[0], here=False, via="dex_193", cut_short=True)]}}
    read_in = {"name": "dex_193", "made_utc": None, "laws": {}, "readings": {LAW: list(rows) + [_reading(4096)]}}
    joined = dex_law.joined(own, [read_in], LAW)
    assert [(row["n"], row["source"], row["here"], row.get("cut_short", False)) for row in joined["readings"][LAW]] == [
        (1024, "study 194's folder", True, False), (1024, "study 193's folder", False, True), (4096, "study 193's folder", False, False)]
    assert joined["read"] == ["dex_194", "dex_193"]


def test_a_file_in_the_import_folder_is_read_before_the_first_page_asks_and_again_when_it_changes(tmp_path, monkeypatch):
    read: list[str] = []
    monkeypatch.setattr(dex_law, "held", lambda path: read.append(path.name) or {"laws": {}, "readings": {}})
    folder, seen = tmp_path / "import", {}
    folder.mkdir()
    (tmp_path / "export").mkdir()
    for place, name, at in ((folder, "dex_1_x.tar.zst", 10), (folder, "README.md", 11), (tmp_path / "export", "dex_2_x.tar.zst", 12),
                            (tmp_path / "export", "dex_3_x.tar.zst", 13)):
        (place / name).write_bytes(b"0")
        os.utime(place / name, (at, at))
    assert dex_law.read_ahead(folder, seen) == 2 and read == ["dex_1_x.tar.zst", "dex_3_x.tar.zst"], "the last one written here"
    assert dex_law.read_ahead(folder, seen) == 0 and dex_law.read_ahead(None, {}) == 0
    os.utime(folder / "dex_1_x.tar.zst", (20, 20))
    assert dex_law.read_ahead(folder, seen) == 1

    def broken(_path):
        raise ValueError("half a file")
    monkeypatch.setattr(dex_law, "held", broken)
    assert dex_law.read_ahead(folder, {}) == 0, "a file still being copied is read again once it has grown"


def test_every_law_of_the_dexes_is_listed_with_what_its_starts_became_at_the_largest_size_they_were_read_at():
    laws = {LAW: {"zone": 4, "role": "member", "codes": ["S193-C4-G1"], "spec": {"terms": [{"op": "edge_count"}]}, "central": False,
                  "class": "keeps square", "status": "mapped"}, "b" * 64: {"zone": 9, "codes": [], "spec": {}, "class": None}}
    empty = {"empty": _cells(0.0) | {"mean_degree": [0.0, 0.0], "giant_fraction": [0.001, 0.0]}}
    read_in = {"name": "dex_193", "laws": laws, "readings": {
        LAW: [_reading(1024, per_start=dict(_row()["per_start"], **empty)), _reading(65536)], "b" * 64: [_reading(64)]}}
    own = {"name": "dex_194", "laws": laws, "readings": {LAW: [_reading(4096, per_start=dict(_row()["per_start"], **empty))]}}
    first, second = dex_law.listed(None, [read_in])
    assert (first["law"], first["at"], first["read_to"], first["zone"], first["class"], first["terms"]) == (
        LAW, 1024, 65536, 4, "keeps square", ["edge_count"])
    assert len(first["words"]) == 8 and first["words"][0] == "E", "a letter a start, in the order the list of behaviours has"
    assert (second["at"], second["words"], second["read_to"]) == (None, None, 64), "its chain from empty alone"
    joined = dex_law.listed(own, [read_in])
    assert [(row["law"][:1], row["at"], row["read_to"]) for row in joined] == [("a", 4096, 65536), ("b", None, 64)]
