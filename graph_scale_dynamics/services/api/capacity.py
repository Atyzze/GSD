from __future__ import annotations

import json
import os
from urllib.parse import parse_qs, urlparse

from graph_scale_dynamics.db import pool as db_pool
from graph_scale_dynamics.observability.console import iso_utc_now
from graph_scale_dynamics.services import dashboard_record, door
from graph_scale_dynamics.services.api import dashboard_limit, deltas, events
from graph_scale_dynamics.services.api.answer_cache import ANSWERS

CONTRACT = "gsd-capacity-1"
PARTS = ["api", "capacity"]
CONTROL_CONCURRENCY = 2
READING = ("what the dashboard holds now: each pool of database slots (in use, waiting, refused since the start, the "
           "oldest holder), its database connections, the API's request threads, the open event streams, the shared "
           "answers and each snapshot (kept, being rebuilt, failing); the web process adds its own connections")


def request_threads(server) -> dict | None:
    return door.load(server)


def record_of(handler):
    return getattr(getattr(handler, "server", None), "record", None)


def rows_asked(handler) -> bool:
    return (parse_qs(urlparse(str(getattr(handler, "path", "") or "")).query).get("rows") or [""])[0] in ("1", "all")


def heard(handler, open_repo, service: str) -> bool:
    try:
        length = int(handler.headers.get("Content-Length", 0))
        body = json.loads(handler.rfile.read(length).decode() or "{}")
        names = [str(n) for n in (body.get("modules") or [])]
        changed = False
        if "modules" in body or "record" not in body:
            with open_repo() as repo:
                changed = repo.publish_runtime_imports(service, names=names)
        rows = [row for row in (body.get("record") or []) if isinstance(row, dict)]
        record = record_of(handler)
        if rows and record is not None:
            record.keep(service, rows)
        handler._json({"service": service, "modules": len(names), "changed": bool(changed), "record": len(rows)})
    except Exception as exc:
        handler._json({"error": f"{type(exc).__name__}: {exc}"}, 500)
    return True


def in_order(campaign_id) -> tuple:
    text = str(campaign_id)
    return (not text.isdigit(), int(text) if text.isdigit() else 0, text)


class View:
    def __init__(self, dashboard, pool, overviews, landscapes, heavy, parts=None):
        control = max(1, int(os.environ.get("GSD_DASHBOARD_CONTROL_CONCURRENCY", CONTROL_CONCURRENCY)))
        self.dashboard, self.control, self.pool = dashboard, dashboard_limit.Slots(control, "control"), pool
        self.landscapes, self.heavy, self.parts = landscapes, heavy, parts
        self.shelves = {overviews.name: overviews}

    def lend(self, make):
        with db_pool.borrowing(self.pool):
            return make()

    def controlled(self) -> None:
        self.control.release()
        for name, shelf in self.shelves.items():
            if name != "overview":
                shelf.mark_stale()

    def shelve(self, *shelves) -> None:
        for shelf in shelves:
            self.shelves[shelf.name] = shelf

    def refreshing(self) -> dict:
        return {"overviews": sorted((key[0] for key in self.shelves["overview"].refreshing()), key=in_order),
                "landscapes": sorted(list(self.landscapes), key=in_order),
                "heavy": sorted((key[0] for key in list(self.heavy)), key=in_order)}

    def payload(self, handler) -> dict:
        return {"contract": CONTRACT, "sampled_utc": iso_utc_now(), "reading": READING,
                "slots": {"dashboard": self.dashboard.snapshot(), "control": self.control.snapshot()},
                "pool": None if self.pool is None else self.pool.snapshot(),
                "request_threads": request_threads(getattr(handler, "server", None)),
                "event_streams": {"limit": events.MOST, "open": events.open_count()},
                "answers": ANSWERS.snapshot(), "refreshing": self.refreshing(), "deltas": deltas.HELD.snapshot(),
                "kept_parts": None if self.parts is None else self.parts.snapshot(),
                "snapshots": {name: shelf.snapshot() for name, shelf in sorted(self.shelves.items())},
                **recorded(record_of(handler), rows_asked(handler))}


def recorded(record, rows: bool) -> dict:
    if record is None:
        return {"record": None}
    said = {"record": record.summary()}
    if rows:
        said["record_rows"] = {"contract": dashboard_record.CONTRACT, "reading": dashboard_record.READING,
                               "rows": record.every_row()}
    return said
