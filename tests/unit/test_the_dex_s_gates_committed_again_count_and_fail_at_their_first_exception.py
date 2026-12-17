from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.research import early_gate as G

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
CRITERION = READINGS / "study_193_dex_gates_criterion.json"
FIRST = READINGS / "study_193_dex_gates_criterion_1.json"
PINNED = ROOT / "tests" / "fixtures" / "committed_readings.json"
QUIET = ("empty", "dark") + ("dark",) * 6
GROWN = ("a line", "dark") + ("dark",) * 6
PENALISED = {"terms": [{"op": G.SQUARES, "coeff": {"c0": 1.0}}]}


def rows(count: int, early, late, *, start: int = 0) -> list[dict]:
    return [{"law": f"law{start + i:05d}", "first": None, "early": early, "late": late, "seconds": 10.0,
             "when": f"{start + i:05d}", "class": "C1", "terms": ()} for i in range(count)]


def criterion() -> dict:
    return json.loads(CRITERION.read_text(encoding="utf-8"))


def conditions(below: dict, at_4096: dict, above: dict | None) -> dict:
    found = {"n": 4096, "below": {"n": 1024, "states": below},
             "starts": {start: {"state": word} for start, word in at_4096.items()}}
    if above is not None:
        found["above"] = {"n": 16384, "read": True, "states": above}
    return found


def test_the_second_commitment_names_the_first_as_replaced_and_both_are_pinned():
    second, first = criterion(), json.loads(FIRST.read_text(encoding="utf-8"))
    pinned = json.loads(PINNED.read_text(encoding="utf-8"))["files"]
    assert second["contract"] == "gsd-dex-gates-criterion-2" and first["contract"] == "gsd-dex-gates-criterion-1"
    assert second["replaces"]["criterion_sha256"] == hashlib.sha256(FIRST.read_bytes()).hexdigest()
    for path in (CRITERION, FIRST):
        assert pinned[str(path.relative_to(ROOT))] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert second["committed_utc"] > first["committed_utc"]
    assert (second["key"]["hits"], second["key"]["agree"]) == (G.CHOSEN[1], G.CHOSEN[2])
    assert {name: bar["kind"] for name, bar in second["bars"].items()} == {
        "G1": "count", "G2": "none_grew", "G3": "paper", "G4": "kept_stays_kept"}
    assert second["bars"]["G2"]["grew_at_most_laws"] == 0 and second["bars"]["G3"]["otherwise_at_most_laws"] == 0
    assert second["bars"]["G4"]["turned_at_most_starts"] == 0


def test_the_gate_s_rows_split_the_held_from_the_let_through_and_held_rows_is_the_first_part():
    laid = rows(400, QUIET, QUIET)
    held, let_on = G.gate_rows(laid, key=G.TWINS_KEY, hits=50, agree=1.0)
    assert held and let_on and not held & let_on
    assert len(held) + len(let_on) == 350
    assert G.held_rows(laid, key=G.TWINS_KEY, hits=50, agree=1.0) == held


def test_g2_counts_every_law_it_stops_that_grew_held_or_let_through_and_fails_at_one():
    laid = rows(60, QUIET, QUIET) + rows(200, QUIET, GROWN, start=60)
    found = G.dex_reading(laid, criterion(), [])
    strict = next(one for one in found["settings"] if (one["hits"], one["agree"]) == (50, 1.0))
    assert strict["stopped_grew"] >= 1
    assert strict["stopped_grew"] >= strict["grew"]
    assert any(law["how"] == "let on" for law in strict["stopped_grew_laws"])
    assert found["verdicts"]["G2"]["verdict"] == "fails"
    assert "let on) reads a line|dark" in found["verdicts"]["G2"]["said"]


def test_g2_holds_on_its_counts_and_says_so_when_it_stopped_nothing():
    found = G.dex_reading(rows(40, QUIET, QUIET), criterion(), [])
    assert found["verdicts"]["G2"]["verdict"] == "holds"
    assert "0 of the 0 laws it stops" in found["verdicts"]["G2"]["said"]
    assert "it stopped no law yet" in found["verdicts"]["G2"]["said"]
    assert found["verdicts"]["G1"] == {"verdict": "counted", "said": found["verdicts"]["G1"]["said"]}
    assert found["verdicts"]["G1"]["said"].startswith("would hold 0 of 40 laws")


def test_g3_fails_at_one_classed_law_that_penalises_squares_and_does_not_keep_the_triangular_lattice():
    keepers = [{"law": f"k{i}", "spec": PENALISED, "words": {"triangular": "kept"}} for i in range(30)]
    held = G.dex_reading(rows(10, QUIET, QUIET), criterion(), keepers)
    assert held["verdicts"]["G3"]["verdict"] == "holds"
    one_off = keepers + [{"law": "liner0000000", "spec": PENALISED, "words": {"triangular": "a line"}}]
    failed = G.dex_reading(rows(10, QUIET, QUIET), criterion(), one_off)
    assert failed["verdicts"]["G3"]["verdict"] == "fails"
    assert failed["verdicts"]["G3"]["said"].endswith("1 do not: liner0000000")


def test_g4_reads_each_lattice_kept_at_1024_at_every_size_above_and_fails_at_one_that_turned():
    kept = {"triangular": "kept", "fcc": "kept", "square": "dark"}
    laws = [{"law": "a", "spec": None, "words": None, "conditions": conditions(kept, kept, kept)},
            {"law": "b", "spec": None, "words": None, "conditions": conditions(kept, kept, None)}]
    found = G.kept_stays_kept(laws)
    assert (found["kept_at_1024"], found["laws"], found["read"], found["turned"]) == (4, 2, 6, 0)
    assert found["sizes"] == {"4096": {"read": 4, "kept": 4}, "16384": {"read": 2, "kept": 2}}
    assert G.dex_reading(rows(10, QUIET, QUIET), criterion(), laws)["verdicts"]["G4"]["verdict"] == "holds"
    turned = laws + [{"law": "c", "spec": None, "words": None,
                      "conditions": conditions(kept, kept, dict(kept, fcc="another"))}]
    verdict = G.dex_reading(rows(10, QUIET, QUIET), criterion(), turned)["verdicts"]["G4"]
    assert verdict["verdict"] == "fails" and verdict["said"].endswith("c fcc reads another at 16,384")


def test_the_twin_patterns_count_each_pattern_s_laws_its_growers_and_where_the_first_came():
    laid = rows(5, QUIET, QUIET) + rows(2, QUIET, GROWN, start=5) + rows(3, GROWN, GROWN, start=7)
    found = {"|".join(one["twins"]): one for one in G.twin_patterns(laid)}
    assert found["empty|dark"]["laws"] == 7 and found["empty|dark"]["grew"] == 2
    assert found["empty|dark"]["first_grower"] == 6 and found["empty|dark"]["quiet_at_1024"] is True
    assert found["a line|dark"]["first_grower"] == 1 and found["a line|dark"]["quiet_at_1024"] is False
    assert abs(sum(one["hours_share"] for one in found.values()) - 1.0) < 1e-9
