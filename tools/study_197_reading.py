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
from tools import study_196_reading as S196  # noqa: E402

STUDY = "197"
NAMES = {"V1": "every start gets every size to 4,096", "V2": "a run ends at rest, at the cap or at its budget",
         "V3": "no start that can move is called at rest for having taken no move", "V4": "no start proved unable to move moves",
         "V5": "every chain's counts add up", "V6": "the blind draw takes only what nothing else waits for",
         "V7": "laws score as often as in 193's draw", "V8": "no law grows a plane from nothing"}
BARS = tuple(NAMES)
JUDGED_AT_LAWS = ("V7", "V8")
STARTS = ("empty", "random", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
STORED = {"given": "random"}


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def _verdict(holds, read: str, **more) -> dict:
    return dict({"holds": holds, "read": read}, **more)


def start_of(row: dict) -> str:
    return STORED.get(str(row.get("chain")), str(row.get("chain")))


def by_law(chains: list[dict]) -> dict[str, dict[str, dict[int, list[dict]]]]:
    out: dict = {}
    for row in chains:
        if row.get("ran"):
            out.setdefault(str(row["candidate_id"]), {}).setdefault(start_of(row), {}).setdefault(int(row["n"]), []).append(row)
    return out


def missed_of(starts: dict[str, dict[int, list[dict]]], sizes: list[int]) -> list[tuple[str, int]]:
    top = max((n for ran in starts.values() for n in ran), default=0)
    out = []
    for start in STARTS:
        ran = starts.get(start) or {}
        for n in [n for n in sizes if n <= top]:
            if n not in ran and not any(row.get("ended_at_cap") for size, rows in ran.items() if size < n for row in rows):
                out.append((start, n))
    return out


def v1(held: dict, ended: list[dict], sizes: list[int]) -> dict:
    mine = [str(law["candidate_id"]) for law in ended if str(law["candidate_id"]) in held]
    missed = {law: found for law in mine if (found := missed_of(held[law], sizes))}
    return _verdict(None if not mine else not missed, f"of {len(mine):,} laws ended, {len(missed):,} have a start without a size the law ran to N={sizes[-1]:,}",
                    missed={law: [list(one) for one in found] for law, found in list(missed.items())[:20]})


def v2(chains: list[dict]) -> dict:
    ends = collections.Counter(str(row.get("seed_ended")) for row in chains if row.get("ran") and row.get("seed_ended"))
    told = ", ".join(f"{why} {count:,}" for why, count in ends.most_common())
    return _verdict(None if not ends else not ends["ceiling"], f"{sum(ends.values()):,} runs: {told}", ends=dict(ends))


def paper(chains: list[dict], members: dict[str, dict], untouched=None) -> dict:
    from graph_scale_dynamics.research import frozen_paper
    said: dict[tuple, bool | None] = {}
    judge = untouched or frozen_paper.untouched
    out: dict = {"proved": 0, "moved": [], "early": [], "waited": 0}
    least = int(criterion()["bars"]["V3"]["multiples"])
    for row in chains:
        law, start, n = str(row["candidate_id"]), str(row.get("chain")), int(row["n"])
        spec = (members.get(law) or {}).get("spec")
        if not row.get("ran") or not spec or start == "given" or not frozen_paper.zero_temperature(spec):
            continue
        key = (law, start, n)
        if key not in said:
            said[key] = judge(spec, start, n)
        moved = int(row.get("accepted_moves") or 0)
        name = [law, start, n, row.get("seed")]
        if said[key] is True:
            out["proved"] += 1
            if moved:
                out["moved"].append(name)
        elif said[key] is False and not moved and row.get("certified"):
            sweeps = float(row.get("moves") or 0) / n
            if sweeps < least * int((spec.get("dynamics") or {}).get("sweeps") or 1):
                out["early"].append(name)
            else:
                out["waited"] += 1
    return out


def v3(found: dict) -> dict:
    return _verdict(not found["early"], f"{len(found['early']):,} called at rest early; {found['waited']:,} never moved in the whole length", early=found["early"][:20])


def v4(found: dict) -> dict:
    return _verdict(None if not found["proved"] else not found["moved"], f"{found['proved']:,} runs of a start proved unable to move, {len(found['moved']):,} of them moved",
                    moved=found["moved"][:20])


def words_at(held: dict, n: int) -> dict[str, int]:
    return {law: sum(1 for start in STARTS if n in (starts.get(start) or {})) for law, starts in held.items()}


def beside(held: dict, before: dict, n: int = 4096) -> dict:
    now, was = words_at(held, n), words_at(before, n)
    both = [law for law in now if law in was]
    return {"laws": len(both), "all_eight_now": sum(1 for law in both if now[law] == 8), "all_eight_before": sum(1 for law in both if was[law] == 8),
            "starts_now": sum(now[law] for law in both), "starts_before": sum(was[law] for law in both)}


def once_free(runs: list[dict]) -> list[dict]:
    ended: dict[tuple, dict[int, str]] = {}
    for row in runs:
        held = ended.setdefault((str(row.get("campaign_id")), str(row.get("candidate_id"))), {})
        n = int(row.get("n") or 0)
        held[n] = max(held.get(n, ""), str(row.get("finished_utc") or ""))
    out = []
    for row in runs:
        below = [at for n, at in ended[(str(row.get("campaign_id")), str(row.get("candidate_id")))].items() if n < int(row.get("n") or 0)]
        out.append(dict(row, created_utc=max([str(row.get("created_utc") or ""), *below])))
    return out


def reading(bundle: Path, before: Path | None = None) -> dict:
    from graph_scale_dynamics.operations import dex as D
    from tools import study_193_reading as S193
    bundle, bars = Path(bundle), criterion()["bars"]
    tables = {name: list(S194.table(bundle, name)) for name in ("chains", "readings", "laws", "runs")}
    study = json.loads(D.files(bundle, ("study.json",))["study.json"])
    mine, ended = S196.drawn(tables["laws"], study)
    drawn = {str(row["candidate_id"]) for row in mine}
    held = by_law([row for row in tables["chains"] if str(row["candidate_id"]) in drawn])
    wanted = int(bars["V7"]["laws"])
    whole, census = len(ended) >= wanted, C.census(ended[:wanted], C.blind_campaigns(study))
    members = {str(row["candidate_id"]): row for row in tables["laws"]}
    said = paper(tables["chains"], members)
    out = {"study": STUDY, "bundle": bundle.name,
           "progress": {"drawn": len(mine), "ended_in_order": len(ended), "judged_at": wanted, "whole": whole}, "census": census,
           "V1": v1(held, ended, [int(n) for n in bars["V1"]["sizes"]]), "V2": v2(tables["chains"]), "V3": v3(said), "V4": v4(said),
           "V5": S195.t7(tables["chains"], tables["readings"], members, {}, False), "V6": S193.r6(once_free(tables["runs"]), study),
           "V7": S196.q7(census, bars["V7"]), "V8": S196.q8(census, bars["V8"])}
    if before is not None:
        out["beside_196"] = beside(held, by_law(list(S194.table(Path(before), "chains"))))
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar], judged=whole or bar not in JUDGED_AT_LAWS)
    return out


def lines(found: dict) -> list[str]:
    at = found["progress"]
    out = [f"{at['drawn']:,} laws drawn blind, the first {at['ended_in_order']:,} of them ended"
           + ("" if at["whole"] else f"; what counts laws is judged once the first {at['judged_at']:,} have")]
    out += [f"{bar}, {NAMES[bar]}, {S194.word(found[bar], found[bar]['judged'])}: {found[bar]['read']}" for bar in BARS]
    side = found.get("beside_196")
    if side:
        out.append(f"beside 196, the {side['laws']:,} laws both drew: {side['all_eight_now']:,} ran all eight starts at N=4,096 where {side['all_eight_before']:,} did, "
                   f"{side['starts_now']:,} starts where {side['starts_before']:,}")
    return out + C.lines(found["census"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_197_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle's folder or its archive")
    parser.add_argument("--before", help="a bundle of study 196, to set the laws both drew side by side")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = reading(Path(args.bundle), Path(args.before) if args.before else None)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
