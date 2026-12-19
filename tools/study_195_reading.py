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

from graph_scale_dynamics.operations import retired  # noqa: E402
from graph_scale_dynamics.research import behaviours as B  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402

STUDY = "195"
BARS = ("T1", "T2", "T3", "T4", "T5", "T6")
EVERY_START = 8
COUNTED = ("T5", "T6")


def criterion() -> dict:
    return json.loads(committed.path(f"study_{STUDY}_criterion.json").read_text(encoding="utf-8"))


def listed() -> tuple[dict[str, dict], dict[str, dict]]:
    found = json.loads(committed.path(f"study_{STUDY}_laws.json").read_text(encoding="utf-8"))
    return ({str(law["candidate_id"]): law for law in found["laws"]},
            {str(law["candidate_id"]): law for law in found["archive"]["laws"]})


def _verdict(holds, read: str, **more) -> dict:
    return dict({"holds": holds, "read": read}, **more)


def t1(check: dict, members: dict[str, dict]) -> dict:
    from graph_scale_dynamics.operations import dex_check
    from tools import study_194_reading as R
    found = R.s6({"laws": {law: one for law, one in (check.get("laws") or {}).items() if law in members}})
    going = dex_check.run_so_far({dex_check.SO_FAR: {law: one for law, one in (check.get(dex_check.SO_FAR) or {}).items() if law in members}})
    differ = sorted(set(found["differ"]) | set(going["differ"]))
    holds = False if differ else (True if found["holds"] or going["matching"] else None)
    read = (f"{found['read']}; while running, {going['matching']} of {going['laws']} members match their record so far, "
            f"{len(going['differ'])} differ")
    return dict(found, holds=holds, read=read, differ=differ, so_far=going)


def t2(chains: list[dict], archive: dict[str, dict]) -> dict:
    ran = collections.Counter(str(row["candidate_id"]) for row in chains if str(row.get("candidate_id")) in archive)
    return _verdict(not ran, f"{sum(ran.values()):,} chains of {len(ran)} of the {len(archive)} archived laws ran here",
                    laws=sorted(ran), chains=sum(ran.values()))


def t3(chains: list[dict], start: int | None) -> dict:
    from graph_scale_dynamics.scheduling import run_length_floor as F
    if start is None:
        return _verdict(None, "the bundle names no size its floor holds from", under={})
    found = F.audit(chains, start)
    missed = int(found["under"][F.AUDIT[3]])
    told = ", ".join(f"{why} {count:,}" for why, count in found["under"].items())
    return _verdict(missed == 0, f"from N={start:,}, {sum(found['under'].values()):,} of {found['seeds']:,} seeds short of the most a "
                    f"smaller size ran: {told}", under=found["under"], missed=found["missed"])


def t4(held: dict, members: dict[str, dict]) -> dict:
    found = B.other_words({law: held["held"].get(law) or {} for law in members})
    return _verdict(not found, f"words outside the six: {found or 'none'}", words=found)


def reached(held: dict, law: str) -> int:
    return sum(1 for word in ((held["held"].get(law) or {}).get(B.TO_N) or {}).values() if word != B.UNREAD)


def t5(held: dict, members: dict[str, dict], bar: dict, ended: dict[str, str]) -> dict:
    starts = {law: reached(held, law) for law in members}
    some = sum(1 for count in starts.values() if count)
    every = sum(1 for count in starts.values() if count >= EVERY_START)
    below = {law: ended.get(law, "still going") for law, count in sorted(starts.items()) if not count}
    holds = some >= int(bar["some_start"]) and every >= int(bar["every_start"])
    return _verdict(holds, f"{some} of the {len(members)} members read here at N=65,536 from at least one start (bar {bar['some_start']}), "
                    f"{every} from all eight (bar {bar['every_start']}); {len(below)} not read there",
                    some_start=some, every_start=every, below=below,
                    by_starts={str(k): v for k, v in sorted(collections.Counter(starts.values()).items())})


def t6(held: dict, members: dict[str, dict], bar: dict) -> dict:
    by_law = held.get("by_law") or {}
    again = {law for law in members
             if retired.space_read([{"n": n, "per_start": cells} for n, cells in (by_law.get(law) or {}).items()])}
    holds = len(again) >= int(bar["read_again"])
    return _verdict(holds, f"{len(again)} of the {len(members)} members read again here by a space probe at N={retired.AT_N:,} or above "
                    f"(bar {bar['read_again']}); {len(members) - len(again)} not, each a law the compare page may show leaving the dex",
                    read_again=len(again), not_again=sorted(set(members) - again))


def shadow(held: dict, members: dict[str, dict]) -> dict:
    found = B.shadow_classes(held["held"], held["by_law"], held["ends"], held["specs"], laws=sorted(set(members) & set(held["by_law"])))
    return {"holds": None, "read": f"{found['changed']:,} of {found['laws']:,} members read here would change class in the shadow; "
            + ", ".join(f"{kind} {count:,}" for kind, count in found["by_kind"].items()), "changed": found["changed"],
            "laws": found["laws"], "by_kind": found["by_kind"]}


def ended_of(bundle: Path, members: dict[str, dict]) -> dict[str, str]:
    from tools import study_194_reading as R
    out = {}
    for row in R.table(Path(bundle), "laws"):
        law = str(row["candidate_id"])
        if law in members and (row.get("decision") or {}).get("action") in ("stop", "done"):
            out[law] = str(row.get("state_reason") or (row.get("decision") or {}).get("action"))
    return out


def reading(bundle: Path) -> dict:
    from tools import behaviour_reading as T
    from tools import floor_audit
    from tools import study_194_reading as R
    held, (members, archive) = T.opened(Path(bundle)), listed()
    bars = criterion()["bars"]
    chains = list(R.table(Path(bundle), "chains"))
    ended = ended_of(Path(bundle), members)
    out = {"study": STUDY, "bundle": Path(bundle).name, "progress": R.ended(Path(bundle), members, held)}
    out.update(T1=t1(R.check_of(Path(bundle)), members), T2=t2(chains, archive), T3=t3(chains, floor_audit.start_of(Path(bundle))),
               T4=t4(held, members), T5=t5(held, members, bars["T5"], ended), T6=t6(held, members, bars["T6"]),
               shadow=shadow(held, members), degrees=R.degree_predictor(held))
    for bar in COUNTED:
        if not out["progress"]["whole"]:
            out[bar] = dict(out[bar], holds=None)
    return out


def lines(found: dict) -> list[str]:
    from tools import study_194_reading as R
    at = found["progress"]
    out = [f"{at['read']} of {at['laws']} members read at N=65,536, {sum(at['ended_below'].values())} ended below it, {at['open']} still "
           f"going" + ("" if at["whole"] else ": a progress reading, not judged")]
    out += [f"  {count} ended: {why}" for why, count in at["ended_below"].items()]
    out += [f"{bar} {R.word(found[bar], at['whole'])}: {found[bar]['read']}" for bar in BARS if bar in found]
    out += [f"the shadow, scored: {found['shadow']['read']}", f"the degree predictor, scored: {found['degrees']['read']}",
            "who leaves the dex and what moved: tools/landscape.py <dex 194> <the dex 195's folder writes>"]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_195_reading.py: see docs/TOOLS.md")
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
