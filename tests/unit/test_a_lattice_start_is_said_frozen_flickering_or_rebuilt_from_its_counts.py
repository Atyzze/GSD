from __future__ import annotations

import pytest

from tools import start_brackets as S

LAW = "a" * 64
SQUARE = 8192


def _row(*, first=SQUARE, end=None, kept=None, adds=0, deletes=0, swaps=0, seed=0, chain="square", n=4096, law=LAW, moves=1000,
         late_lost=0, piece=None, course=None, **more) -> dict:
    end = first + adds - deletes if end is None else end
    kept = first if kept is None else kept
    return dict({"candidate_id": law, "n": n, "seed": seed, "chain": chain, "ran": True, "moves": moves,
                 "accepted_moves": adds + deletes + swaps, "accepted_by_kind": {"add": adds, "delete": deletes, "swap": swaps},
                 "final_edges": end, "start_counts": {"edges": first, "end_edges": end, "kept": kept, "late_lost": late_lost,
                                                      "late_back": 0, "points": 2, "least": kept, "least_sweeps": 60},
                 "largest_piece": piece or {"share": 1.0, "cycle_rank": end - n + 1, "leaves": 0, "max_degree": 4, "degrees": [0, 0, 0, 0, n]},
                 "course": course}, **more)


def _seed(**given) -> dict:
    return S.seed_of(_row(**given))


def test_a_seed_no_move_touched_is_frozen():
    found = _seed()
    assert (found["bracket"], found["kind"], found["lost"], found["new"], found["marks"]) == (S.FROZEN, None, 0, 0, [])


def test_a_seed_that_moved_under_two_in_a_hundred_on_both_counts_is_flickering():
    found = _seed(swaps=5, kept=SQUARE - 10)
    assert (found["bracket"], found["kind"]) == (S.FLICKERING, None)
    assert float(found["lost"]) == pytest.approx(10 / SQUARE) and float(found["new"]) == pytest.approx(10 / SQUARE)


def test_a_rebuilt_seed_is_said_with_its_kind():
    thinned = _seed(deletes=1000, kept=SQUARE - 1000)
    thickened = _seed(adds=1000)
    rewired = _seed(swaps=500, kept=SQUARE - 1000)
    assert [(one["bracket"], one["kind"]) for one in (thinned, thickened, rewired)] == [
        (S.REBUILT, S.THINNED), (S.REBUILT, S.THICKENED), (S.REBUILT, S.REWIRED)]
    assert float(thinned["new"]) == 0 and float(thickened["lost"]) == 0
    assert float(thickened["new"]) == pytest.approx(1000 / (SQUARE + 1000)), "new edges are a share of the end graph's, not of the start's"


def test_the_barrier_is_two_in_a_hundred_and_a_share_at_it_is_over():
    at = _seed(first=5000, deletes=100, kept=4900)
    under = _seed(first=5000, deletes=99, kept=4901)
    assert (at["bracket"], at["kind"], under["bracket"]) == (S.REBUILT, S.THINNED, S.FLICKERING)


def test_a_seed_that_moved_and_ended_on_its_start_is_flickering_and_marked_an_exact_return():
    found = _seed(adds=5, deletes=5)
    assert found["bracket"] == S.FLICKERING and found["marks"] == [S.RETURNED]


def test_a_start_edge_lost_in_the_late_window_is_said_beside_the_word():
    assert _seed(swaps=5, kept=SQUARE - 10, late_lost=3)["marks"] == [S.STILL]


def test_a_seed_without_its_counts_or_breaking_an_identity_gets_no_bracket():
    bare = dict(_row(), start_counts=None)
    assert S.seed_of(bare) == {"bracket": None, "why": S.NO_COUNTS}
    assert S.seed_of(_row(kept=SQUARE - 7)) == {"bracket": None, "why": S.BROKEN}, "edges lost where no move was accepted"
    assert S.seed_of(_row(deletes=10, kept=SQUARE - 30)) == {"bracket": None, "why": S.BROKEN}, "more lost than its deletes allow"


def test_a_start_is_frozen_only_where_no_seed_moved_and_rebuilt_where_any_seed_is():
    frozen, flicker = _seed(), _seed(swaps=5, kept=SQUARE - 10)
    thinned, thickened = _seed(deletes=1000, kept=SQUARE - 1000), _seed(adds=1000)
    assert S.start_of([frozen, frozen, frozen])["bracket"] == S.FROZEN
    mixed = S.start_of([frozen, flicker, frozen])
    assert (mixed["bracket"], mixed["marks"]) == (S.FLICKERING, [S.MIXED])
    assert (S.start_of([flicker, thinned, flicker])["bracket"], S.start_of([flicker, thinned, flicker])["kind"]) == (S.REBUILT, S.THINNED)
    both = S.start_of([thinned, thickened, frozen])
    assert (both["bracket"], both["kind"], both["marks"]) == (S.REBUILT, S.REWIRED, [S.MIXED]), "lost on one seed and new on another"
    assert both["lost"] == [0.0, pytest.approx(1000 / SQUARE)] and both["seeds"] == 3


def test_a_start_with_a_seed_that_has_no_bracket_has_none():
    found = S.start_of([_seed(), {"bracket": None, "why": S.NO_COUNTS}, _seed()])
    assert found["bracket"] is None and found["why"] == [S.NO_COUNTS]
    assert S.start_of([])["bracket"] is None


def test_a_seed_run_at_two_lengths_is_read_on_its_longer_run():
    short = _row(moves=1000)
    long = _row(moves=4000, deletes=1000, kept=SQUARE - 1000)
    kept = S.longer_runs([short, long, _row(seed=1)])
    assert kept[(LAW, 4096, "square", 0)] is long and len(kept) == 2
    assert S.longer_runs([dict(_row(), ran=False)]) == {} and S.longer_runs([_row(n=262144)]) == {}


def _words(word: str = "kept", n: int = 4096, **more) -> dict:
    return {LAW: {n: dict({"square": word}, **more)}}


def test_every_lattice_start_gets_its_bracket_whatever_its_word_and_the_twins_get_none():
    chains = [_row(seed=seed) for seed in range(3)]
    chains += [_row(seed=seed, chain="fcc", first=24576, deletes=3000, kept=21576) for seed in range(3)]
    chains += [_row(seed=seed, chain="given", first=12000, swaps=6000, kept=300) for seed in range(3)]
    chains += [_row(seed=seed, chain="empty", first=0, adds=40, kept=0) for seed in range(3)]
    found = S.reading(chains, _words(fcc="another", given="dark", empty="a line"), {}, name="made")
    at = found["sizes"][4096]
    assert at["said"] and at["starts"] == 2
    assert at["brackets"] == {S.FROZEN: 1, "rebuilt, thinned": 1}
    assert at["by_word"] == {"kept": {S.FROZEN: 1}, "another": {"rebuilt, thinned": 1}}
    assert [(one["start"], one["bracket"]) for one in found["starts"]] == [("fcc", S.REBUILT), ("square", S.FROZEN)]
    given = found["given"][4096]
    assert given["chains"] == 3 and given["lost"] == [0.975, 0.975, 0.975], "the random start's lost share, and no word for it"


def test_a_kept_start_between_one_and_four_in_a_hundred_closes_its_size_and_is_named():
    inside = [_row(seed=seed, deletes=246, kept=SQUARE - 246) for seed in range(3)]
    other = [_row(seed=seed, chain="fcc", first=24576, deletes=3000, kept=21576) for seed in range(3)]
    at = S.reading(inside + other, _words(fcc="kept"), {}, name="made")["sizes"][4096]
    assert not at["said"] and at["brackets"] == {} and at["closing"] == [f"{LAW[:12]} square"]
    assert at["read"] == {"rebuilt, thinned": 2}, "what would have been said is still counted, and is not the reading"
    open_ = S.reading(inside + other, _words("another", fcc="kept"), {}, name="made")["sizes"][4096]
    assert open_["said"] and open_["band"] == [f"{LAW[:12]} square"] and open_["closing"] == [], (
        "a start of another word in the band is named and does not close the size")
    assert open_["brackets"] == {"rebuilt, thinned": 2}


def test_a_start_at_exactly_one_or_four_in_a_hundred_is_in_the_band():
    assert _seed(first=5000, deletes=50, kept=4950)["in_band"] and _seed(first=5000, deletes=200, kept=4800)["in_band"]
    assert not _seed(first=5000, deletes=49, kept=4951)["in_band"] and not _seed(first=5000, deletes=201, kept=4799)["in_band"]
    assert not _seed()["in_band"]


def test_a_bundle_of_before_the_counts_is_refused_and_not_read_from_moves_or_degrees():
    old = [dict(_row(seed=seed), start_counts=None, accepted_by_kind=None, largest_piece=None) for seed in range(3)]
    with pytest.raises(ValueError, match="carries its start counts"):
        S.reading(old, _words(), {}, name="study_194")


def test_the_brackets_are_counted_by_temperature_too():
    zero, finite = "b" * 64, "c" * 64
    specs = {zero: {"dynamics": {"zero_temperature": True}}, finite: {"dynamics": {"beta": 1.0}}}
    chains = [_row(law=zero, seed=seed) for seed in range(3)] + [_row(law=finite, seed=seed, swaps=5, kept=SQUARE - 10) for seed in range(3)]
    at = S.reading(chains, {}, specs, name="made")["sizes"][4096]
    assert at["by_regime"] == {"zero temperature": {S.FROZEN: 1}, "finite temperature": {S.FLICKERING: 1}}
    late = [_row(law=finite, seed=seed, swaps=5, kept=SQUARE - 10, late_lost=2) for seed in range(3)]
    marked = S.reading(late, {}, specs, name="made")["sizes"][4096]
    assert marked["marks_by_regime"] == {"finite temperature": {S.STILL: 1}} and marked["marked"] == {S.STILL: [f"{finite[:12]} square"]}
    assert at["named"][S.FLICKERING] == [f"{finite[:12]} square"]


def _point(sweeps: int, kept: int, edges: int = SQUARE) -> dict:
    return {"sweeps": sweeps, "edges": edges, "kept": kept, "accepted": sweeps}


def test_every_crossing_of_the_barrier_along_a_run_is_named():
    course = [_point(30, SQUARE), _point(60, SQUARE - 400), _point(120, SQUARE - 20), _point(240, SQUARE - 20)]
    back = _row(swaps=10, kept=SQUARE - 20, course=course)
    stays = _row(seed=1, deletes=1000, kept=SQUARE - 1000, course=[_point(30, SQUARE - 10), _point(60, SQUARE - 1000, SQUARE - 1000)])
    found = S.crossings([back, stays, _row(seed=2)], {LAW: {"dynamics": {"zero_temperature": True}}})
    assert found["chains"] == 2 and found["over"] == 2 and found["back"] == 1
    assert found["by_regime"] == {"zero temperature": {"chains": 2, "over": 2, "back": 1}}
    assert found["named"] == [{"law": LAW, "n": 4096, "seed": 0, "start": "square", "crossed": [[60, "over"], [120, "under"]]},
                              {"law": LAW, "n": 4096, "seed": 1, "start": "square", "crossed": [[60, "over"]]}]


def test_the_largest_piece_is_a_path_a_ring_a_branched_tree_or_neither():
    piece = lambda rank, leaves, most, share=1.0: {"cycle_rank": rank, "leaves": leaves, "max_degree": most, "share": share}
    assert [S.shape_of(piece(*given)) for given in ((0, 2, 2), (0, 2, 1), (1, 0, 2), (0, 5, 3), (0, 0, 0), (3, 0, 4), (1, 2, 3))] == [
        S.PATH, S.PATH, S.RING, S.TREE, S.NODE, S.OTHER, S.OTHER]
    assert S.shape_of(None) is None
    assert (S.where_of(piece(0, 2, 2, 0.49)), S.where_of(piece(0, 2, 2, 0.5))) == (S.ON_PIECES, S.ON_A_GIANT)


def test_a_line_and_a_dark_start_are_said_on_pieces_or_on_a_giant_seed_by_seed():
    path = {"share": 1.0, "cycle_rank": 0, "leaves": 2, "max_degree": 2}
    dust = {"share": 0.02, "cycle_rank": 0, "leaves": 2, "max_degree": 2}
    chains = [_row(seed=seed, chain="empty", first=0, adds=4095, kept=0, piece=path) for seed in range(2)]
    chains += [_row(seed=2, chain="empty", first=0, adds=3000, kept=0, piece=dust)]
    chains += [_row(seed=seed, chain="given", first=12000, swaps=6000, kept=300, piece=dust) for seed in range(3)]
    found = S.pieces(chains, _words("kept", empty="a line", given="dark"))[4096]
    assert found["a line"] == {"starts": 1, "seeds": {S.ON_A_GIANT: 2, S.ON_PIECES: 1}, "on a giant on every seed": 0,
                               "on pieces on every seed": 0, "shapes": {S.PATH: 2}}
    assert found["dark"]["seeds"] == {S.ON_PIECES: 3} and found["dark"]["on pieces on every seed"] == 1
    assert "kept" not in found


def test_the_reading_is_said_in_plain_lines():
    chains = [_row(seed=seed) for seed in range(3)] + [_row(seed=seed, chain="fcc", first=24576, deletes=3000, kept=21576) for seed in range(3)]
    said = "\n".join(S.lines(S.whole(chains, _words(fcc="another"), {}, name="made")))
    assert "N=4,096: 2 lattice starts with a bracket: frozen 1, rebuilt, thinned 1" in said
    assert "no kept lattice start between 1% and 4%" in said
