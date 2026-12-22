from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from graph_scale_dynamics.measurements import certificate
from graph_scale_dynamics.research import certificate_known_answers as C
from graph_scale_dynamics.research import look_alikes

ROOT = Path(__file__).resolve().parents[2]
STEEPEST = "to_the_steepest_radius"
ITS_STREAM = "analysis-4.0.0"
LATTICES = {"cubic_torus": lambda n: look_alikes.torus(n, 3), "tesseract_torus": lambda n: look_alikes.torus(n, 4)}


def test_the_certificate_counts_the_smaller_of_the_windowed_and_the_batch_means_count():
    rng = np.random.default_rng(754)
    for phi in (0.0, 0.6, 0.95):
        series = C.ar1(phi, 240, 1, rng)[0]
        counted = certificate.equilibration_certificate(C.envelope_of(series))
        assert counted["effective_samples"] == pytest.approx(C.counts(series, [8])[C.name_of(8)])
        assert counted["effective_samples"] == min(counted["effective_samples_counted"]["windowed"],
                                                   counted["effective_samples_counted"]["batch_means"])
        assert C.window_count(series) == counted["effective_samples_counted"]["windowed"]
        late = series[int(len(series) * 0.4):]
        assert certificate.batch_means_samples(late) == pytest.approx(C.batch_means_count(series, 8))
    still = certificate.equilibration_certificate(C.envelope_of(np.ones(240)))
    assert certificate.batch_means_samples(np.ones(144)) is None and still["effective_samples"] is None
