from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.services.api import study_scope as S


def _landscape(cid: str) -> dict:
    return {"campaign_id": cid, "revision": f"r{cid}", "generated_utc": "2026-12-04T09:06:00Z",
            "analysis_version": "analysis-4.0.0", "limits": {}, "score_model": {"id": "x"},
            "selection": {"headline": "one campaign"}, "counts": {"measured_candidates": 0, "tier_candidates": {"0": 0}},
            "exposure": {"opportunities": 0, "selected": 0}, "dimension_points": [], "top_candidates": []}


class _Handler:
    def __init__(self):
        self.sent = None

    def _json(self, payload, status=200):
        self.sent = (status, payload)

    def _privileged(self):
        return False


class _Fleet:
    def __init__(self, root: Path, ids: list[str]):
        self.root, self.ids, self.built, self.busy = root, ids, [], None

    def body(self, cid: str) -> Path:
        return self.root / f"landscape-{cid}.json"

    def status(self, cid: str):
        body = self.body(cid)
        meta = {"revision": f"r{cid}"} if body.is_file() else None
        return body, None, meta, 1.0 if meta else None, self.busy == cid, None

    def schedule(self, cid: str) -> bool:
        if self.busy is not None:
            return False
        self.busy = cid
        self.built.append(cid)
        return True

    def finish(self) -> str:
        cid, self.busy = self.busy, None
        self.body(cid).write_text(json.dumps(_landscape(cid)))
        return cid


def _scope(tmp_path: Path, fleet: _Fleet, monkeypatch) -> tuple[S.Scope, list]:
    merges = []
    monkeypatch.setattr(S.threading, "Thread", lambda **kw: merges.append(kw) or type("T", (), {"start": lambda self: None})())
    scope = S.Scope(batches=lambda: list(fleet.ids), landscape_status=fleet.status, schedule_landscape=fleet.schedule,
                    landscape_ttl=60.0, cached_overview=None, schedule_overview=None, overview_ttl=60.0,
                    host_snapshot=lambda: {}, incidents=lambda handler: [], cache_root=tmp_path, python="python3",
                    root=tmp_path)
    return scope, merges


def test_a_fresh_study_builds_every_batch_and_merges_them_one_after_another_without_waiting_for_the_page(tmp_path, monkeypatch):
    fleet = _Fleet(tmp_path, [str(i) for i in range(1, 9)])
    scope, merges = _scope(tmp_path, fleet, monkeypatch)
    handler = _Handler()
    scope.serve(handler, "landscape", {"meta": ["1"]})
    assert handler.sent[1]["pending"] and handler.sent[1]["waiting_for"] == fleet.ids and fleet.built == ["1"]
    for step in range(8):
        done = fleet.finish()
        assert scope.batch_done(done), "a batch the page asked for goes on to the next at once"
        assert len(fleet.built) == min(8, step + 2)
    assert fleet.built == fleet.ids and len(merges) == 1, "the last batch read starts the merge, with no request between"
    scope.serve(handler, "landscape", {"meta": ["1"]})
    assert handler.sent[1]["waiting_for"] == [] and len(merges) == 1, "a merge under way is not started twice"


def test_a_batch_read_when_nobody_has_asked_for_the_study_for_a_while_starts_nothing(tmp_path, monkeypatch):
    fleet = _Fleet(tmp_path, ["1", "2"])
    scope, merges = _scope(tmp_path, fleet, monkeypatch)
    fleet.busy = "1"
    fleet.finish()
    assert not scope.batch_done("1") and fleet.built == [] and merges == [], "no page asked: the study is not built"
    scope.serve(_Handler(), "landscape", {"meta": ["1"]})
    assert fleet.built == ["2"]
    scope.asked_at -= S.FOLLOW_SECONDS + 1
    fleet.finish()
    assert not scope.batch_done("2") and merges == [], "a page closed long ago is not followed"
    assert not scope.batch_done("9"), "a campaign outside the study's batches moves nothing"
