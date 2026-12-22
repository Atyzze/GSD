#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import json
import statistics
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.domain.names import LATTICES  # noqa: E402

CONTRACT = "gsd-start-brackets-1"
BARRIER = Fraction(2, 100)
BAND = (Fraction(1, 100), Fraction(4, 100))
COUNTED_TO = 65_536
FROZEN, FLICKERING, REBUILT = "frozen", "flickering", "rebuilt"
THINNED, THICKENED, REWIRED = "thinned", "thickened", "rewired"
RETURNED, MIXED, STILL = "an exact return", "mixed movement", "still changing"
PATH, RING, TREE, NODE, OTHER = "a path", "a ring", "a branched tree", "one node", "other"
ON_PIECES, ON_A_GIANT = "on pieces", "on a giant"
GIVEN, KEPT, UNREAD = "given", "kept", "unread"
SPLIT = ("a line", "dark")
OVER, UNDER = "over", "under"
NAMED = 12
NO_COUNTS = "a seed without its start counts or its moves by kind"
BROKEN = "a seed whose counts break an identity"
NO_SEED = "no seed ran"
BEFORE_THE_COUNTS = ("no chain of {name} carries its start counts: it was made before build 1107, whose worker first counts them. A "
                     "bracket is read from the counts alone and is not guessed from moves or degrees")
SAID = {FROZEN: "no accepted move on any seed",
        FLICKERING: "moves accepted, and on every seed under 2% of the start's edges lost and under 2% of the end graph's edges new",
        REBUILT: "2% or more on any seed: thinned where only the start's edges were lost, thickened where only new ones came, rewired where both"}


def unbroken(row: dict) -> bool:
    from tools import study_195_reading as T
    return not T.identities_broken(row)


def share(part: int, whole: int) -> Fraction:
    return Fraction(int(part), int(whole)) if int(whole) else Fraction(0)


def seed_of(row: dict, whole=unbroken) -> dict:
    counts, kinds = row.get("start_counts"), row.get("accepted_by_kind")
    if not isinstance(counts, dict) or not isinstance(kinds, dict) or counts.get("kept") is None or counts.get("end_edges") is None:
        return {"bracket": None, "why": NO_COUNTS}
    if not whole(row):
        return {"bracket": None, "why": BROKEN}
    first, end, kept = int(counts["edges"]), int(counts["end_edges"]), int(counts["kept"])
    moved = int(row.get("accepted_moves") or 0)
    lost, new = share(first - kept, first), share(end - kept, end)
    if not moved:
        bracket, kind = FROZEN, None
    elif lost < BARRIER and new < BARRIER:
        bracket, kind = FLICKERING, None
    else:
        bracket, kind = REBUILT, REWIRED if lost >= BARRIER and new >= BARRIER else THINNED if lost >= BARRIER else THICKENED
    marks = ([RETURNED] if moved and first == end == kept else []) + ([STILL] if int(counts.get("late_lost") or 0) > 0 else [])
    larger = max(lost, new)
    return {"bracket": bracket, "kind": kind, "lost": lost, "new": new, "in_band": BAND[0] <= larger <= BAND[1], "marks": marks,
            "edges": first, "end_edges": end, "kept": kept, "jaccard": share(kept, first + end - kept) if first + end - kept else Fraction(1)}


def _range(values) -> list[float]:
    found = [float(value) for value in values]
    return [min(found), max(found)]


def start_of(seeds: list[dict]) -> dict:
    without = sorted({str(one["why"]) for one in seeds if one.get("bracket") is None})
    if without or not seeds:
        return {"bracket": None, "why": without or [NO_SEED]}
    said = {one["bracket"] for one in seeds}
    if said == {FROZEN}:
        bracket, kind = FROZEN, None
    elif REBUILT in said:
        lost, new = any(one["lost"] >= BARRIER for one in seeds), any(one["new"] >= BARRIER for one in seeds)
        bracket, kind = REBUILT, REWIRED if lost and new else THINNED if lost else THICKENED
    else:
        bracket, kind = FLICKERING, None
    marks = {mark for one in seeds for mark in one["marks"]} | ({MIXED} if FROZEN in said and len(said) > 1 else set())
    return {"bracket": bracket, "kind": kind, "seeds": len(seeds), "lost": _range(one["lost"] for one in seeds),
            "new": _range(one["new"] for one in seeds), "jaccard": _range(one["jaccard"] for one in seeds),
            "in_band": any(one["in_band"] for one in seeds), "marks": sorted(marks)}


def name_of(row: dict) -> str:
    start = str(row.get("chain") or row.get("start") or "")
    return GIVEN if start == "random" else start


def longer_runs(chains) -> dict[tuple, dict]:
    out: dict[tuple, dict] = {}
    for row in chains:
        if not row.get("ran") or not 0 < int(row.get("n") or 0) <= COUNTED_TO:
            continue
        key = (str(row.get("candidate_id") or row.get("law")), int(row["n"]), name_of(row), int(row["seed"]))
        if key not in out or int(row.get("moves") or 0) > int(out[key].get("moves") or 0):
            out[key] = row
    return out


def label_of(found: dict) -> str:
    return f"{found['bracket']}, {found['kind']}" if found.get("kind") else str(found["bracket"])


def _named(found: dict) -> str:
    return f"{found['law'][:12]} {found['start']}"


def _counted(pairs) -> dict:
    out: dict[str, collections.Counter] = {}
    for key, label in pairs:
        out.setdefault(str(key), collections.Counter())[label] += 1
    return {key: dict(counts) for key, counts in out.items()}


def reading(chains, words: dict, specs: dict, *, name: str, whole=unbroken) -> dict:
    from tools.study_194_reading import regime
    runs = longer_runs(chains)
    if not any(isinstance(row.get("start_counts"), dict) for row in runs.values()):
        raise ValueError(BEFORE_THE_COUNTS.format(name=name))
    seeds: dict[tuple, list[dict]] = collections.defaultdict(list)
    given: dict[int, list[Fraction]] = collections.defaultdict(list)
    for (law, n, start, _seed), row in sorted(runs.items()):
        if start in LATTICES:
            seeds[(law, n, start)].append(seed_of(row, whole))
        elif start == GIVEN:
            found = seed_of(row, whole)
            if found["bracket"] is not None and found["edges"]:
                given[n].append(found["lost"])
    starts = [dict(start_of(found), law=law, n=n, start=start, regime=regime(specs.get(law)),
                   word=((words.get(law) or {}).get(n) or {}).get(start) or UNREAD)
              for (law, n, start), found in sorted(seeds.items())]
    sizes = {}
    for n in sorted({one["n"] for one in starts}):
        here = [one for one in starts if one["n"] == n]
        with_one = [one for one in here if one["bracket"] is not None]
        band = [one for one in with_one if one["in_band"]]
        closing = [one for one in band if one["word"] == KEPT]
        read = dict(collections.Counter(label_of(one) for one in with_one))
        said = not closing
        named: dict[str, list[str]] = {}
        for one in with_one:
            if one["bracket"] != FROZEN:
                named.setdefault(label_of(one), []).append(_named(one))
        sizes[n] = {"starts": len(here), "said": said, "read": read, "brackets": read if said else {},
                    "kept": dict(collections.Counter(label_of(one) for one in with_one if one["word"] == KEPT)) if said else {},
                    "by_word": _counted((one["word"], label_of(one)) for one in with_one) if said else {},
                    "by_regime": _counted((one["regime"], label_of(one)) for one in with_one) if said else {},
                    "band": [_named(one) for one in band], "closing": [_named(one) for one in closing],
                    "without": dict(collections.Counter(why for one in here if one["bracket"] is None for why in one["why"])),
                    "marks": dict(collections.Counter(mark for one in with_one for mark in one["marks"])),
                    "marks_by_regime": _counted((one["regime"], mark) for one in with_one for mark in one["marks"]),
                    "marked": {mark: [_named(one) for one in with_one if mark in one["marks"]]
                               for mark in (RETURNED, MIXED, STILL) if any(mark in one["marks"] for one in with_one)},
                    "named": named}
    return {"contract": CONTRACT, "name": name, "barrier": float(BARRIER), "band": [float(BAND[0]), float(BAND[1])], "said": SAID,
            "sizes": sizes, "starts": starts,
            "given": {n: {"chains": len(found), "lost": [float(min(found)), float(statistics.median(found)), float(max(found))]}
                      for n, found in sorted(given.items())}}


def crossings(chains, specs: dict | None = None) -> dict:
    from tools.study_194_reading import regime
    named, over, back, read = [], 0, 0, 0
    by_regime: dict[str, collections.Counter] = {}
    for (law, n, start, seed), row in sorted(longer_runs(chains).items(), key=lambda held: (held[0][0], held[0][1], held[0][3], held[0][2])):
        counts, course = row.get("start_counts"), row.get("course")
        if start not in LATTICES or not isinstance(counts, dict) or not isinstance(course, list):
            continue
        first = int(counts["edges"])
        points = [point for point in course if isinstance(point, dict) and point.get("kept") is not None and point.get("edges") is not None]
        if not points or not first:
            continue
        read += 1
        kind = by_regime.setdefault(regime((specs or {}).get(law)), collections.Counter())
        kind["chains"] += 1
        state, crossed = UNDER, []
        for point in points:
            kept, edges = int(point["kept"]), int(point["edges"])
            now = OVER if max(share(first - kept, first), share(edges - kept, edges)) >= BARRIER else UNDER
            if now != state:
                crossed.append([point.get("sweeps"), now])
                state = now
        if crossed:
            named.append({"law": law, "n": n, "seed": seed, "start": start, "crossed": crossed})
            over += 1
            back += 1 if state == UNDER else 0
            kind["over"] += 1
            kind["back"] += 1 if state == UNDER else 0
    return {"chains": read, "over": over, "back": back, "named": named,
            "by_regime": {name: {key: int(counts[key]) for key in ("chains", "over", "back")} for name, counts in sorted(by_regime.items())}}


def shape_of(piece: dict | None) -> str | None:
    if not isinstance(piece, dict) or piece.get("leaves") is None:
        return None
    rank, leaves, most = int(piece.get("cycle_rank") or 0), int(piece["leaves"]), int(piece.get("max_degree") or 0)
    if rank == 0 and most == 0:
        return NODE
    if rank == 0 and leaves == 2 and most <= 2:
        return PATH
    if rank == 1 and leaves == 0 and most == 2:
        return RING
    if rank == 0 and most >= 3:
        return TREE
    return OTHER


def where_of(piece: dict | None) -> str | None:
    from graph_scale_dynamics.observability import conditions
    if not isinstance(piece, dict) or piece.get("share") is None:
        return None
    return ON_PIECES if float(piece["share"]) < conditions.rule()["in_pieces_below"] else ON_A_GIANT


def pieces(chains, words: dict) -> dict:
    held: dict[tuple, list[dict]] = collections.defaultdict(list)
    for (law, n, start, _seed), row in sorted(longer_runs(chains).items()):
        word = ((words.get(law) or {}).get(n) or {}).get(start)
        if word in SPLIT and where_of(row.get("largest_piece")) is not None:
            held[(n, word, law, start)].append(row["largest_piece"])
    out: dict[int, dict] = {}
    for (n, word, _law, _start), found in sorted(held.items()):
        at = out.setdefault(n, {}).setdefault(word, {"starts": 0, "seeds": collections.Counter(), "on a giant on every seed": 0,
                                                     "on pieces on every seed": 0, "shapes": collections.Counter()})
        where = [where_of(piece) for piece in found]
        at["starts"] += 1
        at["seeds"].update(where)
        at["on a giant on every seed"] += 1 if set(where) == {ON_A_GIANT} else 0
        at["on pieces on every seed"] += 1 if set(where) == {ON_PIECES} else 0
        at["shapes"].update(shape_of(piece) for piece, on in zip(found, where, strict=True) if on == ON_A_GIANT and word == SPLIT[0])
    said: dict[int, dict] = {}
    for n, by_word in out.items():
        for word, at in by_word.items():
            said.setdefault(n, {})[word] = dict(
                {"starts": at["starts"], "seeds": dict(at["seeds"]), "on a giant on every seed": at["on a giant on every seed"],
                 "on pieces on every seed": at["on pieces on every seed"]},
                **({"shapes": dict(at["shapes"])} if word == SPLIT[0] else {}))
    return said


def whole(chains, words: dict, specs: dict, *, name: str) -> dict:
    chains = list(chains)
    return {"brackets": reading(chains, words, specs, name=name), "crossings": crossings(chains, specs), "pieces": pieces(chains, words)}


def of_bundle(bundle: Path) -> dict:
    from tools import behaviour_reading as T
    from tools import study_194_reading as R
    held = T.opened(Path(bundle))
    return whole(R.table(Path(bundle), "chains"), held["held"], held["specs"], name=Path(bundle).name)


def _listed(counts: dict) -> str:
    return ", ".join(f"{label} {count:,}" for label, count in sorted(counts.items())) or "none"


def _some(names: list[str]) -> str:
    return ", ".join(names[:NAMED]) + (f" and {len(names) - NAMED:,} more" if len(names) > NAMED else "")


def lines(found: dict) -> list[str]:
    brackets = found["brackets"]
    out = [f"{brackets['name']}: every lattice start's bracket from its counts, whatever its word; in shadow, judging nothing",
           f"  frozen: {SAID[FROZEN]}; flickering: {SAID[FLICKERING]}; rebuilt: {SAID[REBUILT]}"]
    for n, at in brackets["sizes"].items():
        if at["said"]:
            out.append(f"N={n:,}: {sum(at['brackets'].values()):,} lattice starts with a bracket: {_listed(at['brackets'])}; "
                       f"no kept lattice start between 1% and 4%" + (f"; of another word in that band: {_some(at['band'])}" if at["band"] else ""))
            out.append(f"  kept: {_listed(at['kept'])}")
            out += [f"  {regime}: {_listed(counts)}" for regime, counts in sorted(at["by_regime"].items())]
            out += [f"  {label}: {_some(names)}" for label, names in sorted(at["named"].items())]
        else:
            out.append(f"N={n:,}: no bracket said: {len(at['closing'])} kept lattice starts lie between 1% and 4%: {_some(at['closing'])}; "
                       f"read, and not said: {_listed(at['read'])}")
        out += [f"  no bracket for {count:,}: {why}" for why, count in sorted(at["without"].items())]
        out += [f"  {mark}: {_some(names)}" for mark, names in sorted(at["marked"].items())]
        out += [f"  {regime}, marked: {_listed(counts)}" for regime, counts in sorted(at["marks_by_regime"].items())]
    for n, at in brackets["given"].items():
        least, middle, most = (f"{100 * value:.1f}%" for value in at["lost"])
        out.append(f"the random start at N={n:,}: {at['chains']:,} chains lost {least} to {most} of the graph they were given, the median {middle}")
    crossed = found["crossings"]
    out.append(f"along the run, from the course: {crossed['over']:,} of {crossed['chains']:,} lattice chains went over the barrier at a "
               f"point, {crossed['back']:,} of them under it again at the end")
    out += [f"  {regime}: {at['over']:,} of {at['chains']:,} over, {at['back']:,} back under" for regime, at in crossed["by_regime"].items()]
    out += [f"  {one['law'][:12]} N={one['n']:,} seed {one['seed']} {one['start']}: "
            + ", ".join(f"{state} at {sweeps:,} sweeps" for sweeps, state in one["crossed"]) for one in crossed["named"][:NAMED]]
    for n, by_word in found["pieces"].items():
        for word, at in by_word.items():
            out.append(f"N={n:,}, {word}: {at['starts']:,} starts, {at['on a giant on every seed']:,} on a giant on every seed, "
                       f"{at['on pieces on every seed']:,} on pieces on every seed; by seed: {_listed(at['seeds'])}"
                       + (f"; the largest piece of a seed on a giant: {_listed(at['shapes'])}" if at.get("shapes") else ""))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/start_brackets.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle's folder or its .tar.zst, of build 1107 or later")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    try:
        found = of_bundle(Path(args.bundle))
    except ValueError as refused:
        print(f"refused: {refused}")
        return 2
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print("\n".join(lines(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
