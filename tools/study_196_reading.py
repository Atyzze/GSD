#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import blind_census as C  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402
from tools import study_194_reading as S194  # noqa: E402
from tools import study_195_reading as S195  # noqa: E402

STUDY = "196"
NAMES = {"Q1": "a run is one start", "Q2": "no size of a start runs shorter than a smaller one",
         "Q3": "every chain's counts add up", "Q4": "every stored mean is its seeds'",
         "Q5": "the blind draw takes only what nothing else waits for", "Q6": "no gate that holds stops a law that scores",
         "Q7": "laws score as often as in 193's draw", "Q8": "no law grows a plane from nothing"}
BARS = tuple(NAMES)
JUDGED_AT_LAWS = ("Q7", "Q8")


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def _verdict(holds, read: str, **more) -> dict:
    return dict({"holds": holds, "read": read}, **more)


def drawn(laws: list[dict], study: dict) -> tuple[list[dict], list[dict]]:
    blind = set(C.blind_campaigns(study))
    mine = sorted((row for row in laws if str(row.get("campaign_id")) in blind), key=lambda row: int(row["candidate_number"]))
    ended = next((at for at, row in enumerate(mine) if S194.ended_because(row) is None), len(mine))
    return mine, mine[:ended]


def q1(chains: list[dict]) -> dict:
    ran: dict[str, list[str]] = collections.defaultdict(list)
    for row in chains:
        ran[str(row["job_id"])].append(str(row.get("chain")))
    several = {job: starts for job, starts in ran.items() if len(starts) != 1}
    return _verdict(None if not ran else not several, f"{len(ran):,} runs, {len(several):,} holding more than one start",
                    several=dict(list(several.items())[:20]))


def q2(chains: list[dict], start: int | None) -> dict:
    from graph_scale_dynamics.scheduling import run_length_floor as F
    if start is None:
        return _verdict(None, "the bundle names no size its floor holds from")
    found = F.audit(chains, start)
    told = ", ".join(f"{why} {count:,}" for why, count in found["under"].items())
    return _verdict(int(found["under"][F.AUDIT[3]]) == 0, f"from N={start:,}, {sum(found['under'].values()):,} of {found['seeds']:,} runs "
                    f"short of the most their start ran at a smaller size: {told}", under=found["under"], missed=found["missed"])


def q6(laws: list[dict], decisions: list[dict], holding: set[str]) -> dict:
    by_law = {str(row["candidate_id"]): row for row in laws}
    met: dict[str, dict[str, set]] = {gate: {"stopped": set(), "let through": set()} for gate in sorted(holding)}
    for row in decisions:
        facts = json.loads(row.get("facts_json") or "{}")
        passed = facts.get("salted_from")
        passed = passed.get("rule") if isinstance(passed, dict) else passed
        law = str(row["candidate_id"])
        if law not in by_law:
            continue
        if row.get("action") in ("stop", "hold") and row.get("rule") in holding:
            met[row["rule"]]["stopped"].add(law)
        elif passed in holding:
            met[passed]["let through"].add(law)
    wrong = {gate: sorted(law for held in kinds.values() for law in held if int(C.score_of(by_law[law]).get("score") or 0) > 0)
             for gate, kinds in met.items()}
    told = "; ".join(f"{gate}: {len(kinds['stopped']):,} stopped, {len(kinds['let through']):,} let through, {len(wrong[gate])} of them scoring"
                     for gate, kinds in met.items())
    return _verdict(None if not any(held for kinds in met.values() for held in kinds.values()) else not any(wrong.values()), told or "none holds",
                    wrong={gate: found for gate, found in wrong.items() if found})


def q7(census: dict, bar: dict) -> dict:
    least, of = int(bar["scoring"]), int(bar["laws"])
    said = f"{census['scoring']} of {census['laws']:,} laws score, where 193's rate gives {least * census['laws'] / of:.1f}"
    return _verdict(census["scoring"] >= least * census["laws"] / of if census["laws"] else None, said)


def q8(census: dict, bar: dict) -> dict:
    most = census["twins_most_d"]
    said = (f"{census['twins_scoring']} laws score on the empty or the random start, the largest dimension one of them reads "
            f"{'none' if most is None else most} (193: {bar['before']}; the bar under {bar['under']})")
    return _verdict(None if not census["laws"] else most is None or float(most) < float(bar["under"]), said,
                    best=[row for regime in census["regimes"].values() for row in regime["best"]])


def reading(bundle: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.research import behaviours
    from tools import floor_audit
    from tools import study_193_reading as S193
    bundle, bars = Path(bundle), criterion()["bars"]
    tables = {name: list(S194.table(bundle, name)) for name in ("chains", "readings", "rungs", "laws", "decisions", "runs")}
    study = json.loads(D.files(bundle, ("study.json",))["study.json"])
    mine, ended = drawn(tables["laws"], study)
    wanted = int(bars["Q7"]["laws"])
    whole = len(ended) >= wanted
    census = C.census(ended[:wanted], C.blind_campaigns(study))
    members = {str(row["candidate_id"]): row for row in tables["laws"]}
    held = {"specs": {law: row["spec"] for law, row in members.items() if row.get("spec")}, "by_law": behaviours.deepest_rows(tables["rungs"])}
    out = {"study": STUDY, "bundle": bundle.name,
           "progress": {"drawn": len(mine), "ended_in_order": len(ended), "judged_at": wanted, "whole": whole}, "census": census,
           "Q1": q1(tables["chains"]), "Q2": q2(tables["chains"], floor_audit.start_of(bundle)),
           "Q3": S195.t7(tables["chains"], tables["readings"], members, {}, False),
           "Q4": S195.t8(tables["rungs"], tables["readings"], tables["chains"], members, False),
           "Q5": S193.r6(tables["runs"], study), "Q6": q6(tables["laws"], tables["decisions"], set(bars["Q6"]["gates"])),
           "Q7": q7(census, bars["Q7"]), "Q8": q8(census, bars["Q8"]), "degrees": S194.degree_predictor(held)}
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar], judged=whole or bar not in JUDGED_AT_LAWS)
    return out


def lines(found: dict) -> list[str]:
    at = found["progress"]
    out = [f"{at['drawn']:,} laws drawn blind, the first {at['ended_in_order']:,} of them ended"
           + ("" if at["whole"] else f"; what counts laws is judged once the first {at['judged_at']:,} have")]
    out += [f"{bar}, {NAMES[bar]}, {S194.word(found[bar], found[bar]['judged'])}: {found[bar]['read']}" for bar in BARS]
    return out + C.lines(found["census"]) + [f"the degree predictor, scored: {found['degrees']['read']}"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_196_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle's folder or its .tar.zst")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = reading(Path(args.bundle))
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
