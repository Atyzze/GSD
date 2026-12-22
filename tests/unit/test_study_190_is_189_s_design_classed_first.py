from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_190_is_189_s_design_on_new_seeds_with_its_budgets_and_no_law_of_known_answer_leading():
    from graph_scale_dynamics.operations import study_design as SD
    design, before = SD.design_for(ROOT, "190"), SD.design_for(ROOT, "189")
    assert design["campaigns"] == before["campaigns"] and design["starts"] == before["starts"]
    assert design["law_budget"] == before["law_budget"] and design["terms_left_out"] == before["terms_left_out"]
    used = {seed for study in SD.designed_studies(ROOT) if study != "190"
            for seed in SD.design_for(ROOT, study).get("search_seeds") or []}
    assert len(set(design["search_seeds"])) == 4 and not set(design["search_seeds"]) & used, "new laws"
    assert design["ladder"]["first_seed"] == 6, "no chain on a seed 188 or 189 read (3 to 5)"
    assert dict(map(tuple, design["ladder"]["budgets"])) == {64: 100 * 10 ** 9, 256: 180 * 10 ** 9,
                                                             1024: 900 * 10 ** 9, 4096: 1800 * 10 ** 9,
                                                             16384: 13 * 10 ** 12, 65536: 24 * 10 ** 12}
    assert design["focus_plan"]["search"]["known_first"] == [], "P1 leads no zone of 190"
