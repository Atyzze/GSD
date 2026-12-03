from __future__ import annotations

from graph_scale_dynamics.research import healing_screen as H
from graph_scale_dynamics.research import mender_screen as S

CONTRACT = "gsd-healing-longer-1"
CRITERION = "healing_longer_criterion.json"
LIGHT = 256
HEAVY = 16
NOT_NEAR = (None, S.LOSES, H.FILLS)


def chosen(healing: dict, mender: dict) -> list[dict]:
    pairs: dict[tuple, dict] = {}
    for pair in healing["healing"]:
        if pair["nearer"]:
            found = pairs.setdefault((pair["law"], pair["start"]), {
                "law": pair["law"], "label": pair["label"], "start": pair["start"], "from": "940", "cleared_at": []})
            found["cleared_at"].append(int(pair["one_in"]))
    for row in mender["summary"]:
        if row.get("control") or row["word"] != S.CLEARS:
            continue
        found = pairs.setdefault((row["law"], row["start"]), {
            "law": row["law"], "label": row["label"], "start": row["start"], "from": "926", "cleared_at": []})
        if found["from"] == "940":
            found["from"] = "940 and 926"
        if LIGHT not in found["cleared_at"]:
            found["cleared_at"].append(LIGHT)
    for found in pairs.values():
        found["cleared_at"] = sorted(set(found["cleared_at"]), reverse=True)
        found["light"] = LIGHT in found["cleared_at"]
    return sorted(pairs.values(), key=lambda p: (p["label"], H.LATTICES.index(p["start"])))


def key_of(record: dict) -> tuple:
    return (str(record["arm"]), str(record["law"]), str(record["start"]), int(record["seed"]))


def _nearer(row: dict) -> bool | None:
    if row["word"] is None:
        return None
    return row["word"] not in NOT_NEAR and row["apart_of_put"] <= 1.0


def _made(held: list[dict], law: str, start: str, one_in: int) -> float | None:
    made = [((record.get("damages") or {}).get(str(one_in)) or {}).get("sweeps_made") for record in held
            if record["law"] == law and record["start"] == start]
    made = [float(value) for value in made if value is not None]
    return S._median(made) if made else None


def cells(records: list[dict], criterion: dict) -> list[dict]:
    out = []
    for arm in criterion["arms"]:
        held = [record for record in records if record["arm"] == arm["name"]]
        for one_in in criterion["damages"]:
            for row in H.rows_at(held, one_in, criterion["bands"]):
                probes = row.get("probes")
                stopped = sum(1 for record in held if record["law"] == row["law"] and record["start"] == row["start"]
                              and record.get("stopped_in") == H.damaged_name(one_in))
                out.append({"arm": arm["name"], "law": row["law"], "label": row["label"], "start": row["start"],
                            "one_in": int(one_in), "control": row.get("control"), "word": row["word"],
                            "apart_of_put": row.get("apart_of_put"), "nearer": _nearer(row),
                            "back": row.get("back"), "still_there": row.get("still_there"),
                            "kept_of_whole": (None if not row.get("kept_whole") else
                                              round(row["kept_damaged"] / row["kept_whole"], 4)),
                            "reads_as_whole": row.get("reads_as_whole"), "unread": row.get("unread", 0),
                            "capped_whole": row.get("capped_whole", 0), "stopped": stopped,
                            "sweeps_made": _made(held, row["law"], row["start"], one_in),
                            "d_s": [H._probe(probes, S.WHOLE, "local_d_s"), H._probe(probes, S.DAMAGED, "local_d_s")],
                            "radius": [H._probe(probes, S.WHOLE, "half_volume_radius"),
                                       H._probe(probes, S.DAMAGED, "half_volume_radius")]})
    return out


def before(healing: dict, mender: dict) -> dict:
    out: dict[str, dict] = {}
    for row in healing["summary"]:
        out[f"{row['law']}|{row['start']}|{row['one_in']}"] = {
            "word": row["word"], "apart_of_put": row["apart_of_put"], "back": row["back"],
            "reads_as_whole": row.get("reads_as_whole"), "from": "940"}
    for row in mender["summary"]:
        key = f"{row['law']}|{row['start']}|{LIGHT}"
        if not row.get("control") and key not in out:
            out[key] = {"word": row["word"], "apart_of_put": row["apart_of_put"], "back": row["back"],
                        "reads_as_whole": row.get("reads_as_whole"), "from": "926"}
    return out


def _all(values: list) -> bool | None:
    if any(value is False for value in values):
        return False
    if any(value is None for value in values):
        return None
    return True


def judged(records: list[dict], criterion: dict, pairs: list[dict], earlier: dict) -> dict:
    found = cells(records, criterion)
    named = {(pair["law"], pair["start"]) for pair in pairs}
    light = {(pair["law"], pair["start"]) for pair in pairs if pair["light"]}
    ours = [cell for cell in found if not cell["control"] and (cell["law"], cell["start"]) in named]
    control = [cell for cell in found if cell["control"]]
    arms = [arm["name"] for arm in criterion["arms"]]
    lottery: dict[str, dict] = {}
    for arm in arms:
        lottery[arm] = {}
        for one_in in criterion["damages"]:
            moving = [cell["back"] for cell in ours if cell["arm"] == arm and cell["one_in"] == one_in
                      and cell["word"] not in (None, S.LOSES, H.FILLS, S.FROZEN)]
            lottery[arm][str(one_in)] = S._median(moving) if moving else None

    def cleared(cell: dict) -> bool | None:
        if cell["word"] is None:
            return None
        return cell["word"] in H.HEALS and bool(cell["nearer"])

    def held_light(names: tuple) -> bool | None:
        wanted = [cell for cell in ours if cell["arm"] in names and cell["one_in"] == LIGHT
                  and (cell["law"], cell["start"]) in light]
        if len(wanted) < len(light) * len(names):
            return None
        return _all([cleared(cell) for cell in wanted])

    heavy = [cell for cell in ours if cell["one_in"] == HEAVY and (cell["law"], cell["start"]) in light]
    holds = {
        "K1": _all([None if cell["word"] is None else cell["word"] != S.MENDS for cell in ours]) if ours else None,
        "K2": _all([None if value is None else value <= criterion["bands"]["lottery_back_at_most"]
                    for by in lottery.values() for value in by.values()]),
        "K3": held_light(("longer",)),
        "K4": held_light(("larger", "both")),
        "K5": (_all([None if cell["word"] is None else cell["word"] not in H.HEALS for cell in control])
               if len(control) == len(arms) * len(criterion["damages"]) else None),
        "K6": (_all([None if cell["nearer"] is None else not cell["nearer"] for cell in heavy])
               if len(heavy) == len(light) * len(arms) else None),
    }
    runs = {}
    for arm in arms:
        held = [record for record in records if record["arm"] == arm]
        runs[arm] = {"all": len(held), "unread": sum(1 for r in held if r.get("unread")),
                     "stopped_at_the_budget": sum(1 for r in held if r.get("stopped_in")),
                     "whole_ended_at_the_cap": sum(1 for r in held if r.get("whole_ended") == S.CAP),
                     "damaged_ended_at_the_cap": {
                         str(k): sum(1 for r in held if ((r.get("damages") or {}).get(str(k)) or {}).get("ended")
                                     == S.CAP) for k in criterion["damages"]}}
    return {"contract": CONTRACT, "criterion": criterion["contract"], "holds": holds,
            "passes": all(value is True for value in holds.values()),
            "failing": [name for name, value in holds.items() if value is False],
            "not_read": [name for name, value in holds.items() if value is None],
            "pairs": pairs, "cells": found, "before": earlier, "lottery": lottery, "runs": runs}


__all__ = ["CONTRACT", "CRITERION", "HEAVY", "LIGHT", "before", "cells", "chosen", "judged", "key_of"]
