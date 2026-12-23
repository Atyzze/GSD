#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.classes.reader import NOT_READ  # noqa: E402
from graph_scale_dynamics.research import limit_sweep as LS  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402
from tools import study_195_reading as S195  # noqa: E402
from tools import study_196_reading as S196  # noqa: E402
from tools import study_197_reading as S197  # noqa: E402

STUDY = "198"
NAMES = {"W1": "every law with a class has its limits", "W2": "a locked start beside the edge that ends its lock does not move", "W3": "the 13 laws put in by hand lock what they were made to lock",
         "W4": "a locked start goes at the edge worked out", "W5": "an edge is the same on a second seed", "W6": "at zero temperature the moves decide as the weights do", "W7": "197's V1 to V5 hold here"}
BARS = tuple(NAMES)
JUDGED_AT_LAWS = ("W4", "W5", "W6")
HAND_FED = "lattice_lock_laws.json"


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def _verdict(holds, read: str, **more) -> dict:
    return dict({"holds": holds, "read": read}, **more)


def optional(bundle: Path, name: str) -> list[dict]:
    try:
        return list(S194.table(bundle, name))
    except (KeyError, OSError, ValueError):
        return []


def archived_of(focus: dict) -> set[str]:
    from graph_scale_dynamics.operations import retired
    return set(retired.here(focus))


def with_a_class(rows: list[dict]) -> set[str]:
    return {str(row["law"]) for row in rows if not {part.partition(":")[0].strip() for part in str(row.get("class") or NOT_READ[0]).split(";")} & set(NOT_READ)}


def w1(limits: list[dict], classed: set[str], archived: set[str]) -> dict:
    done, failed = {row["law"] for row in limits if row["status"] == "done"}, [row for row in limits if row["status"] == "failed"]
    owed = sorted(law for law in classed - archived if law not in done and law not in {row["law"] for row in failed})
    here = [row for row in limits if row["status"] == "done" and not row.get("carried")]
    hours = sum(float(row.get("wall_seconds") or 0.0) for row in here) / 3600.0
    return _verdict(False if failed else None if owed or not done else True, f"{len(done):,} laws have their limits, {len(here):,} swept here in {hours:.1f} core hours; {len(owed):,} owed, {len(failed):,} failed",
                    failed=[[row["law"], row.get("error")] for row in failed[:20]], owed=owed[:20])


def w2(limits: list[dict]) -> dict:
    ran, moved = 0, []
    for row in limits:
        for weight in (row.get("reading") or {}).get("weights") or []:
            for side in ("down", "up"):
                for start, held in (weight[side].get("proved") or {}).items():
                    ran += 1
                    if not held:
                        moved.append([row["law"], weight["term"], side, start])
    return _verdict(None if not ran else not moved, f"{ran:,} locked starts run beside the edge that would end their lock, {len(moved):,} moved", moved=moved[:20])


def by_hand() -> dict[str, list[str]]:
    from graph_scale_dynamics.operations import hand_fed
    held = json.loads((hand_fed.KNOWN_ANSWERS.parent / HAND_FED).read_text(encoding="utf-8"))
    return {hand_fed.law_of(law["spec"])["law"]: list(law["locks"]) for law in held["laws"]}


def w3(chains: list[dict], made: dict[str, list[str]]) -> dict:
    ran, moved, seen = 0, [], set()
    for row in chains:
        law = str(row["candidate_id"])
        if law in made and row.get("ran") and str(row.get("chain")) in made[law]:
            ran += 1
            seen.add((law, str(row["chain"])))
            if int(row.get("accepted_moves") or 0):
                moved.append([law, str(row["chain"]), int(row["n"]), row.get("seed")])
    wanted = {(law, start) for law, starts in made.items() for start in starts}
    return _verdict(False if moved else None if seen != wanted else True, f"{ran:,} runs of the lattices the {len(made):,} laws lock, {len(moved):,} moved; {len(wanted - seen):,} of {len(wanted):,} not run yet", moved=moved[:20])


def edges_of(limits: list[dict], specs: dict[str, dict]) -> list[dict]:
    return [dict(edge, law=row["law"]) for row in limits if row["status"] == "done" and not row.get("carried") and specs.get(row["law"]) for edge in LS.beside_paper(specs[row["law"]], row["reading"])]


def w4(edges: list[dict], bar: dict) -> dict:
    first = [edge for edge in edges if edge["locked_first"]]
    on = [edge for edge in first if edge["kind"] == LS.LOCK]
    return _verdict(None if not first else len(on) >= float(bar["share"]) * len(first), f"of {len(first):,} edges at which a locked start is the first to change, {len(on):,} on the edge worked out",
                    off=[[edge["law"], edge["term"], edge["side"]] for edge in first if edge["kind"] != LS.LOCK][:20])


def w5(edges: list[dict], bar: dict) -> dict:
    same = sum(1 for edge in edges if edge["again"])
    return _verdict(None if not edges else same >= float(bar["share"]) * len(edges), f"{same:,} of {len(edges):,} edges in a weight at zero temperature the same on a second seed")


def _limited(share: dict, most: float) -> bool:
    return any((share.get(side) or {}).get("other_at") is not None and float(share[side]["other_at"]) <= most for side in ("down", "up"))


def w6(limits: list[dict], specs: dict[str, dict], bar: dict) -> dict:
    from graph_scale_dynamics.research import frozen_paper
    cold = [row for row in limits if row["status"] == "done" and not row.get("carried") and frozen_paper.zero_temperature(specs.get(row["law"]))]
    counts = {name: sum(1 for row in cold if _limited(row["reading"][name], float(bar["at_most"]))) for name in (LS.LOCALITY, LS.SWAP)}
    either = sum(1 for row in cold if any(_limited(row["reading"][name], float(bar["at_most"])) for name in (LS.LOCALITY, LS.SWAP)))
    return _verdict(None if not cold else either >= float(bar["share"]) * len(cold), f"of {len(cold):,} laws at zero temperature {either:,} have a limit in the moves: {counts[LS.LOCALITY]:,} in the locality, {counts[LS.SWAP]:,} in the share of swaps")


def w7(tables: dict, study: dict, members: dict[str, dict]) -> dict:
    mine, ended = S196.drawn(tables["laws"], study)
    drawn = {str(row["candidate_id"]) for row in mine}
    blind = [row for row in tables["chains"] if str(row["candidate_id"]) in drawn]
    said = S197.paper(blind, members)
    found = {"V1": S197.v1(S197.by_law(blind), ended, [int(n) for n in S197.criterion()["bars"]["V1"]["sizes"]]), "V2": S197.v2(blind), "V3": S197.v3(said), "V4": S197.v4(S197.paper(tables["chains"], members)),
             "V5": S195.t7(tables["chains"], tables["readings"], members, {}, False)}
    failed = [name for name, one in found.items() if one["holds"] is False]
    return _verdict(False if failed else None if any(one["holds"] is None for one in found.values()) else True, "; ".join(f"{name} {S194.word(one, True)}: {one['read']}" for name, one in found.items()), bars=found)


def reported(edges: list[dict], limits: list[dict]) -> dict:
    kinds = {kind: {"edges": sum(1 for edge in edges if edge["kind"] == kind), "by_chance": round(sum(edge["chance"].get(kind, 0.0) for edge in edges), 1)} for kind in (LS.LOCK, LS.UNLOCKED, LS.TURNS, LS.NEITHER)}
    readings = [row["reading"] for row in limits if row["status"] == "done"]

    def none_found(reading: dict) -> list[str]:
        rows = [(row["term"], row) for row in reading["weights"]] + [(name, reading[name]) for name in (LS.TEMPERATURE, LS.LOCALITY, LS.SWAP)]
        return [name for name, row in rows if all((row.get(side) or {}).get("other_at") is None for side in ("down", "up"))]
    return {"edges": kinds, "a_limit_in_every_parameter": sum(1 for reading in readings if not none_found(reading)), "laws": len(readings)}


def reading(bundle: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    bundle, bars = Path(bundle), criterion()["bars"]
    tables = {name: list(S194.table(bundle, name)) for name in ("chains", "readings", "laws", "runs")}
    found = D.files(bundle, ("study.json", "focus.json"))
    study, focus = json.loads(found["study.json"]), json.loads(found.get("focus.json") or "{}")
    limits, members = optional(bundle, "limits"), {str(row["candidate_id"]): row for row in tables["laws"]}
    specs = {law: row.get("spec") for law, row in members.items() if row.get("spec")}
    classed = with_a_class(optional(bundle, "law_class"))
    edges = edges_of(limits, specs)
    here = sum(1 for row in limits if row["status"] == "done" and not row.get("carried"))
    out = {"study": STUDY, "bundle": bundle.name, "progress": {"swept": here, "judged_at": int(bars["W4"]["laws"]), "whole": here >= int(bars["W4"]["laws"])},
           "W1": w1(limits, classed, archived_of(focus)), "W2": w2(limits), "W3": w3(tables["chains"], by_hand()), "W4": w4(edges, bars["W4"]), "W5": w5(edges, bars["W5"]), "W6": w6(limits, specs, bars["W6"]),
           "W7": w7(tables, study, members), "reported": reported(edges, limits)}
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar], judged=out["progress"]["whole"] or bar not in JUDGED_AT_LAWS)
    return out


def lines(found: dict) -> list[str]:
    at, more = found["progress"], found["reported"]
    out = [f"{at['swept']:,} laws swept here" + ("" if at["whole"] else f"; W4 to W6 are judged once {at['judged_at']:,} have been")]
    out += [f"{bar}, {NAMES[bar]}, {S194.word(found[bar], found[bar]['judged'])}: {found[bar]['read']}" for bar in BARS]
    out.append("edges in the weights at zero temperature: " + "; ".join(f"{one['edges']:,} {kind} ({one['by_chance']:g} by chance)" for kind, one in more["edges"].items()))
    return [*out, f"{more['a_limit_in_every_parameter']:,} of {more['laws']:,} laws have a limit in every parameter"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_198_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle's folder or its .zip")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = reading(Path(args.bundle))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
