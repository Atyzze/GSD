from __future__ import annotations

import time

from graph_scale_dynamics.domain.seeds import STEADY_SQL
from graph_scale_dynamics.operations import surfaces

CONTRACT, FOLDER_CONTRACT = "gsd-law-seen-1", "gsd-folder-seen-1"
RAN_SQL = ("SELECT candidate_id AS law, n, SUM(CASE WHEN status='done' AND start<>'square' THEN 1 ELSE 0 END) AS ended, SUM(CASE WHEN status='done' AND start='square' THEN 1 ELSE 0 END) AS from_the_grid, "
           f"SUM(CASE WHEN status='leased' THEN 1 ELSE 0 END) AS under_way FROM jobs WHERE kind='simulate' AND {STEADY_SQL} AND status IN ('done','leased')")
OF_ONE, BY_SIZE = " AND candidate_id=?", " GROUP BY candidate_id, n ORDER BY candidate_id, n"

NEVER = {"ended": {}, "from_the_grid": 0, "under_way": 0}


def _ran(rows) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for row in map(dict, rows):
        own = out.setdefault(str(row["law"]), dict(NEVER, ended={}))
        for key in ("under_way", "from_the_grid"):
            own[key] += int(row[key] or 0)
        if int(row["ended"] or 0):
            own["ended"][str(int(row["n"]))] = int(row["ended"])
    return out


def ran(repo, law: str) -> dict | None:
    if getattr(repo, "conn", None) is None:
        return None
    return _ran(repo.conn.execute(RAN_SQL + OF_ONE + BY_SIZE, (str(law),)).fetchall()).get(str(law), dict(NEVER, ended={}))


def _short(sizes: list[dict]) -> list[dict]:
    return [{"n": size["n"], "kinds": [{key: one[key] for key in ("kind", "name", "starts")} for one in size["kinds"]]} for size in sizes]


def of_law(repo, blobs, law: str, *, folder: str = "", clock=time.monotonic) -> dict:
    found = surfaces.of_law(repo, blobs, law, folder=folder, clock=clock)
    return {"contract": CONTRACT, "law": str(law), "ran": ran(repo, law), "surfaces": None if found is None else {"sizes": _short(found["sizes"]), "left": found["left"]}}


def of_folder(repo, blobs, *, folder: str = "", clock=time.monotonic) -> dict:
    laws = {law: {"ran": own} for law, own in _ran(repo.conn.execute(RAN_SQL + BY_SIZE).fetchall()).items()}
    left, by_law = 0, {}
    if blobs is not None and surfaces.asked(repo):
        runs, left = surfaces._runs(repo, repo.conn.execute(surfaces.FOLDER_SQL + surfaces.ORDER_SQL).fetchall(), blobs, folder, clock)
        for run in runs:
            by_law.setdefault(run["law"], []).append(run)
    for law, own in by_law.items():
        laws.setdefault(law, {"ran": dict(NEVER, ended={})})["surfaces"] = {"sizes": _short(surfaces.grouped(own))}
    return {"contract": FOLDER_CONTRACT, "laws": laws, "left": left}


__all__ = ["CONTRACT", "FOLDER_CONTRACT", "NEVER", "RAN_SQL", "of_folder", "of_law", "ran"]
