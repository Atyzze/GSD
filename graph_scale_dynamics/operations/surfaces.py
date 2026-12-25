from __future__ import annotations

import json
import time

from graph_scale_dynamics.domain.names import TWINS
from graph_scale_dynamics.research import closed_sheets
from graph_scale_dynamics.services.worker import quiet_phase

CONTRACT, FOLDER_CONTRACT = "gsd-law-surfaces-1", "gsd-folder-surfaces-1"
READ_SECONDS = 1.5
CLOSED, APART, NONE, UNREAD = "closed", "apart", "none", "unread"
SAID = ("what the last graph of each ended run is, told from its links alone (research/closed_sheets.py): a torus, a Klein bottle, another closed sheet, several closed sheets apart, or none, "
        "with the Betti numbers of its faces: pieces, loops that bound nothing, enclosed hollows. It has no vote in a class or a score")
FOLDER_SAID = "every law of this folder whose ended runs were looked at by their links, the ones that close out of nothing (from the empty or the random start) first; how each run is told: "
FOLDER_SQL = ("SELECT j.job_id, j.candidate_id AS law, j.n, j.start, j.seed, r.compact_artifact AS compact FROM jobs j JOIN artifact_retention r ON r.artifact_hash=j.result_artifact WHERE j.kind='simulate' AND j.status='done' "
              f"AND r.compact_artifact IS NOT NULL AND j.spec_json::jsonb #>> '{{execution,one_shot,{quiet_phase.REPORT_KEY}}}' IS NOT NULL")
ORDER_SQL = " ORDER BY j.n, j.start, j.seed, j.job_id"
JOBS_SQL = FOLDER_SQL + " AND j.candidate_id=?" + ORDER_SQL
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


def _runs(rows, blobs, folder: str, clock) -> tuple[list[dict], int]:
    held, begun, runs, left = _SEEN.setdefault(folder, {}), clock(), [], 0
    for row in map(dict, rows):
        job = str(row["job_id"])
        if job not in held:
            if clock() - begun > READ_SECONDS:
                left += 1
                continue
            try:
                held[job] = _read(blobs, str(row["compact"]))
            except (KeyError, OSError, TypeError, ValueError) as failed:
                held[job] = {"kind": UNREAD, "name": "not read", "words": f"{type(failed).__name__}: {failed}"[:200]}
        runs.append(dict(held[job], law=str(row.get("law")), n=int(row["n"]), start=str(row["start"])))
    return runs, left


def of_law(repo, blobs, law: str, *, folder: str = "", clock=time.monotonic) -> dict | None:
    if blobs is None or getattr(repo, "conn", None) is None:
        return None
    runs, left = _runs(repo.conn.execute(JOBS_SQL, (str(law),)).fetchall(), blobs, folder, clock)
    return None if not runs and not left else {"contract": CONTRACT, "read_by": closed_sheets.CONTRACT, "said": SAID, "sizes": grouped(runs), "left": left}


def grown_of(size: dict) -> dict:
    closed = {start: sum(one["starts"].get(start, 0) for one in size["kinds"] if one["kind"] in (CLOSED, APART)) for start in TWINS}
    ended = {start: sum(one["starts"].get(start, 0) for one in size["kinds"]) for start in TWINS}
    return {start: [closed[start], ended[start]] for start in TWINS if ended[start]}


def asked(repo) -> bool:
    if getattr(repo, "conn", None) is None:
        return False
    return any(((json.loads(row["spec_json"] or "{}").get("limits") or {}).get(quiet_phase.REPORT_KEY)) is not None for row in map(dict, repo.conn.execute("SELECT spec_json FROM campaigns").fetchall()))


def of_folder(repo, blobs, *, folder: str = "", clock=time.monotonic) -> dict:
    out = {"contract": FOLDER_CONTRACT, "read_by": closed_sheets.CONTRACT, "said": FOLDER_SAID + SAID, "asked": asked(repo), "laws": [], "left": 0, "none": 0}
    if blobs is None or not out["asked"]:
        return out
    runs, left = _runs(repo.conn.execute(FOLDER_SQL + ORDER_SQL).fetchall(), blobs, folder, clock)
    by_law: dict[str, list[dict]] = {}
    for run in runs:
        by_law.setdefault(run["law"], []).append(run)
    laws = [{"law": law, "sizes": [dict(size, grown=grown_of(size)) for size in grouped(own)]} for law, own in by_law.items()]
    closing = [one for one in laws if any(size["closed"] for size in one["sizes"])]

    def rank(one: dict) -> tuple:
        grown = [(size["n"], sum(closed for closed, _ended in size["grown"].values())) for size in one["sizes"]]
        return (-max((n for n, closed in grown if closed), default=0), -sum(closed for _n, closed in grown), -sum(size["closed"] for size in one["sizes"]), one["law"])
    return dict(out, laws=sorted(closing, key=rank), left=left, none=len(laws) - len(closing))


__all__ = ["APART", "CLOSED", "CONTRACT", "FOLDER_CONTRACT", "FOLDER_SQL", "JOBS_SQL", "NONE", "READ_SECONDS", "SAID", "UNREAD", "asked", "grouped", "grown_of", "of_folder", "of_law", "of_report"]
