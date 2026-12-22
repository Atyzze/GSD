from __future__ import annotations

import copy

from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.scaleflow import equilibration as eq
from tests.unit.test_a_law_runs_from_a_list_of_starts import (LAW_ID, POLICY, SPARSE, STARTS, ZERO_T, _campaign,
                                                               _declared, _first, _health)
from graph_scale_dynamics.scaleflow import engine_door

LATTICES = [(s["name"], s["family"]) for s in STARTS[1:]]


def test_every_chain_decides_by_its_own_certificate_and_no_other_s():
    assert eq.certificate_pass(POLICY, _health(excluded={}, more={"cubic": {}})) == (True, [])
    health = _health(excluded={}, more={"cubic": {}})
    health["equilibration"]["chains"]["cubic"] = {"effective_samples": 2.0, "stationarity": {"normalized_drift": 9.0}}
    passed, failures = eq.certificate_pass(POLICY, health)
    assert not passed and [(f["code"], f["chains"]) for f in failures] == [(eq.CERT_ESS_LOW, ["cubic"]), (eq.CERT_DRIFT, ["cubic"])]
    assert eq.certificate_pass(POLICY, _health(excluded={"square": eq.ENDED_AT_CAP}, more={})) == (True, []), (
        "a chain at the cap holds nothing against another")


def test_every_chain_rests_and_trends_on_its_own():
    envelope = engine_door.run_simulation(ZERO_T, 64, 4, target_sweeps=24, given_start=_first(64, 4),
                                          more_given=_declared(64, 4, LATTICES))
    names = ["empty", "given", *(n for n, _f in LATTICES)]
    assert eq.left_out_chains(envelope) == {}
    rest = eq.rest_reading(envelope, POLICY)
    assert list(rest["chains"]) == names and "left_out" not in rest
    cert = eq.inline_health(envelope, POLICY)["equilibration"]
    assert cert["decide"] == names == list(cert["chains"]) and cert["left_out"] == {}
    assert list(eq.structural_trend(envelope, POLICY)["chains"]) == names
    ended = copy.deepcopy(envelope)
    CL.block(ended, "cubic")["ended"] = {"reason": "mean_degree_cap"}
    assert eq.left_out_chains(ended)["cubic"] == eq.ENDED_AT_CAP


def test_the_rules_fingerprint_covers_a_new_study_s_deciding_spec_and_leaves_one_that_does_not_say_as_it_was():
    from graph_scale_dynamics.decisions.engine import Policy, first_multipliers_of, policy_fingerprint
    old = _campaign(STARTS)
    assert Policy.from_spec(old).spec_decides == ""
    plain = Policy(first_multipliers=first_multipliers_of(old))
    assert policy_fingerprint(Policy.from_spec(old)) == policy_fingerprint(plain), (
        "a campaign whose spec does not say what decides keeps the plain policy's fingerprint, its first multipliers "
        "being its own ladder's")
    new = _campaign(STARTS, hold_structure=True)
    print_one = policy_fingerprint(Policy.from_spec(new))
    assert print_one != policy_fingerprint(Policy.from_spec(old))
    stricter = copy.deepcopy(new)
    stricter["policy"] = dict(stricter.get("policy") or {}, min_effective_samples=16)
    assert policy_fingerprint(Policy.from_spec(stricter)) != print_one, "the certificate's settings decide"
    fewer = copy.deepcopy(new)
    fewer["sampling_contract"]["given_starts"] = STARTS[:2]
    assert policy_fingerprint(Policy.from_spec(fewer)) != print_one, "the starts decide"


def test_a_design_that_says_how_its_starts_are_read_puts_it_on_every_campaign_s_spec():
    import hashlib
    import json
    from pathlib import Path

    from graph_scale_dynamics.observability.starts_reading import hold_structure
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling.provenance import freeze_campaign_spec
    path = Path(__file__).resolve().parents[2] / "tests/fixtures/a_design_of_four_starts.json"
    raw = path.read_bytes()
    design = dict(json.loads(raw), sha256=hashlib.sha256(raw).hexdigest(), path=str(path.name))
    design.pop("starts_reading")
    shipped = freeze_campaign_spec(control.shipped_spec())
    unsaid = SD.campaign_spec(design, shipped, design["campaigns"][0], 0)
    assert not set(SD.STARTS_READING_KEYS) & set(unsaid["sampling_contract"]), "a design that does not say"
    assert not hold_structure(unsaid)
    parted = dict(design, starts_reading={"hold_structure": True})
    spec = SD.campaign_spec(parted, shipped, parted["campaigns"][0], 0)
    assert spec["sampling_contract"]["hold_structure"] is True
    assert hold_structure(spec) and spec["sampling_contract"]["given_starts"] == unsaid["sampling_contract"]["given_starts"]
