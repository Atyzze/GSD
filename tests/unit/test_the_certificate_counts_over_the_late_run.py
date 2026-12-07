from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.measurements import certificate
from graph_scale_dynamics.research import certificate_audit as A
from graph_scale_dynamics.research import certificate_judged as J
from graph_scale_dynamics.scaleflow import certified, engine_door

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_a_law_whose_answer_is_known_is_certified_where_it_reached_it():
    n, k = 256, 4.0
    law = A.er_law(A.er_c0(n, k))
    known = A.er_known(n, A.er_c0(n, k))
    assert abs(known["mean_degree"] - k) < 1e-9
    spec = A.spec_187()
    late = A.run_once(law, n, 0, 64, spec, engine_door.simulate_of("rust"), window=A.LATE_RUN)
    last = A.run_once(law, n, 0, 64, spec, engine_door.simulate_of("rust"), window=A.LAST_CHUNK)
    for run in (late, last):
        assert all(abs(end["mean_degree"] - known["mean_degree"]) <= 4 * known["sd"] for end in run["ends"].values()), (
            "every chain of either run reached G(n, p)")
    assert late["reason"] == "completed", "counted over the late run, a law at its known answer is certified"
    assert last["reason"] == "ceiling" and "EFFECTIVE_SAMPLES_BELOW_TARGET" in dict(last["checks"][-1]["codes"]), (
        "counted over the last chunk alone, the same law was refused for too few samples: the fault of 990's rule")


def test_the_window_is_named_and_the_rule_is_the_second():
    assert certified.CONTRACT == "gsd-certified-2" and certificate.EVERY_CHAIN_CERTIFICATE == "every-chain-certificate-3"
    assert certificate.WINDOWS == ("last_chunk", "late_run")
    try:
        certificate.own_count({"n": 4}, "empty", "the_middle")
    except ValueError as exc:
        assert "late_run" in str(exc)


def test_the_audit_reads_as_it_was_judged():
    criterion = json.loads((READINGS / A.CRITERION).read_text(encoding="utf-8"))
    assert criterion["committed_utc"] == "2026-12-07T00:05:00Z"
    judged = J.judged(json.loads((READINGS / A.RUNS).read_text(encoding="utf-8")))
    before, after = judged["windows"]["last_chunk"], judged["windows"]["late_run"]
    assert (before["K"]["certified"], before["K"]["runs"], before["K"]["verdict"]) == (8, 54, "too_strict")
    assert (after["K"]["certified"], after["K"]["runs"]) == (37, 54) and after["K"]["K1"] and before["K"]["K1"]
    assert before["B"]["ceiling_again_at_x64"] == 36, "190's rule ends every one of 187's runs at the ceiling again"
    assert len(after["B"]["certified_at_x64_then_held"]) == 7 and not after["B"]["certified_at_x64_then_moved"], (
        "every seed the late-run count certifies early holds its structure to four times the length")
    assert before["C"]["rest_refusals"] == {"coarsens_slowly": 62, "other": 3}, "R5: the refusals at rest coarsen"
    assert (before["C"]["certified_at_x64"], before["C"]["certified_at_x256"]) == (8, 22)
