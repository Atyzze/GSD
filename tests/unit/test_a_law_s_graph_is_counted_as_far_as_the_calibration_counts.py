from __future__ import annotations

import json
import re
from pathlib import Path

from graph_scale_dynamics.measurements import structure_census
from graph_scale_dynamics.operations import law_place
from graph_scale_dynamics.scaleflow import one_shot

ROOT = Path(__file__).resolve().parents[2]
LAW = json.loads((ROOT / "graph_scale_dynamics/resources/configs/candidate_sparse_anchor.json").read_text())


def test_a_law_s_readings_count_triangles_cliques_and_squares_as_far_as_the_calibration_does():
    from graph_scale_dynamics.calibration import structure
    assert one_shot.COUNTED_TO == structure.CLIQUE_MAX_N == structure.SQUARE_MAX_N == 1_048_576
    assert structure_census.CLIQUE_MAX_N == structure_census.SQUARE_MAX_N == 262_144, (
        "the census module's own default stays as it is: the module is in the starts' fingerprint, so in the dex's "
        "science, and the reading path asks for its ceiling instead")


def test_every_chain_s_census_is_asked_to_count_to_the_ceiling(monkeypatch):
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from tests.support import designs
    design = designs.of_four_starts()
    spec = SD.campaign_spec(design, control.shipped_spec(), design["campaigns"][0], 0)
    policy = dict(one_shot_policy(spec, 64, fingerprint(LAW), LAW), max_sweeps_multiplier=2)
    envelope = one_shot.run_one_shot(LAW, 64, 0, one_shot=policy, record_points=40)
    asked: list[dict] = []
    real = structure_census.census

    def counting(n, edges, **limits):
        asked.append(limits)
        return real(n, edges, **limits)

    monkeypatch.setattr(structure_census, "census", counting)
    metrics, _ = one_shot.analyze_one_shot_envelope(envelope, seed=0)
    assert len(asked) == len(metrics["census"]) >= 2
    assert all(limits == {"clique_max_n": one_shot.COUNTED_TO, "square_max_n": one_shot.COUNTED_TO} for limits in asked)
    assert all(census["cliques"]["triangles"] is not None for census in metrics["census"].values())


def test_the_law_page_says_the_ceilings_the_reading_path_counts_to_and_draws_with_the_same_before_its_reading():
    limits = law_place.census_limits()
    assert limits == {"counts_to": one_shot.COUNTED_TO, "gap_to": structure_census.GAP_MAX_N,
                      "square_work_budget": structure_census.SQUARE_WORK_BUDGET}
    page = (ROOT / "graph_scale_dynamics/resources/ui/candidate.html").read_text(encoding="utf-8")
    found = re.search(r"let CENSUS_LIMITS=\{counts_to:(\d+),gap_to:(\d+)\};", page)
    assert found and (int(found.group(1)), int(found.group(2))) == (limits["counts_to"], limits["gap_to"])
    assert "262144" not in page, "no ceiling of the census is written into the page by hand"
