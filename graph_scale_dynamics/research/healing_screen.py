from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.research import mender_screen as S

CONTRACT = "gsd-healing-screen-1"
CRITERION = "healing_screen_criterion.json"
LATTICES = ("square", "triangular", "cubic", "bcc", "fcc", "tesseract")
FILLS = "fills"
WORDS = dict(S.WORDS, **{FILLS: "the whole lattice is filled: its start ends at the cap of mean degree, or holds more "
                                "other edges than half the lattice's own"})
ORDER = (S.MENDS, S.CLEARS, S.EASES, S.FROZEN, S.SPREADS, S.COLLAPSES, FILLS, S.LOSES)
POINTS = {S.MENDS: 4, S.CLEARS: 3, S.EASES: 2, S.FROZEN: 1, S.SPREADS: 0, S.COLLAPSES: 0, FILLS: 0, S.LOSES: 0}
HEALS = (S.MENDS, S.CLEARS)
KEEPS_UNDER_DAMAGE = (S.MENDS, S.CLEARS, S.EASES, S.FROZEN)


def damaged_name(one_in: int) -> str:
    return f"{S.DAMAGED}_{int(one_in)}"


def central_laws(dex: dict) -> list[dict]:
    from graph_scale_dynamics.operations import register
    out = []
    for zone in dex.get("zones") or []:
        central = zone.get("central") or {}
        law = (zone.get("laws") or {}).get(str(central.get("law") or ""))
        if not law or not law.get("spec"):
            continue
        found = law.get("conditions") or {}
        starts = {name: {"state": cell.get("state"), "d": cell.get("d")}
                  for name, cell in (found.get("starts") or {}).items()}
        out.append({"law": str(central["law"]), "zone": zone.get("zone"),
                    "label": register.shown_name(central["law"], central.get("label"), law.get("codes"), {}),
                    "codes": list(law.get("codes") or []), "found": (zone.get("found") or {}).get("class"),
                    "class": (zone.get("class") or {}).get("name"), "dynamics": zone.get("dynamics"),
                    "spec": law["spec"], "starts": starts, "read_at": found.get("n")})
    return sorted(out, key=lambda row: (row["zone"] is None, row["zone"] or 0, row["law"]))


def run_law(spec: dict, start: str, n: int, seed: int, sweeps: int, damages, *, simulate=None,
            engine: str | None = None, probe: bool = False) -> dict:
    if simulate is None:
        from graph_scale_dynamics.services.worker.engine_registry import resolve_engine
        engine, simulate, _fingerprint = resolve_engine({})
    edges = S.lattice(start, n)
    family = S.family_of(start)
    hurts = {int(k): S.rewired(edges, n, int(k), seed, start) for k in damages}
    out = simulate(S.law_at(spec, sweeps), int(n), int(seed),
                   given_start={"name": S.WHOLE, "family": family, "edges": edges},
                   more_given=[{"name": damaged_name(k), "family": family, "edges": hurts[k]["edges"]}
                               for k in sorted(hurts, reverse=True)], **S.job_limits(n))
    blocks = {block["start"]: block for block in out["sampling_checkpoint"]["chains"]}
    stopped = (out.get("termination") or {}).get("chain_stopped") if out.get("stopped") else None
    record = {"start": start, "n": int(n), "seed": int(seed), "sweeps": int(sweeps), "engine": engine,
              "edges": len(edges), "stopped_in": stopped, "damages": {}}
    if S.GIVEN not in blocks:
        ending = out.get("termination") or {}
        record["unread"] = (f"the seed's budget was spent in the chain from {stopped} before the lattice began"
                            if stopped else f"the chain from {ending.get('chain') or S.EMPTY} ended at "
                                            f"{ending.get('reason')} before the lattice's starts began")
        return record
    whole_end = S._end(blocks[S.GIVEN])
    record["whole_energy"] = float(blocks[S.GIVEN]["energy"])
    record["whole_sweeps"] = S._sweeps(blocks[S.GIVEN], n)
    record["whole_ended"] = (blocks[S.GIVEN].get("ended") or {}).get("reason")
    if probe:
        record["probes"] = {"plain": S.probed(n, edges, seed), S.WHOLE: S.probed(n, whole_end, seed)}
    for one_in, hurt in sorted(hurts.items(), reverse=True):
        block = blocks.get(damaged_name(one_in))
        if block is None:
            record["damages"][str(one_in)] = {"unread": f"the seed's budget was spent in the chain from {stopped} "
                                                        "before this damaged start began"}
            continue
        damaged_end = S._end(block)
        found = S.reading(set(edges), hurt, whole_end, damaged_end)
        found.update(energy=float(block["energy"]), sweeps_made=S._sweeps(block, n),
                     ended=(block.get("ended") or {}).get("reason"))
        if probe:
            record["probes"][damaged_name(one_in)] = S.probed(n, damaged_end, seed)
        record["damages"][str(one_in)] = found
    return record


def at_damage(record: dict, one_in: int) -> dict | None:
    found = (record.get("damages") or {}).get(str(int(one_in)))
    if record.get("unread") or not found or found.get("unread"):
        return None
    ended = {}
    if record.get("whole_ended"):
        ended[S.WHOLE] = record["whole_ended"]
    if found.get("ended"):
        ended[S.DAMAGED] = found["ended"]
    probes = record.get("probes")
    return {"law": record["law"], "label": record.get("label"), "start": record["start"], "seed": record["seed"],
            "n": record["n"], "sweeps": record["sweeps"], "control": record.get("control"),
            "class": record.get("class"), "edges": found["edges"], "rewired": found["rewired"],
            "whole": found["whole"], "damaged": found["damaged"], "stopped_in": record.get("stopped_in"),
            "ended": ended, "probes": None if not probes else {
                "plain": probes["plain"], S.WHOLE: probes[S.WHOLE],
                S.DAMAGED: probes.get(damaged_name(one_in)) or {}}}


def rows_at(records: list[dict], one_in: int, bands: dict) -> list[dict]:
    flat, unread = [], []
    for record in records:
        found = at_damage(record, one_in)
        if found is None:
            unread.append({"law": record["law"], "label": record.get("label"), "start": record["start"],
                           "seed": record["seed"], "n": record["n"], "sweeps": record["sweeps"],
                           "edges": record.get("edges"), "rewired": round(int(record.get("edges") or 0) / int(one_in)),
                           "control": record.get("control"), "class": record.get("class"), "unread": True})
        else:
            flat.append(found)
    rows = S.summary(flat + unread, dict(bands, one_in=int(one_in)))
    for row in rows:
        row["one_in"] = int(one_in)
        if row["word"] not in (None, S.LOSES) and (row.get("capped_whole") or
                                                   row["other_whole"] >= bands["fills_others_at_least"]):
            row["word"] = FILLS
    return rows


def ranked(rows: list[dict], laws: list[dict], damages) -> list[dict]:
    out = []
    for law in laws:
        mine = [row for row in rows if row["law"] == law["law"] and not row.get("control")]
        words = {str(k): {row["start"]: row["word"] for row in mine if row["one_in"] == int(k)} for k in damages}
        points = sum(POINTS.get(word, 0) for by in words.values() for word in by.values() if word)
        heals = sorted({start for by in words.values() for start, word in by.items() if word in HEALS},
                       key=LATTICES.index)
        keeps = sorted({row["start"] for row in mine if row["word"] not in (None, S.LOSES, FILLS)},
                       key=LATTICES.index)
        through = {str(k): sorted((start for start, word in words[str(k)].items() if word in KEEPS_UNDER_DAMAGE),
                                  key=LATTICES.index) for k in damages}
        nearest = [row["apart_of_put"] for row in mine if row["word"] not in (None, S.LOSES, FILLS, S.FROZEN)
                   and row.get("apart_of_put") is not None]
        out.append({"law": law["law"], "label": law["label"], "zone": law["zone"], "found": law.get("found"),
                    "class": law.get("class"), "dynamics": law.get("dynamics"), "points": points, "heals": heals,
                    "keeps": keeps, "through": through, "words": words,
                    "nearest": None if not nearest else min(nearest),
                    "from_empty": (law.get("starts") or {}).get("empty"),
                    "from_random": (law.get("starts") or {}).get("given")})
    out.sort(key=lambda row: (-row["points"], -len(row["heals"]), -len(row["keeps"]),
                              row["nearest"] if row["nearest"] is not None else float("inf"),
                              row["zone"] if row["zone"] is not None else 10 ** 9, row["law"]))
    for place, row in enumerate(out, 1):
        row["rank"] = place
    return out


def _probe(probes: dict | None, name: str, key: str):
    value = ((probes or {}).get(name) or {}).get(key)
    return None if value is None else round(float(value), 3)


def healing_pairs(rows: list[dict]) -> list[dict]:
    out = []
    for row in rows:
        if row.get("control") or row["word"] not in HEALS:
            continue
        probes = row.get("probes")
        out.append({"law": row["law"], "label": row["label"], "start": row["start"], "one_in": row["one_in"],
                    "word": row["word"], "apart_of_put": row["apart_of_put"],
                    "kept_of_whole": None if not row["kept_whole"] else round(row["kept_damaged"] / row["kept_whole"], 4),
                    "nearer": row["apart_of_put"] <= 1.0, "reads_as_whole": row.get("reads_as_whole"),
                    "d_s": [_probe(probes, S.WHOLE, "local_d_s"), _probe(probes, S.DAMAGED, "local_d_s")],
                    "radius": [_probe(probes, S.WHOLE, "half_volume_radius"),
                               _probe(probes, S.DAMAGED, "half_volume_radius")]})
    return sorted(out, key=lambda pair: (pair["label"] or "", LATTICES.index(pair["start"]), -pair["one_in"]))


def judged(records: list[dict], criterion: dict, laws: list[dict]) -> dict:
    damages = [int(k) for k in criterion["damages"]]
    bands = dict(criterion["bands"])
    rows = [row for k in damages for row in rows_at(records, k, bands)]
    read = [row for row in rows if row["word"] is not None]
    mine = [row for row in read if not row.get("control")]
    control = [row for row in read if row.get("control")]
    moving = [row for row in mine if row["word"] not in (S.LOSES, FILLS, S.FROZEN)]

    def back(one_in: int, starts) -> float | None:
        values = [row["back"] for row in moving if row["one_in"] == one_in and row["start"] in starts]
        return None if not values else round(S._median(values), 4)

    lottery = {str(k): {"without_triangles": back(k, criterion["without_triangles"]),
                        "with_triangles": back(k, criterion["with_triangles"])} for k in damages}
    board = ranked(read, laws, damages)
    holds = {
        "H1": None if not mine else not any(row["word"] == S.MENDS for row in mine if row["one_in"] == damages[0]),
        "H2": None if not mine else not any(row["word"] == S.MENDS for row in mine if row["one_in"] == damages[-1]),
        "H3": None if not board else all(len(row["heals"]) <= 1 for row in board),
        "H4": None if any(lottery[str(k)]["without_triangles"] is None for k in damages) else all(
            lottery[str(k)]["without_triangles"] <= bands["lottery_back_at_most"] for k in damages),
        "H5": None if not control else all(row["word"] not in HEALS for row in control),
        "H6": None if not board else not any(set(row["keeps"]) == set(LATTICES) for row in board)}
    counts = {str(k): {start: {word: sum(1 for row in mine if row["one_in"] == k and row["start"] == start
                                         and row["word"] == word) for word in ORDER}
                       for start in LATTICES} for k in damages}
    return {"contract": CONTRACT, "criterion": criterion.get("contract"), "holds": holds,
            "passes": all(value is True for value in holds.values()),
            "failing": [name for name, value in holds.items() if value is False],
            "not_read": [name for name, value in holds.items() if value is None],
            "damages": damages, "laws": len(laws), "pairs": len({(row["law"], row["start"]) for row in mine}),
            "counts": counts, "lottery": lottery, "board": board, "healing": healing_pairs(read),
            "runs": {"all": len(records), "unread": sum(1 for r in records if r.get("unread")),
                     "stopped_at_the_budget": sum(1 for r in records if r.get("stopped_in")),
                     "damaged_unread": {str(k): sum(1 for r in records if not r.get("unread")
                                                     and ((r.get("damages") or {}).get(str(k)) or {}).get("unread"))
                                        for k in damages},
                     "ended_at_the_cap": {str(k): sum(1 for r in records
                                                      if ((r.get("damages") or {}).get(str(k)) or {}).get("ended")
                                                      == S.CAP) for k in damages},
                     "whole_ended_at_the_cap": sum(1 for r in records if r.get("whole_ended") == S.CAP)},
            "summary": rows}


def load_dex(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


__all__ = ["CONTRACT", "CRITERION", "FILLS", "HEALS", "ORDER", "WORDS", "KEEPS_UNDER_DAMAGE", "LATTICES", "POINTS", "at_damage",
           "central_laws", "damaged_name", "healing_pairs", "judged", "load_dex", "ranked", "rows_at", "run_law"]
