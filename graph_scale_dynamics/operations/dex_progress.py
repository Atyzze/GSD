from __future__ import annotations

from graph_scale_dynamics.operations import dex_level

CONTRACT = "gsd-dex-progress-1"
READING_IN, CHECKING, CHECKED, NOT_READ, LET_GO = "being read in", "being checked", "checked", "not read", "let go"


def _laws_of(record: dict) -> set[str]:
    return {str(law) for law in [*(record.get("laws") or {}), *(record.get("laws_only") or {})]}


def dexes_of(state: dict | None, listed: list[dict], sizes: list[int]) -> list[dict]:
    from graph_scale_dynamics.operations import dex_check, retired
    records = {str(record.get("bundle")): _laws_of(record) for record in dex_check.records(state)}
    check = (state or {}).get(dex_check.STATE) or {}
    not_run, judged, so_far = set(retired.here(state)), check.get("laws") or {}, check.get(dex_check.SO_FAR) or {}
    out, before = [], set()
    order = sorted(listed, key=lambda one: (str((one.get("seeded") or {}).get("at") or "~"), str(one.get("name"))))
    for one in order:
        bundle = str(one.get("bundle") or one.get("name"))
        entry = {"name": str(one.get("name")), "bundle": bundle, "in_folder": bool(one.get("in_folder"))}
        if bundle not in records:
            gone = one.get("seeded") and not one["seeded"].get("selected")
            out.append(dict(entry, state=NOT_READ if not one.get("readable") else LET_GO if gone else READING_IN, why=one.get("why"),
                            laws=one.get("laws"), bytes=one.get("bytes")))
            continue
        whole = records[bundle]
        run = whole - not_run
        elsewhere = set().union(*(laws for name, laws in records.items() if name != bundle)) if len(records) > 1 else set()
        done = [law for law in run if (judged.get(law) or {}).get("verdict") is not None]
        part = {law: so_far[law] for law in run if law in so_far and law not in done}
        share = len(done) + sum(sum(1 for n in sizes if n <= int(entry["n"])) / max(1, len(sizes)) for entry in part.values())
        out.append(dict(entry, state=CHECKED if len(done) >= len(run) else CHECKING, laws=len(run), not_run=len(whole & not_run),
                        new=len(run - before), shared=len(run & elsewhere), checked=len(done),
                        compared=len(done) + len(part), share=round(share / max(1, len(run)), 4),
                        differ=sum(1 for entry in [*(judged[law] for law in done), *part.values()] if entry.get("differ"))))
        before |= whole
    return out


def _cost(n: int, before: int, ends: dict) -> dict:
    workers = max(1, int(ends["workers"]))
    sizes = [size for size in sorted(int(size) for size in ends["each"]) if before < size <= n]
    seconds = {size: int(ends["left"][str(size)]) * float(ends["each"][str(size)]) for size in sizes}
    apart = {size: float(ends["spread"][str(size)]) for size in sizes}
    whole = sum(seconds.values())
    return {"n": n, "seeds": sum(int(ends["left"][str(size)]) for size in sizes), "core_seconds": round(whole, 1),
            "seconds": round(whole / workers, 1), "between_seconds": [round(sum(seconds[size] / apart[size] for size in sizes) / workers, 1),
                                                                      round(sum(seconds[size] * apart[size] for size in sizes) / workers, 1)]}


def larger(level: int, sizes: list[int], ends: dict, laws: int) -> list[dict]:
    return [dict(_cost(n, level, ends), laws=laws - int(ends["through"][str(n)])) for n in sizes if n > level]


def _whole(in_turn: dict | None) -> dict | None:
    rows = [row for row in (in_turn or {}).get("sizes") or [] if row["state"] != "done"]
    if not any(row["left_seconds"] for row in rows):
        return None
    between = [row.get("between_seconds") or [row["left_seconds"]] * 2 for row in rows]
    return {"left_seconds": round(sum(row["left_seconds"] for row in rows), 1), "ends_utc": rows[-1]["ends_utc"],
            "between_seconds": [round(sum(pair[0] for pair in between), 1), round(sum(pair[1] for pair in between), 1)]}


def check_of(state: dict | None, synced: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import dex_check, study_seed
    from graph_scale_dynamics.operations import zone_choice as Z
    phase = ((synced or {}).get("phases") or [None])[0]
    if not phase or not synced.get("eta"):
        return None
    in_turn, so_far = synced.get("in_turn") or {}, synced.get("so_far") or {}
    gone = study_seed.let_go(state)
    judged = {law: entry for law, entry in (((state or {}).get(dex_check.STATE) or {}).get("laws") or {}).items() if law not in gone}
    rows = in_turn.get("sizes") or []
    now = next((i for i, row in enumerate(rows) if row["state"] == "now"), None)
    ended = bool((state or {}).get(dex_check.ZONE))
    return {"laws": int(phase["run_here"]), "checked": sum(1 for entry in judged.values() if entry.get("verdict") not in (None, Z.CARRIED)),
            "matching": int(so_far.get("matching") or 0) + sum(1 for entry in judged.values() if entry.get("verdict") == Z.CONFIRMED),
            "share": 1.0 if ended else synced["eta"]["dex_share"],
            "differ": sorted({law for law, entry in judged.items() if entry.get("differ")} | (set(so_far.get("differ") or []) - set(gone))),
            "ended": ended, "ended_utc": phase.get("finished"), "began_utc": phase.get("began"), "running": synced.get("running"),
            "now": None if ended or now is None else rows[now], "next": None if ended or now is None or now + 1 >= len(rows) else rows[now + 1],
            "whole": None if ended else _whole(in_turn), "by": in_turn.get("by"), "held": in_turn.get("held"), "quiet": in_turn.get("quiet"),
            "seeds_left": 0 if ended else sum(int(row["seeds_left"]) for row in rows if row["state"] != "done")}


def reading(repo, state: dict | None, synced: dict | None, listing: dict) -> dict:
    from graph_scale_dynamics.operations import study_seed
    campaign = study_seed.campaign_of(state) if state else None
    level = dex_level.of(repo, campaign)
    deeper = (synced or {}).get("deeper") if isinstance(synced, dict) else None
    spec = (repo.campaign(str(campaign)) or {}).get("spec") if campaign and level else None
    sizes = dex_level.sizes_of(spec)
    checked_at = [int(n) for n in (spec or {}).get("ladder") or [] if int(n) <= int(level or 0)]
    return {"contract": CONTRACT, "folder": listing.get("folder"), "why": listing.get("why"),
            "dexes": dexes_of(state, listing.get("bundles") or [], checked_at),
            "level": level, "first": sizes[0] if sizes else dex_level.FIRST, "sizes": sizes, "larger": deeper or [],
            "check": check_of(state, synced), "error": (synced or {}).get("error") if isinstance(synced, dict) else None,
            "workers": ((synced or {}).get("eta") or {}).get("workers"),
            "words": dex_level.SAID.format(first=sizes[0] if sizes else dex_level.FIRST)}


__all__ = ["CHECKED", "CHECKING", "CONTRACT", "LET_GO", "NOT_READ", "READING_IN", "check_of", "dexes_of", "larger", "reading"]
