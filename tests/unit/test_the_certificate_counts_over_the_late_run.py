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


def test_two_samples_of_one_random_graph_are_told_apart_only_beyond_their_own_spread():
    n, k = 64, 4.0
    law = A.er_law(A.er_c0(n, k))
    spec = A.spec_187()
    fixed = A.run_once(law, n, 0, 64, spec, engine_door.simulate_of("rust"), window=A.LATE_RUN, structure=A.ABSOLUTE)
    spread = A.run_once(law, n, 0, 64, spec, engine_door.simulate_of("rust"), window=A.LATE_RUN, structure=A.SPREAD)
    assert fixed["reason"] == "ceiling" and dict(fixed["checks"][-1]["codes"]) == {"STARTS_STRUCTURAL_DISAGREED": 1}, (
        "992's limit of 0.15 on the cycle-rank density refused two samples of the same G(n, p)")
    assert spread["reason"] == "completed", "set from the chains' own spread along the run, the same seed is certified"


def test_the_window_is_named_and_the_rule_is_the_third():
    assert certified.CONTRACT == "gsd-certified-3" and certificate.EVERY_CHAIN_CERTIFICATE == "every-chain-certificate-3"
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


def test_the_second_audit_reads_as_it_was_judged():
    judged = J.judged(json.loads((READINGS / "certificate_audit_2_runs.json").read_text(encoding="utf-8")))
    spread, tau = judged["windows"]["late_run, spread"], judged["windows"]["late_run, spread, tau"]
    assert (spread["K"]["certified"], spread["K"]["runs"], spread["K"]["K1"]) == (47, 54, True)
    assert "STARTS_STRUCTURAL_DISAGREED" not in spread["K"]["refused_by_code"]
    assert len(spread["B"]["certified_at_x64_then_held"]) == 7 and not spread["B"]["certified_at_x64_then_moved"]
    assert spread["B"]["certified_at_x256"] == 14 and not spread["B"]["T7_moved"]
    assert tau["K"]["certified"] == 47 and tau["B"]["runs_at_x64"] == 0, (
        "the drift widened by its own correlation time certified no more of the known answer, so it is not the rule")
