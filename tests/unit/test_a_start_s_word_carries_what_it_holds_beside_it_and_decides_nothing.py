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
