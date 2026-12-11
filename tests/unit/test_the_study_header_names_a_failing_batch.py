from __future__ import annotations

from graph_scale_dynamics.services.api import study_scope


class _Handler:
    def __init__(self):
        self.sent: list[tuple[int, dict]] = []

    def _json(self, payload, code=200):
        self.sent.append((code, payload))

    def _privileged(self):
        return False

    def _access_payload(self):
        return {}


def test_a_batch_whose_snapshot_cannot_be_built_is_named_not_hidden_as_warming(tmp_path):
    def cached(key):
        if key[0] == "1":
            return {"campaign_id": "1", "active": [], "dashboard_response": {"build_ms": 800}}, 1.0, False, None
        return None, None, False, "dashboard database capacity busy"

    scheduled: list = []
    scope = study_scope.Scope(batches=lambda: ["1", "2"], landscape_status=None, schedule_landscape=None,
                              landscape_ttl=60.0, cached_overview=cached, schedule_overview=scheduled.append,
                              overview_ttl=4.0, host_snapshot=lambda: {}, incidents=lambda handler: [],
                              cache_root=tmp_path, python="python3", root=tmp_path)
    handler = _Handler()
    scope.overview(handler, {})
    code, payload = handler.sent[-1]
    response = payload["dashboard_response"]
    assert code == 200 and response["pending"] is False and response["stale"] is True
    assert response["waiting_for"] == ["2"], "the study answers with the batch it has and names the one it lacks"
    assert response["last_refresh_error"] == "batch 2: dashboard database capacity busy", response
    assert response["refresh_errors"] == {"2": "dashboard database capacity busy"}
    assert scheduled == [("2", False, False)], "the missing batch is asked for again"
