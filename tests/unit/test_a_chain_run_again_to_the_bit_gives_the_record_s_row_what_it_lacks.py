from __future__ import annotations

from graph_scale_dynamics.operations import dex as D

LAW = "a" * 64
COUNTS = {"edges": 512, "end_edges": 512, "kept": 512}
PROBES = {"d_s": {"value": 2.0, "se": 0.01}, "d_V": {}, "d_B": {}, "d_w": {}, "reach": 8.0, "small_world": False}


def _row(study: str, **more) -> dict:
    return {"law": LAW, "n": 256, "seed": 3, "replicate": 0, "chain": "square", "init": "family", "ran": True, "moves": 6400,
            "accepted_moves": 0, "final_edges": 512, "peak_edges": 512, "max_degree": 4, "work_units": 900, "termination": None,
            "study": study, "source": f"study {study}'s folder", "folder": f"f{study}", "campaign_id": "4", "host": "h", **more}


def _part(name: str, kind: str, rows: list[dict]) -> dict:
    return {"name": name, "study": name, "kind": kind, "laws": {}, "chains": rows, "rungs": []}


def _merged(*parts) -> list[dict]:
    return list(D.merge(list(parts), science={}, made_by={"study": "195", "folder": "here"})["chains"])


def test_the_record_s_row_takes_the_counts_and_values_of_the_run_that_reproduced_it():
    record = _part("dex_194", D.DEX, [_row("194", run="r194")])
    folder = _part("own", D.OWN, [_row("195", run="r195", accepted_by_kind={"add": 0, "delete": 0, "swap": 0}, start_counts=COUNTS,
                                       largest_piece={"share": 1.0}, artifact="art195", probes=PROBES, census={"edges": 512})])
    rows = _merged(record, folder)
    assert len(rows) == 1, "the same chain to the bit is one row"
    row = rows[0]
    assert row["source"] == "study 194's folder" and row["run"] == "r194", "the record's row is kept"
    assert row["start_counts"] == COUNTS and row["probes"] == PROBES and row["artifact"] == "art195" and row["census"] == {"edges": 512}
    said = {"source": "study 195's folder", "campaign_id": "4", "host": "h", "folder": "f195", "run": "r195"}
    assert row["filled_from"] == {"counted": said, "measured": said} and said in row["again"]


def test_what_the_record_s_row_holds_is_kept_and_a_run_that_differs_is_a_row_of_its_own():
    record = _part("dex_194", D.DEX, [_row("194", run="r194", start_counts=COUNTS, artifact="art194", probes=PROBES)])
    other = dict(COUNTS, kept=500)
    folder = _part("own", D.OWN, [_row("195", run="r195", start_counts=other, artifact="art195", probes={"d_s": {"value": 9.0}}),
                                  _row("195", run="r195b", seed=4, start_counts=other)])
    rows = {row["seed"]: row for row in _merged(record, folder)}
    assert rows[3]["start_counts"] == COUNTS and rows[3]["artifact"] == "art194" and rows[3]["probes"] == PROBES
    assert "filled_from" not in rows[3], "nothing the record's row held is replaced"
    assert rows[4]["source"] == "study 195's folder" and rows[4]["start_counts"] == other


def test_a_run_of_before_the_counts_gives_nothing():
    rows = _merged(_part("dex_194", D.DEX, [_row("194", run="r194")]), _part("own", D.OWN, [_row("195", run="r195")]))
    assert "filled_from" not in rows[0] and rows[0].get("probes") is None
