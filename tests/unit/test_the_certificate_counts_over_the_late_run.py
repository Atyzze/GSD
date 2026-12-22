from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.measurements import certificate
from graph_scale_dynamics.scaleflow import certified

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_the_window_is_named_and_the_rule_is_the_third():
    assert certified.CONTRACT == "gsd-certified-4" and certificate.EVERY_CHAIN_CERTIFICATE == "every-chain-certificate-4"
    assert certificate.WINDOWS == ("last_chunk", "late_run")
    try:
        certificate.own_count({"n": 4}, "empty", "the_middle")
    except ValueError as exc:
        assert "late_run" in str(exc)
