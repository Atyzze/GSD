from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from graph_scale_dynamics.research import degree_prediction_extended as X
from graph_scale_dynamics.research.degree_prediction import predicted_mean_degree

ROOT = Path(__file__).resolve().parents[2]
CRITERION = ROOT / "graph_scale_dynamics" / "resources" / "readings" / "predictor_l2_criterion.json"


PARSED_AT_709 = {
    "graph_scale_dynamics/research/degree_prediction_extended.py": "71b223482ae95af446c8615b1dcc5f6ff7b6cd70f16403d2f0821be1b438e7fd",
    "graph_scale_dynamics/research/degree_prediction.py": "4b8128ec71db960eaed302fb8a545d37b0803fe75d00b0d41bb89ba9f71819fa",
}


def test_the_predictor_is_the_one_the_criterion_hashed():
    from graph_scale_dynamics.measurements.parsed_code import normalized_digest
    criterion = json.loads(CRITERION.read_bytes())
    assert set(criterion["sources"]) == set(PARSED_AT_709)
    for relative, digest in PARSED_AT_709.items():
        assert normalized_digest(ROOT / relative) == digest, \
            f"{relative} changed after the predictor was committed: that is a new predictor"


def _law(terms, *, zero_t=False, beta=1.0):
    return {"terms": [{"op": op, "params": ({"k": k} if k is not None else {}),
                       "coeff": {"c0": c, "scale": "one"}} for op, k, c in terms],
            "dynamics": {"beta": beta, "zero_temperature": zero_t}}


