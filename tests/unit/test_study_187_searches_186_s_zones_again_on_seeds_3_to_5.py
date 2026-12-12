from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import focus
from graph_scale_dynamics.operations import seed_edges as E
from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.scheduling.job_creation import first_seed, seeds_of
from tools import study_185_reading as R185
from tools import study_187_reading as R

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())


def test_study_187_is_185_s_design_on_seeds_from_3_with_its_dex_verified_on_the_record_s_own():
    design, control = SD.design_for(ROOT, "187"), SD.design_for(ROOT, "185")
    for other in SD.designed_studies(ROOT):
        if other not in ("187", "186"):
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    assert len(set(design["search_seeds"])) == 4
    for same in ("campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits", "focus_plan",
                 "terms_left_out", "question"):
        assert design[same] == control[same], same
    assert design["ladder"] == dict(control["ladder"], first_seed=3)
    assert focus.plan_for(ROOT, "187")["search"] == focus.plan_for(ROOT, "185")["search"]
    base = SD.without_terms(design, json.loads(json.dumps(SURVEY)), log=lambda *_a: None)
    for index, entry in enumerate(design["campaigns"]):
        assert first_seed(SD.campaign_spec(design, base, entry, index)) == 3, entry["label"]
    dex = SD.campaign_spec(design, base, SD.dex_entry(design), len(design["campaigns"]))
    assert first_seed(dex) == 0 and seeds_of(dex, 3) == [0, 1, 2]
    assert first_seed(SD.campaign_spec(control, base, control["campaigns"][0], 0)) == 0
    criterion = json.loads((READINGS / "study_187_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_187_design.json").read_bytes()).hexdigest()
    assert tuple(criterion["predictions"]) == R.PREDICTED and "tools/study_187_reading.py" in criterion["read_on"]
    kept = json.loads((READINGS / "study_185_criterion.json").read_text(encoding="utf-8"))["predictions"]
    assert all(criterion["predictions"][name] == kept[name] for name in R185.PREDICTED)
    assert "at least 50%" in criterion["predictions"]["P11"] and f"{R.LAW_SHARE:.0%}" == "50%"
    studies = json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]
    ids = [entry["id"] for entry in studies]
    entry = studies[ids.index("187")]
    assert ids[ids.index("187"):ids.index("187") + 6] == ["187", "188", "189", "190", "191", "192"] and entry["criterion"].endswith("study_187_criterion.json")


def test_a_first_seed_is_a_whole_number_from_0():
    design = SD.design_for(ROOT, "187")
    for wrong in (-1, 1.5, True, "3"):
        with pytest.raises(ValueError, match="first seed"):
            SD.first_seed_of(dict(design, ladder=dict(design["ladder"], first_seed=wrong)), design["campaigns"][0])
        with pytest.raises(ValueError, match="first seed"):
            first_seed({"study_design": {"first_seed": wrong}})
    assert first_seed(None) == 0 and first_seed({}) == 0 and seeds_of({"study_design": {"first_seed": 7}}, 2) == [7, 8]


def _zone(centre: str, edges: dict, *, dex: bool) -> dict:
    rows = [{"param": param, "sign": sign, "lo": lo, "hi": hi} for (param, sign), (lo, hi) in edges.items()]
    if dex:
        return {"zone": 9, "centre": centre, "central": {"law": centre, "label": "S184-Z9-G0"},
                "edges": {"4096": {"edges": rows, "found": len(rows)}, "16384": {"edges": [], "read": 0}}}
    return {"centre": centre, "label": "S187-Z9-G0",
            "edges": {f"{row['param']} {'+' if row['sign'] > 0 else '-'}": row for row in rows}}


def test_each_edge_is_the_law_s_where_it_is_found_again_within_a_step_and_the_seeds_otherwise():
    recorded = [_zone("a" * 64, {("term 1 c0", 1): (0.45, 0.5), ("term 1 c0", -1): (0.85, 0.875),
                                 ("term 2 c0", 1): (0.55, 0.6), ("term 2 c0", -1): (0.65, 0.7),
                                 ("term 3 c0", 1): (0.9, 1.0)}, dex=True),
                _zone("b" * 64, {("term 1 c0", 1): (0.1, 0.2)}, dex=True), {"zone": 3, "centre": "c" * 64}]
    again = [_zone("a" * 64, {("term 1 c0", 1): (0.4625, 0.475), ("term 1 c0", -1): (0.875, 0.9),
                              ("term 2 c0", 1): (0.7, 0.75), ("term 3 c0", -1): (0.1, 0.2),
                              ("term 2 c0", -1): (0.75, 0.8)}, dex=False)]
    found = E.compare(recorded, again, n=4096)
    by = {(edge["param"], edge["sign"]): edge for edge in found["zones"][0]["edges"]}
    assert by[("term 1 c0", 1)]["verdict"] == E.LAW and by[("term 1 c0", 1)]["same_bracket"]
    assert by[("term 1 c0", -1)]["verdict"] == E.LAW and by[("term 1 c0", -1)]["steps_apart"] == 0
    assert by[("term 2 c0", -1)]["verdict"] == E.LAW and by[("term 2 c0", -1)]["steps_apart"] == 1
    assert by[("term 2 c0", 1)]["verdict"] == E.SEEDS and by[("term 2 c0", 1)]["steps_apart"] == 2
    assert by[("term 3 c0", 1)]["verdict"] == E.GONE and by[("term 3 c0", -1)]["verdict"] == E.NEW
    assert found["zones"][1]["edges"] == [{"verdict": E.UNREAD, "param": "term 1 c0", "sign": 1}]
    assert len(found["zones"]) == 2, "a zone with no edges recorded is not judged"
    assert found["counts"] == {E.LAW: 3, E.SEEDS: 1, E.GONE: 1, E.NEW: 1, E.UNREAD: 1}
    assert found["judged"] == 5 and found["law_share"] == 0.6
    assert E.words(found).startswith("of 5 recorded edges at N=4,096 read again on the new seeds, 3 are the law's (60%")
    assert E.words(E.compare(recorded, [], n=4096)).startswith("no recorded edge at N=4,096 read again yet")


def _bundle(tmp_path: Path, seeds: dict[str, list[int]]) -> Path:
    (tmp_path / "tables").mkdir(parents=True, exist_ok=True)
    with gzip.open(tmp_path / "tables" / "chains.ndjson.gz", "wt", encoding="utf-8") as handle:
        for campaign, held in seeds.items():
            for seed in held:
                handle.write(json.dumps({"campaign_id": campaign, "seed": seed, "chain": "empty"}) + "\n")
    return tmp_path


def test_p10_holds_only_when_every_campaign_but_the_dex_s_runs_from_seed_3(tmp_path):
    focus_of = {"dex_check": {"campaign": "8"}}
    held = R.p10(focus_of, R.seeds_by_campaign(_bundle(tmp_path / "a", {"8": [0, 1, 2], "10": [3, 4, 5], "5": [3]})))
    assert held["holds"] is True and "every one on seeds from 3" in held["read"] and "[0, 1, 2], the record's own" in held["read"]
    wrong = R.p10(focus_of, R.seeds_by_campaign(_bundle(tmp_path / "b", {"8": [0], "10": [2, 3]})))
    assert wrong["holds"] is False and "campaign 10 on [2]" in wrong["read"]
    moved = R.p10(focus_of, R.seeds_by_campaign(_bundle(tmp_path / "c", {"8": [3], "10": [3]})))
    assert moved["holds"] is False, "the dex's campaign verifies the record on the record's own seeds"
    assert R.p10(focus_of, {})["holds"] is None


def test_p10_counts_the_two_campaigns_that_verify_the_record_and_names_the_standing_controls_apart(tmp_path):
    focus_of = {"dex_check": {"campaign": "7"}, "campaigns": {"N": "5", "S": "6", "E": "9", "V": "10"}}
    assert R.verifying_campaigns(focus_of) == ["7", "10"]
    root = _bundle(tmp_path / "a", {"7": [0, 1, 2], "10": [0, 1, 2], "9": [3, 4, 5], "1": [3, 4, 5], "8": [0, 1, 2]})
    (root / "study.json").write_text(json.dumps({"campaigns": [
        {"campaign_id": "8", "name": "campaign-standing-controls"}, {"campaign_id": "9", "name": "study 187: edges"}]}))
    assert R.controls_campaigns(root) == ["8"] and R.controls_campaigns(tmp_path / "none") == []
    held = R.p10(focus_of, R.seeds_by_campaign(root), R.controls_campaigns(root))
    assert held["holds"] is True, "the verify campaign reads the dex's zones again on the record's own seeds"
    assert "2 campaigns of the study besides those that verify the record ran chains, every one on seeds from 3" in held["read"]
    assert "(7, 10) on seeds [0, 1, 2], the record's own" in held["read"]
    assert "the standing controls (campaign 8) on seeds [0, 1, 2], not judged" in held["read"]
    as_968_read_it = R.p10({"dex_check": {"campaign": "7"}}, R.seeds_by_campaign(root))
    assert as_968_read_it["holds"] is False and "campaign 10 on [0, 1, 2]" in as_968_read_it["read"]
    early = R.p10(focus_of, R.seeds_by_campaign(_bundle(tmp_path / "e", {"7": [0, 1, 2], "10": [0, 1, 2], "8": [0]})), ["8"])
    assert early["holds"] is None and "judged once another campaign of the study has run a chain" in early["read"]
    wrong = _bundle(tmp_path / "b", {"7": [0, 1, 2], "10": [0, 1, 2], "9": [2, 3, 4]})
    assert R.p10(focus_of, R.seeds_by_campaign(wrong), ["8"])["holds"] is False, "an edge's step on a seed of the record"


def test_p11_is_judged_from_twenty_edges_against_the_edges_the_study_before_it_found(tmp_path):
    lines = {(f"term {i} c0", sign): (0.1 * i, 0.1 * i + 0.05) for i in range(1, 12) for sign in (1, -1)}
    before = [_zone("a" * 64, lines, dex=False)]
    same = {key: value for key, value in list(lines.items())[:12]}
    moved = {key: (lo + 0.5, hi + 0.5) for key, (lo, hi) in list(lines.items())[12:]}
    here = {"zones": [_zone("a" * 64, {**same, **moved}, dex=False)]}
    held = R.p11(here, before, tmp_path)
    assert held["holds"] is True and "of 22 recorded edges" in held["read"] and "12 are the law's (55%" in held["read"]
    assert "the edges the dex records" not in held["read"]
    older = [_zone("a" * 64, {key: (lo + 0.5, hi + 0.5) for key, (lo, hi) in lines.items()}, dex=True)]
    beside = R.p11(here, before, tmp_path, older)
    assert beside["holds"] is True, "the dex's edges, a zone's first mapping, are read beside and judge nothing"
    assert "beside, not judged, the edges the dex records: of 22 recorded edges" in beside["read"]
    assert "10 are the law's (45%" in beside["read"]
    fewer = R.p11({"zones": [_zone("a" * 64, dict(list(same.items())[:3]), dex=False)]}, before[:0], tmp_path)
    assert fewer["holds"] is None and "judged from 20" in fewer["read"]
    assert R.p11({"zones": []}, None, tmp_path)["holds"] is None
    assert "--control <186's last bundle>" in R.p11({"zones": []}, None, tmp_path, older)["read"]


def test_a_zone_that_reads_another_class_here_is_said_apart_and_judges_no_edge(tmp_path):
    lines = {(f"term {i} c0", sign): (0.1 * i, 0.1 * i + 0.05) for i in range(1, 12) for sign in (1, -1)}
    gone = {key: (lo + 0.5, hi + 0.5) for key, (lo, hi) in lines.items()}
    before = [dict(_zone("a" * 64, lines, dex=False), **{"class": {"name": "keeps bcc"}}),
              dict(_zone("b" * 64, lines, dex=False), **{"class": {"name": "keeps bcc"}}),
              dict(_zone("c" * 64, lines, dex=False), **{"class": {"name": "keeps fcc"}})]
    here = {"zones": [dict(_zone("a" * 64, lines, dex=False), **{"class": {"name": "keeps bcc"}}),
                      dict(_zone("b" * 64, gone, dex=False), **{"class": {"name": "every start another"}})]}
    held = R.p11(here, before, tmp_path)
    assert held["holds"] is True and "of 22 recorded edges" in held["read"] and "22 are the law's (100%" in held["read"]
    assert "said apart and not judged, the 1 zones that read another class here: of 22 recorded edges" in held["read"]
    assert "22 not read yet" in held["read"].split("; said apart")[0], "a zone not searched here yet is not read yet"


def test_187_is_read_against_the_dex_186_writes_by_a_second_criterion_and_the_first_stays_as_committed():
    first = json.loads((READINGS / "study_187_criterion.json").read_text(encoding="utf-8"))
    second = json.loads((READINGS / "study_187_criterion_2.json").read_text(encoding="utf-8"))
    assert second["supersedes"] == ["graph_scale_dynamics/resources/readings/study_187_criterion.json"]
    assert second["design_sha256"] == first["design_sha256"] == hashlib.sha256(
        (READINGS / "study_187_design.json").read_bytes()).hexdigest(), "the design is the one committed"
    assert tuple(second["predictions"]) == R.PREDICTED
    assert all(second["predictions"][name] == first["predictions"][name] for name in R.PREDICTED if name != "P11")
    assert "the dex 186 writes" in second["predictions"]["P11"] and "at least 50%" in second["predictions"]["P11"]
    assert "--recorded <186's dex>" in second["read_on"]
    assert second["committed_utc"] > first["committed_utc"]
