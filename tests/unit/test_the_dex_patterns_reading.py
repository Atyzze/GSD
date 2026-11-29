from __future__ import annotations

import gzip
import json
from pathlib import Path

from tools import dex_patterns as P

COLUMNS = ["n", "d_s", "d_V", "d_B", "d_w", "reach", "mean_degree", "giant_fraction", "triangles_per_node",
           "squares_per_node", "kappa", "moved"]


def _spec(k: int) -> dict:
    return {"dsl_version": 1, "init": "empty",
            "dynamics": {"beta": 1.0, "kind": "equilibrium", "locality": 0.5, "zero_temperature": True,
                         "move_mix": {"add": 0.3, "delete": 0.3, "swap": 0.4}, "sweeps": 30},
            "terms": [{"coeff": {"c0": 1.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": k}}]}


def _row(n, d=None, d_w=None, degree=4.0, moved=0.0, only=("d_s", "d_V", "d_B")):
    read = {p: (d if p in only else None) for p in ("d_s", "d_V", "d_B")}
    return [n, read["d_s"], read["d_V"], read["d_B"], d_w, 5.0, degree, 1.0, 0.0, 0.0, 0.0, moved]


def _bundle(root: Path) -> Path:
    (root / "tables").mkdir(parents=True)
    reports = root / "campaign_8_reports_x"
    reports.mkdir()
    kept, rings, melted = "a" * 64, "b" * 64, "c" * 64
    (root / "focus.json").write_text(json.dumps({"dex_check": {"campaign": "8", "laws": {
        kept: {"score": 1}, rings: {"score": 38}, melted: {"score": 27}}}}))
    with gzip.open(root / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for law, code, k in ((kept, "S9-C8-G1", 4), (rings, "S9-C8-G2", 2), (melted, "S9-C8-G3", 7), ("d" * 64, "S9-C1-G1", 3)):
            handle.write(json.dumps({"campaign_id": "8" if code != "S9-C1-G1" else "1", "candidate_id": law, "code": code,
                                     "spec": _spec(k)}) + "\n")
    with gzip.open(root / "tables" / "chains.ndjson.gz", "wt", encoding="utf-8") as handle:
        for law in (kept, rings, melted):
            for start in ("empty", "square", "bcc"):
                for n, seconds in ((1024, 2.0), (4096, 8.0)):
                    handle.write(json.dumps({"campaign_id": "8", "candidate_id": law, "chain": start, "n": n, "ran": True,
                                             "seconds": seconds, "ended_at_cap": False, "seed": 0}) + "\n")
    values = {
        kept: {"empty": [_row(1024, degree=0.0, moved=0.0), _row(4096, degree=0.0, moved=0.0)],
               "square": [_row(1024, 2.0, 2.0), _row(4096, 2.01, 2.0)],
               "bcc": [_row(1024, degree=4.0, moved=40.0), _row(4096, degree=4.0, moved=41.0)]},
        rings: {"empty": [_row(1024, 1.0, 2.0, degree=2.0, moved=300.0), _row(4096, 1.0, 2.0, degree=2.0, moved=320.0)],
                "square": [_row(1024, 1.0, 2.0, degree=2.0, moved=300.0), _row(4096, 1.02, 2.0, degree=2.0, moved=310.0)],
                "bcc": [_row(1024, 1.0, 2.0, degree=2.0, moved=300.0), _row(4096, 0.99, 2.0, degree=2.0, moved=305.0)]},
        melted: {"empty": [_row(1024, degree=7.0, moved=5.0), _row(4096, degree=7.0, moved=5.0)],
                 "square": [_row(1024, degree=7.0, moved=3.0), _row(4096, degree=7.0, moved=3.0)],
                 "bcc": [_row(1024, 3.0, degree=7.07, moved=0.13, only=("d_s", "d_V")),
                         _row(4096, 3.04, degree=7.07, moved=0.13, only=("d_s", "d_V"))]}}
    (reports / "28-decision-engine.json").write_text(json.dumps({"body": {"every_chain": {
        "value_columns": COLUMNS, "laws": {law: {"values": table} for law, table in values.items()}}}}))
    return root


def test_the_reading_says_what_each_score_is_what_grows_and_which_lattices_stand(tmp_path):
    found = P.read(_bundle(tmp_path / "study_9"))
    assert found["campaign"] == "8" and found["laws"] == 3 and found["sizes"] == [1024, 4096], "the dex campaign alone"
    by_score = {tier["score"]: tier for tier in found["tiers"]}
    assert by_score[38]["lit"] == {"empty 1": 1, "square 1": 1, "bcc 1": 1} and by_score[38]["wants_degree"] == {"2": 1}
    assert by_score[27]["lit"] == {"bcc 3": 1} and by_score[27]["lit_lattices_end"] == {"moved": 1}, (
        "a lattice thinned by an eighth still reads its own dimension: what 180's laws of 27 are")
    assert by_score[1]["lit_lattices_end"] == {"unmoved": 1}
    grown = found["grown"]
    assert (grown["laws"], grown["of"], grown["highest"], grown["at_two_or_more"]) == (1, 3, 1.0, 0), (
        "only the ring-maker reads anything from empty, and at 1")
    lattices = found["lattices"]
    assert lattices["starts"] == 6 and lattices["stand"] == 2
    assert lattices["one_threshold"] == {"moved_at_most": 0.13, "right": 6, "of": 6}, (
        "a lattice reads as itself where the law barely moved it")
    assert lattices["by_what_the_law_wants"]["its degree"] == {"stands": 1}
    assert lattices["by_what_the_law_wants"]["one less"] == {"stands": 1}, "wanting 7, it thins the bcc lattice of 8"
    assert lattices["read_another_dimension"]["near_one"] == 2 and lattices["read_another_dimension"]["near_one_laws"] == 1
    assert lattices["laws_by_lattices_standing"] == {0: 1, 1: 2}
    assert found["instrument"]["square"]["4096"] == {"untouched": 1, "read_by": {"d_s": 1, "d_V": 1, "d_B": 1, "d_w": 1}}
    assert found["patterns"]["patterns"] == 3 and {"laws": 1, "stand": [], "rings": True, "from_empty": "moved"} in \
        found["patterns"]["largest"]
    assert found["cost"]["core_hours"] == round(9 * 10.0 / 3600.0, 2) and found["cost"]["by_size"] == {"1024": 0.2, "4096": 0.8}
    assert found["cost"]["top_size_reading_nothing"] == round(4 * 8.0 / 90.0, 3)
    assert found["dark"] == {"empty": 1, "at the degree its terms want": 3}, (
        "a start that reads nothing mostly ends as a graph of the degree the law's terms want")
    text = P.render(found)
    assert "From empty or random: 1 of 3 laws read anything there, the highest 1.0; 0 read 1.75 or more" in text
    assert "one threshold, moved at most 0.13, says which stand for 6 of 6" in text


def test_the_step_and_the_end_of_a_start_are_named_as_the_fingerprint_names_them():
    assert [P.quarter(v) for v in (3.0, 3.25, 3.27, 0.98, None)] == ["3", "3", "3-4", "1", None]
    assert P.end_of("square", {"mean_degree": 4.0, "moved": 0}) == "unmoved"
    assert P.end_of("empty", {"mean_degree": 0.0, "moved": 0}) == "empty" and P.end_of("empty", {"mean_degree": 4.0, "moved": 0}) == "moved"
    assert P.end_of("bcc", {"mean_degree": 30.0, "moved": 9, "capped": True}) == "cap" and P.end_of("bcc", {}) == "unread"
    assert P.stands("bcc", {"d_s": 3.2, "d_V": 3.0, "d_w": 9.0}) and not P.stands("bcc", {"d_s": 2.4, "d_V": 2.5})
    assert not P.stands("empty", {"d_s": 2.0}), "only a lattice start has a dimension of its own"
