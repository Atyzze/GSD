from __future__ import annotations

import json
import time
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.observability import fingerprint as F

CONTRACT = "gsd-dex-groups-2"
STATE = "dex_groups"
FLAG = "dex_prints"
EVERY_SECONDS = 60.0
ORDER = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
SEARCHED, SEARCHING, WAITING = "searched", "searching", "waiting"
_LAST: dict[str, float] = {}
_RECORDED: dict[str, tuple[list, dict]] = {}


def prints(repo) -> dict[str, dict]:
    try:
        found = json.loads(repo.get_flag(FLAG, "") or "{}")
    except (TypeError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def print_of(repo, campaign_id: str, law: str, at_n: int = F.AT_N) -> dict | None:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    from graph_scale_dynamics.observability import two_chains
    spec = (repo.campaign(str(campaign_id)) or {}).get("spec") or {}
    starts = (spec.get("sampling_contract") or {}).get("given_starts")
    rows = repo.measurements(str(law), ANALYSIS_VERSION, str(campaign_id))
    return F.of_chains(two_chains.chains_per_rung(rows, starts), int(at_n)) if rows else None


def zone_of(state: dict | None) -> dict[str, int]:
    return {str(law): int(zone["number"]) for zone in ((state or {}).get(STATE) or {}).get("zones") or []
            for law in zone.get("laws") or []}


def family_of(spec: dict) -> str:
    from graph_scale_dynamics.research import neighbourhood as N
    return json.dumps(N.signature(spec), sort_keys=True, default=str)


def bar(found: dict | None) -> list[list]:
    starts = (found or {}).get("starts") or {}
    names = [name for name in ORDER if name in starts] + sorted(name for name in starts if name not in ORDER)
    out = []
    for name in names:
        read = starts[name].get("readout") or {}
        out.append([name, starts[name]["state"], list(starts[name].get("lit") or []), read.get("d"), read.get("step"),
                    read.get("apart")])
    return out


def strip(found: dict | None) -> list[list]:
    starts = (found or {}).get("starts") or {}
    names = [name for name in ORDER if name in starts] + sorted(name for name in starts if name not in ORDER)
    return [[name, starts[name]["state"],
             *[[starts[name]["probes"][probe]["trend"], starts[name]["probes"][probe]["at"]] for probe in F.PROBES]]
            for name in names]


def recorded(folder: Path | None, records: list[dict]) -> dict[str, dict]:
    from graph_scale_dynamics.operations import dex, dex_check
    out: dict[str, dict] = {}
    for record in records:
        path = dex_check.path_of(folder, str(record.get("bundle")))
        if path is None:
            continue
        stamp = dex_check._stamp(path)
        kept = _RECORDED.get(str(path))
        if kept is None or kept[0] != stamp:
            try:
                part = dex.read_part(path)
            except (OSError, ValueError, KeyError):
                continue
            kept = (stamp, {law: entry["fingerprint"] for law, entry in (part.get("laws") or {}).items()
                            if isinstance(entry.get("fingerprint"), dict)
                            and entry["fingerprint"].get("contract") == F.CONTRACT})
            _RECORDED[str(path)] = kept
        for law, found in kept[1].items():
            out.setdefault(law, found)
    return out


def keep(repo, root: Path | None = None, *, now: float | None = None, force: bool = False) -> dict | None:
    from graph_scale_dynamics.operations import dex_check, focus, imports, study_seed
    from graph_scale_dynamics.operations import zone_choice as Z
    state = focus.load(repo)
    if not dex_check.first(state) or not dex_check.records(state):
        return None
    clock = time.monotonic() if now is None else float(now)
    if not force and clock - _LAST.get(str(state["study"]), -1e18) < EVERY_SECONDS:
        return None
    _LAST[str(state["study"])] = clock
    campaign = study_seed.campaign_of(state)
    judged = ((state.get(dex_check.STATE) or {}).get("laws") or {})
    gone = study_seed.let_go(state)
    wanted = sorted(law for law, entry in judged.items()
                    if law not in gone and entry.get("verdict") in (Z.CONFIRMED, Z.UNMATCHED))
    kept = prints(repo)
    before = set(kept)
    for law in wanted:
        if law not in kept and campaign is not None:
            found = print_of(repo, campaign, law)
            if found is not None:
                kept[law] = found
    kept = {law: kept[law] for law in wanted if law in kept}
    unread = [law for law in wanted if law not in kept]
    held = state.get(STATE) or {}
    if (set(kept) == before and held.get("laws") == len(kept) and held.get("contract") == CONTRACT
            and len(held.get("unread") or []) == len(unread)):
        return None
    specs = {law: focus._spec_of(repo, campaign, law) for law in kept}
    families = {law: family_of(spec) for law, spec in specs.items() if spec}
    found = F.consolidated(kept, families)
    theirs = recorded(None if root is None else Path(root) / imports.FOLDER, dex_check.records(state))
    apart = [{"law": law, "code": (judged.get(law) or {}).get("code"), "where": where}
             for law in sorted(kept) if law in theirs and (where := F.differs(theirs[law], kept[law]))]
    zones = []
    for zone in found["zones"]:
        first = zone["laws"][0]
        zones.append({"number": zone["number"], "class": zone["class"], "laws": zone["laws"],
                      "codes": {law: (judged.get(law) or {}).get("code") for law in zone["laws"]},
                      "terms": Z.term_set(specs[first]), "dynamics": Z.dynamics_of(specs[first]),
                      "best": max(int((judged.get(law) or {}).get("score") or 0) for law in zone["laws"]),
                      "strip": strip(kept[first]), "bar": bar(kept[first]), "words": F.words(kept[first])})
    sizes = next((found["sizes"] for found in kept.values()), [])
    ladder = next((found.get("ladder") or [] for found in kept.values()), [])
    state[STATE] = {"contract": CONTRACT, "fingerprint": F.CONTRACT, "n": F.AT_N, "sizes": sizes, "ladder": ladder,
                    "at": utc_now(),
                    "campaign": campaign, "laws": len(kept), "families": found["families"], "zones": zones,
                    "classes": found["classes"], "alone": found["alone"], "differs": apart,
                    "unread": [{"law": law, "code": (judged.get(law) or {}).get("code")} for law in unread],
                    "compared": len([law for law in kept if law in theirs]),
                    "tolerance": {probe: F.tolerance(probe) for probe in F.PROBES}}
    state.setdefault("events", []).append({"at": utc_now(), "dex_grouped": len(kept), "zones": len(zones),
                                           "classes": len(found["classes"])})
    repo.set_flag(FLAG, json.dumps(kept, sort_keys=True, separators=(",", ":")))
    focus.save(repo, state)
    return {"laws": len(kept), "zones": len(zones), "classes": len(found["classes"]), "alone": found["alone"],
            "differs": len(apart), "unread": len(unread)}


def standing(state: dict | None) -> dict[int, dict]:
    from graph_scale_dynamics.operations import zone_search
    held = (state or {}).get(STATE) or {}
    centres = {str(z.get("centre")): z for z in zone_search.zones(state) if z.get("centre")}
    now = str(((state or {}).get("current") or {}).get("law") or "")
    out = {}
    for zone in held.get("zones") or []:
        mapped = next((centres[law] for law in zone["laws"] if law in centres), None)
        out[int(zone["number"])] = ({"status": SEARCHED, "region": mapped.get("region"), "stage": mapped.get("stage"),
                                     "central": mapped.get("central"),
                                     "alike": sum(1 for law in zone["laws"] if law in set(mapped.get("members") or [])
                                                  or law == mapped.get("centre"))}
                                    if mapped is not None else
                                    {"status": SEARCHING} if now in zone["laws"] else {"status": WAITING})
    return out


def reading(state: dict | None) -> dict | None:
    held = (state or {}).get(STATE)
    if not held:
        return None
    where = standing(state)
    zones = [dict(zone, **where.get(int(zone["number"]), {"status": WAITING})) for zone in held.get("zones") or []]
    return dict(held, zones=zones, searched=sum(1 for z in zones if z["status"] == SEARCHED),
                searching=next((z["number"] for z in zones if z["status"] == SEARCHING), None))


def _spent_and_typical(repo, campaign: str | None) -> tuple[dict[int, float], dict[int, float]]:
    if campaign is None:
        return {}, {}
    spent, typical = {}, {}
    for row in repo.conn.execute(
            "SELECT j.n AS n, COALESCE(SUM(a.wall_seconds),0) AS spent, "
            "percentile_cont(0.5) WITHIN GROUP (ORDER BY a.wall_seconds) "
            "FILTER (WHERE j.status='done') AS typical "
            "FROM attempts a JOIN jobs j ON j.job_id=a.job_id WHERE j.campaign_id=? "
            "AND j.kind='simulate' AND a.wall_seconds IS NOT NULL GROUP BY j.n", (str(campaign),)).fetchall():
        spent[int(row["n"])] = float(row["spent"] or 0.0)
        if row["typical"] is not None:
            typical[int(row["n"])] = float(row["typical"])
    return spent, typical


def _cells(repo, campaign: str | None) -> dict[tuple[str, int], dict[str, int]]:
    if campaign is None:
        return {}
    out: dict[tuple[str, int], dict[str, int]] = {}
    for row in repo.conn.execute(
            "SELECT candidate_id, n, status, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND kind='simulate' "
            "GROUP BY candidate_id, n, status", (str(campaign),)).fetchall():
        out.setdefault((str(row["candidate_id"]), int(row["n"])), {})[str(row["status"])] = int(row["c"])
    return out


def _by_size(laws: list[str], sizes: list[int], cells: dict, typical: dict[int, float], seeds: int) -> list[dict]:
    out = []
    for n in sizes:
        row = {"n": int(n), "seeds": 0, "done": 0, "running": 0, "queued": 0, "left_seconds": 0.0, "rough": False}
        each = typical.get(int(n))
        if each is None:
            below = [m for m in typical if m < int(n)]
            each = typical[max(below)] * (int(n) / max(below)) ** 1.25 if below else None
            row["rough"] = True
        for law in laws:
            cell = cells.get((str(law), int(n))) or {}
            done = min(int(seeds), cell.get("done", 0))
            row["seeds"] += int(seeds)
            row["done"] += done
            row["running"] += cell.get("leased", 0)
            row["queued"] += cell.get("queued", 0)
            if each is not None:
                row["left_seconds"] += max(0, int(seeds) - done) * each
        row["rough"] = bool(row["rough"] and row["done"] < row["seeds"])
        out.append(row)
    return out


def sync(repo, state: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import dex_check, study_seed
    if not dex_check.first(state) or not (dex_check.records(state) or (state or {}).get(dex_check.ZONE)):
        return None
    check = (state or {}).get(dex_check.STATE) or {}
    groups = (state or {}).get(STATE) or {}
    home = study_seed.campaign_of(state)
    sizes, level, seeds = dex_check.level_of((repo.campaign(str(home)) or {}).get("spec")) if home else ([], 0, 3)
    gone = study_seed.let_go(state)
    held = [law for law in dex_check.laws_held(repo, home) if law not in gone]
    spent, typical = _spent_and_typical(repo, home)
    by_n = _by_size(held, list(sizes), _cells(repo, home), typical, seeds)
    tally = check.get("counts") or {}
    read = len(check.get("laws") or {})
    denied = sum(1 for entry in (check.get("laws") or {}).values() if entry.get("verdict") == "denied")
    return {"contract": CONTRACT, "level": int(level), "seeds": int(seeds),
            "running": sum(row["running"] for row in by_n),
            "phases": [
                {"key": "check", "title": f"every law run again to N={int(level):,} and compared, chain by chain",
                 "done": read, "of": len(held),
                 "counts": {k: int(tally.get(k) or 0) for k in ("confirmed", "denied", "unmatched")},
                 "spent_seconds": sum(spent.get(n, 0.0) for n in sizes), "began": check.get("began_utc"),
                 "finished": check.get("done_utc"), "by_n": by_n, "rough": any(row["rough"] for row in by_n)},
                {"key": "grouped", "title": (f"every law grouped by the trend of its four probes over its three "
                                             f"highest sizes, to N={F.AT_N:,}"),
                 "done": int(groups.get("laws") or 0) + len(groups.get("unread") or []),
                 "of": max(0, len(held) - denied), "unread": len(groups.get("unread") or []),
                 "zones": len(groups.get("zones") or []),
                 "classes": len(groups.get("classes") or []), "alone": int(groups.get("alone") or 0),
                 "differs": len(groups.get("differs") or []), "compared": int(groups.get("compared") or 0),
                 "finished": groups.get("at") if check.get("done_utc") and groups.get("laws") else None}]}


__all__ = ["CONTRACT", "bar", "FLAG", "ORDER", "SEARCHED", "SEARCHING", "STATE", "WAITING", "family_of", "keep", "print_of",
           "prints", "reading", "recorded", "standing", "strip", "sync", "zone_of"]
