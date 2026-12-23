from __future__ import annotations

from graph_scale_dynamics.reporting import study_bundle as B


def test_the_study_is_the_one_its_first_start_recorded_not_the_folder_s_name(tmp_path):
    from graph_scale_dynamics.operations import study_record as R
    base = tmp_path / "251" / "main" / "var" / "reports"
    assert B.study_id(base) == "default"
    R.write(base.parent, study="256", kind=R.DESIGNED, chosen_by=R.BY_FLAG, log=lambda *_: None)
    assert B.study_id(base) == "256"
