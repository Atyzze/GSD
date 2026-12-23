from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.observability import catalogue as K

ROOT = Path(__file__).resolve().parents[2]
CRITERION = ROOT / "graph_scale_dynamics" / "resources" / "readings" / "still_lattice_criterion_1.json"


def _chain(d=None, degree=None, moved=None, full=False, giant=1.0, reach=None):
    return {"d": d, "mean_degree": degree, "moved": moved, "full": full, "giant": giant, "reach": reach}


def test_a_law_is_placed_by_the_first_kind_that_applies():
    empty = _chain(degree=0.0)
    full = _chain(degree=32.0, full=True)
    assert K.kind({"bcc": _chain(3.45, 27.1, 2.0), "fcc": _chain(3.46, 27.0, 2.1), "empty": empty}) == "made"
    assert K.kind({"empty": _chain(1.0, 2.0, 5.0), "given": _chain(1.02, 2.0, 6.0), "bcc": full}) == "ring"
    assert K.kind({"empty": empty, "given": _chain(degree=0.01), "bcc": _chain(degree=0.0)}) == "empty"
    assert K.kind({"empty": empty, "given": full, "bcc": full, "cubic": full}) == "full"
    assert K.kind({"empty": empty, "given": full, "bcc": _chain(3.0, 8.01, 0.001), "cubic": full}) == "still"
    assert K.kind({"empty": empty, "given": full, "bcc": _chain(3.0, 8.0, 0.0), "cubic": full}) == "frozen"
    assert K.kind({"bcc": _chain(3.0, 8.0, 0.0), "cubic": _chain(3.0, 6.0, 0.002)}) == "still"
    assert K.kind({"empty": _chain(1.0, 2.0, 5.0), "bcc": full}, twin_points=3) == "grown"
    assert K.kind({"empty": _chain(1.0, 2.0, 5.0), "bcc": full}, twin_points=2) == "apart"
    assert K.kind({"bcc": _chain(2.6, 8.0, 3.0), "cubic": _chain(2.0, 6.0, 2.0), "empty": empty}) == "rewired"
    assert K.kind({"bcc": _chain(3.5, 12.0, 4.0), "empty": empty}) == "moved"
    assert K.kind({"given": _chain(degree=1.5, giant=0.1), "empty": _chain(degree=1.2, giant=0.2)}) == "broken"
    assert K.kind({"given": _chain(2.0, 3.0, giant=0.9), "empty": _chain(1.0, 1.5, giant=0.9)}) == "apart"
    assert K.kind({}) == "unread" and K.kind({"bcc": _chain()}) == "unread"
    assert K.kind({"empty": _chain(degree=0.5), "given": _chain(degree=0.7)}) == "unread"


def test_a_lattice_is_still_only_at_its_own_degree_below_the_share_of_moves_and_never_full():
    assert K.still("bcc", _chain(3.0, 8.0, 0.05))
    assert not K.still("bcc", _chain(3.0, 8.0, 0.06))
    assert not K.still("bcc", _chain(3.0, 8.5, 0.0))
    assert not K.still("bcc", _chain(3.0, 8.0, 0.0, full=True))
    assert not K.still("given", _chain(3.0, 8.0, 0.0))
    assert not K.still("bcc", _chain(3.0, 8.0, None))
    assert K.frozen("bcc", _chain(3.0, 8.0, 0.0)) and not K.frozen("bcc", _chain(3.0, 8.0, 0.001))


def test_the_criterion_was_committed_on_the_catalogue_s_numbers():
    criterion = json.loads(CRITERION.read_text(encoding="utf-8"))
    rule = K.rule()
    assert {k: criterion["rule"][k] for k in ("still_at_most", "degree_within", "full_share")} == {
        k: rule[k] for k in ("still_at_most", "degree_within", "full_share")}
    assert set(criterion["predictions"]) == {"S1", "S2", "S3"}
    assert criterion["committed_utc"].startswith("2026-11-24")


SMALL_WORLD_CRITERION = ROOT / "graph_scale_dynamics" / "resources" / "readings" / "small_world_criterion_1.json"


def test_a_small_world_is_where_starts_agree_on_a_random_graph_s_reach_and_a_d_that_rises():
    import math
    expected = math.log(4096 / 2) / math.log(26) + 0.63
    assert abs(K.random_reach(4096, 26.0) - expected) < 1e-12 and K.random_reach(4096, 1.9) is None
    h31_before = {"bcc": _chain(3.48, 27.1, 2.0, reach=4.58), "fcc": _chain(3.48, 27.0, 2.0, reach=4.56)}
    h31 = {"bcc": _chain(4.02, 26.0, 2.0, reach=5.98), "fcc": _chain(4.01, 25.9, 2.0, reach=5.97),
           "empty": _chain(degree=0.0)}
    assert K.small_world(h31["bcc"], h31_before["bcc"], 16384)
    assert K.kind(h31, before=h31_before, n=16384) == "small_world"
    assert K.kind(h31) == "made", "without the size before it a law is not judged a small world"
    assert K.kind(h31, before=h31_before, n=1024) == "made", "nothing is called a small world below 4,096"
    steady = {name: dict(chain, d=3.5) for name, chain in h31.items() if name != "empty"}
    assert K.kind(steady, before=h31_before, n=16384) == "made", "a d that does not rise is a space"
    far = {name: dict(chain, reach=chain["reach"] * 2) for name, chain in h31.items() if name != "empty"}
    assert K.kind(far, before=h31_before, n=16384) == "made", "a reach past twice the random graph's is no small world"
    half = dict(h31_before, fcc=_chain(None, 27.0, 2.0))
    assert K.kind(h31, before=half, n=16384) == "small_world", "an agreeing chain not read before is not judged"
    assert not K.small_world(h31["bcc"], None, 16384)


def test_the_small_world_criterion_was_committed_on_the_catalogue_s_numbers_before_any_bundle_after_the_baseline():
    criterion = json.loads(SMALL_WORLD_CRITERION.read_text(encoding="utf-8"))
    rule = K.rule()["small_world"]
    assert {k: criterion["rule"][k] for k in rule if k != "words"} == {k: v for k, v in rule.items() if k != "words"}
    assert set(criterion["predictions"]) == {"W1", "W2", "W3"}
    assert criterion["committed_utc"] > "2026-11-24T14:22:52Z"
