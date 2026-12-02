from __future__ import annotations

import copy
import json
import random
from pathlib import Path

CONTRACT = "gsd-mender-screen-1"
CRITERION = "mender_screen_criterion.json"
WHOLE, DAMAGED, EMPTY, GIVEN = "whole", "damaged", "empty", "given"
MENDS, CLEARS, EASES, FROZEN, SPREADS, COLLAPSES, LOSES = (
    "mends", "clears", "eases", "frozen", "spreads", "collapses", "loses")
WORDS = {MENDS: "the edges put in are gone, the edges taken out are back, and it made no others",
         CLEARS: "the edges put in are gone and it made no others; the edges taken out are not back",
         EASES: "it ends nearer the lattice than the damage put it, and not clear of it",
         FROZEN: "nothing moved: the whole lattice untouched, the damage as it was put",
         SPREADS: "it ends farther from the lattice than the damage put it",
         COLLAPSES: "the damage took more than half of the lattice with it",
         LOSES: "the whole lattice is not kept edge for edge at this length, damaged or not"}
ORDER = (MENDS, CLEARS, EASES, FROZEN, SPREADS, COLLAPSES, LOSES)
PROBED = ("local_d_s", "half_volume_radius", "giant_fraction")


def _pair(a: int, b: int) -> tuple[int, int]:
    return (int(a), int(b)) if int(a) < int(b) else (int(b), int(a))


def lattice(start: str, n: int) -> list[tuple[int, int]]:
    from graph_scale_dynamics.measurements import starts
    found = starts.BY_NAME.get(str(start))
    if found is None or found.kind != starts.LATTICE:
        raise ValueError(f"{start!r} is not a lattice a law is started from")
    edges = found.edges(int(n))
    if edges is None:
        raise ValueError(f"the {start} lattice has no graph of exactly {n} nodes")
    return sorted({_pair(a, b) for a, b in edges})


def family_of(start: str) -> str:
    from graph_scale_dynamics.measurements import starts
    return str(starts.BY_NAME[str(start)].family)


def rewired(edges: list[tuple[int, int]], n: int, one_in: int, seed: int, start: str = "") -> dict:
    whole = sorted(edges)
    count = round(len(whole) / int(one_in))
    rng = random.Random(f"gsd-mender-screen:{start}:{int(n)}:{int(one_in)}:{int(seed)}")
    target = set(whole)
    held = set(whole)
    removed = sorted(rng.sample(whole, count))
    for edge in removed:
        held.discard(edge)
    added: list[tuple[int, int]] = []
    while len(added) < count:
        a, b = rng.randrange(int(n)), rng.randrange(int(n))
        edge = _pair(a, b)
        if a == b or edge in held or edge in target:
            continue
        held.add(edge)
        added.append(edge)
    return {"edges": sorted(held), "removed": removed, "added": sorted(added)}


def keepers(dex: dict) -> list[dict]:
    from graph_scale_dynamics.observability import conditions as C
    out = []
    for law in dex.get("laws") or []:
        found = law.get("conditions") or {}
        if not found.get("starts") or not law.get("spec"):
            continue
        key = C.class_of(found)
        if key[0] != C.KEEPS:
            continue
        out.append({"law": str(law["law"]), "label": (law.get("codes") or [str(law["law"])[:12]])[-1],
                    "class": C.class_name(key), "kept": list(key[1]), "spec": law["spec"],
                    "read_at": found.get("n")})
    return out


def law_at(spec: dict, sweeps: int) -> dict:
    found = copy.deepcopy(spec)
    found.setdefault("dynamics", {})["sweeps"] = int(sweeps)
    return found


def job_limits(n: int) -> dict:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.engine import engine as E
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    survey = json.loads((Path(PROJECT_ROOT) / "graph_scale_dynamics" / "resources" / "configs"
                         / "campaign_engine_survey.json").read_text(encoding="utf-8"))
    policy = one_shot_policy(survey, int(n), "the mender screen")
    return {"mean_degree_cap": float(policy["mean_degree_cap"]), "work_budget": int(policy["work_budget"]),
            "work_weights": [int(policy["work_unit"]["weights"][part]) for part in E.WORK_PARTS]}


def probed(n: int, edges, seed: int) -> dict:
    from graph_scale_dynamics.research import chained_family
    found = chained_family.read_graph(int(n), sorted(edges), seed=int(seed))
    return {key: found.get(key) for key in PROBED}


def _end(block: dict) -> set:
    return {_pair(a, b) for a, b in block["edge_list"]}


def reading(target: set, hurt: dict, whole_end: set, damaged_end: set) -> dict:
    removed, added = set(hurt["removed"]), set(hurt["added"])
    return {"edges": len(target), "rewired": len(removed),
            "whole": {"kept": len(whole_end & target), "other": len(whole_end - target),
                      "of_the_removed_present": len(whole_end & removed)},
            "damaged": {"kept": len(damaged_end & target), "other": len(damaged_end - target),
                        "added_still_there": len(damaged_end & added), "removed_back": len(damaged_end & removed)}}


def _sweeps(block: dict, n: int) -> float | None:
    moves = ((block.get("accounting") or {}).get("parts") or {}).get("moves")
    return None if moves is None else round(float(moves) / float(n), 2)


def run_pair(spec: dict, start: str, n: int, seed: int, sweeps: int, one_in: int, *, simulate=None,
             engine: str | None = None, probe: bool = False) -> dict:
    if simulate is None:
        from graph_scale_dynamics.services.worker.engine_registry import resolve_engine
        engine, simulate, _fingerprint = resolve_engine({})
    edges = lattice(start, n)
    hurt = rewired(edges, n, one_in, seed, start)
    family = family_of(start)
    out = simulate(law_at(spec, sweeps), int(n), int(seed),
                   given_start={"name": WHOLE, "family": family, "edges": edges},
                   more_given=[{"name": DAMAGED, "family": family, "edges": hurt["edges"]}], **job_limits(n))
    blocks = {block["start"]: block for block in out["sampling_checkpoint"]["chains"]}
    record = {"start": start, "n": int(n), "seed": int(seed), "sweeps": int(sweeps), "one_in": int(one_in),
              "engine": engine, "edges": len(edges), "rewired": len(hurt["removed"]),
              "stopped_in": (out.get("termination") or {}).get("chain_stopped") if out.get("stopped") else None}
    if GIVEN not in blocks or DAMAGED not in blocks:
        ending = out.get("termination") or {}
        record["unread"] = (
            f"the seed's budget was spent in the chain from {record['stopped_in']} before the damaged start began"
            if record["stopped_in"] else
            f"the chain from {ending.get('chain') or EMPTY} ended at {ending.get('reason')} and the run ended before "
            "the lattice's starts began")
        return record
    whole_end, damaged_end = _end(blocks[GIVEN]), _end(blocks[DAMAGED])
    record.update(reading(set(edges), hurt, whole_end, damaged_end))
    record["energy"] = {WHOLE: float(blocks[GIVEN]["energy"]), DAMAGED: float(blocks[DAMAGED]["energy"])}
    record["sweeps_made"] = {WHOLE: _sweeps(blocks[GIVEN], n), DAMAGED: _sweeps(blocks[DAMAGED], n)}
    record["ended"] = {name: (blocks[key].get("ended") or {}).get("reason")
                       for name, key in ((WHOLE, GIVEN), (DAMAGED, DAMAGED)) if blocks[key].get("ended")}
    if probe:
        record["probes"] = {"plain": probed(n, edges, seed), WHOLE: probed(n, whole_end, seed),
                            DAMAGED: probed(n, damaged_end, seed)}
    return record


def _median(values: list[float]) -> float | None:
    ordered = sorted(values)
    if not ordered:
        return None
    middle = len(ordered) // 2
    return float(ordered[middle]) if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2.0


def _rounded(value: float | None) -> float | None:
    return None if value is None else round(float(value), 4)


def shares(records: list[dict]) -> dict:
    rewired_edges = [float(r["rewired"]) for r in records]
    return {
        "seeds": len(records),
        "kept_whole": round(_median([r["whole"]["kept"] / r["edges"] for r in records]), 4),
        "other_whole": round(_median([r["whole"]["other"] / r["edges"] for r in records]), 4),
        "untouched": sum(1 for r in records if r["whole"]["kept"] == r["edges"] and r["whole"]["other"] == 0),
        "still_there": round(_median([r["damaged"]["added_still_there"] / k
                                      for r, k in zip(records, rewired_edges, strict=True)]), 4),
        "back": round(_median([r["damaged"]["removed_back"] / k
                               for r, k in zip(records, rewired_edges, strict=True)]), 4),
        "back_in_whole": round(_median([r["whole"]["of_the_removed_present"] / k
                                        for r, k in zip(records, rewired_edges, strict=True)]), 4),
        "kept_damaged": round(_median([r["damaged"]["kept"] / r["edges"] for r in records]), 4),
        "other_damaged": round(_median([r["damaged"]["other"] / r["edges"] for r in records]), 4),
        "damage_as_put": sum(1 for r, k in zip(records, rewired_edges, strict=True)
                             if r["damaged"]["added_still_there"] == k and r["damaged"]["removed_back"] == 0
                             and r["damaged"]["other"] == k and r["damaged"]["kept"] == r["edges"] - k)}


def classed(found: dict, bands: dict) -> str:
    put = 1.0 / float(bands["one_in"])
    if found["kept_whole"] < bands["kept_whole_at_least"]:
        return LOSES
    if found["untouched"] == found["seeds"] and found["damage_as_put"] == found["seeds"]:
        return FROZEN
    others = found["other_damaged"] - found["other_whole"]
    gone = found["still_there"] <= bands["still_there_at_most"]
    clean = others <= bands["others_at_most_of_the_damage"] * put
    back = found["back"] >= found["back_in_whole"] - bands["back_within"]
    if gone and clean and back:
        return MENDS
    if found["kept_damaged"] < bands["collapsed_below_of_whole"] * found["kept_whole"]:
        return COLLAPSES
    if gone and clean:
        return CLEARS
    return SPREADS if apart_of_put(found, bands) > 1.0 else EASES


def apart_of_put(found: dict, bands: dict) -> float:
    put = 2.0 / float(bands["one_in"])
    apart = (found["kept_whole"] - found["kept_damaged"]) + (found["other_damaged"] - found["other_whole"])
    return round(apart / put, 3)


CAP = "mean_degree_cap"


def summary(records: list[dict], bands: dict) -> list[dict]:
    out = []
    keys = sorted({(r["law"], r["start"]) for r in records})
    for law, start in keys:
        every = sorted((r for r in records if (r["law"], r["start"]) == (law, start)), key=lambda r: r["seed"])
        rows = [r for r in every if not r.get("unread")]
        said = {"law": law, "label": every[0].get("label"), "start": start, "control": every[0].get("control"),
                "class": every[0].get("class"), "n": every[0]["n"], "sweeps": every[0]["sweeps"],
                "edges": every[0]["edges"], "rewired": every[0]["rewired"], "unread": len(every) - len(rows),
                "stopped": sum(1 for r in rows if r.get("stopped_in")),
                "capped": sum(1 for r in rows if (r.get("ended") or {}).get(DAMAGED) == CAP),
                "capped_whole": sum(1 for r in rows if (r.get("ended") or {}).get(WHOLE) == CAP)}
        if not rows:
            out.append(dict(said, seeds=0, word=None, apart_of_put=None, probes=None, reads_as_whole=None))
            continue
        found = shares(rows)
        probes = next((r["probes"] for r in rows if r.get("probes")), None)
        out.append({**said, **found, "word": classed(found, bands), "apart_of_put": apart_of_put(found, bands),
                    "probes": probes, "reads_as_whole": reads_as_whole(probes, bands)})
    return out


def reads_as_whole(probes: dict | None, bands: dict) -> bool | None:
    if not probes:
        return None
    ours, theirs = probes[DAMAGED], probes[WHOLE]
    if ours.get("half_volume_radius") is None or theirs.get("half_volume_radius") is None:
        return None
    if ours.get("local_d_s") is None or theirs.get("local_d_s") is None:
        return False
    return (ours["half_volume_radius"] >= bands["radius_at_least_of_whole"] * theirs["half_volume_radius"]
            and abs(ours["local_d_s"] - theirs["local_d_s"]) <= bands["d_s_within"]
            and ours.get("giant_fraction") == theirs.get("giant_fraction"))


def counted(rows: list[dict]) -> dict:
    out: dict[str, dict[str, int]] = {}
    for row in rows:
        if row.get("control"):
            continue
        by = out.setdefault(row["start"], {word: 0 for word in ORDER})
        if row["word"] is not None:
            by[row["word"]] += 1
    return out


def judged(records: list[dict], criterion: dict) -> dict:
    bands = dict(criterion["bands"], one_in=criterion["one_in"])
    rows = summary(records, bands)
    laws = [row for row in rows if not row.get("control") and row["word"] is not None]
    control = [row for row in rows if row.get("control") and row["word"] is not None]
    moving = [row for row in laws if row["word"] not in (LOSES, FROZEN)]
    without = _rounded(_median([row["back"] for row in moving if row["start"] in criterion["without_triangles"]]))
    within = _rounded(_median([row["back"] for row in moving if row["start"] in criterion["with_triangles"]]))
    holds = {"M1": None if not control else all(row["word"] not in (MENDS, CLEARS) for row in control),
             "M2": None if without is None else without <= bands["lottery_back_at_most"],
             "M3": None if without is None or within is None else within > without,
             "M4": None if not laws else not any(row["word"] == MENDS for row in laws)}
    read = [row for row in laws if row["reads_as_whole"] is not None]
    return {"contract": CONTRACT, "criterion": criterion.get("contract"), "holds": holds,
            "passes": all(value is True for value in holds.values()),
            "failing": [name for name, value in holds.items() if value is False],
            "not_read": [name for name, value in holds.items() if value is None],
            "back": {"without_triangles": without, "with_triangles": within},
            "counts": counted(rows), "pairs": len(laws), "laws": len({row["law"] for row in laws}),
            "not_read_pairs": [{"label": row["label"], "start": row["start"]} for row in rows if row["word"] is None],
            "runs": {"all": len(records), "unread": sum(1 for r in records if r.get("unread")),
                     "stopped_at_the_budget": sum(1 for r in records if r.get("stopped_in")),
                     "damaged_ended_at_the_cap": sum(1 for r in records if (r.get("ended") or {}).get(DAMAGED) == CAP),
                     "whole_ended_at_the_cap": sum(1 for r in records if (r.get("ended") or {}).get(WHOLE) == CAP)},
            "reads_as_whole": {"read": len(read), "as_whole": sum(1 for row in read if row["reads_as_whole"])},
            "menders": [{"law": row["law"], "label": row["label"], "start": row["start"]}
                        for row in laws if row["word"] == MENDS],
            "nearest": [{"law": row["law"], "label": row["label"], "start": row["start"], "word": row["word"],
                         "apart_of_put": row["apart_of_put"]}
                        for row in sorted(moving, key=lambda row: (row["apart_of_put"], row["label"], row["start"]))[:10]],
            "summary": rows}


def load_dex(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


__all__ = ["CLEARS", "COLLAPSES", "CONTRACT", "CRITERION", "DAMAGED", "EASES", "FROZEN", "LOSES", "MENDS", "ORDER",
           "SPREADS", "WHOLE", "WORDS", "apart_of_put", "classed", "counted", "family_of", "job_limits", "judged", "keepers", "lattice", "law_at",
           "load_dex", "probed", "reading", "reads_as_whole", "rewired", "run_pair", "shares", "summary"]
