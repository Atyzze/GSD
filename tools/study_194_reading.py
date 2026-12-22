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

from graph_scale_dynamics.domain.model import CandidateState  # noqa: E402
from graph_scale_dynamics.research import behaviours as B  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402

STUDY = "194"
BARS = ("S1", "S2", "S3", "S4", "S5", "S6", "S7")
WRONG_AT_MOST, SPARED_AT_LEAST, DEX_READ_AT_LEAST = 0.01, 0.25, 0.75
DEX, READ_BEFORE = "dex", "dex, read at 65,536 before"
ZERO, FINITE, NO_SPEC = "zero temperature", "finite temperature", "no spec"
PREDICTED_FROM, PREDICTED_WITHIN = 1024, 0.05


def _verdict(holds, read: str, **more) -> dict:
    return dict({"holds": holds, "read": read}, **more)


def listed() -> dict[str, dict]:
    found = json.loads(committed.path(f"study_{STUDY}_laws.json").read_text(encoding="utf-8"))
    out = {str(law["candidate_id"]): law for law in found["laws"]}
    return out | {str(law): {"candidate_id": str(law), "part": DEX} for law in found["dex"]["not_read_at_65536"]}


def with_the_dex(laws: dict[str, dict], seeded) -> dict[str, dict]:
    return laws | {str(law): {"candidate_id": str(law), "part": READ_BEFORE} for law in seeded or () if str(law) not in laws}


def rule_said(rule: dict) -> str:
    if not rule["starts"]:
        return "no start read at 1,024, 4,096 and 65,536 yet"
    spared = f", {100 * rule['share_spared']:.0f}% of the hours at 65,536 spared" if rule.get("share_spared") is not None else ""
    return (f"wrong on {rule['wrong']} of {rule['starts']} starts ({100 * rule['share_wrong']:.2f}%), "
            f"{rule['laws_wrong']} of {rule['laws']} laws{spared}")


def regime(spec: dict | None) -> str:
    if not spec:
        return NO_SPEC
    return ZERO if (spec.get("dynamics") or {}).get("zero_temperature") else FINITE


def s1(held: dict, laws: dict[str, dict]) -> dict:
    rule, (low, high) = B.MAIN
    found = B.judged(held["by_law"], held["held"], rule, low, high, laws=laws, seconds=held.get("seconds"))
    by_part = {part: B.judged(held["by_law"], held["held"], rule, low, high, laws=[law for law in laws if laws[law]["part"] == part])
               for part in sorted({law["part"] for law in laws.values()})}
    specs = held.get("specs") or {}
    kinds = {law: regime(specs.get(law)) for law in laws}
    by_regime = {kind: B.judged(held["by_law"], held["held"], rule, low, high, laws=[law for law in laws if kinds[law] == kind],
                                seconds=held.get("seconds"))
                 for kind in (ZERO, FINITE, NO_SPEC) if kind in set(kinds.values())}
    holds = (None if not found["starts"] else
             found["share_wrong"] <= WRONG_AT_MOST and (found.get("share_spared") or 0.0) >= SPARED_AT_LEAST)
    parts = "; ".join(f"{part} {one['wrong']} of {one['starts']}" for part, one in by_part.items())
    regimes = "; ".join(f"{kind} {one['wrong']} of {one['starts']}" for kind, one in by_regime.items())
    return _verdict(holds, f"{rule_said(found)}; {parts}; {regimes}", rule=found, parts=by_part, regimes=by_regime)


def s2(held: dict, laws: dict[str, dict]) -> dict:
    found = B.judged(held["by_law"], held["held"], B.PLAIN, *B.MAIN[1], laws=laws, seconds=held.get("seconds"))
    return _verdict(None, rule_said(found), rule=found)


def s3(held: dict, laws: dict[str, dict]) -> dict:
    found = B.other_words({law: held["held"].get(law) or {} for law in laws})
    return _verdict(not found, f"words outside the six: {found or 'none'}", words=found)


def s4(held: dict, laws: dict[str, dict]) -> dict:
    size = collections.Counter((law["was"]["n"], law["was"]["class"]) for law in laws.values() if law.get("was"))
    again: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    for law, entry in laws.items():
        was = entry.get("was")
        now = B.class_key((held["held"].get(law) or {}).get(int(was["n"]))) if was else None
        if entry["part"] == "draw" or now is None:
            continue
        kind = "the only one listed of its class" if size[(was["n"], was["class"])] == 1 else "one of two or more listed"
        again[kind][0] += now == was["class"]
        again[kind][1] += 1
    classes = {n: B.listed(B.classes_at(held["held"], n, laws=laws).values()) for n in B.SIZES}
    stand = ", ".join(f"{n:,}: {row['classes']} in {row['laws']} laws" for n, row in classes.items() if row["laws"])
    told = "; ".join(f"{kind}: {a} of {b} read their class again" for kind, (a, b) in sorted(again.items()))
    return _verdict(None, f"{told or 'no listed class read again yet'}; classes at {stand or 'no size yet'}",
                    again={kind: list(count) for kind, count in again.items()}, classes=classes)


def s5(chains: list[dict]) -> dict:
    from tools import study_193_reading as R
    found = R.r1(chains)
    split = found.get("split") or {}
    missed = sum(int(count) for why, count in split.items() if why in R.SPLIT[2:])
    return _verdict(missed == 0 if split else None, str(found.get("read")), split=split, later_or_missed=missed)


def s6(check: dict) -> dict:
    laws = check.get("laws") or {}
    if not laws:
        return _verdict(None, "no law of the dex compared with its record yet", differ=[])
    differ = sorted(law for law, one in laws.items() if one.get("verdict") == "denied")
    to = collections.Counter(max(int(n) for n in one["sizes"]) for one in laws.values()
                             if one.get("verdict") == "confirmed" and one.get("sizes"))
    none = sum(1 for one in laws.values() if one.get("verdict") == "unmatched")
    said = ", ".join(f"{n:,}: {count}" for n, count in sorted(to.items()))
    return _verdict(not differ, f"{len(differ)} of {len(laws)} laws differ from their record on a chain of the same seed and length; "
                    f"laws by the largest size matched: {said or 'none'}; {none} with no chain of one length to compare",
                    differ=differ, matched_to={str(n): count for n, count in sorted(to.items())}, unmatched=none)


def s7(held: dict) -> dict:
    laws = sorted(held.get("seeded") or ())
    if not laws:
        return _verdict(None, "no dex read in yet")
    read = {law for law in laws if any(word != B.UNREAD for word in ((held["held"].get(law) or {}).get(B.TO_N) or {}).values())}
    return _verdict(len(read) >= DEX_READ_AT_LEAST * len(laws),
                    f"{len(read)} of the dex's {len(laws)} laws read here at N=65,536 from at least one start", laws_read=len(read),
                    laws=len(laws), missing=sorted(set(laws) - read))


def degree_predictor(held: dict) -> dict:
    from graph_scale_dynamics.research import degree_prediction as DP
    from graph_scale_dynamics.scheduling import limits
    within = of = 0
    worst = 0.0
    laws = set()
    for law, spec in sorted((held.get("specs") or {}).items()):
        if regime(spec) != FINITE or DP.law_kind(spec) != DP.KIND_DEGREES:
            continue
        cap = limits.mean_degree_window(spec)[1]
        for n in (size for size in B.SIZES if size >= PREDICTED_FROM):
            measured = B.number((held.get("by_law") or {}).get(law) or {}, n, B.EMPTY, "mean_degree")
            predicted = DP.predicted_mean_degree(spec, n, cap)
            if measured is None or not predicted or predicted.get("too_dense"):
                continue
            miss = abs(float(predicted["mean_degree"]) - measured)
            within, of, worst = within + (miss <= PREDICTED_WITHIN), of + 1, max(worst, miss)
            laws.add(law)
    read = (f"{within} of {of} readings from empty of {len(laws)} laws within {PREDICTED_WITHIN} of the degree predictor, "
            f"the worst {worst:.3f} off" if of else "no law of degrees alone at a finite temperature read from 1,024")
    return {"holds": None, "read": read, "within": within, "of": of, "laws": len(laws), "worst": round(worst, 4)}


def check_of(bundle: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    raw = D.files(Path(bundle), ("focus.json",)).get("focus.json")
    return (json.loads(raw) if raw else {}).get("dex_check") or {}


def table(bundle: Path, name: str):
    from graph_scale_dynamics.operations import dex as D
    from tools.behaviour_reading import lines_of
    member = f"tables/{name}.ndjson.gz"
    return lines_of(D.files(bundle, (member,))[member])


def ended_because(row: dict) -> str | None:
    action = (row.get("decision") or {}).get("action")
    parked = row.get("state") == CandidateState.PARKED.value
    return str(row.get("state_reason") or (row.get("state") if parked else action)) if parked or action in ("stop", "done") else None


def ended(bundle: Path, laws: dict[str, dict], held: dict) -> dict:
    short: collections.Counter = collections.Counter()
    open_ = 0
    for row in table(Path(bundle), "laws"):
        law = str(row["candidate_id"])
        if law not in laws or B.TO_N in (held["held"].get(law) or {}):
            continue
        why = ended_because(row)
        if why is None:
            open_ += 1
        else:
            short[why] += 1
    read = sum(1 for law in laws if B.TO_N in (held["held"].get(law) or {}))
    return {"laws": len(laws), "read": read, "ended_below": dict(short.most_common()), "open": open_,
            "whole": read + sum(short.values()) >= len(laws)}


def reading(bundle: Path) -> dict:
    from tools import behaviour_reading as T
    held, laws = T.opened(Path(bundle)), listed()
    every = with_the_dex(laws, held.get("seeded"))
    out = {"study": STUDY, "bundle": Path(bundle).name, "progress": ended(Path(bundle), every, held)}
    out.update(S1=s1(held, laws), S2=s2(held, laws), S3=s3(held, every), S4=s4(held, every),
               S5=s5(list(table(Path(bundle), "chains"))), S6=s6(check_of(Path(bundle))), S7=s7(held),
               degrees=degree_predictor(held))
    return out


def word(verdict: dict, whole: bool = True) -> str:
    found = {True: "holds", False: "fails", None: "scored"}[verdict.get("holds")]
    return found if whole or found == "scored" else f"{found} so far"


def lines(found: dict) -> list[str]:
    at = found["progress"]
    out = [f"{at['read']} of {at['laws']} laws read at N=65,536, {sum(at['ended_below'].values())} ended below it, {at['open']} still "
           f"going" + ("" if at["whole"] else ": a progress reading, not judged")]
    out += [f"  {count} ended: {why}" for why, count in at["ended_below"].items()]
    out += [f"{bar} {word(found[bar], at['whole'])}: {found[bar]['read']}" for bar in BARS if bar in found]
    if "degrees" in found:
        out.append(f"the degree predictor, scored: {found['degrees']['read']}")
    out += [f"  {one['law'][:12]} from {one['start']}: {one['word']} at 4,096, {one['end']} at 65,536"
            for one in found["S1"]["rule"]["exceptions"]]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_194_reading.py: see docs/TOOLS.md")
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
