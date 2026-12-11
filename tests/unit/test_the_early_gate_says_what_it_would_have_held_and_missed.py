from graph_scale_dynamics.research import early_gate as G

DARK = ("dark",) * 8
FULL = ("full", "full") + ("dark",) * 6
LINE = ("a line",) * 8


def rows(count: int, early, late, *, first=None, start: int = 0) -> list[dict]:
    return [{"law": f"law{start + i:05d}", "first": first, "early": early, "late": late, "seconds": 10.0,
             "when": f"{start + i:05d}", "class": "C1"} for i in range(count)]


def test_a_pattern_is_not_held_before_it_has_its_hits():
    found = G.replay(rows(49, DARK, DARK), key=G.KEYS[0], hits=50, agree=0.98)
    assert found["held"] == 0
    assert found["misses"] == 0
    assert found["laws"] == 49


def test_a_settled_pattern_is_held_save_the_laws_let_through():
    laid = rows(200, DARK, DARK)
    found = G.replay(laid, key=G.KEYS[0], hits=50, agree=0.98)
    let = sum(1 for row in laid[50:] if G.let_through(row["law"], G.share_of(0)))
    assert 0 < let < 150
    assert found["held"] == 150 - let
    assert found["held_seconds"] == 10.0 * found["held"]
    assert found["seconds"] == 2000.0
    assert found["misses"] == 0


def laws_drawn(count: int, let: bool, start: int) -> list[str]:
    out, i = [], start
    while len(out) < count:
        if G.let_through(f"law{i:05d}", G.share_of(0)) == let:
            out.append(f"law{i:05d}")
        i += 1
    return out


def turned(names: list[str]) -> list[dict]:
    return [{"law": law, "first": None, "early": DARK, "late": FULL, "seconds": 10.0, "when": f"9{law}", "class": "C2"}
            for law in names]


def test_a_law_that_turns_after_its_pattern_settled_is_a_miss_and_its_word_hidden():
    laid = rows(60, DARK, DARK) + turned(laws_drawn(5, False, 60))
    found = G.replay(laid, key=G.KEYS[0], hits=50, agree=0.98)
    assert found["misses"] == 5
    assert found["missed_classes"] == 1
    assert found["hidden_words"] == 1
    assert all(miss["told"] == list(DARK) and miss["read"] == list(FULL) for miss in found["missed"])


def test_a_turned_law_let_through_shows_its_word_so_none_is_hidden():
    laid = rows(60, DARK, DARK) + turned(laws_drawn(1, True, 60) + laws_drawn(3, False, 60))
    found = G.replay(laid, key=G.KEYS[0], hits=50, agree=0.98)
    assert found["misses"] == 3
    assert found["hidden_words"] == 0


def test_the_finer_key_splits_what_the_coarse_key_holds_together():
    laid = rows(60, DARK, DARK, first=DARK) + rows(60, DARK, LINE, first=LINE, start=60)
    coarse = G.replay(laid, key=G.KEYS[0], hits=50, agree=0.98)
    fine = G.replay(laid, key=G.KEYS[1], hits=50, agree=0.98)
    assert coarse["misses"] > 0
    assert fine["misses"] == 0
    assert fine["patterns"] == 2


def test_the_reading_is_measured_only_and_says_so():
    found = G.reading(rows(120, DARK, DARK, first=DARK))
    assert found["contract"] == "gsd-early-gate-1"
    assert found["mode"] == "measured"
    assert found["said"].endswith("measured only, the gate holds nothing")
    assert len(found["settings"]) == len(G.KEYS) * len(G.SETTINGS)
    assert (found["chosen"]["key"], found["chosen"]["hits"], found["chosen"]["agree"]) == G.CHOSEN
    assert G.reading([])["said"] == "no law read at both N=1,024 and N=4,096 yet"


def test_the_share_let_through_falls_once_a_pattern_holds_and_rises_after_it_turns():
    from graph_scale_dynamics.decisions import gates as GATES
    assert G.share_of(0) == GATES.TESTING_SHARE
    assert G.share_of(GATES.CONFIRM_AFTER) == GATES.CONFIRMED_SHARE
    assert G.let_through("any law", 1.0)
    assert not G.let_through("any law", 0.0)


def test_the_term_set_splits_laws_of_one_word_by_the_terms_they_have():
    one = {"terms": [{"op": "degree_anchor"}, {"op": "triangle_count"}], "dynamics": {"zero_temperature": True}}
    other = {"terms": [{"op": "degree_anchor"}], "dynamics": {}}
    assert G.terms_of(one) == ("degree_anchor", "triangle_count", True)
    assert G.terms_of(other) == ("degree_anchor", False)
    laid = ([dict(row, terms=G.terms_of(one)) for row in rows(60, DARK, DARK, first=DARK)]
            + [dict(row, terms=G.terms_of(other)) for row in rows(60, DARK, LINE, first=DARK, start=60)])
    assert G.replay(laid, key=G.KEYS[1], hits=50, agree=0.98)["misses"] > 0
    found = G.replay(laid, key=G.KEYS[2], hits=50, agree=0.98)
    assert found["misses"] == 0
    assert found["patterns"] == 2


def test_deferring_reads_every_law_and_the_laws_no_pattern_predicts_sooner():
    laid = rows(200, DARK, DARK)
    for row in laid[100:200:2]:
        row["early"], row["late"] = LINE, LINE
    later = G.deferred(laid, key=G.KEYS[0], hits=50, agree=0.98)
    held = G.held_rows(laid, key=G.KEYS[0], hits=50, agree=0.98)
    assert later["held"] == len(held) > 0 and later["let_on"] == 200 - len(held) and later["every_law_read"]
    assert later["hours"] == round(2000.0 / 3600.0, 2)
    assert later["sooner_mean"] > 0 and later["sooner_median"] >= 0, "a law let on never waits behind a held one"
    half = later["read_by"]["50%"]
    assert half["deferred"] >= half["now"]
    assert later["held_from"] == round(1.0 - 10.0 * len(held) / 2000.0, 4)
    assert G.held_rows(laid, key=G.KEYS[0], hits=50, agree=0.98) == held, "the same laws a replay would hold"
    assert G.replay(laid, key=G.KEYS[0], hits=50, agree=0.98)["held"] == len(held)


def test_the_reading_says_what_deferring_would_change():
    found = G.reading(rows(200, DARK, DARK))
    assert found["deferred"]["key"] == G.DEFERRED[0] and "deferring instead of holding" in found["said"]
    assert "every law read" in found["said"] and "deferred" in G.short(found)
