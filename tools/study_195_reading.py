#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations import retired  # noqa: E402
from graph_scale_dynamics.research import behaviours as B  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402

STUDY = "195"
BARS = ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8")
NAMES = {"T1": "no member differs from its record", "T2": "no archived law runs", "T3": "the run-length floor holds",
         "T4": "no seventh word", "T5": "as many members read at 65,536 as in 194",
         "T6": "as many members read again by a space probe as in 194", "T7": "every chain carries its counts, and they add up",
         "T8": "every stored mean is its seeds' mean"}
EVERY_START = 8
COUNTED = ("T5", "T6")
COUNTED_TO = 65_536
NAMED = 12
IDENTITIES = ("its accepted moves are its adds, deletes and swaps", "its end edges are its start's, its adds less its deletes",
              "it lost no more of its start than its deletes and twice its swaps",
              "it gained no more than its adds and twice its swaps", "with no accepted move it lost and gained nothing",
              "it lost no more of its start than its moves and its net change allow")
STORED = {"d_s": "d_s", "d_V": "d_v", "d_B": "d_b", "d_w": "d_w", "reach": "half_volume_radius"}
MEAN_DIGITS, ERROR_DIGITS = 6, 4
NOTHING_APART = 1e-12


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
    found = F.audit(chains, start, by_start=False)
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


def identities_broken(row: dict) -> list[str]:
    kinds, counts = row.get("accepted_by_kind"), row.get("start_counts")
    if not isinstance(kinds, dict) or not isinstance(counts, dict) or row.get("final_edges") is None:
        return []
    adds, deletes, swaps = (int(kinds.get(kind) or 0) for kind in ("add", "delete", "swap"))
    moves, first, kept, end = int(row.get("accepted_moves") or 0), int(counts["edges"]), int(counts["kept"]), int(row["final_edges"])
    lost, new, net = first - kept, end - kept, end - first
    most = 2 * moves - 2 * net if net >= 0 else 2 * moves + net
    held = (moves == adds + deletes + swaps, net == adds - deletes, 0 <= lost <= deletes + 2 * swaps,
            0 <= new <= adds + 2 * swaps, bool(moves) or (lost == 0 and new == 0), lost <= most)
    return [said for said, holds in zip(IDENTITIES, held, strict=True) if not holds]


def _named(row: dict) -> str:
    return f"{str(row.get('candidate_id'))[:12]} N={row.get('n')} seed {row.get('seed')} {row.get('chain') or row.get('start')}"


def t7(chains: list[dict], readings: list[dict], members: dict[str, dict], archive: dict[str, dict], whole: bool = True) -> dict:
    ran = [row for row in chains if row.get("ran") and str(row.get("candidate_id")) in members
           and int(row.get("n") or 0) <= COUNTED_TO]
    missing = [row for row in ran if not isinstance(row.get("start_counts"), dict) or not isinstance(row.get("accepted_by_kind"), dict)]
    broken = [(row, found) for row in ran if (found := identities_broken(row))]
    extra = sorted({str(row.get("candidate_id")) for row in chains
                    if row.get("ran") and str(row.get("candidate_id")) not in members and str(row.get("candidate_id")) not in archive})
    jobs: dict[str, set] = {}
    for row in chains:
        if row.get("artifact"):
            jobs.setdefault(str(row["artifact"]), set()).add(str(row.get("job_id")))
    read = [row for row in readings if str(row.get("candidate_id")) in members]
    unlinked = [row for row in read if len(jobs.get(str(row.get("input_artifact") or ""), ())) != 1]
    flight = [] if whole else [row for row in unlinked if not jobs.get(str(row.get("input_artifact") or ""))]
    unlinked = [row for row in unlinked if row not in flight]
    holds = None if not ran else not (missing or broken or extra or unlinked)
    said = (f"{len(ran):,} chains of the members ran here, at sizes to N={COUNTED_TO:,}: {len(missing):,} without their start counts or "
            f"their moves by kind, {len(broken):,} breaking an identity, {len(extra)} laws outside the list, "
            f"{len(unlinked):,} of {len(read):,} readings naming no one run"
            + (f"; {len(flight):,} set apart, read after the bundle took the chains, their runs' rows not in it yet" if flight else ""))
    return _verdict(holds, said, chains=len(ran), missing=[_named(row) for row in missing[:NAMED]],
                    broken=[f"{_named(row)}: {'; '.join(found)}" for row, found in broken[:NAMED]], extra=extra[:NAMED],
                    unlinked=[_named(row) for row in unlinked[:NAMED]], in_flight=[_named(row) for row in flight[:NAMED]],
                    counts={"missing": len(missing), "broken": len(broken), "extra": len(extra), "unlinked": len(unlinked),
                            "in_flight": len(flight)})


def _rounded(value: float, digits: int) -> float:
    return float(f"{float(value):.{digits}g}")


def _same(stored, value: float, digits: int) -> bool:
    if stored is None:
        return False
    stored, value = float(stored), float(value)
    if abs(stored - value) <= NOTHING_APART:
        return True
    if stored == 0.0:
        return False
    last_place = 10.0 ** (math.floor(math.log10(abs(stored))) - digits + 1)
    return abs(stored - value) <= last_place * (1 + 1e-9)


def seeds_of_each_start(readings: list[dict], chains: list[dict], members: dict[str, dict]) -> tuple[dict, set]:
    length: dict[str, int] = {}
    for row in chains:
        if row.get("artifact") and isinstance(row.get("moves"), (int, float)):
            length[str(row["artifact"])] = max(length.get(str(row["artifact"]), 0), int(row["moves"]))
    found: dict[tuple, dict] = {}
    twice: set[tuple] = set()
    for row in readings:
        if str(row.get("candidate_id")) not in members:
            continue
        key = (str(row.get("campaign_id")), str(row["candidate_id"]), int(row["n"]), str(row.get("start")))
        ran = length.get(str(row.get("input_artifact") or ""))
        held = found.setdefault(key, {})
        before = held.get(row.get("seed"))
        if before is None:
            held[row.get("seed")] = (ran, row)
        elif ran is None or before[0] is None or ran == before[0]:
            twice.add(key)
        elif ran > before[0]:
            held[row.get("seed")] = (ran, row)
    return found, twice


def behind(rungs: list[dict], readings: list[dict], chains: list[dict], members: dict[str, dict]) -> dict[tuple, str]:
    artifacts = {str(row["artifact"]) for row in chains if row.get("artifact")}
    run: dict[tuple, set] = {}
    for row in chains:
        if row.get("ran") and str(row.get("candidate_id")) in members:
            run.setdefault((str(row.get("campaign_id")), str(row["candidate_id"]), int(row["n"])), set()).add(str(row.get("seed")))
    late: set[tuple] = set()
    for row in readings:
        key = (str(row.get("campaign_id")), str(row.get("candidate_id")), int(row["n"]))
        if row.get("input_artifact") and str(row["input_artifact"]) not in artifacts:
            late.add(key)
    out: dict[tuple, str] = {}
    for rung in rungs:
        key = (str(rung.get("campaign_id")), str(rung.get("candidate_id")), int(rung["n"]))
        seeds = run.get(key) or set()
        if key in late:
            out[key] = "a seed read after the bundle took the chains"
        elif isinstance(rung.get("seeds"), int) and rung["seeds"] < len(seeds):
            out[key] = f"its summary over {rung['seeds']} of the {len(seeds)} seeds run"
    return out


def t8(rungs: list[dict], readings: list[dict], chains: list[dict], members: dict[str, dict], whole: bool = True) -> dict:
    found, twice = seeds_of_each_start(readings, chains, members)
    late = {} if whole else behind(rungs, readings, chains, members)
    cells, apart, unjudged, flight = 0, [], 0, []
    for rung in rungs:
        law = str(rung.get("candidate_id"))
        if law not in members:
            continue
        for start, stored in (rung.get("per_start") or {}).items():
            key = (str(rung.get("campaign_id")), law, int(rung["n"]), str(start))
            why = late.get(key[:3])
            if why:
                flight.append(f"{law[:12]} N={key[2]} {start}: {why}")
                continue
            for probe, column in STORED.items():
                held = (stored or {}).get(probe)
                if not isinstance(held, list) or not held or held[0] is None:
                    continue
                values = [float(row[column]) for _ran, row in (found.get(key) or {}).values() if row.get(column) is not None]
                if key in twice or not values:
                    unjudged += 1
                    continue
                cells += 1
                mean = sum(values) / len(values)
                error = (math.sqrt(sum((value - mean) ** 2 for value in values) / (len(values) - 1) / len(values))
                         if len(values) > 1 else None)
                stored_error = held[1] if len(held) > 1 else None
                same = _same(held[0], mean, MEAN_DIGITS) and (
                    stored_error is None if error is None else _same(stored_error, error, ERROR_DIGITS))
                if not same:
                    apart.append(f"{law[:12]} N={key[2]} {start} {probe}: stored {held[0]}, its {len(values)} seeds give "
                                 f"{_rounded(mean, MEAN_DIGITS)}")
    holds = None if not cells else not apart
    return _verdict(holds, f"{cells:,} stored means and errors of the members' starts set against their seeds: {len(apart):,} "
                    f"differ; {unjudged:,} not judged, a seed of theirs read twice with nothing to tell the runs apart or "
                    f"read by no row" + (f"; {len(flight):,} starts set apart, a seed of their law and size read after the "
                                         f"bundle took the chains or not yet in its summary" if flight else ""),
                    cells=cells, differ=len(apart), named=apart[:NAMED], unjudged=unjudged, in_flight=flight[:NAMED],
                    set_apart=len(flight))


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
    readings = list(R.table(Path(bundle), "readings"))
    ended = ended_of(Path(bundle), members)
    out = {"study": STUDY, "bundle": Path(bundle).name, "progress": R.ended(Path(bundle), members, held)}
    whole = bool(out["progress"]["whole"])
    out.update(T1=t1(R.check_of(Path(bundle)), members), T2=t2(chains, archive), T3=t3(chains, floor_audit.start_of(Path(bundle))),
               T4=t4(held, members), T5=t5(held, members, bars["T5"], ended), T6=t6(held, members, bars["T6"]),
               T7=t7(chains, readings, members, archive, whole),
               T8=t8(list(R.table(Path(bundle), "rungs")), readings, chains, members, whole),
               shadow=shadow(held, members), degrees=R.degree_predictor(held))
    for bar in COUNTED:
        if not out["progress"]["whole"]:
            out[bar] = dict(out[bar], holds=None)
    for bar in BARS:
        out[bar] = dict(out[bar], name=NAMES[bar])
    return out


def lines(found: dict) -> list[str]:
    from tools import study_194_reading as R
    at = found["progress"]
    out = [f"{at['read']} of {at['laws']} members read at N=65,536, {sum(at['ended_below'].values())} ended below it, {at['open']} still "
           f"going" + ("" if at["whole"] else ": a progress reading, not judged")]
    out += [f"  {count} ended: {why}" for why, count in at["ended_below"].items()]
    out += [f"{bar}, {NAMES[bar]}, {R.word(found[bar], at['whole'])}: {found[bar]['read']}" for bar in BARS if bar in found]
    for bar, lists in (("T7", ("missing", "broken", "extra", "unlinked", "in_flight")), ("T8", ("named", "in_flight"))):
        out += [f"  {bar} ({NAMES[bar]}), {kind}: {name}" for kind in lists for name in (found.get(bar) or {}).get(kind) or []]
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
