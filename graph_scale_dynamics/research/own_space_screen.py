from __future__ import annotations

import time
from pathlib import Path

from graph_scale_dynamics.artifact_store import graph_archive as A
from graph_scale_dynamics.research import own_space_healing as H

CONTRACT = "gsd-own-space-screen-1"
SEEDS = 3
SIZE = 1024
SAID = ("each class's central law: its first three seeds at one size run again from the dex's own records, kept in the "
        "graph archive only where they reproduce the dex to the bit; every start whose end state the law made (at least "
        "one accepted move) and certified, damaged and run on as the healing harness does, the probes read at the long "
        "arm's end (criterion 3); words per law, start, size and damage, and per class as shares; no vote")
MADE, NOT_MADE, NOT_CERTIFIED, NOT_KEPT = "made", "no accepted move", "not certified", "not reproduced to the bit"


def classed(path) -> tuple[dict, dict]:
    from graph_scale_dynamics.operations import dex as D
    part = D.read_part(Path(path))
    merged = D.merge([part], science=dict(part.get("science") or {}),
                     made_by={"study": part.get("study"), "folder": "own_space_screen"})
    return part, D.with_classes(D.with_trails(merged))


def centres(document: dict) -> list[dict]:
    table = (document.get("classes") or {}).get("table") or {}
    return [{"law": str(entry["centre"]), "class": str(entry.get("name")), "number": entry.get("number"),
             "members": len(entry.get("members") or []), "words": entry.get("words") or {}}
            for entry in table.get("classes") or [] if entry.get("centre")]


def plan(part: dict, chosen: list[dict], n: int = SIZE, seeds: int = SEEDS) -> dict:
    from graph_scale_dynamics.operations import zone_bench as B
    out = None
    for centre in chosen:
        spec = B.spec_of(part, law=centre["law"], to_n=int(n))
        first = sorted({int(job["seed"]) for job in spec["jobs"] if int(job["n"]) == int(n)})[:int(seeds)]
        jobs = [next(job for job in spec["jobs"] if int(job["n"]) == int(n) and int(job["seed"]) == seed)
                for seed in first]
        if out is None:
            out = dict(spec, law=None, laws={}, executions={}, jobs=[], without_execution=0)
        out["laws"].update(spec["laws"])
        out["executions"].update({job["run"]: spec["executions"][job["run"]] for job in jobs})
        out["jobs"].extend(jobs)
        out["without_execution"] += int(spec.get("without_execution") or 0)
    return dict(out or {}, own_space_screen={"contract": CONTRACT, "n": int(n), "seeds": int(seeds),
                                           "laws": [centre["law"] for centre in chosen]})


def moved(part: dict, laws) -> dict[tuple, int]:
    wanted = set(laws)
    return {(str(row["law"]), int(row["n"]), int(row["seed"]), str(row.get("chain"))): int(row.get("accepted_moves") or 0)
            for row in part.get("chains") or [] if str(row.get("law")) in wanted}


def eligible(entry: dict, accepted: dict[tuple, int]) -> list[tuple[dict, str]]:
    out = []
    for chain in entry.get("chains") or []:
        key = (str(entry["law"]), int(entry["n"]), int(entry["seed"]), str(chain["start"]))
        if not chain.get("ran") or chain.get("held_back") is not False or chain.get("refused_alone"):
            out.append((chain, NOT_CERTIFIED))
        elif int(accepted.get(key) or 0) <= 0:
            out.append((chain, NOT_MADE))
        else:
            out.append((chain, MADE))
    return out


def run(archive, entries: list[dict], accepted: dict[tuple, int], engine: str, *, probes_at: int | None = H.LONG,
        done=None, damages=H.DAMAGES):
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    simulate = simulate_of(engine)
    finished = set(done or ())
    for entry in entries:
        spec = archive.spec(A.LAWS, entry["law_spec"])
        for chain, why in eligible(entry, accepted):
            key = (str(entry["law"]), int(entry["n"]), int(entry["seed"]), str(chain["start"]))
            if key in finished:
                continue
            said = {"law": key[0], "n": key[1], "seed": key[2], "start": key[3], "entry": entry["name"]}
            if why != MADE:
                yield dict(said, left=why)
                continue
            began = time.monotonic()
            edges = archive.graph(int(entry["n"]), chain["sha256"])
            record = H.run_start(spec, key[1], key[2], key[3], edges, simulate=simulate, engine=engine,
                                 damages=damages, probes_at=probes_at)
            yield dict(record, **said, wall=round(time.monotonic() - began, 3))


def of_envelope(envelope: dict, law: str, spec: dict, simulate, engine: str, *, name: str | None = None,
                probes_at=H.LONG, damages=H.DAMAGES, lengths=H.LENGTHS) -> list[dict]:
    from graph_scale_dynamics.artifact_store.retention import kept_terminal
    from graph_scale_dynamics.domain import chain_list as CL
    from graph_scale_dynamics.reporting import study_tables as T
    n, seed = int(envelope["n"]), int(envelope["seed"])
    compact = {"rung_terminal": kept_terminal(envelope.get("rung_terminal"))}
    kept = {str(r.get("start")): r for r in CL.records(envelope)}
    edges, chains, accepted = {}, [], {}
    for block in CL.blocks(envelope):
        start = str(block.get("start"))
        edges[start] = block.get("edge_list") or []
        chains.append({"start": start, "ran": not (kept.get(start) or {}).get("skipped"),
                       **T.chain_verdict(compact, start), "refused_alone": T.start_refused(compact, start)})
        accepted[(str(law), n, seed, start)] = int(T.chain_work(kept.get(start) or {}, None)["accepted_moves"] or 0)
    entry = {"law": str(law), "n": n, "seed": seed, "chains": chains}
    out = []
    for chain, why in eligible(entry, accepted):
        said = {"law": str(law), "n": n, "seed": seed, "start": chain["start"], "entry": name}
        if why != MADE:
            out.append(dict(said, left=why))
            continue
        began = time.monotonic()
        record = H.run_start(spec, n, seed, chain["start"], edges[chain["start"]], simulate=simulate, engine=engine,
                             damages=damages, probes_at=probes_at, lengths=lengths)
        out.append(dict(record, **said, wall=round(time.monotonic() - began, 3)))
    return out


def of_longer_envelope(envelope: dict, law: str, spec: dict, simulate, engine: str, *,
                       name: str | None = None) -> list[dict]:
    return of_envelope(envelope, law, spec, simulate, engine, name=name, probes_at=(H.LONG, H.LONGEST),
                       lengths=H.THREE)


def words_of(records: list[dict], damages=H.DAMAGES, lengths=H.LENGTHS) -> list[dict]:
    groups: dict[tuple, list[dict]] = {}
    for record in records:
        if record.get("left"):
            continue
        groups.setdefault((record["law"], int(record["n"]), record["start"]), []).append(record)
    out = []
    for (law, n, start), held in sorted(groups.items()):
        for cell in H.words(held, damages, lengths):
            out.append(dict(cell, law=law, n=n, start=start))
    return out


KEPT = ("put", "worst", "absolute", "spread", "giant", "removed", "added")


def summary_of(records: list[dict], damages=H.DAMAGES, lengths=H.LENGTHS) -> list[dict]:
    out: dict[str, dict] = {}
    for cell in words_of(records, damages, lengths):
        held = out.setdefault(str(cell["start"]), {"start": str(cell["start"]), "seeds": int(cell["seeds"]),
                                                    "words": {}, "end": {}, "kept": {}})
        at = tuple(lengths).index(int(cell["length"]))
        end = cell.get("end")
        held["words"].setdefault(cell["damage"], [None] * len(lengths))[at] = cell["word"]
        held["end"].setdefault(cell["damage"], [None] * len(lengths))[at] = (
            None if end is None else float(f"{float(end):.3g}"))
        held["kept"].setdefault(cell["damage"], [None] * len(lengths))[at] = {
            key: cell.get(key) for key in KEPT if cell.get(key) is not None}
    left = sorted({(str(r["start"]), str(r["left"])) for r in records if r.get("left")})
    return list(out.values()) + [{"start": start, "left": why} for start, why in left if start not in out]


def longer_summary_of(records: list[dict], damages=H.DAMAGES) -> list[dict]:
    return summary_of(records, damages, H.THREE)


def shares(words: list[dict], chosen: list[dict], length: int = H.LONG) -> list[dict]:
    by_law: dict[str, list[dict]] = {}
    for cell in words:
        if int(cell["length"]) == int(length) and cell.get("word") is not None:
            by_law.setdefault(str(cell["law"]), []).append(cell)
    out = []
    for centre in chosen:
        cells = by_law.get(centre["law"]) or []
        counted: dict[str, int] = {}
        for cell in cells:
            counted[cell["word"]] = counted.get(cell["word"], 0) + 1
        starts = sorted({cell["start"] for cell in cells})
        out.append({"class": centre["class"], "number": centre["number"], "law": centre["law"], "starts": starts,
                    "cells": len(cells), "words": counted,
                    "shares": {word: round(count / len(cells), 3) for word, count in counted.items()} if cells else {},
                    "restores_all": bool(cells) and all(cell["word"] == H.RESTORES for cell in cells)})
    return out


__all__ = ["longer_summary_of", "of_longer_envelope", "CONTRACT", "KEPT", "MADE", "NOT_CERTIFIED", "NOT_KEPT", "NOT_MADE", "SAID", "SEEDS", "SIZE", "centres", "classed",
           "eligible", "moved", "of_envelope", "plan", "run", "shares", "summary_of", "words_of"]
