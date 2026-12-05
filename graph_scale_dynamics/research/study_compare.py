from __future__ import annotations

import collections
import gzip
import json
import re
from pathlib import Path

CONTRACT = "gsd-study-compare-6"
CRITERION = "study_186_criterion_3.json"
DIGITS = 12
STORED_DIGITS, SPREAD_DIGITS = 6e-6, 6e-4
RUNG_KEYS = {"d_s": "d_s", "d_V": "d_v", "d_B": "d_b", "d_w": "d_w", "mean_degree": "mean_degree",
             "giant_fraction": "giant_fraction"}
SEED_KEYS = {"d_s": "d_s", "d_V": "d_v", "d_B": "d_b", "d_w": "d_w", "reach": "half_volume_radius"}
READ_HERE = "the old dex's number read here too, on the chains it was read from"
ON_FEWER_SEEDS = "the old dex's number read on fewer of the very same seeds"
NOT_RUN_HERE = "the old dex's number read on chains not run here"
READINGS = (READ_HERE, ON_FEWER_SEEDS, NOT_RUN_HERE)
RECORD = "study_185_record.json"
DECIDED = ("action", "rule", "next_n", "at_n")
RUNG_IDENTITY = ("analysis_version", "campaign_id", "folder", "law", "n", "science", "source", "study", "via")
TABLE = Path("tables") / "decisions.ndjson.gz"
AT_N, ABOVE_N = 4096, 16384
STUDY_OF = re.compile(r"^study[ _]([^ _']+)")
DEX_OF = re.compile(r"^dex_([^_]+)_")
SHORTER = "read here on shorter chains than the record"
ONE_SEED = "the old dex's number is one seed's"
ANOTHER_RUN = "the old dex holds the law from another study's run"
OTHERWISE = "otherwise"
CAUSES = (SHORTER, ONE_SEED, ANOTHER_RUN, OTHERWISE)


def _order(row: dict) -> str:
    return str(row.get("decision_id") or "")


def _rows(path: Path):
    if not Path(path).is_file():
        return
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def part_of(path, tree) -> dict:
    from graph_scale_dynamics.operations import dex, zone_bench
    return zone_bench.rebuilt(dex.read_part(path), tree)


def own(rows, study: str | None):
    return [row for row in rows or [] if study is None or str(row.get("study")) == str(study)]


def study_of(source) -> str:
    found = STUDY_OF.match(str(source or ""))
    return found.group(1) if found else ""


def _taken(who: str, study: str | None, besides: str | None) -> bool:
    return (study is None or who == str(study)) and (besides is None or who != str(besides))


def runs_of(part: dict, study: str | None = None, *, besides: str | None = None) -> list[dict]:
    out = []
    for row in part.get("chains") or []:
        if _taken(str(row.get("study") or study_of(row.get("source"))), study, besides):
            out.append(row)
        for again in row.get("again") or []:
            who = study_of(again.get("source"))
            if _taken(who, study, besides):
                out.append(dict(row, source=again.get("source"), campaign_id=again.get("campaign_id"),
                                run=again.get("run"), folder=again.get("folder"), study=who, again=None,
                                folded=True))
    return out


def same(a, b, digits: int | None = DIGITS) -> bool:
    import math
    if digits is None or not all(isinstance(v, float) for v in (a, b)):
        return a == b
    return math.isclose(a, b, rel_tol=10.0 ** -digits, abs_tol=10.0 ** -digits)


def chains(new: dict, was: dict, *, new_study: str | None = None, was_study: str | None = None,
           besides: str | None = None) -> dict:
    from graph_scale_dynamics.operations import zone_bench
    held, seen = {}, set()
    for row in runs_of(was, was_study, besides=besides):
        if row.get("ran", True):
            seen.add((str(row["law"]), int(row["n"]), int(row["seed"]), str(row["chain"])))
            if row.get("run"):
                held.setdefault((str(row["law"]), int(row["n"]), int(row["seed"]), str(row["chain"]),
                                 str(row["run"])), row)
    compared, apart = 0, []
    tally: collections.Counter = collections.Counter()
    for row in runs_of(new, new_study):
        if not row.get("ran", True):
            continue
        key = (str(row["law"]), int(row["n"]), int(row["seed"]), str(row["chain"]), str(row.get("run")))
        if not row.get("run") or key not in held:
            if row.get("folded"):
                tally["same_under_another_execution"] += 1
            elif key[:4] in seen:
                tally["apart_under_another_execution"] += 1
            else:
                tally["alone"] += 1
            continue
        compared += 1
        tally["folded"] += bool(row.get("folded"))
        differ = [name for name in zone_bench.DIGEST
                  if zone_bench.digest(row).get(name) != zone_bench.digest(held[key]).get(name)]
        if differ:
            apart.append({"law": key[0], "n": key[1], "seed": key[2], "start": key[3], "what": differ})
    return {"compared": compared, "same": compared - len(apart), **{key: int(tally[key]) for key in (
        "folded", "same_under_another_execution", "apart_under_another_execution", "alone")},
            "apart": apart[:40], "apart_count": len(apart)}


def chain_sets(part: dict, study: str | None = None, *, besides: str | None = None) -> dict[tuple, frozenset]:
    from graph_scale_dynamics.operations import zone_bench
    out: dict[tuple, set] = collections.defaultdict(set)
    for row in runs_of(part, study, besides=besides):
        if row.get("ran", True):
            out[(str(row["law"]), int(row["n"]), str(row.get("source")), str(row.get("campaign_id")))].add(
                (int(row["seed"]), str(row.get("chain")), int(row.get("sweeps_multiplier") or 0),
                 tuple(sorted(zone_bench.digest(row).items()))))
    return {key: frozenset(value) for key, value in out.items()}


def rungs(new: dict, was: dict, *, new_study: str | None = None, was_study: str | None = None,
          besides: str | None = None, digits: int | None = DIGITS) -> dict:
    mine_sets, their_sets = chain_sets(new, new_study), chain_sets(was, was_study, besides=besides)
    was_rungs = collections.defaultdict(list)
    for row in own(was.get("rungs"), was_study):
        if besides is None or str(row.get("study")) != str(besides):
            was_rungs[(str(row["law"]), int(row["n"]))].append(row)
    compared, apart, unmatched = 0, [], 0
    for row in own(new.get("rungs"), new_study):
        law, n = str(row["law"]), int(row["n"])
        mine = mine_sets.get((law, n, str(row.get("source")), str(row.get("campaign_id"))))
        if not mine:
            continue
        alike = [other for other in was_rungs.get((law, n), [])
                 if their_sets.get((law, n, str(other.get("source")), str(other.get("campaign_id")))) == mine
                 and other.get("seeds") == row.get("seeds")
                 and other.get("analysis_version") == row.get("analysis_version")]
        if not alike:
            unmatched += 1
            continue
        match = alike[0]
        compared += 1
        keys = sorted((set(row) & set(match)) - set(RUNG_IDENTITY))
        differ = [key for key in keys if not same(row[key], match[key], digits)]
        if differ:
            apart.append({"law": law, "n": n, "what": differ[:8]})
    return {"compared": compared, "same": compared - len(apart), "on_other_chains": unmatched, "apart": apart[:40],
            "apart_count": len(apart)}


def lengths(part: dict, law: str, n: int, study: str | None) -> dict[str, int]:
    here = there = 0
    for row in runs_of(part):
        if str(row["law"]) != str(law) or int(row["n"]) != int(n):
            continue
        sweeps = int(row.get("sweeps_multiplier") or 0)
        if study is not None and str(row.get("study")) == str(study):
            here = max(here, sweeps)
        else:
            there = max(there, sweeps)
    return {"here": here, "record": there}


def read_by(part: dict, study: str | None, n: int) -> set[str] | None:
    if study is None:
        return None
    return {str(row["law"]) for row in own(part.get("rungs"), study) if int(row["n"]) == int(n)}


def study_of_dex(part: dict | None) -> str | None:
    if not part:
        return None
    if part.get("study"):
        return str(part["study"])
    found = DEX_OF.match(str(part.get("name") or ""))
    return found.group(1) if found else None


def one_seed(numbers: dict) -> bool:
    spreads = [value[1] for held in (numbers or {}).values() for value in (held or {}).values()
               if isinstance(value, list) and len(value) == 2]
    return bool(spreads) and all(spread is None for spread in spreads)


def cause(law: str, theirs: dict, sweeps: dict, own: set[str] | None) -> str:
    lengths = sweeps.get(law) or {}
    if lengths and lengths["here"] < lengths["record"]:
        return SHORTER
    if one_seed(theirs.get("numbers") or {}):
        return ONE_SEED
    if own is not None and law not in own:
        return ANOTHER_RUN
    return OTHERWISE


def numbers(new: dict, was: dict, n: int = 4096, *, was_study: str | None = None, new_study: str | None = None,
            own_study: str | None = None) -> dict:
    compared, apart = 0, []
    only = read_by(was, was_study, n)
    sweeps = sweeps_at(new, new_study) if new_study is not None else {}
    own = read_by(was, own_study, n) if own_study else None
    tally: dict[str, dict] = {name: {"laws": set(), "starts": 0} for name in CAUSES}
    for law, entry in sorted((new.get("laws") or {}).items()):
        if only is not None and law not in only:
            continue
        mine = entry.get("conditions") or {}
        theirs = ((was.get("laws") or {}).get(law) or {}).get("conditions") or {}
        if int(mine.get("n") or 0) != n or int(theirs.get("n") or 0) != n:
            continue
        for start, held in sorted((theirs.get("numbers") or {}).items()):
            compared += 1
            if (mine.get("numbers") or {}).get(start) != held:
                why = cause(law, theirs, sweeps, own)
                apart.append({"law": law, "start": start, "cause": why})
                tally[why]["laws"].add(law)
                tally[why]["starts"] += 1
    return {"compared": compared, "same": compared - len(apart), "apart": apart[:40], "apart_count": len(apart),
            "causes": {name: {"laws": len(held["laws"]), "starts": held["starts"]} for name, held in tally.items()
                       if held["starts"]},
            "laws_by_cause": {name: sorted(held["laws"]) for name, held in tally.items() if held["laws"]},
            "otherwise_count": tally[OTHERWISE]["starts"], "old_study": own_study}


def tables_of(root: Path | None, laws, n: int = AT_N) -> dict | None:
    folder = Path(root) / "tables" if root is not None else None
    if folder is None or not (folder / "rung_readings.ndjson.gz").is_file():
        return None
    laws = {str(law) for law in laws}
    rungs: dict[tuple, dict] = collections.defaultdict(dict)
    seeds: dict[tuple, dict] = collections.defaultdict(lambda: collections.defaultdict(dict))
    for row in _rows(folder / "rung_readings.ndjson.gz"):
        if str(row.get("candidate_id")) in laws and int(row.get("n") or 0) == int(n):
            rungs[(str(row["candidate_id"]), str(row["campaign_id"]))][str(row["start"])] = row
    for row in _rows(folder / "readings.ndjson.gz"):
        if str(row.get("candidate_id")) in laws and int(row.get("n") or 0) == int(n):
            seeds[(str(row["candidate_id"]), str(row["campaign_id"]), str(row["start"]))][int(row["seed"])].update(
                {key: row.get(column) for key, column in SEED_KEYS.items()})
    for row in _rows(folder / "chains.ndjson.gz"):
        if str(row.get("candidate_id")) in laws and int(row.get("n") or 0) == int(n) and row.get("ran", True):
            held = seeds[(str(row["candidate_id"]), str(row["campaign_id"]), str(row["chain"]))][int(row["seed"])]
            held["mean_degree"] = 2.0 * float(row.get("final_edges") or 0) / int(n)
            held["sweeps"] = int(row.get("sweeps_multiplier") or 0)
    return {"rungs": rungs, "seeds": seeds}


def _stored_digits(stored, found) -> bool:
    if stored is None or found is None:
        return stored is None and found is None
    return abs(float(stored) - float(found)) <= STORED_DIGITS * max(1.0, abs(float(stored)))


def _spread_digits(stored, found) -> bool:
    if stored is None or found is None:
        return stored is None and found is None
    return abs(float(stored) - float(found)) <= SPREAD_DIGITS * abs(float(stored)) + STORED_DIGITS


def rung_gives(numbers: dict, readings: dict) -> bool:
    read = 0
    for start, held in (numbers or {}).items():
        mine = readings.get(start)
        if mine is None:
            return False
        for key, column in RUNG_KEYS.items():
            stored = (held.get(key) or [None])[0]
            if stored is None and mine.get(column) is None:
                continue
            if not _stored_digits(stored, mine.get(column)):
                return False
            read += 1
    return read > 0


def _mean_and_spread(values: list) -> list | None:
    import math
    values = [float(value) for value in values if value is not None]
    if not values:
        return None
    mean = sum(values) / len(values)
    if len(values) < 2:
        return [mean, None]
    spread = math.sqrt(sum((value - mean) ** 2 for value in values) / (len(values) - 1))
    return [mean, spread / math.sqrt(len(values))]


def seeds_give(start: str, held: dict, seeds: dict[int, dict]) -> list[list[int]]:
    import itertools
    out = []
    for size in range(1, len(seeds) + 1):
        for chosen in itertools.combinations(sorted(seeds), size):
            read, alike = 0, True
            for key in (*SEED_KEYS, "mean_degree"):
                found = _mean_and_spread([seeds[seed].get(key) for seed in chosen])
                stored = held.get(key)
                if found is None and (stored is None or (start == "empty" and key in SEED_KEYS and key != "reach")):
                    continue
                if stored is None or found is None or not _stored_digits(stored[0], found[0]) \
                        or not _spread_digits(stored[1], found[1]):
                    alike = False
                    break
                read += 1
            if alike and read:
                out.append(list(chosen))
    return out


def provenance(new: dict, was: dict, laws, tables: dict | None, n: int = AT_N) -> dict:
    if tables is None:
        return not_read("the new bundle carries no rows of each start's readings (tables/rung_readings, 951)")
    out, tally = {}, {name: {"laws": set(), "starts": 0} for name in READINGS}
    for law in sorted(set(laws)):
        mine = (((new.get("laws") or {}).get(law) or {}).get("conditions") or {}).get("numbers") or {}
        theirs = (((was.get("laws") or {}).get(law) or {}).get("conditions") or {}).get("numbers") or {}
        campaigns = sorted({campaign for (held, campaign) in tables["rungs"] if held == law}, key=_campaign_order)
        entry = {"new_number_of": [c for c in campaigns if rung_gives(mine, tables["rungs"][(law, c)])],
                 "old_number_read_here_in": [c for c in campaigns if rung_gives(theirs, tables["rungs"][(law, c)])],
                 "starts": {}}
        for start, held in sorted(theirs.items()):
            if mine.get(start) == held:
                continue
            if entry["old_number_read_here_in"]:
                said = {"reading": READ_HERE, "campaigns": entry["old_number_read_here_in"]}
            else:
                subsets = {campaign: seeds_give(start, held, seeds)
                           for (other, campaign, chain), seeds in tables["seeds"].items()
                           if other == law and chain == start}
                subsets = {campaign: found for campaign, found in subsets.items() if found}
                fewer = {campaign: [seeds for seeds in found if len(seeds) < len(
                    tables["seeds"][(law, campaign, start)])] for campaign, found in subsets.items()}
                fewer = {campaign: found for campaign, found in fewer.items() if found}
                said = ({"reading": ON_FEWER_SEEDS, "seeds": fewer} if fewer
                        else {"reading": NOT_RUN_HERE})
            entry["starts"][start] = said
            tally[said["reading"]]["laws"].add(law)
            tally[said["reading"]]["starts"] += 1
        readings = sorted({said["reading"] for said in entry["starts"].values()}, key=READINGS.index)
        entry["reading"] = readings[0] if len(readings) == 1 else readings
        out[law] = entry
    return {"laws": out, "readings": {name: {"laws": len(held["laws"]), "starts": held["starts"]}
                                      for name, held in tally.items() if held["starts"]},
            "laws_by_reading": {name: sorted(held["laws"]) for name, held in tally.items() if held["laws"]}}


def _campaign_order(campaign: str):
    return (int(campaign) if str(campaign).isdigit() else 10 ** 9, str(campaign))


def sweeps_at(part: dict, study: str | None, n: int = AT_N) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = collections.defaultdict(lambda: {"here": 0, "record": 0})
    for row in runs_of(part):
        if int(row["n"]) != int(n):
            continue
        side = "here" if study is not None and str(row.get("study")) == str(study) else "record"
        held = out[str(row["law"])]
        held[side] = max(held[side], int(row.get("sweeps_multiplier") or 0))
    return dict(out)


def words(new: dict, record: dict, *, read_here: set[str] | None = None, new_study: str | None = None) -> dict:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import schemes as S
    letters = record["letters"]
    sweeps = sweeps_at(new, new_study) if new_study is not None else {}
    compared, carried, apart = 0, 0, []
    tally: collections.Counter = collections.Counter()
    for law, held in sorted((record.get("laws") or {}).items()):
        if read_here is not None and law not in read_here:
            carried += 1
            continue
        found = ((new.get("laws") or {}).get(law) or {}).get("conditions") or {}
        if int(found.get("n") or 0) != int(held.get("n") or 0) or len(found.get("starts") or {}) != len(C.ORDER):
            continue
        compared += 1
        at = "".join(letters.get(str((found["starts"].get(name) or {}).get("state")), "?") for name in C.ORDER)
        above = found.get("above") or {}
        up = ("".join(letters.get(str((above.get("states") or {}).get(name)), "?") for name in C.ORDER)
              if above.get("read") else None)
        theirs_up = held.get("above")
        name = S.class_name(S.class_of("916", found))
        both_above, alike_sizes = up is not None and theirs_up is not None, (up is None) == (theirs_up is None)
        what = [label for label, asked, mine, theirs in (
            ("words", True, at, held.get("words")), ("above", both_above, up, theirs_up),
            ("class_916", alike_sizes, name, held.get("class_916"))) if asked and mine != theirs]
        tally.update({"words_same": at == held.get("words"), "above_compared": both_above,
                      "above_same": both_above and up == theirs_up, "classes_compared": alike_sizes,
                      "classes_916_same": alike_sizes and name == held.get("class_916"),
                      "above_here_alone": up is not None and theirs_up is None,
                      "above_in_the_record_alone": up is None and theirs_up is not None})
        if what:
            lengths = sweeps.get(law)
            shorter = bool(lengths) and lengths["here"] < lengths["record"]
            tally["apart_on_shorter_chains"] += shorter
            apart.append({"law": law, "what": what, "here": {"words": at, "above": up, "class_916": name},
                          "record": {k: held.get(k) for k in ("words", "above", "class_916")},
                          **({"sweeps_at_4096": lengths, "on_shorter_chains": shorter} if lengths else {})})
    shorter_than_the_record = sum(1 for law, lengths in sweeps.items() if law in (record.get("laws") or {})
                                  and lengths["here"] and lengths["here"] < lengths["record"])
    return {"compared": compared, "same": compared - len(apart), **{key: int(tally[key]) for key in (
        "words_same", "above_compared", "above_same", "classes_compared", "classes_916_same", "above_here_alone",
        "above_in_the_record_alone", "apart_on_shorter_chains")},
            "read_here_on_shorter_chains": shorter_than_the_record, "of": len(record.get("laws") or {}),
            "carried_from_older_builds": carried, "apart": apart[:40], "apart_count": len(apart)}


def _facts(row: dict) -> dict:
    facts = row.get("facts_json")
    try:
        found = json.loads(facts) if isinstance(facts, str) else facts
    except ValueError:
        found = None
    return found if isinstance(found, dict) else {}


def past_its_budget(facts: dict) -> bool:
    return any(float(use.get("budget_fraction") or 0.0) > 1.0 for use in facts.get("budget_use") or []
               if isinstance(use, dict))


def decisions(new_root: Path, was_root: Path) -> dict:
    from graph_scale_dynamics.decisions.replay import replay
    replayed: dict[tuple, list] = collections.defaultdict(list)
    recorded_was: dict[tuple, list] = collections.defaultdict(list)
    priced: set[tuple] = set()
    unreplayed = 0
    was_rows = sorted(_rows(Path(was_root) / TABLE), key=_order)
    for row in was_rows:
        key = (str(row.get("campaign_id")), str(row.get("candidate_id")), int(row.get("at_n") or 0))
        held = {name: row.get(name) for name in DECIDED}
        recorded_was[key].append(held)
        if past_its_budget(_facts(row)):
            priced.add(key)
        inputs = row.get("inputs_json")
        if not inputs:
            unreplayed += 1
            replayed[key].append(dict(held, recorded=True))
            continue
        again = replay(json.loads(inputs) if isinstance(inputs, str) else inputs)
        replayed[key].append({name: getattr(again, name) for name in DECIDED})
    mine: dict[tuple, list] = collections.defaultdict(list)
    new_rows = sorted(_rows(Path(new_root) / TABLE), key=_order)
    for row in new_rows:
        mine[(str(row.get("campaign_id")), str(row.get("candidate_id")), int(row.get("at_n") or 0))].append(
            {name: row.get(name) for name in DECIDED})
    compared, apart, allowed, deciding = 0, [], [], []
    for key in sorted(set(mine) & set(replayed)):
        compared += 1
        theirs = [{name: one.get(name) for name in DECIDED} for one in replayed[key]]
        if mine[key] != theirs:
            entry = {"campaign_id": key[0], "law": key[1], "at_n": key[2], "here": mine[key], "was": replayed[key]}
            if still_deciding(mine[key], theirs):
                deciding.append(entry)
            else:
                (allowed if key in priced else apart).append(entry)
    moved = sum(1 for key, held in recorded_was.items()
                if held != [{name: one.get(name) for name in DECIDED} for one in replayed[key]])
    return {"compared": compared, "same": compared - len(apart) - len(allowed) - len(deciding),
            "was_replayed": sum(1 for held in replayed.values() for one in held if not one.get("recorded")),
            "was_without_inputs": unreplayed, "was_otherwise_on_these_rules": moved,
            "under_942s_price": allowed[:40], "under_942s_price_count": len(allowed),
            "still_deciding": deciding[:40], "still_deciding_count": len(deciding),
            "apart": apart[:40], "apart_count": len(apart)}


def still_deciding(mine: list[dict], theirs: list[dict]) -> bool:
    return (0 < len(mine) < len(theirs) and mine == theirs[:len(mine)]
            and str(mine[-1].get("action")) == "run_next")


def focus_zones(root: Path | None) -> list[dict]:
    path = Path(root) / "focus.json" if root is not None else None
    if path is None or not path.is_file():
        return []
    held = json.loads(path.read_text(encoding="utf-8"))
    return [dict(zone, terms=sorted(zone.get("core") or [])) for zone in held.get("zones") or []
            if isinstance(zone, dict) and zone.get("stage") == "mapped"]


def _class_name(zone: dict) -> str:
    return str((zone.get("class") or {}).get("name") or "")


def _terms(zone: dict) -> frozenset:
    return frozenset(zone.get("core") or zone.get("terms") or [])


def _held_terms(zone: dict) -> frozenset:
    return frozenset(zone.get("terms") or []) | _terms(zone)


def focus_tries(root: Path | None) -> dict[str, dict]:
    from graph_scale_dynamics.operations import seed_edges as E
    path = Path(root) / "focus.json" if root is not None else None
    if path is None or not path.is_file():
        return {}
    held = json.loads(path.read_text(encoding="utf-8"))
    return {str(E.key_of(zone)): {"label": zone.get("label"), "stage": zone.get("stage"), "why": zone.get("why")}
            for zone in held.get("zones") or [] if isinstance(zone, dict) and E.key_of(zone)}


def _said(zone: dict) -> dict:
    from graph_scale_dynamics.operations import seed_edges as E
    return {"class": _class_name(zone), "terms": sorted(_terms(zone)), "centre": E.key_of(zone),
            "label": zone.get("label")}


def mapped(new_zones: list[dict], *pools: list[dict], tried: dict[str, dict] | None = None) -> dict:
    from graph_scale_dynamics.operations import seed_edges as E
    pairs, apart, alone, second = [], [], [], []
    by_pool = [0] * len(pools)
    taken: set = set()
    pending = []
    for zone in new_zones:
        key = E.key_of(zone)
        hit = next(((index, other) for index, pool in enumerate(pools) for other in pool
                    if key and E.key_of(other) == key and _class_name(other) == _class_name(zone)), None)
        if hit is None or key in taken:
            pending.append(zone)
            continue
        taken.add(key)
        by_pool[hit[0]] += 1
        pairs.append((hit[1], zone))
    for zone in pending:
        same_kind = [(index, other) for index, pool in enumerate(pools) for other in pool
                     if E.key_of(other) and _class_name(other) == _class_name(zone) and _terms(other) == _terms(zone)]
        free = [(index, other) for index, other in same_kind if E.key_of(other) not in taken]
        if same_kind and not free:
            second.append(dict(_said(zone), was=sorted({str(E.key_of(other)) for _index, other in same_kind}),
                               tried_here=(tried or {}).get(str(E.key_of(zone)))))
            continue
        if not free:
            alone.append(_said(zone))
            continue
        index, match = free[0]
        taken.add(E.key_of(match))
        by_pool[index] += 1
        pairs.append((match, zone))
        apart.append({"class": _class_name(zone), "terms": sorted(_terms(zone)), "here": E.key_of(zone),
                      "was": E.key_of(match)})
    counts: collections.Counter = collections.Counter()
    far = []
    for was, zone in pairs:
        if E.key_of(was) != E.key_of(zone):
            continue
        edges = E.compare([was], [zone], n=4096)
        counts.update(edges["counts"])
        far += [dict(line, zone=zone.get("label") or E.key_of(zone)) for entry in edges["zones"]
                for line in entry["edges"] if line["verdict"] not in (E.LAW, E.UNREAD)]
    return {"compared": len(pairs) + len(second), "centres_same": len(pairs) - len(apart),
            "centres_apart": apart[:40], "second_zones": second[:40], "second_zones_count": len(second),
            "mapped_here_alone": alone[:40], "mapped_here_alone_count": len(alone), "matched_by_pool": by_pool,
            "edges": {name: int(counts[name]) for name in (E.LAW, E.SEEDS, E.GONE, E.NEW, E.UNREAD)},
            "edges_further": far[:40], "edges_further_count": len(far)}


def zones_read(new_bundle: Path, new: dict, was: dict | None, was_bundle: Path | None) -> dict:
    here = focus_zones(new_bundle)
    in_dex = list((was or {}).get("zones") or [])
    in_bundle = focus_zones(was_bundle)
    if here and (in_dex or in_bundle):
        against = ", else ".join(name for name, held in (("the zone the old bundle's focus mapped", in_bundle),
                                                         ("the old dex's zone", in_dex)) if held)
        return dict(mapped(here, in_bundle, in_dex, tried=focus_tries(was_bundle)),
                    pools=["the old bundle's focus", "the old dex"],
                    read_from=f"the zones the new bundle's focus mapped, each against {against} of its centre, "
                              "else of its class and very term set")
    if was is not None:
        return dict(zones(new, was), read_from="every zone both dexes hold")
    return not_read("185's zones are in dex 185 or 185's bundle: give --was-dex or --was")


def zones(new: dict, was: dict) -> dict:
    from graph_scale_dynamics.operations import seed_edges as E
    def keyed(part):
        return {(str((zone.get("class") or {}).get("name")), tuple(zone.get("terms") or [])): zone
                for zone in part.get("zones") or [] if (zone.get("class") or {}).get("name")}
    mine, theirs = keyed(new), keyed(was)
    both = sorted(set(mine) & set(theirs))
    centres = [key for key in both if E.key_of(mine[key]) != E.key_of(theirs[key])]
    edges = E.compare([theirs[key] for key in both], [mine[key] for key in both], n=4096)
    far = [dict(line, zone=zone["zone"]) for zone in edges["zones"] for line in zone["edges"]
           if line["verdict"] not in (E.LAW, E.UNREAD)]
    return {"compared": len(both), "centres_same": len(both) - len(centres),
            "centres_apart": [{"class": key[0], "terms": list(key[1])} for key in centres][:40],
            "edges": edges["counts"], "edges_further": far[:40], "edges_further_count": len(far)}


def not_read(why: str) -> dict:
    return {"read": False, "why": why, "compared": 0, "apart_count": 0}


def compared(new_bundle: Path, new_dex, was_bundle: Path | None, was_dex, tree, record: dict, *,
             new_study: str | None = "186", was_study: str | None = None, digits: int | None = DIGITS) -> dict:
    new = part_of(new_dex, tree)
    was = part_of(was_dex, tree) if was_dex is not None else None
    against, besides = (was, None) if was is not None else (new, new_study)
    held = (numbers(new, was, was_study=was_study, new_study=new_study, own_study=study_of_dex(was))
            if was is not None else not_read("each start's numbers at 4,096 are dex 185's own: give --was-dex"))
    if was is not None:
        apart = {law for laws in (held.get("laws_by_cause") or {}).values() for law in laws}
        held["readings"] = provenance(new, was, apart, tables_of(new_bundle, apart))
    return {"contract": CONTRACT,
            "new": {"dex": new.get("name"), "bundle": Path(new_bundle).name, "study": new_study},
            "was": {"dex": (was or {}).get("name"), "bundle": Path(was_bundle).name if was_bundle else None,
                    "study": was_study, "in_the_new_dex": was is None}, "digits": digits,
            "P1": chains(new, against, new_study=new_study, was_study=was_study, besides=besides),
            "P2": {"numbers": held,
                   "rungs": rungs(new, against, new_study=new_study, was_study=was_study, besides=besides,
                                  digits=digits)},
            "P3": with_readings(words(new, record, read_here=read_by(against, was_study, AT_N), new_study=new_study),
                                held.get("readings") if isinstance(held, dict) else None),
            "P4": (decisions(new_bundle, was_bundle) if was_bundle is not None
                   else not_read("185's decisions are in 185's bundle: give --was")),
            "P5": zones_read(new_bundle, new, was, was_bundle)}


def with_readings(found: dict, readings: dict | None) -> dict:
    laws = (readings or {}).get("laws") or {}
    by: dict[str, list[str]] = collections.defaultdict(list)
    for entry in found.get("apart") or []:
        said = (laws.get(entry["law"]) or {}).get("reading")
        by[said if isinstance(said, str) else "not among the starts apart" if said is None else "several"].append(
            entry["law"])
    return dict(found, apart_by_reading=dict(by)) if laws else found


def judged(found: dict) -> dict:
    def read(part: dict) -> bool:
        return part.get("read", True) is not False

    p2 = found["P2"]
    holds = {"P1": found["P1"]["compared"] > 0 and not found["P1"]["apart_count"],
             "P2": (p2["numbers"]["compared"] + p2["rungs"]["compared"]) > 0
                   and not p2["numbers"]["apart_count"] and not p2["rungs"]["apart_count"],
             "P3": found["P3"]["compared"] > 0 and not found["P3"]["apart_count"],
             "P4": (found["P4"]["compared"] > 0 and not found["P4"]["apart_count"]) if read(found["P4"])
                   else None,
             "P5": (found["P5"]["compared"] > 0 and found["P5"]["centres_same"] == found["P5"]["compared"]
                    and not found["P5"]["edges_further_count"]) if read(found["P5"]) else None}
    return dict(found, holds=holds, passes=all(value is True for value in holds.values()),
                failing=[k for k, v in holds.items() if v is False],
                not_read=[k for k, v in holds.items() if v is None])
