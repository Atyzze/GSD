from __future__ import annotations

import hashlib
import json
import threading
import time
from collections import OrderedDict

CONTRACT = "gsd-law-now-1"
SAID = ("one law's stamp: a digest of what its page is drawn from (its jobs, probes, summaries, films and decisions by their "
        "states and counts, and the rows of the study's state it reads by their own digests), read in one short query, so an "
        "open page asks every second and reads the law again only when the stamp moved")
KEPT_LAWS = 48
KEPT_SECONDS = 60.0
HERE = "campaign_id IN (SELECT campaign_id FROM campaigns) AND candidate_id=?"
STAMP_SQL = (
    "SELECT "
    f"(SELECT string_agg(s, ',' ORDER BY s) FROM (SELECT status || ':' || COUNT(*) || ':' || SUM(lease_generation) || ':' || "
    f"MAX(updated_utc) AS s FROM jobs WHERE {HERE} GROUP BY status) j) AS jobs, "
    f"(SELECT string_agg(s, ',' ORDER BY s) FROM (SELECT status || ':' || COUNT(*) || ':' || MAX(updated_utc) AS s "
    f"FROM analysis_queue WHERE {HERE} GROUP BY status) q) AS probes, "
    f"(SELECT COUNT(*) || ':' || COALESCE(MAX(created_utc),'') FROM rung_summaries WHERE {HERE}) AS rungs, "
    f"(SELECT string_agg(state || ':' || updated_utc, ',' ORDER BY campaign_id) FROM campaign_candidates WHERE {HERE}) AS states, "
    f"(SELECT string_agg(auxiliary_attempt_id || ':' || status || ':' || COALESCE(started_utc,''), ',' ORDER BY auxiliary_attempt_id) "
    f"FROM auxiliary_attempts WHERE {HERE}) AS films, "
    "(SELECT string_agg(key || ':' || digest, ',' ORDER BY key) FROM study_state) AS study, "
    "(SELECT value::jsonb #>> ARRAY['contenders', ?] FROM control WHERE key=? AND left(value,1)='{') AS pushed")
GOING_SQL = (f"SELECT (SELECT COUNT(*) FROM jobs WHERE {HERE} AND status='leased') "
             f"+ (SELECT COUNT(*) FROM analysis_queue WHERE {HERE} AND status IN ('queued','leased')) AS c")

_LOCK = threading.Lock()
_KEPT: OrderedDict[tuple, tuple[str, float, dict]] = OrderedDict()


def stamp(repo, law: str) -> str:
    from graph_scale_dynamics.operations import focus
    law = str(law)
    row = dict(repo.conn.execute(STAMP_SQL, (law,) * 6 + (focus.FLAG,)).fetchone())
    return hashlib.sha256(json.dumps(dict(row, law=law), sort_keys=True).encode("utf-8")).hexdigest()[:24]


def going(repo, law: str) -> bool:
    return int(repo.conn.execute(GOING_SQL, (str(law),) * 2).fetchone()["c"]) > 0


def reading(repo, law: str) -> dict:
    from graph_scale_dynamics.operations import films
    open_films = [film for film in films.films_of(repo, str(law)) if film["status"] in films.OPEN]
    keys = ("attempt", "status", "start", "n", "seed", "left", "waits", "expected")
    return {"contract": CONTRACT, "law": str(law), "stamp": stamp(repo, law),
            "films": [{key: film.get(key) for key in keys} for film in films.timed(repo, open_films)]}


def kept(repo, law: str, campaign: str | None, read, *, clock=time.monotonic) -> dict:
    key, now_stamp = (str(getattr(repo, "db_target", "")), str(law), str(campaign or "")), stamp(repo, law)
    with _LOCK:
        held = _KEPT.get(key)
        if held is not None and held[0] == now_stamp and clock() - held[1] < KEPT_SECONDS:
            _KEPT.move_to_end(key)
            return dict(held[2], stamp=now_stamp)
    found = read()
    if not going(repo, law) and not any(film.get("status") in ("submitted", "running") for film in (found.get("films") or {}).get("films") or []):
        with _LOCK:
            _KEPT[key] = (now_stamp, clock(), found)
            while len(_KEPT) > KEPT_LAWS:
                _KEPT.popitem(last=False)
    return dict(found, stamp=now_stamp)


__all__ = ["CONTRACT", "KEPT_LAWS", "KEPT_SECONDS", "SAID", "going", "kept", "reading", "stamp"]
