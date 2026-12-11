from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.services.api import study_scope as S


class _Handler:
    def __init__(self):
        self.sent = None

    def _json(self, payload, code=200):
        self.sent = (code, payload)

    def _privileged(self):
        return False

    def _access_payload(self):
        return {"link": "none"}


def _payload(cid: str, *, running: int = 0, queued: int = 0) -> dict:
    return {"campaign_id": cid, "status": "active", "active": [], "runtime_counts": {},
            "rung_distribution": [{"n": 64, "running": running, "queued": queued}],
            "dashboard_response": {"build_ms": 800.0}}


def _scope(tmp_path, kept: dict, scheduled: list, rebuilding: int = 0, landscapes: list | None = None):
    body = tmp_path / "landscape.json"
    body.write_text("{}")
    return S.Scope(batches=lambda: list(kept),
                   landscape_status=lambda cid: (body, None, {"revision": f"r{cid}"}, kept[cid][1], False, None),
                   schedule_landscape=lambda cid: (landscapes if landscapes is not None else []).append(cid) or True,
                   landscape_ttl=16.0, cached_overview=lambda key: (*kept[key[0]], False, None),
                   schedule_overview=lambda key: scheduled.append(key[0]), overview_ttl=4.0, host_snapshot=lambda: {},
                   incidents=lambda handler: [], cache_root=tmp_path, python="python3",
                   root=Path(__file__).resolve().parents[2], overview_slots=3, overview_rebuilding=lambda: rebuilding)


def test_a_busy_campaign_is_rebuilt_each_tick_and_an_idle_one_every_ten_minutes(tmp_path):
    kept = {"1": (_payload("1", running=2), 5.0), "2": (_payload("2"), 120.0), "3": (_payload("3", queued=4), 2.0)}
    kept.update({str(i): (_payload(str(i)), 300.0) for i in range(4, 366)})
    scheduled: list = []
    handler = _Handler()
    _scope(tmp_path, kept, scheduled).serve(handler, "overview", {})
    assert scheduled == ["1"], f"only the busy campaign past its tick is rebuilt: {scheduled[:8]}"
    code, said = handler.sent
    response = said["dashboard_response"]
    assert code == 200 and response["batches"] == 365 and response["idle_batches"] == 363
    assert response["source_age_ms"] == 5000.0, "an idle campaign's age is not the study's staleness"


def test_idle_campaigns_due_again_trickle_in_beside_the_busy_ones(tmp_path):
    kept = {"1": (_payload("1", running=1), 9.0)}
    kept.update({str(i): (_payload(str(i)), 700.0) for i in range(2, 300)})
    scheduled: list = []
    _scope(tmp_path, kept, scheduled, rebuilding=1).serve(_Handler(), "overview", {})
    assert scheduled[0] == "1" and len(scheduled) == 3, f"the busy one, then idle ones up to the turns: {scheduled}"
    scheduled.clear()
    _scope(tmp_path, kept, scheduled, rebuilding=3).serve(_Handler(), "overview", {})
    assert scheduled == ["1"], "with every turn taken, no idle rebuild is queued behind them"


def test_the_study_is_merged_once_until_a_snapshot_changes(tmp_path, monkeypatch):
    kept = {str(i): (_payload(str(i)), 1.0) for i in range(1, 50)}
    merged: list = []
    real = S.merge_overviews
    monkeypatch.setattr(S, "merge_overviews", lambda payloads: merged.append(len(payloads)) or real(payloads))
    scope = _scope(tmp_path, kept, [])
    for _ in range(5):
        scope.serve(_Handler(), "overview", {})
    assert merged == [49]
    kept["7"] = (_payload("7", running=1), 0.5)
    scope.serve(_Handler(), "overview", {})
    assert merged == [49, 49]


def test_a_study_answers_with_the_campaigns_it_has_while_others_are_first_built(tmp_path):
    kept = {"1": (_payload("1"), 1.0), "2": (None, None)}
    scheduled: list = []
    handler = _Handler()
    _scope(tmp_path, kept, scheduled).serve(handler, "overview", {})
    response = handler.sent[1]["dashboard_response"]
    assert response["pending"] is False and response["stale"] is True and response["waiting_for"] == ["2"]
    assert scheduled == ["2"]


def test_an_idle_campaign_s_landscape_waits_its_ten_minutes(tmp_path):
    kept = {"1": (_payload("1", running=1), 20.0), "2": (_payload("2"), 120.0)}
    landscapes: list = []
    _scope(tmp_path, kept, [], landscapes=landscapes).advance()
    assert landscapes == ["1"]
