from __future__ import annotations

from graph_scale_dynamics.reporting import study_tables as T
from graph_scale_dynamics.scaleflow import certified
from graph_scale_dynamics.scaleflow import equilibration as eq


def _health(chains: dict) -> dict:
    return {"regime": "zero_temperature", "structural_trend": {"chains": {}},
            "at_rest": {"limit_late_descent_share": 0.01, "chains": chains}}


def test_every_failure_of_a_chain_names_the_chain_it_belongs_to():
    passed, reasons = eq.certificate_pass({}, _health({
        "empty": {"at_rest": True, "late_descent_share": 0.0},
        "tesseract": {"at_rest": False, "late_descent_share": 0.2}}))
    assert not passed and [r["chains"] for r in reasons] == [["tesseract"]]
    assert eq.own_count_failures({}, {"chains": {"fcc": {"effective_samples": 2}}}, "fcc")[0]["chains"] == ["fcc"]
    held = []
    eq._pairs_pass({}, {"empty|given": {"chains": ["empty", "given"], "split": {"energy": 9.0}}}, held)
    assert held[0]["chains"] == ["empty", "given"]


def test_a_start_is_certified_on_its_own_when_its_last_two_checks_name_it_in_no_failure():
    not_at_rest = {"code": "NOT_AT_REST", "detail": "x", "chains": ["tesseract"]}
    rows = [{"failures": [not_at_rest]}, {"failures": [not_at_rest]}]
    metrics = {"health": {"rung_terminal": {"reason": "ceiling", "failures": [not_at_rest]},
                          "sampling_checkpoints": rows}}
    assert certified.chain_alone(metrics, "empty") == {"certified": True}
    alone = certified.chain_alone(metrics, "tesseract")
    assert alone["certified"] is False and [f["code"] for f in alone["why"]] == ["NOT_AT_REST"]
    rows[0]["failures"] = [dict(not_at_rest, chains=["empty"])]
    assert certified.chain_alone(metrics, "empty")["certified"] is False, "two checks in a row, as the seed's rule"
    unnamed = {"health": {"rung_terminal": {"reason": "ceiling", "failures": [{"code": "CERTIFICATE_MISSING"}]},
                          "sampling_checkpoints": [{"failures": [{"code": "CERTIFICATE_MISSING"}]}] * 2}}
    assert certified.chain_alone(unnamed, "empty")["certified"] is False, "a failure that names no chain is every chain's"


def test_the_bundle_says_which_start_held_a_seed_back():
    named = {"rung_terminal": {"reason": "ceiling", "failures": [
        {"code": "NOT_AT_REST", "detail": "x", "chains": ["tesseract"]},
        {"code": "STARTS_DISAGREED", "detail": "y", "chains": ["empty", "given"]}]}}
    assert T.chain_verdict(named, "tesseract") == {"held_back": True, "held_by": ["NOT_AT_REST"]}
    assert T.chain_verdict(named, "square") == {"held_back": False, "held_by": None}
    assert T.chain_verdict(named, "given") == {"held_back": True, "held_by": ["STARTS_DISAGREED"]}
    assert T.chain_verdict({"rung_terminal": {"reason": "completed", "passes_in_a_row": 2}}, "fcc") == {
        "held_back": False, "held_by": None}
    older = {"rung_terminal": {"reason": "ceiling", "failures": [{"code": "NOT_AT_REST", "detail": "x"}]}}
    assert T.chain_verdict(older, "fcc") == {"held_back": None, "held_by": None}
    assert {"held_back", "held_by"} <= set(T.CHAIN_FIELDS)
