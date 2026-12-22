from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
from pathlib import Path

import pytest

from graph_scale_dynamics.research import gate_tree as T
from graph_scale_dynamics.scheduling import memory_hold
from graph_scale_dynamics.services.api import campaign_manager as CM

_ids = iter(range(10_000))


def row(at_n, action, rule):
    return {"decision_id": f"d{next(_ids):05d}", "at_n": at_n, "action": action, "rule": rule, "facts": {}}


DECISIONS = {"A": [row(256, "run_next", "base_block"), row(1024, "run_next", "base_block")],
             "B": [row(256, "stop", "empty")],
             "C": [row(256, "run_next", "base_block")]}
COLUMNS = ["law", "n", "start", "seed", "attempts", "simulation_seconds", "cpu_seconds", "peak_memory_bytes", "final_edges",
           "final_mean_degree", "ended", "window_fraction", "d_s_seconds", "d_V_seconds", "d_B_seconds",
           "d_w_seconds", "interrupted"]


def seed(law, n, s, wall=1.0, degree=3.0, start="empty"):
    return [law, n, start, s, 1, wall, wall, 1, 10, degree, None, 0.1, 0.1, 0.1, 0.1, 0.1, 0]


SEEDS = {"columns": COLUMNS, "laws": ["A", "B", "C"],
         "rows": [seed(0, 256, s) for s in range(3)] + [seed(1, 256, s) for s in range(3)]
         + [seed(2, 256, s) for s in range(3)] + [seed(0, 1024, s, degree=4.0) for s in range(3)]
         + [seed(2, 1024, 0, degree=5.0), seed(2, 1024, 1, wall=None)]}


def _run(seed_, start, giant, valid):
    return {"candidate_id": "A", "n": 256, "start": start, "seed": seed_, "created_utc": "1",
            "metrics": {"chain_probes": {start: {"d_s": {"valid": valid}}}, "census": {start: {"largest_component": {"size": giant}}}}}


def _stretched_tree(finished_at_65k: int) -> dict:
    return {"laws": 1000, "graphs": 3000, "gates": [],
            "rungs": [{"n": 256, "finished": 1000, "went_on": 1000, "graphs": 3000, "graphs_in_progress": 0},
                      {"n": 65536, "finished": finished_at_65k, "went_on": finished_at_65k // 2,
                       "stopped": {"no_finite_dimension": finished_at_65k - finished_at_65k // 2},
                       "graphs": 3 * finished_at_65k, "graphs_in_progress": 2}]}


def test_the_campaign_rows_carry_the_graphs_beside_the_laws():
    rows = CM._rung_rows({256: 10, 1024: 4}, {256: 9}, {256: 30, 1024: 11})
    assert [(r["n"], r["laws"], r["graphs"], r["measured"]) for r in rows] == [(256, 10, 30, 9), (1024, 4, 11, 0)]
    assert "graphs" in CM._LAWS_BY_RUNG and "result_artifact IS NOT NULL" in CM._LAWS_BY_RUNG


