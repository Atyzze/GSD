from __future__ import annotations

import time

from graph_scale_dynamics.db.control_documents import ControlDocument, study_mutation
from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-own-films-1"
FLAG = "own_films"
SHARE, SHARES = 0.125, (0.0, 0.125, 0.25, 0.5)
STARTS_AT_LEAST = 2
SIZES_TO = 1024
OPEN_AT_MOST = 24
LOOKED_EVERY_SECONDS = 30.0
LISTED = 200
SAID = ("a law is even at a size when the runs of two of its starts or more settled there on one piece in which every node has the same number of links, the same from both, as a closed sheet "
        "or a lattice has, and one of them moved to get there; this box lists those of the dex this folder writes. The folder makes a video by itself only of the central law of each class, once the "
        "dex check has run that law again here and nothing of it differed from its record: one settled seed from every start, at the largest size up to N=1,024 where the most starts have settled, and no "
        "more of these videos at a time than this share of the workers. One that was cancelled or deleted is not made again unless it is asked for; any other law's video is made when it is pressed for")
ENDED_SQL = """
SELECT s.candidate_id AS law, s.n AS n, s.start AS start, s.seed AS seed, s.job_id AS job, s.created_utc AS at, (c.value #>> '{final,max_degree}')::bigint AS most,
       (c.value #>> '{final,edge_count}')::bigint AS edges, COALESCE((c.value ->> 'accepted_moves')::bigint, 0) AS moved
FROM seed_chains s, LATERAL jsonb_array_elements(s.chains_json::jsonb) c(value)
WHERE s.n<=? AND s.created_utc>=? AND s.chains_json LIKE '%"certified":true%' AND c.value ->> 'start'=s.start AND NOT COALESCE((c.value ->> 'skipped')::boolean, FALSE)
ORDER BY s.created_utc, s.job_id
"""
COMPACT_SQL = "SELECT r.compact_artifact AS compact FROM jobs j JOIN artifact_retention r ON r.artifact_hash=j.result_artifact WHERE j.job_id=?"
_SEEN: dict[str, dict] = {}


def document(repo) -> dict:
    found = ControlDocument(repo, FLAG, default={}).read()
    return found if isinstance(found, dict) and found.get("contract") == CONTRACT else {"contract": CONTRACT, "share": SHARE, "laws": [], "count": 0, "refused": {}}


def at_once(repo) -> int:
    from graph_scale_dynamics.operations import push_ladder
    share = float(document(repo)["share"])
    return max(1, int(share * push_ladder.workers(repo))) if share > 0 else 0


def links_of(n: int, edges, most) -> int | None:
    return int(most) if edges and most and int(most) * int(n) == 2 * int(edges) else None


def in_the_dex(repo) -> set[str]:
    from graph_scale_dynamics.operations import dex
    return {str(law) for law in dex.written(repo).get("members") or []}


def in_one_piece(repo, blobs, job: str, start: str) -> bool:
    from graph_scale_dynamics.observability import course
    row = repo.conn.execute(COMPACT_SQL, (str(job),)).fetchone()
    if row is None or not row["compact"] or blobs is None:
        return False
    try:
        found = course.largest_piece_of_chain(blobs.get_json(str(row["compact"]), verify=True), str(start))
    except (OSError, ValueError):
        return False
    return found is not None and found.get("share") == 1.0


def settled(repo, blobs, *, folder: str) -> dict[tuple[str, int], dict[str, dict[int, dict]]]:
    held = _SEEN.setdefault(folder, {"since": "", "cells": {}, "jobs": {}})
    for row in repo.conn.execute(ENDED_SQL, (SIZES_TO, held["since"])).fetchall():
        held["since"], key = str(row["at"]), (str(row["job"]), str(row["start"]))
        if key in held["jobs"]:
            continue
        links = links_of(row["n"], row["edges"], row["most"])
        if links is not None and not in_one_piece(repo, blobs, *key):
            links = None
        held["jobs"][key] = links
        held["cells"].setdefault((str(row["law"]), int(row["n"])), {}).setdefault(str(row["start"]), {})[int(row["seed"])] = {"links": links, "moved": int(row["moved"]) > 0}
    return held["cells"]


def even(cells: dict) -> list[dict]:
    out = []
    for (law, n), starts in cells.items():
        by_links: dict[int, set[str]] = {}
        moved: set[int] = set()
        for start, seeds in starts.items():
            for one in seeds.values():
                if one["links"] is not None:
                    by_links.setdefault(one["links"], set()).add(start)
                    if one["moved"]:
                        moved.add(one["links"])
        found = [(len(names), links) for links, names in by_links.items() if len(names) >= STARTS_AT_LEAST and links in moved]
        if found:
            _count, links = max(found)
            out.append({"law": law, "n": n, "links": links, "starts": sorted(by_links[links]), "settled": sorted(starts)})
    return sorted(out, key=lambda one: (-len(one["starts"]), one["n"], one["law"]))


def confirmed(state: dict | None, law: str) -> bool:
    from graph_scale_dynamics.operations import dex_check
    from graph_scale_dynamics.operations import zone_choice as Z
    entry = (((state or {}).get(dex_check.STATE) or {}).get("laws") or {}).get(str(law)) or {}
    return entry.get("verdict") in (Z.CONFIRMED, Z.UNMATCHED, Z.READ) and not int(entry.get("differ") or 0)


def central(repo) -> list[str]:
    from graph_scale_dynamics.operations import central_work, focus
    centres = central_work.centres(repo)
    state = focus.load(repo) if centres else None
    return list(dict.fromkeys(one["law"] for one in centres if confirmed(state, one["law"])))


def size_for(cells: dict, law: str, begun: set[int]) -> int | None:
    sizes = {n: len(starts) for (held, n), starts in cells.items() if held == law}
    chosen = {n: starts for n, starts in sizes.items() if n in begun} or sizes
    return max(chosen, key=lambda n: (chosen[n], n), default=None)


def _folder(repo) -> str:
    from graph_scale_dynamics.operations import dex
    return str(dex.folder_id(repo) or "")


@study_mutation
def tick(repo, blobs=None, *, clock=time.monotonic) -> dict | None:
    from graph_scale_dynamics.operations import dex, films
    if getattr(repo, "conn", None) is None:
        return None
    folder = _folder(repo)
    looked = _SEEN.setdefault(folder, {"since": "", "cells": {}, "jobs": {}})
    if looked.get("at") is not None and clock() - looked["at"] < LOOKED_EVERY_SECONDS:
        return None
    looked["at"] = clock()
    kept = in_the_dex(repo)
    cells = settled(repo, blobs, folder=folder)
    found = [one for one in even(cells) if one["law"][:dex.KEPT_ID] in kept]
    held = document(repo)
    made = {(str(film["law"]), int(film["n"]), str(film["start"])): film for film in films.films_of(repo)}
    room = OPEN_AT_MOST - sum(1 for film in made.values() if film[films.OWN] and film["status"] in films.OPEN)
    asked, laws, refused = 0, set(), dict(held.get("refused") or {})
    for law in central(repo) if float(held["share"]) > 0 else ():
        n = size_for(cells, law, {film["n"] for film in made.values() if film["law"] == law and film[films.OWN]})
        for start in sorted(cells[(law, n)]) if n is not None else ():
            key = f"{law}:{n}:{start}"
            if asked >= room or (law, n, start) in made or key in refused:
                continue
            said = films.ask(repo, law=law, n=n, start=start, seed=min(cells[(law, n)][start]), own=True)
            if said.get("refused"):
                refused[key] = str(said["refused"])[:300]
            elif said.get("asked"):
                asked += 1
                laws.add(law)
    now = dict(held, laws=found[:LISTED], count=len(found), refused=refused)
    if now != held:
        ControlDocument(repo, FLAG).write(now, sort_keys=True)
    return {"asked": asked, "laws": len(laws), "even": len(found)}


@study_mutation
def press(repo, share) -> dict:
    from graph_scale_dynamics.operations import films
    if isinstance(share, bool) or not isinstance(share, (int, float)) or not 0.0 <= float(share) <= 1.0:
        raise ValueError("the share of the workers that make videos by themselves is a number from 0 to 1")
    ControlDocument(repo, FLAG).write(dict(document(repo), share=float(share), chosen_utc=utc_now()), sort_keys=True)
    let_go = 0
    if not share:
        let_go = int(repo.conn.execute(f"DELETE FROM auxiliary_attempts WHERE work_kind=? AND status=? AND {films.OWN_SQL}", (films.WORK_KIND, films.SUBMITTED)).rowcount or 0)
    return dict(reading(repo), let_go=let_go)


def reading(repo) -> dict:
    from graph_scale_dynamics.operations import films, law_code, names
    held, numbers = document(repo), names.law_numbers(repo)
    by_cell: dict[tuple[str, int], dict[str, list]] = {}
    shown: dict[tuple[str, int], list[dict]] = {}
    counts = {films.SUBMITTED: 0, films.RUNNING: 0, films.DONE: 0}
    for film in films.films_of(repo):
        if film[films.OWN] and film["status"] in counts:
            counts[film["status"]] += 1
        by_cell.setdefault((str(film["law"]), int(film["n"] or 0)), {}).setdefault(str(film["status"]), []).append(str(film["start"]))
        if film["status"] == films.DONE:
            shown.setdefault((str(film["law"]), int(film["n"] or 0)), []).append(
                {"attempt": film["attempt"], "law": film["law"], "start": film["start"], "n": film["n"], "seed": film["seed"], "ends": film["ends"], "cover": bool((film.get("cover") or {}).get("artifact"))})
    laws = []
    for one in held["laws"]:
        here = by_cell.get((one["law"], int(one["n"]))) or {}
        laws.append(dict(one, name=law_code.name(one["law"], numbers.get(one["law"])), videos=len(set(here.get(films.DONE) or [])), films=shown.get((one["law"], int(one["n"]))) or [],
                         on_the_way=len(set(here.get(films.SUBMITTED) or []) | set(here.get(films.RUNNING) or []))))
    return {"contract": CONTRACT, "said": SAID, "share": float(held["share"]), "shares": list(SHARES), "at_once": at_once(repo), "running": counts[films.RUNNING], "queued": counts[films.SUBMITTED],
            "made": counts[films.DONE], "count": int(held.get("count") or 0), "laws": laws, "refused": len(held.get("refused") or {})}


__all__ = ["CONTRACT", "FLAG", "SAID", "SHARE", "SHARES", "at_once", "central", "confirmed", "document", "even", "in_the_dex", "links_of", "press", "reading", "settled", "size_for", "tick"]
