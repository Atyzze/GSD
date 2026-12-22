from __future__ import annotations

import math

from graph_scale_dynamics.research import richer_words as W

LAW = "c" * 64


def test_a_dark_start_says_why_and_a_line_says_on_what():
    from graph_scale_dynamics.operations import compressed_classes as K
    pieces = {"state": "dark", "giant": 0.31, "degree": 1.2}
    random_like = {"state": "dark", "giant": 1.0, "degree": 7.0}
    numbers = {"reach": [0.9 * math.log(4096) / math.log(6.0), 0.1], "kappa": [-1.3, 0.01]}
    assert W.of_start(pieces, {}, 4096, None) == [K.IN_PIECES]
    assert W.of_start(random_like, numbers, 4096, "a web") == [K.SMALL_WORLD, "a web"]
    far = {"reach": [3.0 * math.log(4096) / math.log(6.0), 0.1]}
    assert W.of_start(random_like, far, 4096, None) == [K.OTHER_DARK], "reach past the catalogue's bound is no random graph"
    assert W.of_start({"state": "a line", "giant": 0.98, "did": "a graph"}, {}, 4096, "flat") == [W.ON_A_GIANT, "flat"]
    assert W.of_start({"state": "a line", "giant": 0.98, "did": "in pieces"}, {}, 4096, None) == [W.ON_PIECES]
    assert W.of_start({"state": "a line", "giant": 0.49}, {}, 4096, None) == [W.ON_PIECES], "under half the graph"
    assert W.of_start({"state": "a line", "giant": 0.5}, {}, 4096, None) == [W.ON_A_GIANT], "half is the rule's own bound"
    assert W.of_start({"state": "empty"}, {}, 4096, "flat") == [], "an empty start holds nothing beside its word"
    assert W.of_start({"state": "kept"}, {}, 4096, "triangled") == ["triangled"]


def test_the_tags_of_a_law_come_from_its_conditions_and_leave_its_words_alone():
    found = {"n": 4096, "starts": {"bcc": {"state": "dark", "giant": 0.2}, "square": {"state": "kept"}},
             "numbers": {"square": {"kappa": [0.0, 0.0], "mean_degree": [4.0, 0.0]}}, "shapes": {"bcc": "clumps"}}
    tags = W.of_conditions(found)
    assert tags == {"bcc": ["in pieces", "clumps"], "square": ["flat"]}, "a shape the conditions lack is read from the curvature"
    assert W.searchable(tags) == ["bcc: clumps", "bcc: in pieces", "square: flat"]
    assert found["starts"]["bcc"]["state"] == "dark" and set(found["starts"]) == {"bcc", "square"}
    assert W.of_conditions(None) == {}


def test_from_size_to_size_each_start_s_word_is_set_against_the_next_and_split_on_pieces_or_a_giant():
    found = {64: {"starts": {"bcc": {"state": "a line", "giant": 0.3}, "empty": {"state": "empty"}}},
             256: {"starts": {"bcc": {"state": "dark", "giant": 0.9}, "empty": {"state": "empty"}}},
             1024: {"starts": {"bcc": {"state": "dark", "giant": 0.95}}}}
    rows = W.between_sizes(found)
    assert [(row["start"], row["from"], row["to"], row["word"], row["side"], row["changed"]) for row in rows] == [
        ("bcc", 64, 256, "a line", W.ON_PIECES, True), ("empty", 64, 256, "empty", None, False),
        ("bcc", 256, 1024, "dark", W.ON_A_GIANT, False)]


def test_the_einstein_ratio_is_read_seed_by_seed_against_the_frozen_lattices_of_the_same_size():
    probe = lambda d_s, d_v, d_w: {"d_s": {"value": d_s}, "d_V": {"value": d_v}, "d_w": {"value": d_w}}
    assert W.einstein(probe(2.0, 2.0, 2.0)) == 1.0
    assert W.einstein(probe(2.0, 2.0, None)) is None and W.einstein(None) is None
    assert W.einstein({"d_s": {"value": 2.0, "refusal": None}, "d_V": {"value": 0.0}, "d_w": {"value": 2.0}}) is None
    row = lambda seed, start, ratio, moves: {"candidate_id": LAW, "n": 4096, "seed": seed, "chain": start,
                                             "accepted_moves": moves, "probes": probe(2.0 * ratio, 2.0, 2.0)}
    chains = [row(1, "square", 0.98, 0), row(2, "square", 1.02, 0), row(1, "bcc", 1.30, 50), row(2, "bcc", 1.25, 50),
              row(1, "fcc", 1.30, 50), row(2, "fcc", 1.00, 50)]
    found = W.einstein_by_seed(chains)
    assert found["span"]["4096"][:2] == [0.98, 1.02] and found["span"]["4096"][2] == 2
    assert [(one["start"], one["seeds"]) for one in found["every_seed_outside"]] == [("bcc", ["1", "2"])], (
        "a start is named only where every seed lies outside the frozen lattices' span")
    assert W.einstein_by_seed([row(1, "bcc", 1.3, 5)])["every_seed_outside"] == [], "no frozen lattice at that size, no span"


def test_the_empty_and_random_starts_are_apart_only_where_their_ranges_of_end_edges_do_not_meet():
    row = lambda start, seed, edges, n=4096: {"candidate_id": LAW, "n": n, "seed": seed, "chain": start, "ran": True,
                                             "final_edges": edges}
    apart = [row("empty", 1, 100), row("empty", 2, 120), row("given", 1, 130), row("given", 2, 150)]
    meet = [row("empty", 1, 100, 1024), row("empty", 2, 140, 1024), row("given", 1, 130, 1024)]
    found = W.twins_by_edges(apart + meet + [row("empty", 1, 5, 256)])
    assert found["pairs"] == 2 and found["apart"] == 1, "a size with one twin alone is no pair"
    by_n = {one["n"]: one for one in found["rows"]}
    assert by_n[4096]["said"] == W.APART and by_n[4096]["ranges"] == {"empty": [100, 120], "given": [130, 150]}
    assert by_n[1024]["said"] == W.MEET


def test_the_tool_says_each_part_in_plain_lines():
    from tools import richer_words as T
    found = {"laws": 2, "at_the_largest": {"dark": {"in pieces": 3}}, "by_temperature": {"dark, in pieces": {T.ZERO: 3}},
             "between_sizes": [{"from": 64, "to": 256, "word": "dark on pieces", "starts": 4, "another_word_then": 1}],
             "twins": {"pairs": 5, "apart": 2, "rows": []},
             "einstein": {"span": {"4096": [0.98, 1.02, 2]}, "starts": 3,
                          "every_seed_outside": [{"law": LAW, "n": 4096, "start": "bcc", "seeds": ["1"], "ratios": [1.3]}]}}
    said = "\n".join(T.lines(found))
    for want in ("2 laws read at their largest size", "  dark: in pieces 3", "  dark, in pieces: zero temperature 3",
                 "64 to 256, dark on pieces: 1 of 4 another word", "2 of 5 laws and sizes end in ranges of edges that do not meet",
                 "N=4,096 0.980 to 1.020 (2 chains)", "1 starts with every seed outside it", f"{LAW[:12]} N=4,096 bcc: 1.300"):
        assert want in said, want
