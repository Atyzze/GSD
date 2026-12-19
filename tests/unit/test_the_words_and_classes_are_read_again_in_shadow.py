from __future__ import annotations

from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.research import behaviours as B

N = 4096
LINE = {"mean_degree": [2.0, 0.001], "giant_fraction": [1.0, 0.0], "reach": [900.0, 5.0], "d_s": [1.01, 0.01], "d_V": [1.02, 0.01]}
SCRAPS = dict(LINE, giant_fraction=[0.1, 0.01])
EMPTY = {"mean_degree": [0.0, 0.0], "giant_fraction": [1.0 / N, 0.0]}


def test_the_names_of_the_shadow_are_the_words_and_wear_of_916():
    assert set(B.OFF_ITS_DEGREE) == {C.THINNED, C.THICKENED, C.BREAKING, C.IN_PIECES}
    assert (B.KEPT, B.LINE, B.DARK, B.ANOTHER, B.FULL, B.EMPTY) == (C.IS_KEPT, C.IS_LINE, C.IS_DARK, C.IS_ANOTHER, C.IS_FULL, C.IS_EMPTY)


def test_a_line_read_on_scraps_is_dark_in_the_shadow_and_a_line_on_a_whole_graph_stays_a_line():
    by_n = {N: {"empty": SCRAPS, "given": LINE}}
    now, shadow = B.words(by_n, None)[N], B.shadow_words(by_n, {}, None)[N]
    assert now["empty"] == now["given"] == B.LINE, "916 reads a line on a piece of a tenth of the graph"
    assert shadow == {"empty": B.DARK, "given": B.LINE}


def test_a_lattice_kept_off_its_own_degree_is_another_in_the_shadow():
    cell = {"state": B.KEPT, "did": C.THICKENED}
    assert B.shadow_state(cell) == B.ANOTHER
    assert B.shadow_state({"state": B.KEPT, "did": C.REWIRED}) == B.KEPT == B.shadow_state({"state": B.KEPT, "did": C.UNTOUCHED})
    assert B.shadow_state({"state": B.LINE, "did": C.A_GRAPH}) == B.LINE


def test_the_shadow_s_class_is_read_at_the_largest_size_all_eight_starts_read():
    whole = {start: "empty" for start in B.order()}
    assert B.class_at_the_largest({1024: whole, 4096: dict(whole, bcc="refused"), 256: dict(whole, fcc="dark")}) == (1024, "EEEEEEEE")
    assert B.class_at_the_largest({4096: {"empty": "empty"}}) is None


def test_every_law_whose_class_would_change_is_listed_with_why():
    whole = {start: EMPTY for start in B.order()}
    by_law = {"a": {N: whole, 65536: dict(whole, empty=LINE)}, "b": {N: whole}, "c": {N: dict(whole, empty=SCRAPS)}}
    held = B.read(by_law, {})
    found = B.shadow_classes(held, by_law, {}, {})
    rows = {one["law"]: one for one in found["rows"]}
    assert set(rows) == {"a", "c"} and found["laws"] == 3 and found["changed"] == 2
    assert rows["a"]["shadow_at"] == 65536 and rows["a"]["by_the_size"] and not rows["a"]["by_the_words"]
    assert rows["c"]["by_the_words"] and not rows["c"]["by_the_size"], "a line on scraps at 4,096 is dark in the shadow"


def test_the_tool_says_how_many_change_and_names_each():
    from tools import shadow_classes as T
    found = {"laws": 3, "changed": 1, "by_kind": {"read to read": 1}, "by_the_words": 1, "by_the_size": 0,
             "rows": [{"law": "c" * 64, "now": "LEEEEEEE", "at": N, "shadow": "DEEEEEEE", "shadow_at": N}]}
    said = T.said(found, 0)
    assert said[0].startswith("1 of the 3 laws a space probe reads at N=4,096 or above would change class") and "before 1102" in said[0]
    assert said[-1] == "  cccccccccccc: LEEEEEEE at N=4,096, DEEEEEEE at N=4,096"
    assert T.members({"x": {N: {"empty": LINE}}, "y": {1024: {"empty": LINE}}}) == ["x"]
