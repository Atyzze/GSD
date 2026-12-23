from __future__ import annotations

from graph_scale_dynamics.operations import retired

CONTRACT = "gsd-dex-small-1"
NOTES = "notes"
RUN = ("law", "n", "seed", "replicate", "chain", "init", "science")
CHECKED = (*RUN, "ran", "moves", "accepted_moves", "final_edges", "peak_edges", "max_degree", "work_units", "termination", "ended_at_cap",
           "certified", "certified_under", "refused", "seed_ended", "sweeps_multiplier", "run", "source", "folder", "campaign_id", "study", "host", "via", "zone",
           "recorded_utc")
LEFT_OUT = ("work_parts",)
READING_LEFT_OUT = ("over_run",)
SPACE_FROM = retired.AT_N
SAID = ("a run is kept once, the longest its law, size, start and seed was given (and the longest that came to rest, where the longest did "
        "not); a reading goes with its runs, unless it is the only one of its law a space probe read at N=4,096 or above; of a law in the "
        "archive its make-up, its word, what was read of it from N=4,096 up and the check numbers of its runs are kept; a law with a note keeps all "
        "of it wherever it is")


def _place(row: dict) -> tuple:
    from graph_scale_dynamics.research import landscape
    return landscape._place(row)


def _places(row: dict) -> list[tuple]:
    return [_place(row)] + [_place(again) for again in row.get("again") or []]


def _length(row: dict) -> tuple:
    return bool(row.get("ran", True)), int(row.get("moves") or 0)


def _kept(rows: list[dict]) -> list[dict]:
    most = max(map(_length, rows))
    kept = [row for row in rows if _length(row) == most]
    rested = [row for row in rows if row.get("certified")]
    if rested and not any(row.get("certified") for row in kept):
        most = max(map(_length, rested))
        kept += [row for row in rested if _length(row) == most]
    return kept


def runs_of(chains: list[dict]) -> tuple[list[dict], list[dict]]:
    found: dict[tuple, list[dict]] = {}
    for row in chains:
        found.setdefault(tuple(row.get(key) for key in RUN), []).append(row)
    kept, gone = [], []
    for rows in found.values():
        stays = rows if len(rows) == 1 else _kept(rows)
        kept.extend(stays)
        if len(stays) < len(rows):
            held = {id(row) for row in stays}
            gone.extend(row for row in rows if id(row) not in held)
    return kept, gone


def _runs_at(chains: list[dict]) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = {}
    for row in chains:
        for place in _places(row):
            out.setdefault((str(row.get("law")), row.get("n"), row.get("seed"), place), []).append(row)
    return out


def readings_of(readings: list[dict], kept: list[dict], gone: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    here, lost = _runs_at(kept), _runs_at(gone)
    stay, leave = [], []
    for row in readings:
        keys = [(str(row.get("law")), row.get("n"), seed, _place(row)) for seed in row.get("seed_list") or []]
        (leave if any(key in lost for key in keys) and not any(key in here for key in keys) else stay).append(row)
    read = {str(row.get("law")) for row in stay if retired.space_read([row], SPACE_FROM)}
    back = [row for row in leave if str(row.get("law")) not in read and retired.space_read([row], SPACE_FROM)]
    wanted = {(str(row.get("law")), row.get("n"), seed, _place(row)) for row in back for seed in row.get("seed_list") or []}
    again = {id(row): row for key in wanted for row in lost.get(key) or []}
    return stay + back, [row for row in leave if not any(row is one for one in back)], list(again.values())


def archived_of(laws: list[dict]) -> set[str]:
    return {str(entry["law"]) for entry in laws if retired.archived(entry) and not entry.get(NOTES)}


def check_numbers(row: dict) -> dict:
    return {key: row[key] for key in CHECKED if key in row}


def thin(row: dict) -> dict:
    out = {key: value for key, value in row.items() if key not in LEFT_OUT}
    if isinstance(out.get("seconds"), float):
        out["seconds"] = float(f"{out['seconds']:.4g}")
    return out


def _order(row: dict) -> tuple:
    return str(row.get("law")), int(row.get("n") or 0), str(row.get("chain") or ""), int(row.get("seed") or 0), int(row.get("moves") or 0)


def small(chains: list[dict], readings: list[dict], archived: set[str]) -> dict:
    kept, gone = runs_of(chains)
    stay, leave, again = readings_of(readings, kept, gone)
    stay = [row if str(row.get("law")) not in archived else {key: value for key, value in row.items() if key not in READING_LEFT_OUT}
            for row in stay if str(row.get("law")) not in archived or int(row.get("n") or 0) >= SPACE_FROM]
    kept = sorted(kept + again, key=_order)
    out = [check_numbers(row) if str(row.get("law")) in archived else thin(row) for row in kept]
    return {"chains": out, "readings": stay,
            "said": {"contract": CONTRACT, "said": SAID, "chains": len(out), "chains_before": len(chains), "readings": len(stay),
                     "readings_before": len(readings), "archived_laws": len(archived),
                     "archived_chains": sum(1 for row in kept if str(row.get("law")) in archived)}}


def runs_named(chains: list[dict]) -> set[str]:
    return {str(one["run"]) for row in chains for one in [row, *(row.get("again") or [])] if one.get("run")}


__all__ = ["CHECKED", "CONTRACT", "NOTES", "SAID", "archived_of", "check_numbers", "readings_of", "runs_named", "runs_of", "small", "thin"]
