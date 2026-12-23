from __future__ import annotations

import re
from pathlib import Path

from graph_scale_dynamics.observability import law_score as L
from graph_scale_dynamics.services.api import landscape_worker as W

ROOT = Path(__file__).resolve().parents[2]


def _point(settled: int, *, einstein: int = 0, kind: str = "empty") -> dict:
    items = dict({probe: 2 if i < settled else 1 for i, probe in enumerate(L.PROBES)}, **{L.EINSTEIN: einstein})
    point = {"law_score": {"score": 10, "parts": {kind: {"value": 8, "to_n": 16384, "items": items}}}}
    W.score_bands(point)
    return point


def test_a_law_s_band_is_how_many_probes_settled_under_the_score_and_the_fifth_asks_the_einstein_relation():
    assert [_point(n)["landscape_band"] for n in range(5)] == [
        W.BAND_FLOWING, W.BAND_CONTRACTING, W.BAND_TIER2, W.BAND_TIER3, W.BAND_TIER4]
    assert _point(4, einstein=2)["landscape_band"] == W.BAND_EINSTEIN and _point(3, einstein=2)["landscape_band"] == W.BAND_TIER3
    assert _point(2)["settled_probes"] == list(L.PROBES[:2])


def test_a_lattice_start_bands_a_law_only_where_it_is_asked_for():
    point = _point(4, kind="cubic")
    assert (point["landscape_band"], point["settled_probes"]) == (W.BAND_FLOWING, [])
    assert point["landscape_band_with_lattices"] == W.BAND_TIER4


def test_a_law_the_score_board_has_not_reached_reads_as_not_settled():
    for held in (None, L.zero(4096)):
        point = {"law_score": held}
        W.score_bands(point)
        assert (point["landscape_band"], point["settled_probes"]) == (W.BAND_FLOWING, [])


def test_the_band_names_are_distinct_and_ordered_deepest_first():
    assert len(set(W.LANDSCAPE_BANDS)) == len(W.LANDSCAPE_BANDS)
    assert W.LANDSCAPE_BANDS[:3] == (W.BAND_EINSTEIN, W.BAND_TIER4, W.BAND_TIER3), "the 5th band is the deepest (783)"
    assert W.LANDSCAPE_BANDS[-1] == W.BAND_FLOWING and set(W.LANDSCAPE_BANDS[:-1]) == W.SETTLED_BANDS


def test_what_a_law_is_named_after_goes_to_the_hover_that_reads_it():
    phenotype = {"contract": W.BASE_BLOCK_CONTRACT, "base_sizes": [64, 256, 1024, 4096], "per_n": {}, "extension_sizes": [16384, 65536]}
    found = W.named({"rungs": []}, reference=None, phenotype=phenotype)
    assert found == {"control_family": None, "plateau_break": None, "top_rung": 65536}
    page = (ROOT / "graph_scale_dynamics" / "resources" / "ui" / "app.js").read_text(encoding="utf-8")
    assert all(re.search(rf"\.{field}\b", page) for field in found), "a field no page reads is not sent"
    assert not re.search(r"\bstability_", page), "the page reads nothing of the score that left"
