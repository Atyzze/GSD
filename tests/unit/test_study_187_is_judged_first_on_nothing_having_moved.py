from __future__ import annotations

import hashlib
import json
from pathlib import Path



ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
PREDICTED = tuple(f"P{number}" for number in range(1, 12))
STABLE = ("S1", "S2", "S3")
JUDGED = STABLE + PREDICTED
CRITERION = "graph_scale_dynamics/resources/readings/study_187_criterion_4.json"


def test_187_s_third_criterion_reads_the_stabilization_first_and_the_edges_against_what_186_found():
    second = json.loads((READINGS / "study_187_criterion_2.json").read_text(encoding="utf-8"))
    third = json.loads((READINGS / "study_187_criterion_3.json").read_text(encoding="utf-8"))
    assert third["supersedes"] == ["graph_scale_dynamics/resources/readings/study_187_criterion_2.json"]
    assert third["design_sha256"] == second["design_sha256"] == hashlib.sha256(
        (READINGS / "study_187_design.json").read_bytes()).hexdigest(), "the design is the one committed"
    assert tuple(third["predictions"]) == JUDGED == STABLE + PREDICTED
    moved = {name for name in PREDICTED if third["predictions"][name] != second["predictions"][name]}
    assert moved == {"P3", "P11"}, "every other prediction is the second criterion's word for word"
    assert third["predictions"]["P3"].startswith("26 to 43 zones are offered")
    assert "study 186 found itself" in third["predictions"]["P11"] and "at least 50%" in third["predictions"]["P11"]
    assert "from twenty edges" in third["predictions"]["P11"]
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
    assert tuple(fourth["predictions"]) == JUDGED
    moved = {name for name in JUDGED if fourth["predictions"][name] != third["predictions"][name]}
    assert moved == {"P10"}, "every other prediction is the third criterion's word for word, and no band moves"
    for said in ("the dex's own and the one that reads its zones again", "the standing controls", "not judged"):
        assert said in fourth["predictions"]["P10"], said
    assert "second start" in fourth["committed_before"] and "could not run" in fourth["why_a_fourth"]
    assert fourth["committed_utc"] > third["committed_utc"]
    assert all(fourth[key] == third[key] for key in ("question", "numbers_from", "not_predicted", "passes"))
    pinned = json.loads((ROOT / "tests" / "fixtures" / "committed_readings.json").read_text(encoding="utf-8"))["files"]
    assert CRITERION in pinned and "graph_scale_dynamics/resources/readings/study_187_criterion_3.json" in pinned, (
        "a criterion is never edited after it is committed")
