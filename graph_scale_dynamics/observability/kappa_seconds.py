from __future__ import annotations

import hashlib
import json
import time

FLAG_PREFIX = "kappa_seconds:"
KAPPA_SECONDS_CONTRACT = "gsd-kappa-seconds-3"
SCAN_LIMIT = 2000
SCAN_INTERVAL_SECONDS = 30.0
SAMPLE_SIZE = 201
_LAST_SCAN: dict[str, float] = {}


def _key(campaign_id: str) -> str:
    return FLAG_PREFIX + str(campaign_id)


def _load(repo, campaign_id: str) -> dict:
    try:
        state = json.loads(repo.get_flag(_key(campaign_id), "") or "{}")
    except (TypeError, ValueError):
        state = {}
    if state.get("contract") != KAPPA_SECONDS_CONTRACT:
        state = {"contract": KAPPA_SECONDS_CONTRACT, "cursor": ["", ""], "rungs": {}}
    return state


def _slot(campaign_id: str, n: int, count: int) -> int:
    digest = hashlib.sha256(f"{campaign_id}:{n}:{count}".encode()).digest()
    return int.from_bytes(digest[:8], "big") % count


def add(state: dict, campaign_id: str, n: int, seconds: float) -> None:
    rung = state["rungs"].setdefault(str(int(n)), {"count": 0, "sum": 0.0, "sample": []})
    rung["count"] += 1
    rung["sum"] = round(rung["sum"] + float(seconds), 6)
    if len(rung["sample"]) < SAMPLE_SIZE:
        rung["sample"].append(round(float(seconds), 6))
    else:
        j = _slot(campaign_id, int(n), rung["count"])
        if j < SAMPLE_SIZE:
            rung["sample"][j] = round(float(seconds), 6)


def scan(repo, campaign_id: str, *, now: float | None = None, limit: int = SCAN_LIMIT) -> int:
    clock = time.monotonic() if now is None else float(now)
    if clock - _LAST_SCAN.get(str(campaign_id), -1e18) < SCAN_INTERVAL_SECONDS:
        return 0
    _LAST_SCAN[str(campaign_id)] = clock
    state = _load(repo, campaign_id)
    after_utc, after_id = state["cursor"]
    rows = repo.conn.execute(
        "SELECT m.analysis_id, m.created_utc, m.n, (m.metrics_json::jsonb #>> '{probe_seconds,kappa}') AS kappa, "
        "(m.metrics_json::jsonb #>> '{health,rung_terminal,work,units}') AS work, "
        "(m.metrics_json::jsonb #>> '{health,rung_terminal,work,budget}') AS budget, "
        "(m.metrics_json::jsonb #>> '{health,rung_terminal,work,first_chunk,units}') AS first_units "
        "FROM (SELECT analysis_id FROM measurements WHERE campaign_id=? AND (created_utc, analysis_id) > (?, ?) "
        "ORDER BY created_utc, analysis_id LIMIT ?) AS page "
        "JOIN measurements m ON m.campaign_id=? AND m.analysis_id=page.analysis_id "
        "ORDER BY m.created_utc, m.analysis_id",
        (str(campaign_id), str(after_utc), str(after_id), int(limit), str(campaign_id))).fetchall()
    counted = 0
    for row in rows:
        state["cursor"] = [str(row["created_utc"]), str(row["analysis_id"])]
        note_work(state, int(row["n"]), row["work"], budget=row["budget"], first=row["first_units"])
        try:
            seconds = float(row["kappa"]) if row["kappa"] is not None else None
        except (TypeError, ValueError):
            seconds = None
        if seconds is None:
            continue
        add(state, str(campaign_id), int(row["n"]), seconds)
        counted += 1
    if rows:
        repo.set_flag(_key(campaign_id), json.dumps(state, separators=(",", ":")))
    return counted


def _units(value) -> int | None:
    try:
        return int(float(value)) if value is not None else None
    except (TypeError, ValueError):
        return None


def note_work(state: dict, n: int, work, *, budget=None, first=None) -> None:
    units = _units(work)
    if units is None:
        return
    rung = state["rungs"].setdefault(str(int(n)), {"count": 0, "sum": 0.0, "sample": []})
    rung["work_most"] = max(int(rung.get("work_most") or 0), units)
    own, first_units = _units(budget), _units(first)
    if own:
        rung["work_most_share"] = round(max(float(rung.get("work_most_share") or 0.0), units / own), 4)
        rung["work_budgets"] = sorted(set(rung.get("work_budgets") or []) | {own})
        counts = rung.setdefault("work_by_budget", {})
        counts[str(own)] = int(counts.get(str(own)) or 0) + 1
        if units > own:
            rung["work_past_own"] = int(rung.get("work_past_own") or 0) + 1
        if first_units is not None and first_units > own:
            rung["work_first_past_own"] = int(rung.get("work_first_past_own") or 0) + 1
    rung["work_seeds"] = int(rung.get("work_seeds") or 0) + 1
    kept = rung.setdefault("work_sample", [])
    if len(kept) < SAMPLE_SIZE:
        kept.append(units)
    else:
        j = _slot("work", int(n), rung["work_seeds"])
        if j < SAMPLE_SIZE:
            kept[j] = units


def _at(sample: list, share: float):
    return sample[min(len(sample) - 1, int(share * len(sample)))] if sample else None


def work_band(rung: dict) -> dict:
    work = sorted(int(units) for units in rung.get("work_sample") or [])
    return {"work_units_p05": _at(work, 0.05), "work_units_median": _at(work, 0.5), "work_units_p95": _at(work, 0.95)}


def ladder_cells(repo, campaign_id: str) -> dict[int, dict]:
    state = _load(repo, campaign_id)
    out = {}
    for n, rung in state["rungs"].items():
        sample = sorted(rung.get("sample") or [])
        median = (sample[len(sample) // 2] if len(sample) % 2 else
                  (sample[len(sample) // 2 - 1] + sample[len(sample) // 2]) / 2) if sample else None
        tail = (lambda q: round(sample[min(len(sample) - 1, int(q * len(sample)))], 3) if sample else None)
        out[int(n)] = {"kappa_median_seconds": None if median is None else round(median, 3),
                       "kappa_p05_seconds": tail(0.05), "kappa_p95_seconds": tail(0.95),
                       "kappa_seconds_total": round(float(rung.get("sum") or 0.0), 1),
                       "kappa_timed_measurements": int(rung.get("count") or 0),
                       "work_units_most": rung.get("work_most"), "work_seeds_read": int(rung.get("work_seeds") or 0),
                       "work_most_share": rung.get("work_most_share"),
                       "work_budgets": list(rung.get("work_budgets") or []),
                       "work_by_budget": dict(rung.get("work_by_budget") or {}),
                       "work_past_own": int(rung.get("work_past_own") or 0),
                       "work_first_past_own": int(rung.get("work_first_past_own") or 0),
                       **work_band(rung)}
    return out
