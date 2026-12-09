from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.operations import standing_controls, zone_live
from graph_scale_dynamics.services.api import dashboard_workers

ROOT = Path(__file__).resolve().parents[2]


class Repo:
    def __init__(self, campaigns):
        self.campaigns = campaigns

    def all_campaigns(self):
        return self.campaigns


def _campaign(cid, *, study=None, kind=None, part=None, name=None):
    design = {key: value for key, value in (("study", study), ("kind", kind)) if value is not None}
    if part:
        design["focus"] = {"part": part}
    return {"campaign_id": cid, "name": name or f"campaign {cid}", "spec": {"study_design": design}}


def test_the_push_and_the_standing_controls_each_have_their_own_role_on_the_dex_page():
    repo = Repo([_campaign("1", study="186", kind="blind"), _campaign("8", study="186", kind="seed"),
                 _campaign("10", study="186", kind="focus", part="P"),
                 _campaign("9", name=standing_controls.NAME),
                 _campaign("3", study="185", kind="blind")])
    roles = zone_live.roles_of(repo, {"study": "186"})
    assert roles == {"1": zone_live.BLIND, "8": zone_live.DEX, "10": zone_live.PUSHED, "9": zone_live.CONTROLS}, (
        "the laws of known answer a folder was given before 1001 run in no study and are still listed; another "
        "study's campaign is not")
    assert zone_live.CONTROLS == "hand fed"
    assert zone_live.part_of({}, zone_live.CONTROLS, "9", "L") == "a law of known answer, hand fed before 1001"


def test_the_dex_page_has_no_section_of_leftovers():
    page = (ROOT / "graph_scale_dynamics" / "resources" / "ui" / "map.js").read_text(encoding="utf-8")
    assert "pushing and leftovers" not in page, "the push and the controls are named, not left over (962)"
    assert "pushing: the push list" in page and "hand fed: laws of known answer" in page
    assert "standing control" not in page, "the word leaves the pages (1001)"


def test_home_s_study_list_knows_the_standing_controls_by_name():
    row = {"spec_json": '{"name": "campaign-standing-controls"}'}
    assert dashboard_workers._name_of(row) == dashboard_workers.CONTROLS_NAME == standing_controls.NAME
    assert dashboard_workers._name_of({"spec_json": "not json"}) == ""
