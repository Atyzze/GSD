from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import positive_control as PC  # noqa: E402
from benchmark_campaign import DEFAULT_SPEC, control_spec  # noqa: E402


def test_the_campaign_runs_every_law_through_every_rung_with_its_given_chain_at_the_torus():
    criterion = PC.load_criterion()
    spec = control_spec(json.loads(DEFAULT_SPEC.read_text()))
    assert spec["sampling_contract"]["given_start"] == {"family": "periodic_square_lattice"}
    policy = spec["engine"]["policy"]
    assert policy["base_sizes"] == criterion["rungs"] and policy["deep_sizes"] == []
    assert policy["audit_fraction"] == 1.0 and policy["seeds"] == criterion["seeds"]
    assert spec["search_policy"]["kind"] == "hand", "no proposals: the criterion's laws only"


def _chains(**by_label):
    ids = {law["label"]: law["candidate_id"] for law in PC.control_laws(PC.load_criterion())}
    return {ids[label]: dict(zip(("empty", "given", "given_implied_d_s"), value, strict=True))
            for label, value in by_label.items()}


GLASS, TORUS = "no finite dimension", "finite dimension"


def test_the_judge_passes_what_the_criterion_expects_and_nothing_else():
    criterion = PC.load_criterion()
    expected = _chains(P1=(GLASS, TORUS, 2.02), P2=(GLASS, TORUS, 1.98), N1=(GLASS, GLASS, None),
                       N2=(GLASS, "not decidable yet", None))
    assert PC.judge(criterion, expected)["overall"] == "pass"
    melted = dict(expected, **_chains(P1=(GLASS, GLASS, None)))
    assert PC.judge(criterion, melted)["overall"] == "fail", "a positive whose given chain lost the torus fails"
    frozen = dict(expected, **_chains(N1=(GLASS, TORUS, 2.0)))
    result = PC.judge(criterion, frozen)
    assert result["overall"] == "fail", "a negative that keeps a geometry is a false positive"
    assert [r["label"] for r in result["laws"] if r["verdict"] == "fail"] == ["N1"]
    wrong_dimension = dict(expected, **_chains(P2=(GLASS, TORUS, 3.1)))
    assert PC.judge(criterion, wrong_dimension)["overall"] == "fail", "a torus reads two dimensions"
    reached = dict(expected, **_chains(P1=(TORUS, TORUS, 2.0)))
    assert PC.judge(criterion, reached)["overall"] == "fail", \
        "the empty start reaching the torus is news, and not this criterion's pass"
    waiting = {k: v for k, v in expected.items() if k != PC.control_laws(criterion)[3]["candidate_id"]}
    assert PC.judge(criterion, waiting)["overall"] == "incomplete"


def test_the_check_says_what_the_folder_judged_and_a_bundle_without_known_answers_has_not_passed(tmp_path, capsys):
    criterion = PC.load_criterion()
    passed = PC.judge(criterion, _chains(P1=(GLASS, TORUS, 2.02), P2=(GLASS, TORUS, 1.98), N1=(GLASS, GLASS, None),
                                         N2=(GLASS, "not decidable yet", None)))
    file = tmp_path / "study.json"
    file.write_text(json.dumps({"campaigns": [{"campaign_id": "1"}, {"campaign_id": "2", "known_answers": passed}]}))
    assert PC.main(["check", str(tmp_path)]) == 0 and "PASS" in capsys.readouterr().out
    unread = {"overall": "unreadable", "why": "KeyError: 'laws'"}
    file.write_text(json.dumps({"campaigns": [{"campaign_id": "2", "known_answers": passed}, {"campaign_id": "3", "known_answers": unread}]}))
    assert PC.main(["check", str(tmp_path)]) == 1 and "campaign 3: unreadable, KeyError" in capsys.readouterr().out
    file.write_text(json.dumps({"campaigns": [{"campaign_id": "1"}]}))
    assert PC.main(["check", str(tmp_path)]) == 1 and "no campaign of known answers" in capsys.readouterr().out
