from __future__ import annotations

import collections
import math
from pathlib import Path

CONTRACT = "gsd-landscape-2"
SIZES = (64, 256, 1024, 4096, 16384, 65536, 262144, 1048576)
SEEDS, ENOUGH, SURE = 3, 30, 0.01
FROM_N = 1024
NEAR, ERRORS = 0.25, 3.0
LONGER = 2.0
READ, JUDGED = 0.45, 0.97
NOT_AT_REST = "not at rest"
NUMBERS = ("d_s", "d_V", "mean_degree")
DIMENSIONS = ("d_s", "d_V")
SHOWN = 60
BROKEN, CHANGED, NOTHING, FEW = "broken", "changed", "nothing", "few"
CHANCE = "chance"
EXACT = 1e-9
NOT_IN_THE_LATER = "not in the later dex"
DIFFERENCE = ("laws_in", "laws_out", "deeper", "classes", "words", "numbers")


def _told(report, share: float, what: str) -> None:
    if report is not None:
        report(round(share, 3), what)


def known_of(laws: dict) -> dict:
    known: dict = {"spec": set(), "dynamics": set(), "ops": collections.defaultdict(set), "coeff": set()}
    for entry in laws.values():
        spec = entry.get("spec") or {}
        known["spec"] |= set(spec)
        known["dynamics"] |= set(spec.get("dynamics") or {})
        for term in spec.get("terms") or []:
            known["ops"][str(term.get("op"))] |= set(term.get("params") or {})
            known["coeff"] |= set(term.get("coeff") or {})
    return known


def without_the_new(spec: dict, known: dict) -> tuple[dict, list[dict], list[str]]:
    terms, added, keys = [], [], []
    for term in spec.get("terms") or []:
        op = str(term.get("op"))
        if op not in known["ops"]:
            added.append({"op": op, "c0": (term.get("coeff") or {}).get("c0")})
            continue
        params = {key: value for key, value in (term.get("params") or {}).items() if key in known["ops"][op]}
        coeff = {key: value for key, value in (term.get("coeff") or {}).items() if key in known["coeff"]}
        keys += [f"{op}.{key}" for key in (set(term.get("params") or {}) - set(params)) | (set(term.get("coeff") or {}) - set(coeff))]
        terms.append(dict(term, params=params, coeff=coeff))
    dynamics = {key: value for key, value in (spec.get("dynamics") or {}).items() if key in known["dynamics"]}
    keys += [f"dynamics.{key}" for key in (spec.get("dynamics") or {}) if key not in dynamics]
    out = {key: value for key, value in spec.items() if key in known["spec"]}
    keys += [key for key in spec if key not in out]
    return dict(out, terms=terms, dynamics=dynamics), added, sorted(keys)


def bases_of(before: dict, after: dict) -> dict[str, dict]:
    from graph_scale_dynamics.dsl import dsl
    known = known_of(before["laws"])
    out = {}
    for law, entry in after["laws"].items():
        if law in before["laws"]:
            out[law] = {"base": law, "added": [], "keys": [], "zero": True}
            continue
        plain, added, keys = without_the_new(entry.get("spec") or {}, known)
        base = None
        if added or keys:
            try:
                base = dsl.fingerprint(plain)
            except (KeyError, TypeError, ValueError):
                base = None
        base = base if base in before["laws"] else None
        out[law] = {"base": base, "added": added, "keys": keys,
                    "zero": base is not None and not keys and all(not float(term["c0"] or 0.0) for term in added)}
    return out


def _like(row: dict, law: str) -> tuple:
    return law, row.get("n"), row.get("seed"), row.get("replicate"), row.get("chain"), row.get("init"), row.get("moves")


def _place(row: dict) -> tuple:
    return str(row.get("source")), str(row.get("campaign_id") or ""), str(row.get("folder") or "")


def _runs(rows):
    for row in rows:
        if not row.get("ran", True):
            continue
        for place in [_place(row)] + [_place(again) for again in row.get("again") or []]:
            yield row, place


def lengths_of(runs: list[dict]) -> dict[tuple, float]:
    out: dict[tuple, float] = {}
    for row, place in _runs(runs):
        if row.get("n") and row.get("moves"):
            key = (str(row.get("law")), int(row["n"]), place)
            out[key] = max(out.get(key, 0.0), float(row["moves"]) / int(row["n"]))
    return out


def filled_of(runs: list[dict]) -> set[tuple]:
    from graph_scale_dynamics.observability import conditions
    last: dict[tuple, dict] = {}
    for row, place in _runs(runs):
        key = (str(row.get("law")), int(row.get("n") or 0), place, str(row.get("chain")), row.get("seed"))
        if key not in last or (row.get("moves") or 0) >= (last[key].get("moves") or 0):
            last[key] = row
    seeds: dict[tuple, list[bool]] = collections.defaultdict(list)
    for key, row in last.items():
        seeds[key[:4]].append(bool(row.get("ended_at_cap")))
    share = float(conditions.rule()["full_share"])
    return {key for key, ended in seeds.items() if sum(ended) / len(ended) >= share}


def as_long(one: dict, two: dict) -> bool:
    both = (one.get("length"), two.get("length"))
    return None in both or max(both) < LONGER * min(both)


def zero_check(before_runs: list[dict], after_runs: list[dict], bases: dict[str, dict]) -> dict:
    from graph_scale_dynamics.operations.dex import RUN_AGAIN
    held: dict[tuple, set] = collections.defaultdict(set)
    there = set()
    for row, place in _runs(before_runs):
        key = _like(row, str(row.get("law")))
        held[key].add(tuple(str(row.get(name)) for name in RUN_AGAIN))
        there.add((key, place))
    same, differ, laws, sizes = 0, [], set(), set()
    added: set[str] = set()
    for row, place in _runs(after_runs):
        of = bases.get(str(row.get("law"))) or {}
        if not of.get("zero"):
            continue
        key = _like(row, of["base"])
        if key not in held or (key, place) in there:
            continue
        laws.add(of["base"])
        sizes.add(int(row["n"]))
        added |= {term["op"] for term in of["added"]}
        mine = tuple(str(row.get(name)) for name in RUN_AGAIN)
        if mine in held[key]:
            same += 1
        else:
            other = sorted(held[key])[0]
            differ.append({"law": str(row["law"]), "n": int(row["n"]), "seed": row.get("seed"), "start": row.get("chain"),
                           "what": {name: [was, now] for name, was, now in zip(RUN_AGAIN, other, mine, strict=True) if was != now}})
    return {"runs": same + len(differ), "same": same, "differ_count": len(differ), "differ": differ[:SHOWN],
            "laws": len(laws), "to_n": max(sizes, default=None), "with_the_term_at_zero": sorted(added),
            "ok": None if not same and not differ else not differ}


def _identity(row: dict) -> tuple:
    return row.get("n"), row.get("source"), str(row.get("campaign_id") or ""), row.get("folder")


def _whole(row: dict) -> bool:
    return isinstance(row.get("per_start"), dict) and bool(row["per_start"]) and not row.get("cut_short")


def _seeds(row: dict) -> int:
    return len(row.get("seed_list") or []) or int(row.get("seeds") or 0)


def readings_of(rows: list[dict], spec: dict | None, others: list[dict] = (), ran: dict | None = None, filled=(), only=None) -> list[dict]:
    from graph_scale_dynamics.observability import conditions
    from graph_scale_dynamics.research import behaviours
    by_source: dict[tuple, dict[int, dict]] = collections.defaultdict(dict)
    best: dict[int, dict] = {}
    for row in sorted([*others, *rows], key=_seeds):
        if _whole(row):
            best[int(row["n"])] = row["per_start"]
    for row in rows:
        if _whole(row):
            by_source[_identity(row)[1:]][int(row["n"])] = row
    out = []
    for source, sizes in by_source.items():
        for n, row in sizes.items():
            if only is not None and not only(n):
                continue
            below = {size: sizes[size]["per_start"] if size in sizes else best[size] for size in {*sizes, *best} if size < n}
            words = dict(behaviours.words({**below, n: row["per_start"]}, spec).get(n) or {})
            words = {start: word for start, word in words.items() if word != behaviours.UNREAD}
            words.update({start: conditions.IS_FULL for start in words if (str(row.get("law")), n, _place(row), start) in filled})
            for start, block in (row.get("refused_starts") or {}).items():
                if (block or {}).get("refused") == "NOT_AT_REST":
                    words[start] = NOT_AT_REST
            if words:
                out.append({"n": n, "words": words, "numbers": row["per_start"], "seeds": set(row.get("seed_list") or []),
                            "ran": _seeds(row), "place": source, "length": (ran or {}).get((str(row.get("law")), n, _place(row)))})
    return out


def _letters(words: dict) -> str | None:
    from graph_scale_dynamics.research import behaviours, study_record
    if any(words.get(start) in (None, NOT_AT_REST) for start in behaviours.order()):
        return None
    return study_record.letters(words, behaviours.order())


def _cell(numbers: dict, start: str, key: str) -> tuple[float, float] | None:
    found = (numbers.get(start) or {}).get(key)
    if not isinstance(found, (list, tuple)) or not found or not isinstance(found[0], (int, float)):
        return None
    return float(found[0]), float(found[1]) if len(found) > 1 and isinstance(found[1], (int, float)) else 0.0


def pair(one: dict, two: dict) -> dict:
    both = sorted(set(one["words"]) & set(two["words"]))
    rested = [start for start in both if NOT_AT_REST not in (one["words"][start], two["words"][start])]
    out = {"starts": len(rested), "moved": [(start, one["words"][start], two["words"][start]) for start in rested
                                            if one["words"][start] != two["words"][start]],
           "rest": len([start for start in both if one["words"][start] != NOT_AT_REST]),
           "as_long": as_long(one, two), "lengths": [one.get("length"), two.get("length")], "kinds": (_letters(one["words"]), _letters(two["words"])),
           "lost_rest": [start for start in both if one["words"][start] != NOT_AT_REST and two["words"][start] == NOT_AT_REST],
           "numbers": {}}
    for key in NUMBERS:
        read = shifted = 0
        for start in rested:
            was, now = _cell(one["numbers"], start, key), _cell(two["numbers"], start, key)
            if one["words"][start] != two["words"][start] or was is None or now is None or not (was[1] or now[1]):
                continue
            read += 1
            shifted += abs(now[0] - was[0]) > ERRORS * math.hypot(was[1], now[1])
        out["numbers"][key] = (read, shifted)
    return out


def _best(readings: list[dict], n: int) -> dict | None:
    return max((one for one in readings if one["n"] == n), key=lambda one: (one["ran"], one["place"]), default=None)


def matched(old: list[dict], new: list[dict], n: int) -> tuple[dict, dict] | None:
    return max(((one, two) for one in old for two in new if one["n"] == two["n"] == n),
               key=lambda both: (as_long(*both), both[0]["ran"] + both[1]["ran"], both[0]["place"], both[1]["place"]), default=None)


def chance_pairs(readings: list[dict]) -> dict[int, dict]:
    out = {}
    for n in {one["n"] for one in readings}:
        at = sorted((one for one in readings if one["n"] == n and len(one["seeds"]) >= SEEDS), key=lambda one: (-one["ran"], one["place"]))
        found = next(((one, two) for i, one in enumerate(at) for two in at[i + 1:]
                      if not one["seeds"] & two["seeds"] and as_long(one, two)), None)
        if found:
            out[n] = pair(*found)
    return out


def _log_choose(n: int, k: int) -> float:
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher(k: int, n: int, other_k: int, other_n: int) -> float | None:
    if not n or not other_n:
        return None
    total, drawn = n + other_n, k + other_k
    whole = _log_choose(total, drawn)
    tail = sum(math.exp(_log_choose(n, x) + _log_choose(other_n, drawn - x) - whole)
               for x in range(k, min(n, drawn) + 1) if 0 <= drawn - x <= other_n)
    return min(1.0, tail)


def at_most(k: int, n: int) -> float | None:
    if not n:
        return None
    if k:
        return None
    return 1.0 - SURE ** (1.0 / n)


def _side(pairs: list[dict], key: str, of: str) -> dict:
    return {"laws": sum(1 for one in pairs if one[of]), "laws_moved": sum(1 for one in pairs if one[key]),
            "starts": sum(one[of] for one in pairs), "starts_moved": sum(len(one[key]) for one in pairs)}


def _against(pairs: list[dict], chance: list[dict], key: str, of: str) -> dict:
    mine, noise = _side(pairs, key, of), _side(chance, key, of)
    return dict(mine, chance=noise, p=fisher(mine["laws_moved"], mine["laws"], noise["laws_moved"], noise["laws"]),
                at_most=at_most(mine["laws_moved"], mine["laws"]))


def _numbers(pairs: list[dict], chance: list[dict]) -> dict:
    out = {}
    for key in NUMBERS:
        mine = [sum(one["numbers"][key][i] for one in pairs) for i in (0, 1)]
        noise = [sum(one["numbers"][key][i] for one in chance) for i in (0, 1)]
        out[key] = {"starts": mine[0], "shifted": mine[1], "chance": {"starts": noise[0], "shifted": noise[1]}}
    return out


def _points(readings: dict[str, list[dict]], n: int) -> list[tuple[str, str, dict]]:
    out = []
    for law, found in readings.items():
        best = _best(found, n)
        for start in (best or {}).get("words") or {}:
            at = {key: _cell(best["numbers"], start, key) for key in DIMENSIONS}
            if best["words"][start] != NOT_AT_REST and at["d_s"] is not None:
                out.append((law, start, at))
    return out


def _apart(one: dict, two: dict) -> bool:
    for key in DIMENSIONS:
        if one[key] is None or two[key] is None:
            continue
        gap = abs(one[key][0] - two[key][0])
        if gap > NEAR and gap > ERRORS * math.hypot(one[key][1], two[key][1]):
            return True
    return False


def alone(points: list, held: list, *, besides: bool) -> list[tuple[str, str, dict]]:
    return [(law, start, at) for law, start, at in points
            if all(_apart(at, other) for of, _start, other in held if not (besides and of == law))]


def dimensions(before: dict[str, list[dict]], after: dict[str, list[dict]], n: int, base: dict[str, str | None]) -> dict:
    held, fresh = _points(before, n), _points(after, n)
    of = {law for law, _s, _at in held}
    both = {law for law, _s, _at in fresh if base.get(law) in of}
    out = {"n": n, "laws": len(both), "laws_found": 0, "chance": None, "p": None, "found": []}
    if not held or not fresh:
        return out
    found = alone(fresh, held, besides=False)
    usual = {law for law, _s, _at in alone(held, held, besides=True)}
    mine = len({law for law, _s, _at in found} & both)
    return dict(out, laws_found=mine, chance={"laws": len(of), "laws_found": len(usual)}, p=fisher(mine, len(both), len(usual), len(of)),
                found=[{"law": law, "base": base.get(law), "first": law not in both, "start": start,
                        **{key: at[key][0] if at[key] else None for key in DIMENSIONS}} for law, start, at in found[:SHOWN]])


def combinations(before: dict[str, list[dict]], after: dict[str, list[dict]], n: int, base: dict[str, str | None], chance: list[dict]) -> dict:
    was = {law: key for law, found in before.items() if (one := _best(found, n)) and (key := _letters(one["words"]))}
    now = {law: key for law, found in after.items() if (one := _best(found, n)) and (key := _letters(one["words"]))}
    by_key: dict[str, set] = collections.defaultdict(set)
    for law, found in before.items():
        for one in found:
            by_key[_letters(one["words"]) or ""].add(law)
    twice = [one for one in chance if None not in one["kinds"]]
    novel = [one for one in twice if one["kinds"][0] != one["kinds"][1] and not by_key.get(one["kinds"][1], set()) - {one["law"]}]
    both = {law for law in now if base.get(law) in was}
    fresh: dict[str, list[str]] = collections.defaultdict(list)
    for law, key in now.items():
        if key not in by_key:
            fresh[key].append(law)
    found = sum(1 for laws in fresh.values() for law in laws if law in both)
    expected = len(both) * len(novel) / len(twice) if twice else None
    had = collections.Counter(was[base[law]] for law in both)
    gone = {key: laws for key, laws in had.items() if key not in set(now.values())}
    first = {law for law in now if law not in both}
    return {"n": n, "before": {"laws": len(was), "kinds": len(set(was.values()))}, "after": {"laws": len(now), "kinds": len(set(now.values()))},
            "laws": len(both), "found": found, "expected": None if expected is None else round(expected, 2),
            "p": fisher(found, len(both), len(novel), len(twice)), "chance": {"laws": len(twice), "laws_found": len(novel)},
            "first": {"laws": len(first), "new_kinds": sum(1 for laws in fresh.values() if set(laws) <= first)},
            "fresh": [{"words": key, "laws": sorted(laws, key=lambda law: (law in first, law))[:SHOWN], "first": set(laws) <= first}
                      for key, laws in sorted(fresh.items(), key=lambda kv: (set(kv[1]) <= first, -len(kv[1]), kv[0]))][:SHOWN],
            "gone": [{"words": key, "laws": laws} for key, laws in sorted(gone.items(), key=lambda kv: (-kv[1], kv[0]))][:SHOWN]}


def words_seen(readings: dict[str, list[dict]]) -> dict[str, int]:
    laws: dict[str, set] = collections.defaultdict(set)
    for law, found in readings.items():
        for one in found:
            for word in one["words"].values():
                laws[word].add(law)
    return {word: len(held) for word, held in sorted(laws.items())}


def sizes_judged(by_n: dict[int, dict]) -> list[int]:
    return [n for n, at in by_n.items() if n >= FROM_N and at["words"]["laws"] >= ENOUGH and at["words"]["chance"]["laws"] >= ENOUGH]


def _size_to_lead(by_n: dict[int, dict]) -> int | None:
    enough = sizes_judged(by_n)
    if enough:
        surest = min(enough, key=lambda n: (by_n[n]["words"]["p"], -n))
        if by_n[surest]["words"]["p"] < SURE / len(enough):
            return surest
        return min(enough, key=lambda n: ((by_n[n]["words"]["chance"]["laws_moved"] + 1) / (by_n[n]["words"]["chance"]["laws"] + 2), -n))
    return max(by_n, key=lambda n: (n >= FROM_N, by_n[n]["words"]["laws"], n), default=None)


def verdict(made: dict) -> dict:
    zero, by_n, at = made["zero"], made["by_n"], made["at"]
    if zero["ok"] is False:
        return {"state": BROKEN, "why": ["zero"]}
    lead = by_n.get(at) or {}
    sure = SURE / max(1, len(sizes_judged(by_n)))
    why = [name for name, found, bar in (("words", lead.get("words"), sure), ("rest", lead.get("rest"), sure),
                                         ("combinations", made.get("combinations"), SURE), ("dimensions", made.get("dimensions"), SURE))
           if found and found.get("p") is not None and found["p"] < bar]
    if any(one["judged"] for one in made["new_words"]):
        why.insert(0, "new_words")
    if why:
        return {"state": CHANGED, "why": why}
    words = lead.get("words") or {}
    if (words.get("laws") or 0) < ENOUGH:
        return {"state": FEW, "why": []}
    if words.get("laws_moved") and ((words.get("chance") or {}).get("laws") or 0) < ENOUGH:
        return {"state": FEW, "why": [CHANCE]}
    return {"state": NOTHING, "why": []}


def compared(before: dict, after: dict, before_runs: list[dict], after_runs: list[dict], *, rows_of=None, report=None) -> dict:
    if rows_of is None:
        from graph_scale_dynamics.operations.dex_law import _rows_in as rows_of
    bases = bases_of(before, after)
    added = collections.Counter(term["op"] for of in bases.values() for term in of["added"])
    keys = collections.Counter(key for of in bases.values() for key in of["keys"])
    made = {"contract": CONTRACT, "before": {"name": before["name"], "made_utc": before.get("made_utc"), "laws": len(before["laws"])},
            "after": {"name": after["name"], "made_utc": after.get("made_utc"), "laws": len(after["laws"])},
            "new_terms": dict(sorted(added.items())), "new_keys": dict(sorted(keys.items())),
            "zero": zero_check(before_runs, after_runs, bases)}
    if made["zero"]["ok"] is False:
        return dict(made, by_n={}, at=None, new_words=[], verdict={"state": BROKEN, "why": ["zero"]})
    laws_to_read = len(before["readings"]) + len(after["readings"])
    _told(report, READ, "reading how each start ends")
    old, fresh, chance = {}, {}, collections.defaultdict(list)
    pairs, uneven = collections.defaultdict(list), collections.defaultdict(list)
    ran, ran_after = lengths_of(before_runs), lengths_of(after_runs)
    filled, filled_after = filled_of(before_runs), filled_of(after_runs)
    for i, law in enumerate(before["readings"]):
        if i % 50 == 0:
            _told(report, READ + (JUDGED - READ) * i / laws_to_read, "reading how each start ends")
        old[law] = readings_of(rows_of(before, law), (before["laws"].get(law) or {}).get("spec"), ran=ran, filled=filled)
        for n, found in chance_pairs(old[law]).items():
            chance[n].append(dict(found, law=law))
    run = 0
    for i, law in enumerate(after["readings"], len(before["readings"])):
        if i % 50 == 0:
            _told(report, READ + (JUDGED - READ) * i / laws_to_read, "reading how each start ends")
        rows = rows_of(after, law)
        there = {_identity(row) for row in rows_of(before, law)} if law in before["readings"] else set()
        mine = [row for row in rows if _identity(row) not in there]
        if not mine:
            continue
        run += 1
        fresh[law] = readings_of(mine, (after["laws"].get(law) or {}).get("spec"), rows, ran_after, filled_after)
        if law not in before["readings"]:
            for n, found in chance_pairs(fresh[law]).items():
                chance[n].append(dict(found, law=law))
        base = (bases.get(law) or {}).get("base")
        for n in {one["n"] for one in fresh[law]}:
            both = matched(old.get(base) or [], fresh[law], n)
            if both is not None:
                found = dict(pair(*both), law=law, base=base, added=bases[law]["added"])
                (pairs if found["as_long"] else uneven)[n].append(found)
                if not found["as_long"]:
                    fresh[law] = [one for one in fresh[law] if one["n"] != n]
    made["run_after"] = run
    by_n = {}
    for n in sorted({*pairs, *uneven}):
        by_n[n] = {"longer": _side(uneven[n], "moved", "starts"),
                   "words": _against(pairs[n], chance[n], "moved", "starts"), "rest": _against(pairs[n], chance[n], "lost_rest", "rest"),
                   "numbers": _numbers(pairs[n], chance[n])}
    at = _size_to_lead(by_n)
    _told(report, JUDGED, "comparing with chance")
    base = {law: of["base"] for law, of in bases.items()}
    read_at = collections.Counter(one["n"] for found in fresh.values() for one in found if one["n"] >= FROM_N)
    where = at or max(read_at, key=lambda n: (read_at[n], n), default=None)
    was_words, now_words = words_seen(old), words_seen(fresh)
    changed = {one["law"] for found in pairs.values() for one in found} | {law for law, of in bases.items() if of["added"] or of["keys"]}
    of_the_rules = words_seen({law: found for law, found in fresh.items() if law in changed})
    moved = sorted((one for n in pairs for one in [dict(found, n=n) for found in pairs[n]] if one["moved"] or one["lost_rest"]),
                   key=lambda one: (-one["n"], -len(one["moved"]), one["law"]))
    ways = collections.Counter()
    laws_by_way = collections.defaultdict(set)
    for one in pairs.get(at) or []:
        for _start, was, now in one["moved"]:
            ways[(was, now)] += 1
            laws_by_way[(was, now)].add(one["law"])
    made.update(
        by_n=by_n, at=at, words={"before": was_words, "after": now_words},
        new_words=[{"word": word, "laws": laws, "judged": of_the_rules.get(word, 0)} for word, laws in now_words.items() if word not in was_words],
        gone_words=[word for word in was_words if word not in now_words] if at else [],
        ways=[{"from": was, "to": now, "starts": count, "laws": len(laws_by_way[(was, now)])} for (was, now), count in ways.most_common()],
        moved=[{"law": one["law"], "base": one["base"], "n": one["n"], "added": one["added"],
                "starts": [list(found) for found in one["moved"]] + [[start, None, NOT_AT_REST] for start in one["lost_rest"]]}
               for one in moved[:SHOWN]], moved_count=len(moved),
        longer=[{"law": one["law"], "base": one["base"], "n": n, "ran": [round(length) for length in one["lengths"]],
                 "starts": [list(found) for found in one["moved"]]}
                for n in sorted(uneven, reverse=True) for one in sorted(uneven[n], key=lambda one: (-len(one["moved"]), one["law"]))
                if one["moved"]][:SHOWN],
        combinations=combinations(old, fresh, where, base, chance[where]) if where else None,
        dimensions=dimensions(old, fresh, where, base) if where else None)
    _told(report, JUDGED, "listing every difference")
    whole = {law: readings_of(rows_of(after, law), (after["laws"].get(law) or {}).get("spec"), ran=ran_after, filled=filled_after)
             for law in after["readings"]}
    made["difference"] = difference(before, after, old, whole)
    made["verdict"] = verdict(made)
    _told(report, 1.0, "done")
    return made


def _read_to(readings: list[dict]) -> int | None:
    return max((int(one["n"]) for one in readings), default=None)


def _class(entry: dict | None) -> str | None:
    from graph_scale_dynamics.operations import dex_changes
    return dex_changes.class_of(entry or {})


def _from(entry: dict | None) -> str | None:
    codes = list((entry or {}).get("codes") or [])
    return str(codes[0]) if codes else None


def moved_by(was: tuple[float, float] | None, now: tuple[float, float] | None) -> bool:
    if was is None or now is None:
        return False
    error = math.hypot(was[1], now[1])
    return abs(now[0] - was[0]) > (ERRORS * error if error > 0 else EXACT)


def why_out(entry: dict | None, archived: dict | None) -> str:
    reason = ((archived or {}).get("why") if isinstance(archived, dict) else None) or ((entry or {}).get("archived") or {}).get("why")
    return str(reason) if reason else NOT_IN_THE_LATER


def members(laws: dict[str, dict]) -> dict[str, dict]:
    from graph_scale_dynamics.operations import retired
    return {law: entry for law, entry in laws.items() if not retired.archived(entry)}


def difference(before: dict, after: dict, old: dict[str, list[dict]], new: dict[str, list[dict]]) -> dict:
    from graph_scale_dynamics.operations import retired
    was, now = members(before["laws"]), members(after["laws"])
    archived = after.get("archived") or {}
    laws_in = [{"law": law, "from": _from(now[law]), "class": _class(now[law]), "read_to": _read_to(new.get(law) or [])}
               for law in sorted(now) if law not in was]
    laws_out = [{"law": law, "from": _from(was[law]), "class": _class(was[law]), "read_to": _read_to(old.get(law) or []),
                 "why": why_out(None, (after["laws"].get(law) or {}).get(retired.KEY) or archived.get(law))}
                for law in sorted(was) if law not in now]
    deeper, classes, words, numbers = [], [], [], []
    for law in sorted(set(was) & set(now)):
        one, two = old.get(law) or [], new.get(law) or []
        to = (_read_to(one), _read_to(two))
        if (to[1] or 0) > (to[0] or 0):
            deeper.append({"law": law, "from": to[0], "to": to[1]})
        kinds = (_class(was[law]), _class(now[law]))
        if kinds[0] != kinds[1]:
            classes.append({"law": law, "was": kinds[0], "now": kinds[1]})
        for n in sorted({one_["n"] for one_ in one} & {two_["n"] for two_ in two}):
            first, second = _best(one, n), _best(two, n)
            for start in sorted(set(first["words"]) | set(second["words"])):
                said = (first["words"].get(start), second["words"].get(start))
                if said[0] != said[1]:
                    words.append({"law": law, "n": n, "start": start, "was": said[0], "now": said[1]})
                    continue
                for key in NUMBERS:
                    cells = (_cell(first["numbers"], start, key), _cell(second["numbers"], start, key))
                    if moved_by(*cells):
                        numbers.append({"law": law, "n": n, "start": start, "probe": key, "was": list(cells[0]), "now": list(cells[1])})
    found = {"laws_in": laws_in, "laws_out": laws_out, "deeper": deeper, "classes": classes, "words": words, "numbers": numbers}
    return dict(found, counts={key: len(rows) for key, rows in found.items()},
                laws_words=len({row["law"] for row in words}), laws_numbers=len({row["law"] for row in numbers}))


def read(before, after, *, report=None) -> dict:
    from graph_scale_dynamics.operations import dex, dex3, dex_law
    import json
    sides, runs = [], []
    for i, path in enumerate((Path(before), Path(after))):
        _told(report, 0.01 + READ / 2 * i, f"reading {path.name}")
        tables = dex.tables_of(path)
        if tables is None:
            raise ValueError(f"{path.name} is a dex of an older layout, without each run's numbers: write it again on this build first")
        sides.append(dex_law.held(path))
        manifest = json.loads(tables[dex3.MANIFEST])
        runs.append(dex3.table_rows(tables, manifest, dex3.CHAIN_RUNS))
    made = said(compared(*sides, *runs, report=report))
    return dict(made, codes={law: codes for law in shown(made) if (codes := codes_of(sides, law))})


def shown(made: dict) -> set[str]:
    laws = {one["law"] for one in (made.get("moved") or []) + (made.get("longer") or []) + made["zero"]["differ"]}
    laws |= {law for one in (made.get("combinations") or {}).get("fresh") or [] for law in one["laws"]}
    laws |= {one["law"] for key in DIFFERENCE for one in (made.get("difference") or {}).get(key) or []}
    return laws | {one["law"] for one in (made.get("dimensions") or {}).get("found") or []}


def codes_of(sides: list[dict], law: str) -> list:
    return next((codes for side in reversed(sides) if (codes := (side["laws"].get(law) or {}).get("codes"))), [])


def _count(k: int, one: str, many: str | None = None) -> str:
    return f"{k:,} {one if k == 1 else many or one + 's'}"


def _about(expected: float) -> str:
    return f"{expected:.0f}" if expected >= 1 else f"{expected:.1f}"


def _percent(share: float) -> str:
    return f"{100 * share:.1f}".rstrip("0").rstrip(".") + "%"


def _rules(made: dict) -> str:
    news = [f"the term {name}" for name in made["new_terms"]] + [f"the setting {name}" for name in made["new_keys"]]
    return f"in the later dex and in no law of the earlier one: {', '.join(news)}" if news else "both dexes ran the same rules"


def headline(made: dict) -> str:
    zero, state, why = made["zero"], made["verdict"]["state"], made["verdict"]["why"]
    if state == BROKEN:
        return (f"Stop here: {zero['differ_count']:,} of {_count(zero['runs'], 'run')} that should repeat the old ones exactly came out "
                f"differently. Nothing below that can be trusted until they do.")
    lead = (made["by_n"].get(made["at"]) or {}).get("words")
    if state == NOTHING:
        if not lead["laws_moved"]:
            return (f"Nothing changed. All {_count(lead['starts'], 'start')} of the {_count(lead['laws'], 'law')} read both ways at N={made['at']:,} "
                    f"end as before; a change in {_percent(lead['at_most'])} of the laws or more would have shown.")
        return (f"Nothing changed beyond chance: {lead['laws_moved']} of {_count(lead['laws'], 'law')} read both ways at N={made['at']:,} moved, "
                f"and new seeds alone move {lead['chance']['laws_moved']} of {lead['chance']['laws']:,}.")
    if state == FEW and CHANCE in why:
        return (f"Too early to say: {lead['laws_moved']} of {_count(lead['laws'], 'law')} read both ways at N={made['at']:,} moved, and "
                f"new seeds were read twice for {_count(lead['chance']['laws'], 'law')} only, too few to say what chance alone moves "
                f"(the answer needs at least {ENOUGH}).")
    if state == FEW:
        read = lead["laws"] if lead else 0
        return (f"Too early to say: {_count(read, 'law')} read both ways so far{f' at N={made["at"]:,}' if read else ''}, "
                f"and the answer needs at least {ENOUGH}.")
    parts = []
    if "new_words" in why:
        parts.append("starts end in a way no law showed before: " + ", ".join(one["word"] for one in made["new_words"] if one["judged"]))
    if "words" in why:
        parts.append(f"{lead['laws_moved']} of {_count(lead['laws'], 'law')} read both ways at N={made['at']:,} end differently, where new "
                     f"seeds alone move {lead['chance']['laws_moved']} of {lead['chance']['laws']:,}")
    if "rest" in why:
        rest = made["by_n"][made["at"]]["rest"]
        parts.append(f"{_count(rest['laws_moved'], 'law')} of {rest['laws']:,} no longer come to rest from a start that did, where new seeds "
                     f"alone do that in {rest['chance']['laws_moved']} of {rest['chance']['laws']:,}")
    if "combinations" in why:
        found = made["combinations"]
        parts.append(f"{_count(found['found'], 'law')} of {found['laws']:,} show a combination of the eight starts no law showed before, where "
                     f"chance alone gives about {_about(found['expected'])}")
    if "dimensions" in why:
        found = made["dimensions"]
        parts.append(f"{_count(found['laws_found'], 'law')} of {found['laws']:,} read a dimension far from every earlier one, where "
                     f"{found['chance']['laws_found']} of {found['chance']['laws']:,} did before")
    return "The landscape changed: " + "; ".join(parts) + "."


def lines(made: dict) -> list[str]:
    zero, out = made["zero"], [_rules(made)[0].upper() + _rules(made)[1:] + "."]
    if zero["ok"] is None:
        out.append("No run of the later dex repeats one of the earlier dex, so it is not shown that the code still gives the old runs.")
    elif zero["ok"]:
        term = f", with {', '.join(zero['with_the_term_at_zero'])} at zero" if zero["with_the_term_at_zero"] else ""
        out.append(f"The code still gives the old runs{term}: {_count(zero['runs'], 'run')} of {_count(zero['laws'], 'law')} made again up "
                   f"to N={zero['to_n']:,}, all the same to the last move.")
    if made["verdict"]["state"] == BROKEN:
        return out[:1]
    found = made.get("combinations")
    if found and found["laws"]:
        usual = "" if found["expected"] is None else f", where chance alone gives about {_about(found['expected'])}"
        out.append(f"Of the {_count(found['laws'], 'law')} read both ways at N={found['n']:,} from all eight starts, {found['found']} show a "
                   f"combination no law of the earlier dex showed{usual}.")
    if found and found["first"]["laws"]:
        out.append(f"{_count(found['first']['laws'], 'law')} read there for the first time {'adds' if found['first']['laws'] == 1 else 'add'} "
                   f"{_count(found['first']['new_kinds'], 'combination')} to the list: more laws seen, which says nothing of the rules.")
    longer = {n: at["longer"] for n, at in made["by_n"].items() if n >= FROM_N and at["longer"]["laws"]}
    if longer:
        out.append("Left out, because one of the two runs was at least twice as long: " + ", ".join(
            f"{_count(at['laws'], 'law')} at N={n:,} ({at['laws_moved']} moved)" for n, at in longer.items()) + ".")
    if found and found["gone"]:
        out.append(f"{_count(len(found['gone']), 'combination')} of the laws read both ways showed up before and not after.")
    if made.get("gone_words"):
        out.append("No start ends any more as: " + ", ".join(made["gone_words"]) + ".")
    if made.get("difference"):
        out.append(difference_said(made["difference"]))
    return out


def difference_said(found: dict) -> str:
    counts = found["counts"]
    return (f"Between the two: {_count(counts['laws_in'], 'law')} in the later dex alone, {_count(counts['laws_out'], 'law')} in the earlier "
            f"alone, {_count(counts['deeper'], 'law')} read to a larger size, {_count(counts['classes'], 'law')} of another class, "
            f"{_count(counts['words'], 'start')} of {_count(found['laws_words'], 'law')} ending otherwise at a size both read, and "
            f"{_count(counts['numbers'], 'probe value')} of {_count(found['laws_numbers'], 'law')} moved by more than {ERRORS:g} errors; "
            "every one listed.")


def said(made: dict) -> dict:
    return dict(made, headline=headline(made), lines=lines(made))


__all__ = ["BROKEN", "CHANCE", "CHANGED", "CONTRACT", "DIFFERENCE", "FEW", "NOTHING", "NOT_AT_REST", "NOT_IN_THE_LATER",
           "bases_of", "chance_pairs", "combinations", "compared", "difference", "difference_said", "dimensions", "fisher", "headline",
           "known_of", "lengths_of", "lines", "matched", "pair", "read", "readings_of", "said",
           "verdict", "without_the_new", "words_seen", "zero_check"]
