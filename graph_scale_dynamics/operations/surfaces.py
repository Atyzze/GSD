from __future__ import annotations

import time

from graph_scale_dynamics.research import closed_sheets
from graph_scale_dynamics.services.worker import quiet_phase

CONTRACT = "gsd-law-surfaces-1"
READ_SECONDS = 1.5
CLOSED, APART, NONE, UNREAD = "closed", "apart", "none", "unread"
SAID = ("what the last graph of each ended run is, told from its links alone (research/closed_sheets.py): a torus, a Klein bottle, another closed sheet, several closed sheets apart, or none, "
        "with the Betti numbers of its faces: pieces, loops that bound nothing, enclosed hollows. It has no vote in a class or a score")
JOBS_SQL = ("SELECT j.job_id, j.n, j.start, j.seed, r.compact_artifact AS compact FROM jobs j JOIN artifact_retention r ON r.artifact_hash=j.result_artifact WHERE j.kind='simulate' AND j.status='done' "
            f"AND r.compact_artifact IS NOT NULL AND j.candidate_id=? AND j.spec_json::jsonb #>> '{{execution,one_shot,{quiet_phase.REPORT_KEY}}}' IS NOT NULL ORDER BY j.n, j.start, j.seed, j.job_id")
_SEEN: dict[str, dict] = {}


def of_report(report: dict | None) -> dict:
    found = report or {}
    sheets = [one for one in found.get("sheets") or [] if one.get("name")]
    if found.get("closed") is None:
        return {"kind": UNREAD, "name": "not read", "words": found.get("words") or found.get("error") or "its record says nothing of it"}
    if not found["closed"]:
        return {"kind": NONE, "name": "no closed sheet", "betti": (found.get("off") or {}).get("betti"), "words": found.get("words")}
    if int(found.get("pieces") or 1) > 1:
        return {"kind": APART, "name": f"{int(found['pieces'])} closed sheets apart", "words": found.get("words")}
    [one] = sheets
    size = None if one.get("width") is None else f"{one['width']} round, {one['length']:g} long"
    return {"kind": CLOSED, "name": one["name"], "faces": one.get("faces"), "betti": one.get("betti"), "size": size, "words": found.get("words")}


def _read(blobs, compact: str) -> dict:
    terminal = blobs.get_json(compact, verify=True).get("rung_terminal") or {}
    return of_report((terminal.get("quiet") or {}).get("report"))


def grouped(runs: list[dict]) -> list[dict]:
    order, sizes = (CLOSED, APART, NONE, UNREAD), {}
    for run in runs:
        kinds = sizes.setdefault(int(run["n"]), {})
        one = kinds.setdefault((run["kind"], run["name"], run.get("faces")), {"kind": run["kind"], "name": run["name"], "faces": run.get("faces"), "runs": 0, "betti": run.get("betti") if run["kind"] == CLOSED else None, "starts": {}, "sizes": {}})
        one["runs"] += 1
        one["starts"][run["start"]] = one["starts"].get(run["start"], 0) + 1
        if run.get("size"):
            one["sizes"][run["size"]] = one["sizes"].get(run["size"], 0) + 1
    return [{"n": n, "ended": sum(one["runs"] for one in kinds.values()), "closed": sum(one["runs"] for one in kinds.values() if one["kind"] in (CLOSED, APART)),
             "kinds": sorted(kinds.values(), key=lambda one: (order.index(one["kind"]), -one["runs"], one["name"]))} for n, kinds in sorted(sizes.items())]


def of_law(repo, blobs, law: str, *, folder: str = "", clock=time.monotonic) -> dict | None:
    if blobs is None or getattr(repo, "conn", None) is None:
        return None
    held, begun, runs, left = _SEEN.setdefault(folder, {}), clock(), [], 0
    for row in map(dict, repo.conn.execute(JOBS_SQL, (str(law),)).fetchall()):
        job = str(row["job_id"])
        if job not in held:
            if clock() - begun > READ_SECONDS:
                left += 1
                continue
            try:
                held[job] = _read(blobs, str(row["compact"]))
            except (KeyError, OSError, TypeError, ValueError) as failed:
                held[job] = {"kind": UNREAD, "name": "not read", "words": f"{type(failed).__name__}: {failed}"[:200]}
        runs.append(dict(held[job], n=int(row["n"]), start=str(row["start"])))
    return None if not runs and not left else {"contract": CONTRACT, "read_by": closed_sheets.CONTRACT, "said": SAID, "sizes": grouped(runs), "left": left}


__all__ = ["APART", "CLOSED", "CONTRACT", "JOBS_SQL", "NONE", "READ_SECONDS", "SAID", "UNREAD", "grouped", "of_law", "of_report"]
