from __future__ import annotations

import argparse
import hashlib
import json
import sys
import threading
import time
from pathlib import Path

from graph_scale_dynamics.services.api import admin_view, deltas, freshness
from graph_scale_dynamics.services.api.law_order import LATTICE_WHO, law_rank

STUDY = "study"
CONTRACT = "gsd-study-scope-1"
TOP = 100
BLIND_TOP = 2 * TOP
_LADDER_ADDS = ("abandoned", "analysing", "attempts", "chains", "completed", "done_without_artifact", "graphs",
                "interrupted", "budget_ended_seeds", "budget_ended_laws", "running_laws", "queued_laws", "running_graphs",
                "work_past_own", "work_first_past_own", "work_by_budget",
                "running_memory_bytes",
                "analysing_laws", "queued_analyses_laws",
                "interrupted_seconds", "kappa_timed_measurements", "laws", "measured", "memory_timed_attempts",
                "probe_timed_measurements", "work_seeds_read", "queued", "queued_analyses", "running", "running_seconds", "simulations",
                "stopped", "left", "still_here", "done", "d_s_ran", "d_V_ran", "d_B_ran", "d_w_ran",
                "d_s_timed", "d_V_timed", "d_B_timed", "d_w_timed")
_LADDER_COUNTS_BY_RULE = ("stopped_by_rule", "left_by_rule", "parked_by_rule", "done_by_rule")
_LADDER_MAX = ("max_seconds", "work_units_most", "work_most_share",
               "fallback_reservation_bytes", "peak_bytes_max",
               "longest_unfinished_seconds", "running_peak_bytes")
_LADDER_MOST_RAN_UNDER = ("work_budget", "budget_seconds")
_LADDER_MIN = ("min_seconds", "peak_bytes_min")


def _add(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a + b
    if isinstance(a, dict) and isinstance(b, dict):
        return {key: (_add(a[key], b[key]) if key in a and key in b else a.get(key, b.get(key)))
                for key in {**a, **b}}
    return a if a is not None else b


LATTICE_KINDS = LATTICE_WHO
BLIND_GROUP = "A"


def _scored_at(point: dict, name: str) -> bool:
    found = point.get("law_score") or {}
    return found.get("by") in LATTICE_KINDS and found.get("chain") == name


def merge_every_chain(bodies: list[dict]) -> dict:
    names, points, counts, contract = [], {}, {}, None
    for body in bodies:
        every, cid = body.get("every_chain") or {}, str(body.get("campaign_id"))
        contract = contract or every.get("contract")
        names.extend(name for name in every.get("names") or [] if name not in names)
        for name, drawn in (every.get("points") or {}).items():
            points.setdefault(name, []).extend(dict(point, campaign_id=point.get("campaign_id") or cid)
                                               for point in drawn or [] if _scored_at(point, name))
        for name, counted in (every.get("counts") or {}).items():
            counts[name] = _add(counts[name], counted or {}) if name in counts else dict(counted or {})
    return {"contract": contract, "names": names, "points": points, "counts": counts}


def merge_landscapes(bodies: list[dict]) -> dict:
    if not bodies:
        return {"campaign_id": STUDY, "contract": CONTRACT, "batches": [], "dimension_points": [], "counts": {},
                "top_candidates": [], "blind_top_candidates": []}
    points, top, counts, blind, blind_top = [], [], {}, {}, []
    for body in bodies:
        cid = str(body.get("campaign_id"))
        points.extend(dict(point, campaign_id=point.get("campaign_id") or cid) for point in body.get("dimension_points") or [])
        rows = [dict(row, campaign_id=row.get("campaign_id") or cid) for row in body.get("top_candidates") or []]
        top.extend(rows)
        counts = _add(counts, body.get("counts") or {}) if counts else dict(body.get("counts") or {})
        if body.get("group") == BLIND_GROUP:
            blind = _add(blind, body.get("counts") or {}) if blind else dict(body.get("counts") or {})
            blind_top.extend(rows)
    first = bodies[0]
    batches = [str(b.get("campaign_id")) for b in bodies]
    selection = dict(first.get("selection") or {})
    selection["headline"] = f"all {len(batches)} batches: campaigns {', '.join(batches)}"
    ledgers = [b["gates_ledger"] for b in bodies if isinstance(b.get("gates_ledger"), dict)]
    return {**{key: first.get(key) for key in ("analysis_version", "limits", "score_model")},
            "campaign_id": STUDY, "contract": CONTRACT, "batches": batches,
            "revision": revision_of([b.get("revision") for b in bodies]),
            "generated_utc": max(str(b.get("generated_utc") or "") for b in bodies),
            "counts": counts, "blind_counts": blind,
            "blind_batches": [str(b.get("campaign_id")) for b in bodies if b.get("group") == BLIND_GROUP],
            "dimension_points": points, "refused_candidates": [],
            "selection": selection, "top_candidates": sorted(top, key=law_rank)[:TOP],
            "blind_top_candidates": sorted(blind_top, key=law_rank)[:BLIND_TOP],
            "lattice_who": list(LATTICE_WHO), "gates_ledger": merge_ledgers(ledgers),
            "every_chain": merge_every_chain(bodies)}


def merge_ledgers(ledgers: list[dict]) -> dict | None:
    if not ledgers:
        return None
    import copy
    merged = copy.deepcopy(max(ledgers, key=lambda g: int(g.get("decisions_read") or 0)))
    if not any("scored_from" in g for g in ledgers):
        return merged
    for gate, by_size in (merged.get("gates") or {}).items():
        for n, entry in by_size.items():
            theirs = [((g.get("gates") or {}).get(gate) or {}).get(n) or {} for g in ledgers]
            entry["scored"] = sum(int(e.get("scored") or 0) for e in theirs)
            best = max((e for e in theirs if e.get("best_score") is not None), key=lambda e: e["best_score"],
                       default=None)
            entry["best_score"], entry["best_law"] = (best["best_score"], best.get("best_law")) if best else (None, None)
    merged["scored_from"] = sorted({c for g in ledgers for c in g.get("scored_from") or []})
    merged["scored_at_least"] = any(g.get("scored_at_least") for g in ledgers)
    return merged


def revision_of(revisions: list) -> str:
    return hashlib.sha256("|".join(str(r) for r in revisions).encode("utf-8")).hexdigest()[:20]


_LADDER_RANGE = frozenset({"seeds_per_law", "starts_per_law"})


def _most_ran_under(numbers: list[tuple]):
    if not numbers:
        return None
    ran = any(weight for _value, weight in numbers)
    held: dict = {}
    for value, weight in numbers:
        held[value] = held.get(value, 0) + (weight if ran else 1)
    return max(sorted(held), key=lambda value: held[value])


def merge_ladder(ladders: list[list[dict]]) -> list[dict]:
    by_n: dict = {}
    for rows in ladders:
        for row in rows or []:
            by_n.setdefault(int(row.get("n") or 0), []).append(row)
    out = []
    for n in sorted(by_n):
        rows = by_n[n]
        merged = {"n": n}
        weights = [max(0, int(r.get("completed") or 0)) for r in rows]
        for key in {k for r in rows for k in r} - {"n", "budget_apart"}:
            values = [r.get(key) for r in rows]
            numbers = [(v, w) for v, w in zip(values, weights, strict=True)
                       if isinstance(v, (int, float)) and not isinstance(v, bool)]
            if key in _LADDER_ADDS or key.endswith("_total"):
                merged[key] = sum(v for v, _w in numbers) if numbers else None
            elif key in _LADDER_RANGE:
                merged[key] = min((v for v, _w in numbers), default=None)
                merged[f"{key}_most"] = max((v for v, _w in numbers), default=None)
            elif key in _LADDER_MAX:
                merged[key] = max((v for v, _w in numbers), default=None)
            elif key in _LADDER_MOST_RAN_UNDER:
                own = [(v, w) for v, w, row in zip(values, weights, rows, strict=True)
                       if isinstance(v, (int, float)) and not isinstance(v, bool) and not row.get("budget_apart")]
                merged[key] = _most_ran_under(own or numbers)
            elif key in _LADDER_MIN:
                merged[key] = min((v for v, _w in numbers), default=None)
            elif key == "max_unfinished":
                merged[key] = _the_longest_is_unfinished(rows)
            elif key == "work_budgets":
                merged[key] = sorted({int(v) for value in values for v in (value or [])})
            elif key in _LADDER_COUNTS_BY_RULE:
                total: dict = {}
                for value in values:
                    total = _add(total, value or {}) if total else dict(value or {})
                merged[key] = total
            elif numbers:
                weight = sum(w for _v, w in numbers)
                merged[key] = (sum(v * w for v, w in numbers) / weight) if weight else numbers[0][0]
            else:
                merged[key] = next((v for v in values if v is not None), None)
        out.append(merged)
    whole = sum(float(r.get("rung_seconds_total") or 0.0) for r in out)
    for row in out:
        if "compute_share" in row:
            row["compute_share"] = (float(row.get("rung_seconds_total") or 0.0) / whole) if whole else None
        row["weighted"] = "medians and percentiles weighted by the graphs each batch completed at this size"
    return out


def _the_longest_is_unfinished(rows: list[dict]) -> bool:
    timed = [r for r in rows if isinstance(r.get("max_seconds"), (int, float))]
    if not timed:
        return False
    longest = max(timed, key=lambda r: (float(r["max_seconds"]), bool(r.get("max_unfinished"))))
    return bool(longest.get("max_unfinished"))


def blind_or_every(payloads: list[dict]) -> list[dict]:
    return [p for p in payloads if p.get("blind_draw")] or list(payloads)


def merge_overviews(payloads: list[dict]) -> dict:
    first = dict(max(payloads, key=lambda p: float((p.get("dashboard_response") or {}).get("built_at") or 0.0)))
    batches = [str(p.get("campaign_id")) for p in payloads]
    first.update({
        "campaign_id": STUDY, "batches": batches, "name": f"all {len(batches)} batches",
        "status": "active" if any(p.get("status") == "active" for p in payloads) else first.get("status"),
        "rung_distribution": merge_ladder([p.get("rung_distribution") or [] for p in blind_or_every(payloads)]),
        "analysis_backlog": sum(int(p.get("analysis_backlog") or 0) for p in payloads),
        "study_scope": {"contract": CONTRACT, "batches": batches,
                        "ladder_batches": [str(p.get("campaign_id")) for p in blind_or_every(payloads)],
                        "reading": ("the study's batches together: the rung ladder of the blind draw's batches alone (of every batch where "
                                    "none is the blind draw's); the fleet's own parts, its workers' work among them, from the batch read last")}})
    for key in ("runtime_counts", "analysis_queue"):
        total: dict = {}
        for p in payloads:
            total = _add(total, p.get(key) or {}) if total else dict(p.get(key) or {})
        first[key] = total
    return first


MERGE_RETRY_SECONDS = 60.0
FOLLOW_SECONDS = 120.0
IDLE_TTL_SECONDS = 600.0


def busy(payload: dict | None) -> bool:
    if not payload or "rung_distribution" not in payload or "runtime_counts" not in payload:
        return True
    if payload.get("paused"):
        return False
    counts = payload.get("runtime_counts") or {}
    if int(counts.get("simulation_leases") or 0) or int(counts.get("analysis_leases") or 0) or any(
            str(row.get("campaign_id")) == str(payload.get("campaign_id")) for row in payload.get("active") or []):
        return True
    return any(int(row.get("running") or 0) or int(row.get("queued") or 0)
               for row in payload.get("rung_distribution") or [])


class Scope:
    def __init__(self, *, batches, landscape_status, schedule_landscape, landscape_ttl, cached_overview,
                 schedule_overview, overview_ttl, host_snapshot, incidents, cache_root: Path, python: str, root: Path,
                 overview_slots: int = 1, overview_rebuilding=lambda: 0, asked=None, on_merged=lambda: None):
        self.batches, self.landscape_status, self.schedule_landscape = batches, landscape_status, schedule_landscape
        self.landscape_ttl, self.cached_overview, self.schedule_overview = landscape_ttl, cached_overview, schedule_overview
        self.overview_ttl, self.host_snapshot, self.incidents = overview_ttl, host_snapshot, incidents
        self.overview_slots = max(1, int(overview_slots))
        self.overview_rebuilding, self.asked, self.on_merged = overview_rebuilding, asked, on_merged
        self._merged: tuple | None = None
        self.cache_root, self.python, self.root = Path(cache_root), python, root
        self.merging = threading.Lock()
        self.merge_failed: dict | None = None
        self.asked_at: float | None = None

    def _lively(self, cid) -> bool:
        return self.cached_overview is None or busy(self.cached_overview((cid, False, False))[0])

    def serve(self, handler, kind: str, query) -> None:
        (self.landscape if kind == "landscape" else self.overview)(handler, query)

    def paths(self) -> tuple[Path, Path]:
        return self.cache_root / "landscape-study.json", self.cache_root / "landscape-study.meta.json"

    def _merge_in_a_child(self, sources: list[Path], wanted: str | None = None) -> None:
        import subprocess
        import time
        body, meta = self.paths()
        try:
            done = subprocess.run([self.python, "-m", "graph_scale_dynamics.services.api.study_scope", "--out", str(body),
                                   "--meta", str(meta), *map(str, sources)], cwd=self.root, timeout=600,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=False)
            failed = done.returncode != 0
            why = (done.stderr or b"").decode("utf-8", "replace").strip().splitlines()[-1:] if failed else []
        except (OSError, subprocess.SubprocessError) as exc:
            failed, why = True, [f"{type(exc).__name__}: {exc}"]
        finally:
            self.merging.release()
        self.merge_failed = ({"revision": wanted, "at": time.monotonic(), "error": (why or ["the merge failed"])[0][:300]}
                             if failed else None)
        self.on_merged()

    def followed(self) -> bool:
        return self.asked_at is not None and time.monotonic() - self.asked_at < FOLLOW_SECONDS

    def batch_done(self, campaign_id: str) -> bool:
        if not self.followed() or str(campaign_id) not in {str(cid) for cid in self.batches() or []}:
            return False
        self.advance()
        return True

    def advance(self, admin: bool = False) -> dict | None:
        ids = self.batches() or []
        if not ids:
            return None
        metas, sources, waiting, errors, due = [], [], [], {}, []
        for place, cid in enumerate(ids):
            body_path, _meta_path, meta, age, refreshing, error = self.landscape_status(cid)
            if error and (meta is None or not body_path.is_file()):
                errors[str(cid)] = str(admin_view.refresh_error(error, admin))[:300]
            missing = meta is None or not body_path.is_file()
            ttl = self.landscape_ttl if self._lively(cid) else IDLE_TTL_SECONDS
            if (missing or age is None or age >= ttl) and not refreshing:
                due.append((not missing, -(age if age is not None else float("inf")), place, cid))
            if missing:
                waiting.append(cid)
            metas.append(meta or {})
            sources.append(body_path)
        for _built, _age, _place, cid in sorted(due):
            if self.schedule_landscape(cid):
                break
        wanted = revision_of([m.get("revision") for m in metas])
        body, meta_path = self.paths()
        try:
            have = json.loads(meta_path.read_text(encoding="utf-8")).get("revision")
        except (OSError, ValueError):
            have = None
        failed = self.merge_failed if (self.merge_failed or {}).get("revision") == wanted else None
        backing_off = failed is not None and time.monotonic() - failed["at"] < MERGE_RETRY_SECONDS
        if not waiting and have != wanted and not backing_off and self.merging.acquire(blocking=False):
            threading.Thread(target=self._merge_in_a_child, args=(sources, wanted), name="gsd-landscape-study",
                             daemon=True).start()
        return {"ids": ids, "waiting": waiting, "errors": errors, "wanted": wanted, "have": have, "failed": failed,
                "body": body}

    def landscape(self, handler, query) -> None:
        self.asked_at = time.monotonic()
        admin = handler._privileged()
        found = self.advance(admin)
        if found is None:
            handler._json({"error": "this folder's study has no batch", "campaign_id": STUDY}, 404)
            return
        ids, waiting, errors, wanted, have, failed, body = (found[key] for key in (
            "ids", "waiting", "errors", "wanted", "have", "failed", "body"))
        if (query.get("meta") or ["0"])[0] == "1":
            ready = have is not None
            handler._json({"campaign_id": STUDY, "contract": CONTRACT, "batches": ids, "revision": have,
                           "pending": not ready, "stale": have != wanted, "waiting_for": waiting,
                           **({"errors": errors} if errors else {}),
                           **({"last_refresh_error": admin_view.refresh_error(failed["error"], admin)}
                              if failed else {}),
                           "retry_after_ms": 500 if not ready or have != wanted else None}, 200 if ready else 202)
        elif body.is_file():
            handler._send_file(deltas.since_of(body, (query.get("since") or [None])[0]) or body, "application/json; charset=utf-8")
        else:
            handler._json({"campaign_id": STUDY, "pending": True, "waiting_for": waiting, "retry_after_ms": 500}, 202)

    def advance_overviews(self, ids: list | None = None) -> tuple:
        ids = list(self.batches() or []) if ids is None else ids
        payloads, stale_any, refreshing_any, oldest, failed, waiting = [], False, False, 0.0, {}, []
        rebuilding, idle = self.overview_rebuilding(), 0
        shelved = {cid: self.cached_overview((cid, False, False)) for cid in ids}
        rest = freshness.rest_seconds(self.overview_ttl, [freshness.build_seconds(held[0]) for held in shelved.values() if busy(held[0])])
        for cid in ids:
            key = (cid, False, False)
            cached, age, refreshing, error = shelved[cid]
            lively = busy(cached)
            stale = cached is None or age is None or age >= (rest if lively else IDLE_TTL_SECONDS)
            if stale and not refreshing and (lively or rebuilding < self.overview_slots):
                self.schedule_overview(key)
                refreshing, rebuilding = True, rebuilding + (0 if lively else 1)
            if lively:
                stale_any, refreshing_any = stale_any or stale, refreshing_any or refreshing
                oldest = max(oldest, age or 0.0)
            idle += 0 if lively else 1
            if error:
                failed[str(cid)] = error
            if cached is None:
                waiting.append(cid)
            else:
                payloads.append(cached)
        return payloads, stale_any, refreshing_any, oldest, failed, waiting, idle, rest

    def overview(self, handler, query) -> None:
        ids = self.batches() or []
        if not ids:
            handler._json({"error": "this folder's study has no batch", "campaign_id": STUDY}, 404)
            return
        if self.asked is not None:
            self.asked.ask(STUDY)
        payloads, stale_any, refreshing_any, oldest, failed, waiting, idle, rest = self.advance_overviews(ids)
        if not payloads:
            handler._json({"campaign_id": STUDY, "dashboard_response": {
                "pending": True, "stale": True, "refreshing": True, "retry_after_ms": 250,
                "cache_contract": "gsd-dashboard-async-cache-2", "waiting_for": waiting,
                **failures(failed, handler._privileged())}})
            return
        signature = tuple(id(found) for found in payloads)
        if self._merged is None or self._merged[0] != signature:
            self._merged = (signature, merge_overviews(payloads), [freshness.build_seconds(p) for p in payloads])
        payload, builds = dict(self._merged[1]), self._merged[2]
        payload["access"] = handler._access_payload()
        payload["system_resources"] = self.host_snapshot()
        response = dict(payload.get("dashboard_response") or {})
        response.update({"pending": False, "stale": bool(stale_any or waiting), "refreshing": bool(refreshing_any),
                         "source_age_ms": round(oldest * 1000.0, 1), "batches": len(ids), "idle_batches": idle,
                         **({"waiting_for": waiting} if waiting else {}),
                         **freshness.answer(rest, builds, self.overview_slots),
                         "retry_after_ms": 100 if stale_any else None, "incidents": self.incidents(handler),
                         "cache_contract": "gsd-dashboard-async-cache-2", **failures(failed, handler._privileged())})
        payload["dashboard_response"] = response
        handler._json(payload, 200)


def failures(failed: dict, admin: bool) -> dict:
    if not failed:
        return {}
    first = sorted(failed, key=lambda cid: (not cid.isdigit(), int(cid) if cid.isdigit() else 0, cid))[0]
    return {"last_refresh_error": admin_view.refresh_error(
                f"batch {first}: {failed[first]}" + (f" (and {len(failed) - 1} other batch(es))" if len(failed) > 1
                                                     else ""), admin),
            "refresh_errors": {cid: admin_view.refresh_error(text, admin) for cid, text in failed.items()}}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="merge the study's batches' landscapes into one file")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--meta", type=Path, required=True)
    parser.add_argument("sources", type=Path, nargs="+")
    args = parser.parse_args(argv)
    started = time.monotonic()
    merged = merge_landscapes([json.loads(path.read_text(encoding="utf-8")) for path in args.sources])
    deltas.leave_beside(args.out, deltas.read_before(args.out), merged, sum(path.stat().st_size for path in args.sources))
    for target, document in ((args.out, merged),
                             (args.meta, {"campaign_id": STUDY, "revision": merged.get("revision"),
                                          "batches": merged.get("batches"), "generated_utc": merged.get("generated_utc"),
                                          "points": len(merged.get("dimension_points") or []),
                                          "seconds": round(time.monotonic() - started, 2)})):
        partial = target.with_suffix(target.suffix + ".partial")
        partial.write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")
        partial.replace(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
