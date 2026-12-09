from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.services.api import study_scope as S

ROOT = Path(__file__).resolve().parents[2]


def _payload(cid: str, blind: bool, laws: int) -> dict:
    return {"campaign_id": cid, "blind_draw": blind, "status": "active", "active": [{"candidate_id": f"law-{cid}"}],
            "proposed": [], "analysis_backlog": 0, "rung_distribution": [{"n": 64, "laws": laws, "graphs": 8 * laws}]}


def test_the_study_s_fleet_ladder_reads_the_blind_draw_and_now_researching_every_batch():
    merged = S.merge_overviews([_payload("1", True, 3), _payload("2", True, 4), _payload("7", False, 50)])
    assert [row["laws"] for row in merged["rung_distribution"]] == [7], "class work's sizes stay off Home's ladder"
    assert merged["study_scope"]["ladder_batches"] == ["1", "2"]
    assert {row["candidate_id"] for row in merged["active"]} == {"law-1", "law-2", "law-7"}, "Now researching is global"
    plain = S.merge_overviews([_payload("1", False, 3), _payload("2", False, 4)])
    assert [row["laws"] for row in plain["rung_distribution"]] == [7], "a folder with no blind draw reads every batch"


def test_the_top_100_box_carries_its_one_checkbox_ticked():
    page = (ROOT / "graph_scale_dynamics/resources/ui/index.html").read_text(encoding="utf-8")
    assert 'id="topClassedOut" checked' in page and "leave out classed laws" in page
