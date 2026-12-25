from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def test_an_extend_only_campaign_is_never_a_proposal_target():
    from graph_scale_dynamics.services.proposer.main import proposal_targets

    actives = [{"campaign_id": "1", "spec": {"search": {"extend_only": True}}},
               {"campaign_id": "2", "spec": {}}]
    assert [c["campaign_id"] for c in proposal_targets(actives)] == ["2"]


def test_extend_only_is_the_only_switch_left():
    from graph_scale_dynamics.services.proposer.main import proposal_targets

    """498 retired `GSD_PROPOSE_ALL_ACTIVE`, so extend-only composes with nothing.

    Two switches applied in order was the design; the outer one was an
    environment variable that silenced a whole campaign, and the operator met
    that failure on their own fleet. One switch, per campaign, on the record.
    """
    actives = [{"campaign_id": "1", "spec": {"search": {"extend_only": True}}},
               {"campaign_id": "2", "spec": {}}]
    assert [c["campaign_id"] for c in proposal_targets(actives)] == ["2"]


@pytest.mark.parametrize("campaign,expected", [
    ({"campaign_id": "a", "extend_only": "1"}, True),
    ({"campaign_id": "a", "extend_only": "true"}, True),
    ({"campaign_id": "a", "extend_only": "0"}, False),
    ({"campaign_id": "a"}, False),
    ({"campaign_id": "a", "spec": '{"search":{"extend_only":true}}'}, True),
    ({"campaign_id": "a", "spec": "not json"}, False),
])
def test_extend_only_is_read_from_the_row_or_the_spec(campaign, expected):
    from graph_scale_dynamics.services.proposer.main import extend_only

    assert extend_only(campaign) is expected


def test_the_banner_says_which_campaigns_stopped_proposing():
    from graph_scale_dynamics.services.proposer.main import proposal_target_banner

    line = proposal_target_banner([{"campaign_id": "1",
                                    "spec": {"search": {"extend_only": True}}}])
    assert "extend-only" in line and "1" in line
    assert "continuations and deeper rungs continue" in line


def test_the_engine_is_declared_so_uv_sync_cannot_delete_it():
    import tomllib

    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert "gsd-engine-rs" in config["project"]["dependencies"]
    assert config["tool"]["uv"]["sources"]["gsd-engine-rs"] == {"path": "engines/engine_rs"}
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8")
    assert "gsd-engine-rs" in lock
