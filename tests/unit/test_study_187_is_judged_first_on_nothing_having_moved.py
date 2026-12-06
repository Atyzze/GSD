from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from tools import study_185_reading as R185
from tools import study_187_reading as R

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
LAW = "a" * 64
ORDER = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
RECORD = {"source": "study 186's folder", "study": "186", "campaign_id": "8"}
HERE = {"source": "study 187's folder", "study": "187", "campaign_id": "7"}


def _chain(**more) -> dict:
    row = {"law": LAW, "n": 4096, "seed": 0, "chain": "empty", "run": "r1", "ran": True, "sweeps_multiplier": 16,
           "termination": None, "final_edges": 900, "peak_edges": 950, "max_degree": 9, "moves": 10, "accepted_moves": 4,
           "work_units": 12}
    return {**row, **RECORD, **more}


def _rung(**more) -> dict:
    row = {"law": LAW, "n": 4096, "seeds": 2, "analysis_version": "analysis-5.3.0", "d_s": 1.5, "d_s_se": 0.1,
           "per_start": {"cubic": {"d_s": [1.5, 0.1]}}}
    return {**row, **RECORD, **more}


def _conditions(states: dict, numbers: dict | None = None) -> dict:
    return {"n": 4096, "starts": {name: {"state": states.get(name, "dark")} for name in ORDER},
            "numbers": numbers or {"square": {"mean_degree": [4.0, 0.0]}}}


def test_187_s_third_criterion_reads_the_stabilization_first_and_the_edges_against_what_186_found():
    second = json.loads((READINGS / "study_187_criterion_2.json").read_text(encoding="utf-8"))
    third = json.loads((READINGS / "study_187_criterion_3.json").read_text(encoding="utf-8"))
    assert third["supersedes"] == ["graph_scale_dynamics/resources/readings/study_187_criterion_2.json"]
    assert third["design_sha256"] == second["design_sha256"] == hashlib.sha256(
        (READINGS / "study_187_design.json").read_bytes()).hexdigest(), "the design is the one committed"
    assert tuple(third["predictions"]) == R.JUDGED == R.STABLE + R.PREDICTED
    moved = {name for name in R.PREDICTED if third["predictions"][name] != second["predictions"][name]}
    assert moved == {"P3", "P11"}, "every other prediction is the second criterion's word for word"
    assert third["predictions"]["P3"].startswith(f"{R.OFFERED_FROM} to {R.OFFERED_TO} zones are offered")
    assert "study 186 found itself" in third["predictions"]["P11"] and "at least 50%" in third["predictions"]["P11"]
    assert f"{R.LAW_SHARE:.0%}" == "50%" and f"from {'twenty' if R.EDGES_AT_LEAST == 20 else '?'} edges" in third["predictions"]["P11"]
    for given in ("--recorded <186's dex>", "--dex <187's dex>", "--control <186's last bundle>"):
        assert given in third["read_on"], given
    assert third["committed_utc"] > second["committed_utc"] and "before any law" in third["committed_before"]
    laws = third["one_reading"]["laws"]
    assert len(laws) == 19 and all(len(law) == 64 and code.startswith("S18") for law, code in laws.items())


def test_187_s_fourth_criterion_changes_only_how_p10_names_the_campaigns_there_are():
    third = json.loads((READINGS / "study_187_criterion_3.json").read_text(encoding="utf-8"))
    fourth = json.loads((READINGS / "study_187_criterion_4.json").read_text(encoding="utf-8"))
    assert fourth["supersedes"] == ["graph_scale_dynamics/resources/readings/study_187_criterion_3.json"]
    assert fourth["design_sha256"] == third["design_sha256"] and fourth["one_reading"] == third["one_reading"]
    assert tuple(fourth["predictions"]) == R.JUDGED
    moved = {name for name in R.JUDGED if fourth["predictions"][name] != third["predictions"][name]}
    assert moved == {"P10"}, "every other prediction is the third criterion's word for word, and no band moves"
    for said in ("the dex's own and the one that reads its zones again", "the standing controls", "not judged"):
        assert said in fourth["predictions"]["P10"], said
    assert "second start" in fourth["committed_before"] and "could not run" in fourth["why_a_fourth"]
    assert fourth["committed_utc"] > third["committed_utc"]
    assert all(fourth[key] == third[key] for key in ("question", "numbers_from", "not_predicted", "passes"))
    assert R.CRITERION.endswith("study_187_criterion_4.json") and R.criterion() == fourth
    pinned = json.loads((ROOT / "tests" / "fixtures" / "committed_readings.json").read_text(encoding="utf-8"))["files"]
    assert R.CRITERION in pinned and "graph_scale_dynamics/resources/readings/study_187_criterion_3.json" in pinned, (
        "a criterion is never edited after it is committed")


def test_s1_holds_when_every_chain_run_again_the_same_way_is_the_record_s_to_the_bit():
    was = {"chains": [_chain(), _chain(seed=1)]}
    same = R.s1({"chains": [_chain(**HERE), _chain(seed=1, **HERE), _chain(seed=3, **HERE)]}, was, "187")
    assert same["holds"] is True and same["read"].startswith("2 of 2 chains of the dex read in")
    assert "1 run here alone" in same["read"]
    moved = R.s1({"chains": [_chain(**HERE), _chain(seed=1, final_edges=901, **HERE)]}, was, "187")
    assert moved["holds"] is False and "seed 1 empty (final_edges)" in moved["read"]
    assert R.s1({"chains": [_chain(run="another way", **HERE)]}, was, "187")["holds"] is None
    assert R.s1({"chains": [_chain(final_edges=1)]}, was, "187")["holds"] is None, "only 187's own runs are read"


def test_s2_reads_a_rung_against_any_reading_the_dex_holds_of_the_very_same_chains():
    older = {"source": "study 184's folder", "study": "184", "campaign_id": "11"}
    was = {"chains": [_chain(), _chain(seed=1), _chain(**older), _chain(seed=1, **older)],
           "rungs": [_rung(d_s=9.9, **older), _rung()]}
    chains = [_chain(**HERE), _chain(seed=1, **HERE)]
    same = R.s2({"chains": chains, "rungs": [_rung(**HERE)]}, was, "187")
    assert same["holds"] is True and same["read"].startswith("1 of 1 rung readings")
    assert "(1 of them as another reading than the first the dex lists of those chains)" in same["read"]
    moved = R.s2({"chains": chains, "rungs": [_rung(d_s=1.5000001, **HERE)]}, was, "187")
    assert moved["holds"] is False and "N=4,096 (d_s)" in moved["read"], "to the last digit"
    block = R.s2({"chains": chains, "rungs": [_rung(per_start={"cubic": {"d_s": [1.6, 0.1]}}, **HERE)]}, was, "187")
    assert block["holds"] is False and "(per_start)" in block["read"]
    fewer = R.s2({"chains": chains[:1], "rungs": [_rung(seeds=1, **HERE)]}, was, "187")
    assert fewer["holds"] is None and "1 read here on other chains" in fewer["read"], "a rung of other seeds is another"



def test_s3_judges_the_words_of_the_laws_read_on_the_record_s_own_numbers_and_names_the_rest():
    laws = [f"{index:064x}" for index in range(13)]
    kept = _conditions({"square": "kept"})
    was = {"laws": {law: {"conditions": kept} for law in laws}}
    rungs = [_rung(law=law, **HERE) for law in laws]
    named = {laws[0]: "S186-Z7-G0", "f" * 64: "S186-Z10-G0"}
    same = R.s3({"laws": {law: {"conditions": kept} for law in laws}, "rungs": rungs}, was, "187", named)
    assert same["holds"] is True and same["read"].startswith("13 of 13 laws read here at 4,096")
    other = _conditions({"square": "kept"}, {"square": {"mean_degree": [4.00001, 0.0]}})
    mine = {law: {"conditions": kept} for law in laws}
    mine[laws[0]] = {"conditions": other}
    mine[laws[1]] = {"conditions": other}
    apart = R.s3({"laws": mine, "rungs": rungs}, was, "187", named)
    assert apart["holds"] is True and apart["read"].startswith("11 of 11 laws")
    assert "2 laws whose numbers here are not the dex's: 1 of the one reading's 2 (S186-Z7-G0) and 1 others" in apart["read"]
    mine[laws[2]] = {"conditions": _conditions({"square": "dark"})}
    words = R.s3({"laws": mine, "rungs": rungs}, was, "187", named)
    assert words["holds"] is False and f"words apart: {laws[2][:12]}" in words["read"]
    few = R.s3({"laws": {law: {"conditions": kept} for law in laws[:9]}, "rungs": rungs[:9]}, was, "187", named)
    assert few["holds"] is None and "judged from 10 laws" in few["read"]
    carried = R.s3({"laws": mine, "rungs": [_rung(law=law) for law in laws]}, was, "187", named)
    assert carried["holds"] is None and carried["read"].startswith("0 of 0 laws"), "a law 187 did not read is carried"
    taken = {law: {"conditions": dict(kept, taken="as recorded")} for law in laws[:2]}
    held = R.s3({"laws": {**{law: {"conditions": kept} for law in laws}, **taken}, "rungs": rungs}, was, "187", named)
    assert held["read"].startswith("11 of 11 laws") and "2 laws held as the dex records them, not read here" in held["read"]


def test_the_stabilization_is_said_first_and_not_judged_until_both_dexes_are_given(monkeypatch, tmp_path):
    base = {"study": "187", "build": 968, "read_utc": "2026-12-06T10:00:00Z", "not_predicted": {},
            "predictions": {name: {"holds": True, "read": "as predicted"} for name in R185.PREDICTED}}
    monkeypatch.setattr(R.B, "read", lambda root: json.loads(json.dumps(base)))
    monkeypatch.setattr(R.B, "render", lambda found: "head\n" + "\n".join(
        f"{name} holds: {found['predictions'][name]['read']}" for name in R185.PREDICTED) + "\n\nNot predicted")
    monkeypatch.setattr(R.R, "focus_of", lambda root: {"zones": [], "dex_check": {"campaign": "7"}})
    found = R.read(tmp_path)
    assert found["criterion"] == R.CRITERION and found["contract"] == "gsd-study-187-reading-2"
    assert all(found["predictions"][name] == {"holds": None, "read": R.NO_DEX} for name in R.STABLE)
    assert found["predictions"]["P3"] == {"holds": None, "read": "the second size is not read yet"}
    assert R.verdict(found) == "is not judged yet"
    lines = R.render(found).splitlines()
    assert "by study 187's criterion it is not judged yet (8 of 14 hold, 0 fail, 6 not yet)" in lines[0]
    assert [line[:2] for line in lines[1:4]] == ["S1", "S2", "S3"] and lines[1].startswith("S1 not yet: the dex this")
    assert lines[4].startswith("P1 holds") and lines[13].startswith("P10 not yet") and lines[14].startswith("P11 not yet")
    part = {"chains": [_chain(**HERE)], "rungs": [], "laws": {}}
    again = R.read(tmp_path, new=part, was={"chains": [_chain(final_edges=1)], "rungs": [], "laws": {}})
    assert again["predictions"]["S1"]["holds"] is False and R.verdict(again) == "fails"


def test_a_judged_reading_names_the_four_files_it_was_read_on_and_every_prediction():
    found = {"study": "187", "build": 968, "read_utc": "2026-12-06T10:00:00Z", "not_predicted": {"ticks": {}},
             "predictions": {name: {"holds": True, "read": "as predicted"} for name in R.JUDGED}}
    files = {"bundle": "study_187_a", "recorded": "dex_186_a", "dex": "dex_187_a", "control": "study_186_a"}
    held = R.judged(found, files)
    assert held["contract"] == "gsd-study-187-judged-1" and held["criterion"] == R.CRITERION
    assert held["verdict"] == "passes" and held["said_first"] == ["S1", "S2", "S3"] and held["read_on"] == files
    assert tuple(held["predictions"]) == R.JUDGED and held["study_build"] == 968
    with pytest.raises(ValueError, match="not given: control, dex"):
        R.judged(found, {"bundle": "study_187_a", "recorded": "dex_186_a"})
