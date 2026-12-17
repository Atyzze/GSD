from __future__ import annotations

from graph_scale_dynamics.research import behaviours as B

LAW, OTHER = "a" * 64, "b" * 64


def _cells(**starts):
    return {name: {"reach": [reach, 0.1], "mean_degree": [degree, 0.0]} for name, (reach, degree) in starts.items()}


def _held(**by_n):
    return {LAW: {int(n[1:]): states for n, states in by_n.items()}}


def test_one_word_at_both_sizes_calls_it_and_another_never_does():
    by_n = {1024: _cells(empty=(10, 0), cubic=(10, 6), fcc=(10, 5)), 4096: _cells(empty=(10, 0), cubic=(16, 6), fcc=(16, 5))}
    held = {1024: {"empty": "empty", "cubic": "kept", "fcc": "another", "bcc": "refused"},
            4096: {"empty": "empty", "cubic": "dark", "fcc": "another", "bcc": "refused"}}
    for rule in (B.PLAIN, B.SHARP):
        assert B.calls(by_n, held, rule, 1024, 4096) == {"empty": "empty"}


def test_a_line_is_called_only_where_its_reach_more_than_doubles_and_a_dark_start_only_where_its_degree_stays():
    by_n = {1024: _cells(empty=(100, 2), given=(100, 2.02), square=(5, 4.0), cubic=(5, 0.4)),
            4096: _cells(empty=(390, 2), given=(150, 2.02), square=(6, 3.9), cubic=(5, 0.1))}
    held = {n: {"empty": "a line", "given": "a line", "square": "dark", "cubic": "dark"} for n in (1024, 4096)}
    assert set(B.calls(by_n, held, B.PLAIN, 1024, 4096)) == {"empty", "given", "square", "cubic"}
    assert set(B.calls(by_n, held, B.SHARP, 1024, 4096)) == {"empty", "square"}, (
        "a line whose reach grows 1.5 times has shortcuts and goes dark; a degree falling by three quarters is emptying")


def test_the_rule_is_judged_start_by_start_its_wrong_calls_named_and_its_hours_counted():
    by_law = {LAW: {1024: _cells(empty=(100, 2), given=(100, 2)), 4096: _cells(empty=(390, 2), given=(390, 2)), 65536: {}}}
    held = _held(n1024={"empty": "a line", "given": "a line"}, n4096={"empty": "a line", "given": "a line"},
                 n65536={"empty": "a line", "given": "dark", "cubic": "kept"})
    seconds = {(LAW, 65536, start): 3600.0 for start in ("empty", "given", "cubic")}
    found = B.judged(by_law, held, B.SHARP, 1024, 4096, seconds=seconds)
    assert (found["starts"], found["wrong"], found["laws"], found["laws_wrong"]) == (2, 1, 1, 1)
    assert found["exceptions"] == [{"law": LAW, "start": "given", "word": "a line", "end": "dark"}]
    assert found["hours"] == 3.0 and found["hours_spared"] == 2.0 and found["by_word"] == {"a line": [1, 2]}
    held[LAW][65536]["given"] = "refused"
    assert B.judged(by_law, held, B.SHARP, 1024, 4096)["starts"] == 1, "a start refused at the large size judges nothing"


def test_the_classes_count_whole_laws_the_ones_seen_once_and_the_chance_the_next_is_new():
    whole = dict.fromkeys(B.order(), "empty")
    held = {LAW: {1024: whole}, OTHER: {1024: dict(whole, fcc="kept")}, "c" * 64: {1024: whole},
            "d" * 64: {1024: dict(whole, fcc="refused")}, "e" * 64: {1024: {"empty": "empty"}}}
    found = B.listed(B.classes_at(held, 1024).values())
    assert (found["laws"], found["classes"], found["once"]) == (3, 2, 1) and found["next_new"] == round(1 / 3, 4)
    assert found["named"][0] == ["EEEEEEEE", 2]
    assert B.other_words({LAW: {1024: {"empty": "a torus", "given": "refused"}}}) == {"a torus": 1}


def test_a_list_is_drawn_by_hash_leaves_out_what_was_read_and_holds_each_class_to_a_few_laws():
    words = [dict.fromkeys(B.order(), word) for word in ("empty", "dark")]
    laws = {f"{i:064x}": {1024: words[i % 2], 4096: words[i % 2]} for i in range(60)}
    used = {f"{0:064x}", f"{1:064x}"}
    one = B.chosen(laws, {}, used=used, salt="s", draw=10, each=3)
    assert one == B.chosen(dict(reversed(laws.items())), {}, used=used, salt="s", draw=10, each=3), "the order read in changes nothing"
    assert one != B.chosen(laws, {}, used=used, salt="t", draw=10, each=3) and not used & set(one)
    assert sum(part == "draw" for part in one.values()) == 10 and sum(part == "classes" for part in one.values()) <= 6
