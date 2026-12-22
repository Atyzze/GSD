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
