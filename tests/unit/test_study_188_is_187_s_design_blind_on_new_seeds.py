from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_study_188_is_187_s_design_on_four_new_search_seeds_with_no_dex_at_its_start():
    design, base = SD.design_for(ROOT, "188"), SD.design_for(ROOT, "187")
    for other in SD.designed_studies(ROOT):
        if other != "188":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    assert len(set(design["search_seeds"])) == 4 and all(0 < seed < 2 ** 63 for seed in design["search_seeds"])
    for same in ("campaigns", "engine", "starts", "groups", "law_budget", "axes", "limits", "focus_plan",
                 "terms_left_out", "ladder", "focus", "finds", "starts_reading"):
        assert design[same] == base[same], same
    assert {key: value for key, value in design["dex"].items() if key != "label"} == (
        {key: value for key, value in base["dex"].items() if key != "label"}), "the dex's campaign waits for an import"
    assert [entry["kind"] for entry in design["campaigns"]] == ["blind"] * 4


def _census(regime: str, shares: dict[int, float]) -> dict:
    return {"by_regime_and_n": [{"regime": regime, "n": n, "sizes": 100, "certified": share}
                                for n, share in shares.items()]}
