from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.research import early_gate as G

ROOT = Path(__file__).resolve().parents[2]
QUIET_TWINS = ("empty", "dark")
KEEPS_TRIANGULAR = QUIET_TWINS + ("dark", "kept", "dark", "dark", "dark", "dark")
DARK_LATTICES = QUIET_TWINS + ("dark",) * 6
LINES = ("a line", "a line") + ("a line",) * 6
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
CRITERION = READINGS / "study_193_dex_gates_criterion.json"
FIRST = READINGS / "study_193_dex_gates_criterion_1.json"


def rows(count: int, early, late, *, start: int = 0) -> list[dict]:
    return [{"law": f"law{start + i:05d}", "first": None, "early": early, "late": late, "seconds": 10.0,
             "when": f"{start + i:05d}", "class": "C1", "terms": ()} for i in range(count)]


def test_the_twin_key_judges_the_twins_alone_so_a_lattice_that_changes_is_no_miss():
    laid = rows(60, KEEPS_TRIANGULAR, KEEPS_TRIANGULAR) + rows(60, KEEPS_TRIANGULAR, DARK_LATTICES, start=60)
    twins = G.replay(laid, key=G.TWINS_KEY, hits=50, agree=0.98)
    whole = G.replay(laid, key=G.KEYS[0], hits=50, agree=0.98)
    assert twins["held"] > 0 and twins["misses"] == 0
    assert whole["misses"] > 0


def test_the_twin_key_never_holds_a_pattern_that_foretells_growth():
    laid = rows(120, LINES, LINES)
    found = G.replay(laid, key=G.TWINS_KEY, hits=50, agree=0.98)
    assert found["held"] == 0
    assert G.acts_on(G.TWINS_KEY, ("a line", "a line")) is False
    assert G.acts_on(G.KEYS[0], LINES) is True


def test_the_early_gate_the_dex_writes_is_unchanged_by_the_dex_s_keys():
    laid = rows(120, KEEPS_TRIANGULAR, KEEPS_TRIANGULAR)
    found = G.reading(laid)
    assert len(found["settings"]) == len(G.KEYS) * len(G.SETTINGS)
    assert all(one["key"] in G.KEYS for one in found["settings"])
    assert "dex_keys" not in G.short(found)
    assert G.TWINS_KEY not in G.KEYS
