from __future__ import annotations

import threading
from pathlib import Path

CONTRACT = "gsd-recompute-1"
BY = "the recompute"
KEPT = 2
SAID = ("each law of the dex run once more here above the sizes this folder has read each of its starts at, to the "
        "deepest size the dex holds it, so every reading of the dex carries each start: the laws go onto the push "
        "list after any already there, each pushed until its deepest size, its runs here kept and its probes read "
        "as every push's; the price is the record's own chain time of one reading a size")
_HELD: dict[str, tuple[int, dict]] = {}
_LOCK = threading.Lock()


def _chain_seconds(path: Path) -> dict[tuple[str, int], float]:
    from graph_scale_dynamics.operations import dex
    groups: dict[tuple, dict] = {}
    for row in dex._rows(dex.files(path, (dex.CHAINS,)).get(dex.CHAINS)):
        if not row.get("ran", True) or row.get("n") is None:
            continue
        key = (str(row.get("law")), int(row["n"]), str(row.get("source")), str(row.get("campaign_id")))
        held = groups.setdefault(key, {"seeds": set(), "seconds": 0.0})
        if row.get("seed") is not None:
            held["seeds"].add(int(row["seed"]))
        held["seconds"] += float(row.get("seconds") or 0.0)
    best: dict[tuple[str, int], tuple[int, float]] = {}
    for (law, n, _source, _campaign), held in groups.items():
        was = best.get((law, n))
        if was is None or len(held["seeds"]) > was[0]:
            best[(law, n)] = (len(held["seeds"]), held["seconds"])
    return {key: seconds for key, (_seeds, seconds) in best.items()}


def planned(path) -> dict:
    from graph_scale_dynamics.operations import dex_law
    path = Path(path)
    stamp = path.stat().st_mtime_ns
    with _LOCK:
        found = _HELD.get(str(path))
        if found is not None and found[0] == stamp:
            return found[1]
    made = dex_law.held(path)
    seconds = _chain_seconds(path)
    laws, by_n = [], {}
    for law, rows in sorted(made["readings"].items()):
        sizes = {int(row["n"]) for row in rows if row.get("n")}
        if not sizes:
            continue
        each = max((int(row["n"]) for row in rows if row.get("per_start") or row.get("here")), default=0)
        wanted = sorted(n for n in sizes if n > each)
        if not wanted:
            continue
        cost = sum(seconds.get((law, n), 0.0) for n in wanted)
        laws.append({"law": law, "from": each or None, "to": max(wanted), "sizes": wanted,
                     "chain_seconds": round(cost, 1), "codes": (made["laws"].get(law) or {}).get("codes") or []})
        for n in wanted:
            held = by_n.setdefault(n, {"readings": 0, "chain_seconds": 0.0})
            held["readings"] += 1
            held["chain_seconds"] = round(held["chain_seconds"] + seconds.get((law, n), 0.0), 1)
    laws.sort(key=lambda entry: (-int(entry["to"]), -float(entry["chain_seconds"]), entry["law"]))
    found = {"contract": CONTRACT, "dex": made["name"], "made_utc": made["made_utc"], "laws": laws,
             "readings": sum(len(entry["sizes"]) for entry in laws),
             "chain_seconds": round(sum(float(entry["chain_seconds"]) for entry in laws), 1),
             "by_n": {str(n): by_n[n] for n in sorted(by_n)}}
    with _LOCK:
        _HELD[str(path)] = (stamp, found)
        while len(_HELD) > KEPT:
            _HELD.pop(next(iter(_HELD)))
    return found


def home_of(repo, state: dict, law: str) -> str | None:
    from graph_scale_dynamics.operations import focus, study_seed
    wanted = [study_seed.campaign_of(state)] + focus.own_campaigns(repo, str(state["study"]))
    for campaign in [c for c in wanted if c]:
        if repo.candidate(str(law), str(campaign)) is not None:
            return str(campaign)
    return None


def _path(repo) -> Path | None:
    from graph_scale_dynamics.operations import dex
    found = (dex.written(repo) or {}).get("path")
    return Path(found) if found and Path(found).is_file() else None


def run(repo, state: dict | None) -> dict:
    from graph_scale_dynamics.domain.model import utc_now
    from graph_scale_dynamics.operations import focus, modes, push
    if not state:
        raise ValueError("this folder has no study in focus: there is no dex to recompute")
    path = _path(repo)
    if path is None:
        raise ValueError("this folder has written no dex yet: the recompute is read from the dex it writes")
    plan = planned(path)
    listed = set(push.laws(state))
    added, there, not_here = [], [], []
    for entry in plan["laws"]:
        law = entry["law"]
        if law in listed:
            there.append(law)
            continue
        home = home_of(repo, state, law)
        if home is None:
            not_here.append(law)
            continue
        until = int(entry["to"]) if int(entry["to"]) < push.CEILING else None
        if push.add(state, law, home, focus.label(repo, home, law), by=BY, until=until):
            added.append(law)
    if added:
        state.setdefault("events", []).append({"at": utc_now(), "recompute": len(added), "dex": plan["dex"],
                                               "readings": plan["readings"]})
        modes.keep(repo, state)
        focus.save(repo, state)
    return {"contract": CONTRACT, "dex": plan["dex"], "added": len(added), "listed_already": len(there),
            "not_held_here": len(not_here), "laws": len(plan["laws"]), "readings": plan["readings"],
            "chain_seconds": plan["chain_seconds"]}


def reading(repo, state: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import push
    if not state:
        return None
    path = _path(repo)
    if path is None:
        return None
    plan = planned(path)
    ours = [entry for entry in push.entries(state) if entry.get("by") == BY]
    done = [entry for entry in (state.get("pushed_done") or []) if entry.get("by") == BY]
    return {"contract": CONTRACT, "dex": plan["dex"], "laws": len(plan["laws"]), "readings": plan["readings"],
            "chain_seconds": plan["chain_seconds"], "by_n": plan["by_n"], "on_the_list": len(ours),
            "done": len(done), "said": SAID}


__all__ = ["BY", "CONTRACT", "SAID", "home_of", "planned", "reading", "run"]
