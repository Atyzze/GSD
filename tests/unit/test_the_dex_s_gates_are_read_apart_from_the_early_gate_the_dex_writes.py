from __future__ import annotations

import json
import sys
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


def test_a_held_law_whose_twin_grows_is_counted_as_grown_and_missed():
    laid = rows(60, KEEPS_TRIANGULAR, KEEPS_TRIANGULAR)
    turned = [dict(row, late=("a line", "dark") + KEEPS_TRIANGULAR[2:]) for row in rows(40, KEEPS_TRIANGULAR, None,
                                                                                            start=60)]
    found = G.dex_reading(laid + turned)
    strict = next(one for one in found["settings"] if (one["hits"], one["agree"]) == (50, 1.0))
    assert strict["grew"] > 0
    assert strict["grew"] == strict["misses"]
    assert set(strict["grew_laws"]) <= {row["law"] for row in turned}


def test_the_early_gate_the_dex_writes_is_unchanged_by_the_dex_s_keys():
    laid = rows(120, KEEPS_TRIANGULAR, KEEPS_TRIANGULAR)
    found = G.reading(laid)
    assert len(found["settings"]) == len(G.KEYS) * len(G.SETTINGS)
    assert all(one["key"] in G.KEYS for one in found["settings"])
    assert "dex_keys" not in G.short(found)
    assert G.TWINS_KEY not in G.KEYS


def test_the_paper_rule_reads_the_sign_of_the_induced_square_term():
    penalised = {"terms": [{"op": G.SQUARES, "coeff": {"c0": 2.5}}]}
    rewarded = {"terms": [{"op": G.SQUARES, "coeff": {"c0": -2.5}}]}
    laws = ([{"law": f"p{i}", "spec": penalised, "words": {"triangular": "kept"}} for i in range(9)]
            + [{"law": "p9", "spec": penalised, "words": {"triangular": "dark"}}]
            + [{"law": "r0", "spec": rewarded, "words": {"triangular": "kept"}},
               {"law": "u0", "spec": penalised, "words": None}])
    found = G.paper_rule(laws)
    assert (found["classed"], found["penalised"], found["kept"], found["keepers"], found["found"]) == (11, 10, 9, 10, 9)
    assert found["otherwise"] == ["p9"]


def test_the_first_commitment_s_bars_say_not_yet_until_enough_laws_and_then_judge():
    criterion = json.loads(FIRST.read_text(encoding="utf-8"))
    assert criterion["contract"] == "gsd-dex-gates-criterion-1" and criterion["study"] == "193"
    few = G.dex_reading(rows(40, KEEPS_TRIANGULAR, KEEPS_TRIANGULAR), criterion, [])
    assert {name: one["verdict"] for name, one in few["verdicts"].items()} == {"G1": "not yet", "G2": "not yet",
                                                                              "G3": "not yet"}
    many = G.dex_reading(rows(400, KEEPS_TRIANGULAR, KEEPS_TRIANGULAR), criterion,
                         [{"law": f"p{i}", "spec": {"terms": [{"op": G.SQUARES, "coeff": {"c0": 1.0}}]},
                           "words": {"triangular": "kept"}} for i in range(25)])
    assert {name: one["verdict"] for name, one in many["verdicts"].items()} == {"G1": "holds", "G2": "holds",
                                                                               "G3": "holds"}


def test_the_tool_reads_the_dex_s_keys_and_leaves_out_the_laws_they_were_found_on(tmp_path, monkeypatch, capsys):
    sys.path.insert(0, str(ROOT))
    from tools import early_gate as T
    laid = rows(120, KEEPS_TRIANGULAR, KEEPS_TRIANGULAR)
    laws = [{"law": row["law"], "spec": None, "words": None} for row in laid]
    monkeypatch.setattr(T, "read_of", lambda path: (laid, laws))
    monkeypatch.setattr(T, "laws_in", lambda path: {row["law"] for row in laid[:20]} if path else set())
    out = tmp_path / "read.json"
    assert T.main(["a_dex.tar.zst", "--leave-out", "the_dex_found_on.tar.zst", "--json", str(out)]) == 0
    said = capsys.readouterr().out
    assert "100 laws judged, 20 of the dex left out" in said
    written = json.loads(out.read_text(encoding="utf-8"))
    one = next(iter(written.values()))
    assert one["dex_keys"]["laws"] == 100 and one["dex_keys"]["left_out"] == 20
    assert one["dex_keys"]["contract"] == "gsd-dex-gates-1" and one["dex_keys"]["mode"] == "measured"
    assert set(one["dex_keys"]["verdicts"]) == {"G1", "G2", "G3", "G4"}
    assert "the twins at 1,024, each pattern" in said and "kept lattices: 0 starts on 0 laws" in said
