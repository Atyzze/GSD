from __future__ import annotations

from graph_scale_dynamics.observability import incidents
from graph_scale_dynamics.services.api import admin_view, freshness, study_scope

CACHE_CONTRACT = "gsd-dashboard-async-cache-2"


class Overviews:
    def __init__(self, shelf, study, asked, *, ttl: float, ttl_paused: float, host_snapshot):
        self.shelf, self.study, self.asked = shelf, study, asked
        self.ttl, self.ttl_paused, self.host_snapshot = float(ttl), float(ttl_paused), host_snapshot

    def _rest(self, cached: dict | None) -> float:
        if (cached or {}).get("paused"):
            return self.ttl_paused
        return freshness.rest_seconds(self.ttl, [freshness.build_seconds(cached)])

    def advance(self, campaign_id: str) -> tuple:
        key = (str(campaign_id), False, False)
        cached, age, refreshing, error = self.shelf.read(key)
        rest = self._rest(cached)
        stale = cached is None or age is None or age >= rest
        if stale and not refreshing:
            self.shelf.schedule(key)
            refreshing = True
        return cached, age, refreshing, error, rest, stale

    def keep(self) -> None:
        for key in self.asked.still():
            if key == study_scope.STUDY:
                self.study.advance_overviews()
            else:
                self.advance(key)

    def get(self, handler, campaign_id: str) -> None:
        self.asked.ask(campaign_id)
        cached, age, refreshing, error, rest, stale = self.advance(campaign_id)
        said = {"refreshing": bool(refreshing), "cache_contract": CACHE_CONTRACT,
                "last_refresh_error": admin_view.refresh_error(error, handler._privileged()),
                "incidents": admin_view.incidents(incidents.recent(4), handler._privileged())}
        if cached is None:
            handler._json({"campaign_id": str(campaign_id), "access": handler._access_payload(),
                           "dashboard_response": {"pending": True, "stale": True, "retry_after_ms": 100, **said}})
            return
        response = {**(cached.get("dashboard_response") or {}), "pending": False, "stale": bool(stale),
                    "source_age_ms": None if age is None else round(age * 1000.0, 1),
                    **freshness.answer(rest, [freshness.build_seconds(cached)], 1),
                    "retry_after_ms": 100 if stale else None, **said}
        payload = {**cached, "access": handler._access_payload(), "system_resources": self.host_snapshot(),
                   "dashboard_response": response}
        handler._json(payload, 404 if "error" in payload else 200)
