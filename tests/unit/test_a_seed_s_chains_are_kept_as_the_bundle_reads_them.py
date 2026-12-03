from __future__ import annotations

from graph_scale_dynamics.artifact_store.retention import chain_summaries, compact_payload
from graph_scale_dynamics.reporting import study_tables as T


def _envelope() -> dict:
    return {"schema": "s", "n": 64, "seed": 2, "execution_spec_hash": "e" * 16,
            "chains": [{"start": "empty", "init": "empty", "accepted_moves": 40, "seconds": 0.25,
                        "termination": {"reason": "budget"}, "ended": True,
                        "final": {"edge_count": 70, "peak_edge_count": 71, "max_degree": 6, "mean_degree": 2.19,
                                  "energy": -3.0, "ledgers": {"edge_count": 70}},
                        "accounting": {"parts": {"moves": 6400, "evaluations": 9}, "counts": {"add": 3}}},
                       {"start": "cubic", "init": "given", "skipped": True}]}


def test_a_seed_s_chains_keep_what_the_bundle_reads_of_them_and_nothing_heavy():
    compact = compact_payload(_envelope(), {"empty": {"2": 64}})
    kept = chain_summaries(compact)
    assert [chain["start"] for chain in kept] == ["empty", "cubic"]
    empty, cubic = kept
    assert empty["termination"] == "budget" and empty["ended"] is True and cubic["skipped"] is True
    assert empty["final"] == {"edge_count": 70, "peak_edge_count": 71, "max_degree": 6, "mean_degree": 2.19,
                              "energy": -3.0}
    assert "ledgers" not in empty["final"] and "degree_histogram" not in empty
    work = T.chain_work(compact["chains"][0], {"moves": 1, "evaluations": 0, "changes": 0, "lists": 0, "entries": 0, "tests": 0})
    assert (work["moves"], work["accepted_moves"]) == (empty["parts"]["moves"], empty["accepted_moves"])
