from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.reporting import study_reading as R
from graph_scale_dynamics.scaleflow.probes import Bucket

ROOT = Path(__file__).resolve().parents[2]
T0_16 = {"zero_temperature": True, "dense_cap": 16.0, "label": "zero temperature, mean degree to 16"}
FINITE_32 = {"zero_temperature": False, "dense_cap": 32.0, "label": "finite temperature, mean degree to 32"}
POLICY = {"base_sizes": [64, 256, 1024, 4096], "deep_sizes": [16384, 65536, 262144, 1048576, 4194304],
          "deep_lane_widths": [[1048576, 4], [4194304, 1]], "plateau_from_n": 262144}


def _decision(law, at, rule, action="stop", next_n=None, when="2026-09-27T01:00:00Z", did=None):
    return {"candidate_id": law, "at_n": at, "rule": rule, "action": action, "next_n": next_n,
            "created_utc": when, "decision_id": did or f"{when}-{law}-{rule}"}


def _gate(name, withheld, through, *, salted=True, rung=256, later=None, settled=None, unsalted=None):
    return {"gate": name, "stage": "final verdict", "salted": salted, "withheld": withheld, "let_through": through,
            "by_rung": {str(rung): {"withheld": withheld, "let_through": through}},
            "let_through_later": later or {}, "settled_later_share": settled,
            "unsalted_settled_later_share_at_the_same_rungs": unsalted}


def _trajectory(law, top_bucket):
    return {"candidate_id": law, "sizes": [64, 256, 1024, 4096],
            "probe_buckets": {"d_s": [None, None, None, top_bucket]}}


def test_every_refusal_bucket_is_about_one_thing():
    refusals = {b.value for b in Bucket if b.value.startswith("REFUSED_")}
    groups = (R.GEOMETRY, R.LIMITS, R.SAMPLING)
    assert set().union(*groups) == refusals, "a refusal bucket no group names reads as 'other refusal'"
    assert sum(len(g) for g in groups) == len(refusals), "and none is in two groups"
    assert R.kind_of(None) == "read" and R.kind_of("CONVERGED") == "read"


def _tool():
    spec = importlib.util.spec_from_file_location("tool_read_bundle", ROOT / "tools" / "read_bundle.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


