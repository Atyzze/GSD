from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import class_pushes, push, zone_search, zoning
from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_194_draws_no_law_blind_maps_no_edge_and_reads_193_s_dex_deeper():
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.scheduling import run_length_floor as F
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    design = SD.design_for(ROOT, "194")
    assert design["study"] == "194" and design["law_budget"] == 0, "no blind draw: three said it already"
    assert SD.dex_entry(design)["verify_to"] == 65536, "every law of dex 193 read again to 65,536"
    search = design["focus_plan"]["search"]
    assert search["edges"] is False and search["class_push_to"] == 65536
    assert len(search["push_first"]) == 35 and {one["to"] for one in search["push_first"]} == {262144}, (
        "the central laws of the classes that read a line or another on some start, to 262,144")
    assert search["six"] == {"seeds": 6, "central_from": 1024, "pushed_from": 4096}
    for index, entry in enumerate(design["campaigns"]):
        spec = SD.campaign_spec(design, control.shipped_spec(), entry, index)
        assert validate_campaign(spec) == [] and F.armed_from(spec) == 1024, "the floor armed from 1,024, as in 193"


def test_its_criterion_was_committed_on_its_design_and_names_how_each_bar_is_read():
    criterion = json.loads((READINGS / "study_194_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((READINGS / "study_194_design.json").read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == {"C1", "C2", "C3", "C4", "C5"} and "tools/study_194_reading.py" in criterion["read_on"]
    assert "low_n_criterion_1.json" in criterion["read_on"] and "study_193_record.json" in criterion["read_on"]
    studies = {entry["id"]: entry for entry in json.loads((READINGS / "studies.json").read_text())["studies"]}
    assert studies["194"]["design"].endswith("study_194_design.json") and studies["194"]["laws"] == 0


def test_a_zone_steps_no_coupling_when_the_design_maps_no_edge():
    assert zone_search.edges_read({"plan": {"search": {}}}) is True, "a design that says nothing maps its edges"
    assert zone_search.edges_read({"plan": {"search": {"edges": False}}}) is False


def test_a_class_s_central_law_is_pushed_to_the_size_the_design_names(monkeypatch):
    monkeypatch.setattr(class_pushes, "chosen", lambda state: [
        {"class": "C1", "law": "a" * 64, "of": "5", "label": "S194-Z1-G0", "zone": 1, "reached": 0},
        {"class": "C2", "law": "b" * 64, "of": "5", "label": "S194-Z2-G0", "zone": 2, "reached": 0}])
    state = {zoning.KEY: {"done": True}, "events": [], "plan": {"search": {"class_push_to": 65536}}}
    push.add(state, "b" * 64, "5", "S194-Z2-G0", by="the operator")
    assert class_pushes.keep(state) == 2
    assert {e["law"][:1]: e.get("until") for e in push.entries(state)} == {"a": 65536, "b": 65536}
    assert class_pushes.to_of({"plan": {"search": {}}}) is None, "and to the N limit where the design names none"


def test_the_reader_names_its_five_bars():
    from tools import study_194_reading as T
    assert T.BARS == ("C1", "C2", "C3", "C4", "C5")
    assert [T.word({"holds": h}) for h in (True, False, None)] == ["holds", "fails", "scored"]
