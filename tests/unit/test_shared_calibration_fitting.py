import json
from pathlib import Path

import pytest
from graph_scale_dynamics.calibration import deviation, fitting
from graph_scale_dynamics.services import calibration_core

CASES = json.loads((Path(__file__).resolve().parents[1] / 'fixtures' / 'finite_size_reporting_970.json').read_text())['cases']


def test_reporting_and_calibration_service_use_the_same_fitting_functions():
    assert deviation.finite_size_fit is calibration_core.finite_size_fit is fitting.finite_size_fit
    assert deviation.ladder_trend is calibration_core._ladder_trend is fitting.ladder_trend


@pytest.mark.parametrize('case', CASES, ids=[case['name'] for case in CASES])
def test_shared_fitting_preserves_build_970_outputs(case):
    assert fitting.finite_size_fit(case['rows'], 'd_s') == case['fit']
    assert fitting.ladder_trend(case['rows'], 'd_s') == case['trend']
