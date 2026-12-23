from __future__ import annotations

from graph_scale_dynamics.observability import catalogue as K
from graph_scale_dynamics.observability import conditions as C

DEGREE = K.rule()["lattice_degrees"]


def side(degree, *, moved=(0.0, 0.0, 0.0), giant=1.0, capped=0, d_s=None, d_V=None, d_B=None) -> dict:
    return {"mean_degree": {"mean": degree}, "giant_fraction": {"mean": giant},
            "moved": {"median": sorted(moved)[len(moved) // 2] if moved else None, "values": list(moved),
                      "seeds": len(moved), "of": 3},
            "ended_at_cap": {"seeds": capped, "of": 3},
            "d_s": {"mean": d_s}, "d_V": {"mean": d_V}, "d_B": {"mean": d_B}}


def rung(n: int, **starts) -> dict:
    return {"n": n, **{k: v for k, v in starts.items() if k in C.TWINS},
            "more_given": {k: v for k, v in starts.items() if k not in C.TWINS}}


def untouched(name: str, n: int = 4096) -> dict:
    return side(DEGREE[name], **C.references()[name][n])


def test_the_rule_takes_its_numbers_from_the_catalogue_and_says_the_ones_it_adds():
    held, given = C.rule(), K.rule()
    assert held["empty_at_most"] == given["empty_at_most"] and held["full_share"] == given["full_share"]
    assert held["in_pieces_below"] == given["broken_below"] and held["line_at_most"] == given["ring_below"]
    assert held["degree_within"] == given["degree_within"] and held["untouched_at_most"] == given["frozen_at_most"] == 0.0
    assert (held["own_within"], held["apart_beyond"], held["breaking_below"], held["wanted_within"]) == (0.25, 0.5, 0.9, 0.5)
    assert held["early_n"] == 1024 and C.CONTRACT == "gsd-conditions-1"


def test_every_untouched_lattice_of_the_calibration_table_is_kept_at_every_size_it_is_read():
    refs = C.references()
    assert set(DEGREE) <= set(refs), "every lattice start has its untouched reading in the table"
    for name in DEGREE:
        for n, read in refs[name].items():
            cell = C.of_start(name, side(DEGREE[name], **read), n)
            assert (cell["state"], cell["did"], cell["reads"]) == (C.IS_KEPT, C.UNTOUCHED, C.OWN), (name, n, cell)
    assert set(refs["tesseract"][4096]) == {"d_s", "d_V"} and abs(refs["tesseract"][4096]["d_V"] - 3.56) < 0.02, (
        "what an untouched tesseract of 4,096 reads, not 4")
    assert C.whole_dimension("tesseract") == 4 and C.whole_dimension("bcc") == 3


def test_what_was_done_to_a_lattice_start_is_one_word():
    assert C.wear_of("bcc", side(8.0)) == C.UNTOUCHED
    assert C.wear_of("bcc", side(8.0, moved=(0.0, 0.0, 0.001))) == C.REWIRED, "one seed moved: not untouched"
    assert C.wear_of("bcc", side(7.07, moved=(0.13, 0.13, 0.13))) == C.THINNED
    assert C.wear_of("bcc", side(7.7, moved=(0.1,) * 3)) == C.REWIRED, "within the catalogue's 5% of its own degree"
    assert C.wear_of("square", side(4.9, moved=(0.4,) * 3)) == C.THICKENED
    assert C.wear_of("cubic", side(4.6, moved=(1.0,) * 3, giant=0.8)) == C.BREAKING
    assert C.wear_of("fcc", side(2.7, moved=(1.0,) * 3, giant=0.3)) == C.IN_PIECES
    assert C.wear_of("fcc", side(0.01, moved=(2.0,) * 3, giant=0.0)) == C.EMPTIED
    assert C.wear_of("fcc", side(31.0, moved=(2.0,) * 3, capped=2)) == C.FULL
    assert C.wear_of("fcc", {}) == C.UNREAD
    assert C.wear_of("bcc", {"mean_degree": {"mean": 8.0}, "moved": {"median": 0.0}}) == C.UNTOUCHED, (
        "a table that kept only the median over its seeds is read by it")


def test_what_a_law_made_from_empty_or_random_is_one_word():
    assert C.made_of(side(0.0, moved=())) == C.NOTHING
    assert C.made_of(side(7.02, moved=(3.0,) * 3), wanted=7) == C.AT_WANTED
    assert C.made_of(side(5.0, moved=(3.0,) * 3), wanted=7) == C.A_GRAPH
    assert C.made_of(side(2.0, moved=(3.0,) * 3, giant=0.1), wanted=2) == C.IN_PIECES
    assert C.made_of(side(32.0, moved=(3.0,) * 3, capped=3)) == C.FULL
    assert C.made_of(side(6.0)) == C.UNTOUCHED, "a random start no move was taken on"


def test_a_start_reads_its_lattice_s_own_only_within_a_quarter_of_what_the_untouched_lattice_reads_there():
    assert C.reads_of("bcc", side(7.07, d_s=3.03, d_V=3.07), 4096) == C.OWN, "a bcc thinned by an eighth reads as bcc"
    assert C.reads_of("tesseract", side(7.07, d_s=4.36, d_V=4.02), 4096) == C.ANOTHER, (
        "a tesseract thinned by an eighth reads 0.46 above the untouched one's d_V of 3.56")
    assert C.reads_of("tesseract", side(8.0, d_s=4.14, d_V=3.56), 4096) == C.OWN
    assert C.reads_of("cubic", side(4.4, d_s=1.3, d_V=1.5, d_B=1.4), 4096) == C.LINE
    assert C.reads_of("square", side(4.0), 4096) == C.DARK
    assert C.reads_of("square", side(4.0, d_s=2.1, d_V=2.2), 64) == C.OWN, (
        "no reference below 1,024: the lattice's whole dimension stands in")
    assert C.reads_of("empty", side(2.0, d_s=1.0, d_V=1.02), 4096) == C.LINE
    assert C.reads_of("given", side(6.0, d_s=2.3, d_V=2.2), 4096) == C.ANOTHER
    assert C.reads_of("empty", {"mean_degree": {"mean": 3.0}, "d_w": {"mean": 2.0}}, 4096) == C.DARK, (
        "the walk's own exponent is no dimension of the graph")


def test_the_condition_judged_is_one_of_six_and_the_flags_judge_nothing():
    moved = (0.13,) * 3
    thinned = C.of_start("bcc", side(7.07, moved=moved, d_s=3.03, d_V=3.07), 4096)
    assert (thinned["state"], thinned["did"], thinned["reads"], thinned["flags"]) == (C.IS_KEPT, C.THINNED, C.OWN, [])
    apart = C.of_start("triangular", side(7.06, moved=moved, d_s=2.4, d_V=3.4), 4096,
                       below=side(7.0, moved=moved, d_s=2.1, d_V=2.3), early=side(6.0, moved=moved))
    assert (apart["state"], apart["did"], apart["flags"]) == (C.IS_ANOTHER, C.THICKENED, [C.APART, C.RISING])
    early = C.of_start("fcc", untouched("fcc"), 4096, early=untouched("fcc", 1024))
    assert early["state"] == C.IS_KEPT and early["flags"] == [C.EARLY]
    assert C.of_start("cubic", side(0.0, moved=()), 4096)["state"] == C.IS_EMPTY
    assert C.of_start("cubic", side(31.0, moved=moved, capped=3, d_s=3.0), 4096)["state"] == C.IS_FULL
    assert C.of_start("cubic", side(7.0, moved=moved), 4096)["state"] == C.IS_DARK
    assert C.of_start("cubic", side(4.2, moved=moved, giant=0.7, d_s=1.3, d_V=1.4), 4096)["state"] == C.IS_LINE
    assert C.of_start("given", side(6.0), 4096)["state"] == C.IS_DARK, "a random graph left alone is not a lattice kept"
    assert C.of_start("empty", side(0.0, moved=()), 4096)["state"] == C.IS_EMPTY
    assert set(C.STATES) == {C.IS_FULL, C.IS_EMPTY, C.IS_KEPT, C.IS_LINE, C.IS_ANOTHER, C.IS_DARK, C.IS_REFUSED, C.IS_MOVING}
    refused = dict(side(7.0, moved=moved), refused_rung={"refused": "BUDGET", "seeds": "2 of 3"})
    cell = C.of_start("cubic", refused, 4096)
    assert (cell["state"], cell["refused"], cell["seeds"], cell["d"]) == (C.IS_REFUSED, "BUDGET", "2 of 3", None)
    capped = dict(side(31.0, moved=moved, capped=3, d_s=3.0), refused_rung={"refused": "DEGREE_CAP", "seeds": "0 of 3"})
    assert C.of_start("cubic", capped, 4096)["state"] == C.IS_FULL, (
        "a start whose seeds ran past the cap reads full: the cap is what was measured, no probe value is taken")
    found = {"starts": {"empty": {"state": C.IS_ANOTHER}, "cubic": {"state": C.IS_KEPT}}}
    assert C.class_of(found)[0] == C.GROWS
    assert C.class_of(dict(found, above={"states": {"cubic": C.IS_REFUSED}})) == [C.UNREAD_CLASS], (
        "a start refused at the class size above leaves the law unread")
    found["starts"]["cubic"] = {"state": C.IS_REFUSED}
    assert C.class_of(found) == [C.UNREAD_CLASS] and C.class_name([C.UNREAD_CLASS]).startswith("unread")
    assert C.UNREAD_CLASS in C.PARKED_WHOLE, "an unread law gets no zone and no search"


def chains_of(**starts) -> dict:
    return {"rungs": [rung(1024, **{name: untouched(name, 1024) if name in DEGREE and cell["moved"]["median"] == 0.0
                                    else cell for name, cell in starts.items()}),
                      rung(4096, **starts)]}


MOVED = (0.13,) * 3
KEEPER = chains_of(empty=side(0.0, moved=()), given=side(7.03, moved=(2.0,) * 3), square=side(7.02, moved=(1.0,) * 3),
                   triangular=untouched("triangular"), bcc=side(7.07, moved=MOVED, d_s=3.03, d_V=3.07))
CHANGER = chains_of(empty=side(0.0, moved=()), given=side(7.03, moved=(2.0,) * 3),
                    tesseract=side(7.07, moved=MOVED, d_s=4.36, d_V=4.02), bcc=side(7.07, moved=MOVED, d_s=3.03, d_V=3.07))
WORN = chains_of(empty=side(0.0, moved=()), triangular=side(7.06, moved=MOVED, d_s=2.4, d_V=3.4))
BROKEN = chains_of(empty=side(0.0, moved=()), cubic=side(4.6, moved=(1.0,) * 3, giant=0.8, d_s=2.2, d_V=2.3))
RINGS = chains_of(**{name: side(2.0, moved=(5.0,) * 3, d_s=1.0, d_V=1.0) for name in C.ORDER})
TO_LINE = chains_of(empty=side(0.0, moved=()), fcc=side(2.8, moved=(5.0,) * 3, d_s=1.2, d_V=1.3), bcc=untouched("bcc"))
GROWN = chains_of(empty=side(4.0, moved=(5.0,) * 3, d_s=2.0, d_V=2.05), square=untouched("square"))
NOTHING = chains_of(empty=side(0.0, moved=()), given=side(7.0, moved=(2.0,) * 3), cubic=side(7.0, moved=(2.0,) * 3))


def test_a_law_s_class_is_what_it_does_and_to_which_lattices():
    def named(chains) -> tuple:
        found = C.of_chains(chains, 4096, wanted=7)
        return C.role(found), C.class_name(C.class_of(found))
    assert named(KEEPER) == (C.KEEPS, "keeps triangular and bcc")
    assert named(CHANGER) == (C.CHANGES, "changes tesseract, keeps bcc")
    assert named(WORN) == (C.CHANGES, "changes triangular")
    assert named(RINGS) == (C.MAKES_LINE, "makes a line from every start")
    assert named(TO_LINE) == (C.TO_LINE, "turns fcc into a line, keeps bcc")
    assert named(GROWN) == (C.GROWS, "reads above a line from empty, keeps square")
    assert named(NOTHING) == (C.NO_START_READS, "no start reads")
    keeper = C.of_chains(KEEPER, 4096, wanted=7)
    assert keeper["starts"]["given"]["did"] == C.AT_WANTED and keeper["starts"]["triangular"]["flags"] == [C.EARLY]
    assert C.moves_a_kept_lattice(keeper) and not C.moves_a_kept_lattice(C.of_chains(TO_LINE, 4096))
    assert C.of_chains(KEEPER, 16384) is None, "not read to that size: no condition"
    assert "bcc: kept (thinned, reads its own at 3.05)" in C.words(keeper)
    assert ["triangular", "kept", "untouched", "its own", 2.0, ["early"]] in C.strip(keeper)
    assert (C.worn(C.of_chains(CHANGER, 4096)), C.worn(C.of_chains(WORN, 4096)), C.worn(C.of_chains(BROKEN, 4096))) == (
        C.SOUND, C.WORN_APART, C.WORN_BREAKING)


def test_two_laws_are_alike_when_every_start_is_in_the_same_condition_whatever_was_done_to_it():
    thinned = C.of_chains(KEEPER, 4096, wanted=7)
    rewired = C.of_chains(chains_of(empty=side(0.0, moved=()), given=side(9.0, moved=(2.0,) * 3),
                                    square=side(4.4, moved=(1.0,) * 3), triangular=side(6.1, moved=MOVED, d_s=2.05, d_V=2.1),
                                    bcc=untouched("bcc")), 4096, wanted=7)
    assert C.alike(thinned, rewired) == (True, "every one of its 5 starts in the same condition at N=4,096"), (
        "thinned or untouched, a lattice that reads as itself is kept: the words for what was done judge nothing")
    assert C.alike(thinned, C.of_chains(CHANGER, 4096)) == (True, "every one of its 3 starts in the same condition at N=4,096"), (
        "only the starts read on both are compared")
    lost = C.of_chains(chains_of(empty=side(0.0, moved=()), given=side(7.03, moved=(2.0,) * 3),
                                 square=side(7.02, moved=(1.0,) * 3), triangular=side(7.0, moved=(1.0,) * 3),
                                 bcc=side(0.0, moved=())), 4096)
    assert C.alike(thinned, lost) == (False, "the triangular start is kept on one and dark on the other, and 1 more start")
    assert C.differing(thinned, lost) == [{"start": "triangular", "was": "kept", "now": "dark"},
                                          {"start": "bcc", "was": "kept", "now": "empty"}]
    assert C.alike(thinned, None)[0] is None and C.alike(thinned, dict(thinned, n=16384))[0] is None


def test_keepers_are_parked_whole_a_class_of_lines_is_searched_in_one_zone_and_the_changers_go_first_soundest_first():
    found = {"keep1": C.of_chains(KEEPER, 4096), "keep2": C.of_chains(KEEPER, 4096), "keep3": C.of_chains(KEEPER, 4096),
             "sound": C.of_chains(CHANGER, 4096), "apart": C.of_chains(WORN, 4096), "broken": C.of_chains(BROKEN, 4096),
             "ring1": C.of_chains(RINGS, 4096), "ring2": C.of_chains(RINGS, 4096), "ring3": C.of_chains(RINGS, 4096),
             "line": C.of_chains(TO_LINE, 4096), "grown": C.of_chains(GROWN, 4096), "dark": C.of_chains(NOTHING, 4096)}
    families = dict.fromkeys(found, "A") | {"keep3": "B", "ring2": "B", "ring3": "B"}
    best = {"ring1": 38, "ring2": 19, "ring3": 19, "sound": 27, "keep1": 27}
    got = C.consolidated(found, families, best)
    offered = [(z["number"], z["role"], z["laws"]) for z in got["zones"] if z["parked"] is None]
    assert offered == [(1, C.GROWS, ["grown"]), (2, C.CHANGES, ["sound"]), (3, C.CHANGES, ["apart"]),
                       (4, C.CHANGES, ["broken"]), (5, C.TO_LINE, ["line"]), (6, C.MAKES_LINE, ["ring2", "ring3"])], (
        "what reads above a line from empty first, then the changers from sound to breaking, then the lines")
    parked = {tuple(z["laws"]): z["parked"] for z in got["zones"] if z["parked"] is not None}
    assert parked == {("ring1",): "its class is searched as zone 6: one zone a class of lines",
                      ("keep1", "keep2"): C.PARKED_WHOLE[C.KEEPS], ("keep3",): C.PARKED_WHOLE[C.KEEPS],
                      ("dark",): C.PARKED_WHOLE[C.NO_START_READS]}
    assert got["offered"] == 6 and got["parked"] == {"zones": 4, "laws": 5, "classes": 2} and got["alone"] == 5
    assert [z["number"] for z in got["zones"]] == list(range(1, 11)) and got["laws"] == 12 and got["families"] == 2
    classes = {entry["name"]: entry for entry in got["classes"]}
    keeps = classes["keeps triangular and bcc"]
    assert (keeps["laws"], keeps["families"], keeps["offered"], keeps["of"], keeps["moves"]) == (3, 2, [], "keep1", 3)
    assert keeps["parked"] == C.PARKED_WHOLE[C.KEEPS] and len(keeps["zones"]) == 2
    rings = classes["makes a line from every start"]
    assert rings["offered"] == [6] and rings["parked"] is None and rings["of"] == "ring1" and len(rings["zones"]) == 2
    assert [entry["number"] for entry in got["classes"]] == list(range(1, 9))
    assert all(zone["class"] == classes[zone["name"]]["number"] for zone in got["zones"])
