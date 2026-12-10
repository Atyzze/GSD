from __future__ import annotations

CONTRACT = "gsd-heal-reading-1"
VERIFIED, HEALED, DIFFERS, REFUSED, UNREAD = "verified", "healed", "differs", "refused", "unread"
VERDICTS = (VERIFIED, HEALED, DIFFERS, REFUSED, UNREAD)
COUNTERS = ("accepted_moves", "final_edges", "peak_edges", "max_degree", "work_units")
WORDS = {
    VERIFIED: "the seed here certified, every chain the record holds of it here at the record's own length with the "
              "record's counters: the record's reading stands, now with a verdict",
    HEALED: "the seed here certified at another length than the record's: the reading here replaces the record's",
    DIFFERS: "the seed here certified at the record's own length with a counter apart: neither is taken until read again",
    REFUSED: "the seed here not certified, nor its longer chain: the record's reading is not taken, nothing replaces it",
    UNREAD: "not run here yet, or not from any start the record ran"}


def law_verdict(seeds: dict[str, int]) -> str:
    from graph_scale_dynamics.operations import zone_choice as Z
    counted = {name: int((seeds or {}).get(name) or 0) for name in VERDICTS}
    if counted[DIFFERS]:
        return Z.DENIED
    read = counted[VERIFIED] + counted[HEALED]
    return Z.CONFIRMED if read and read == sum(counted.values()) else Z.UNMATCHED


def seed_key(row: dict) -> tuple:
    return (str(row.get("law")), int(row.get("n") or 0), row.get("seed"), row.get("replicate"))


def _seeds(rows) -> dict[tuple, dict[str, list[dict]]]:
    out: dict[tuple, dict[str, list[dict]]] = {}
    for row in rows or []:
        if not row.get("ran") or not row.get("n"):
            continue
        out.setdefault(seed_key(row), {}).setdefault(str(row.get("chain")), []).append(row)
    for chains in out.values():
        for runs in chains.values():
            runs.sort(key=lambda row: int(row.get("moves") or 0))
    return out


def _runs(value) -> list[dict]:
    return sorted(value, key=lambda row: int(row.get("moves") or 0)) if isinstance(value, list) else [value]


def certified(chains: dict[str, dict]) -> bool | None:
    verdicts = {row.get("certified") for row in chains.values()}
    if True in verdicts and not ({False} & verdicts) and not any(row.get("refused") for row in chains.values()):
        return True
    if False in verdicts or any(row.get("refused") for row in chains.values()):
        return False
    return None


def _apart(theirs: dict, runs: list[dict], chain: str) -> list[dict]:
    same = next((row for row in runs if row.get("moves") == theirs.get("moves")), None)
    if same is None:
        return []
    return [{"chain": chain, "what": key, "record": theirs.get(key), "here": same.get(key)}
            for key in COUNTERS if theirs.get(key) is not None and same.get(key) != theirs.get(key)]


def judged(record: dict, here: dict | None) -> dict:
    if not here:
        return {"verdict": UNREAD, "why": "not run here yet"}
    record = {chain: _runs(value) for chain, value in record.items()}
    here = {chain: _runs(value) for chain, value in here.items()}
    shared = sorted(set(record) & set(here))
    if not shared:
        return {"verdict": UNREAD, "why": f"no start the record ran is run here (the record's: {', '.join(sorted(record))})"}
    apart = [one for chain in shared for one in _apart(record[chain][-1], here[chain], chain)]
    final = {chain: runs[-1] for chain, runs in here.items()}
    verdict = certified(final)
    if verdict is not True:
        refused = sorted({str(row.get("refused")) for row in final.values() if row.get("refused")})
        found = {"verdict": REFUSED, "why": ", ".join(refused) or "no verdict"}
        return dict(found, apart=apart[:8]) if apart else found
    if apart:
        return {"verdict": DIFFERS, "apart": apart[:8], "chains": len(shared)}
    longer = [{"chain": chain, "record": record[chain][-1].get("moves"), "here": final[chain].get("moves")}
              for chain in shared if final[chain].get("moves") != record[chain][-1].get("moves")]
    if longer:
        first = {chain: runs[0] for chain, runs in here.items()}
        at_first = certified(first) is True
        return {"verdict": HEALED, "lengths": longer[:8], "chains": len(shared),
                "longer_here": sum(1 for one in longer if int(one["here"] or 0) > int(one["record"] or 0)),
                "certified_at_first": at_first,
                "first_longer": at_first and any(int(first[chain].get("moves") or 0)
                                                 > int(record[chain][-1].get("moves") or 0) for chain in shared)}
    return {"verdict": VERIFIED, "chains": len(shared)}


def _cost(chains: dict[str, list[dict]] | None) -> tuple[float, int, int]:
    rows = [row for runs in (chains or {}).values() for row in runs]
    return (sum(float(row.get("seconds") or 0.0) for row in rows), sum(int(row.get("work_units") or 0) for row in rows),
            sum(int(row.get("moves") or 0) for row in rows))


def made_here(record_part: dict, healed_part: dict, key: str = "chains") -> list[dict]:
    rows = list(healed_part.get(key) or [])
    study = healed_part.get("study")
    if study is not None and str(study) != str(record_part.get("study")):
        return [row for row in rows if str(row.get("study")) == str(study)]
    if key == "chains":
        recorded = {row.get("run") for row in record_part.get(key) or [] if row.get("run")}
        return [row for row in rows if not row.get("run") or row.get("run") not in recorded]
    sources = {str(row.get("source")) for row in record_part.get(key) or []}
    return [row for row in rows if str(row.get("source")) not in sources]


def run_here(record_part: dict, healed_part: dict) -> list[dict]:
    return made_here(record_part, healed_part, "chains")


def part_here(record_part: dict, healed_part: dict) -> dict:
    return dict(healed_part, chains=made_here(record_part, healed_part, "chains"),
                rungs=made_here(record_part, healed_part, "rungs"))


def reading(record_part: dict, healed_part: dict) -> dict:
    from graph_scale_dynamics.operations import zone_choice as Z
    record, here = _seeds(record_part.get("chains")), _seeds(run_here(record_part, healed_part))
    dynamics = {str(law): Z.dynamics_of(entry.get("spec")) for law, entry in (record_part.get("laws") or {}).items()}
    sizes: dict[int, dict] = {}
    laws: dict[str, dict] = {}
    spent_by: dict[int, dict] = {}
    differs, apart_refused, longer_zero = [], 0, 0
    for key, chains in sorted(record.items(), key=lambda item: (item[0][1], item[0][0], str(item[0][2]))):
        law, n = key[0], key[1]
        found = judged(chains, here.get(key))
        verdict = found["verdict"]
        held = sizes.setdefault(n, {name: 0 for name in VERDICTS})
        held[verdict] += 1
        laws.setdefault(law, {name: 0 for name in VERDICTS})[verdict] += 1
        spent = spent_by.setdefault(n, {"record": 0.0, "here": 0.0, "read": 0, "unread_record": 0.0, "record_read": 0.0,
                                        "record_work": 0, "here_work": 0, "record_moves": 0, "here_moves": 0})
        seconds, work, moves = _cost(chains)
        spent["record"] += seconds
        if verdict == UNREAD:
            spent["unread_record"] += seconds
        else:
            mine = _cost(here.get(key))
            spent["read"] += 1
            spent["record_read"] += seconds
            spent["here"] += mine[0]
            spent["record_work"] += work
            spent["here_work"] += mine[1]
            spent["record_moves"] += moves
            spent["here_moves"] += mine[2]
        if verdict == DIFFERS:
            differs.append({"law": law, "n": n, "seed": key[2], "apart": found["apart"]})
        if verdict == REFUSED and found.get("apart"):
            apart_refused += 1
            differs.append({"law": law, "n": n, "seed": key[2], "apart": found["apart"], "refused": True})
        if verdict == HEALED and dynamics.get(law) == "zero temperature" and found.get("first_longer"):
            longer_zero += 1
    return {"contract": CONTRACT, "words": WORDS, "seeds": sum(sum(row.values()) for row in sizes.values()),
            "by_size": {str(n): row for n, row in sorted(sizes.items())},
            "laws": {law: row for law, row in sorted(laws.items())},
            "law_verdicts": {law: law_verdict(row) for law, row in sorted(laws.items())}, "differs": differs[:50],
            "differs_count": sum(row[DIFFERS] for row in sizes.values()), "apart_refused": apart_refused,
            "zero_temperature_longer_here": longer_zero,
            "seconds": {str(n): {k: (round(v, 1) if isinstance(v, float) else v) for k, v in row.items()}
                        for n, row in sorted(spent_by.items())}}


def words_at(found: dict | None, n: int) -> tuple | None:
    from graph_scale_dynamics.observability import conditions as C
    starts = (found or {}).get("starts") or {}
    if int((found or {}).get("n") or 0) != int(n) or len(starts) != len(C.ORDER):
        return None
    return tuple(str((starts.get(name) or {}).get("state") or "unread") for name in C.ORDER)


def settled_at_both(found: dict | None) -> tuple | None:
    from graph_scale_dynamics.classes import reader as R
    return R.settled_words(found) if (found or {}).get("above") else None


def class_changes(record: dict[str, dict], here: dict[str, dict], *, at_n: int = 4096) -> dict:
    from graph_scale_dynamics.observability import conditions as C
    compared, changed, settled, settled_changed = 0, [], 0, 0
    for law in sorted(here):
        mine, theirs = words_at(here[law], at_n), words_at(record.get(law), at_n)
        if mine is None or theirs is None:
            continue
        compared += 1
        if mine != theirs:
            changed.append({"law": law, "starts": [name for name, a, b in zip(C.ORDER, theirs, mine, strict=True)
                                                   if a != b],
                            "record": dict(zip(C.ORDER, theirs, strict=True)),
                            "here": dict(zip(C.ORDER, mine, strict=True))})
        both = settled_at_both(here[law]), settled_at_both(record.get(law))
        if both[0] is not None and both[1] is not None:
            settled += 1
            settled_changed += both[0] != both[1]
    return {"at_n": int(at_n), "read_here": sum(1 for law in here if words_at(here[law], at_n) is not None),
            "compared": compared, "changed": len(changed), "laws": changed[:50],
            "settled_compared": settled, "settled_changed": settled_changed,
            "said": (f"each law's eight words at N={int(at_n):,}, read here and in the record on the same basis (the "
                     "criterion's class); the words settled at 4,096 and 16,384 compared only where both read 16,384")}


APPLIED = "gsd-heal-applied-1"
APPLIED_RULE = ("the record's rows kept beside the rows made here, each with its seed's verdict, never taken as a "
                "reading (unverified prior); a law every seed of which is verified or healed takes its readings here; "
                "a law with a seed that differs takes none, here or in the record, until it is read again; a law with "
                "a seed refused or unread takes what is read here, where its own seeds are certified")


def applied(record_part: dict, healed_part: dict) -> dict:
    from graph_scale_dynamics.operations import prior
    from graph_scale_dynamics.operations import zone_choice as Z
    mine = part_here(record_part, healed_part)
    record, here = _seeds(record_part.get("chains")), _seeds(mine.get("chains"))
    verdicts = {key: judged(chains, here.get(key))["verdict"] for key, chains in record.items()}
    counted: dict[str, dict[str, int]] = {}
    sizes: dict[int, dict[str, int]] = {}
    for key, verdict in verdicts.items():
        counted.setdefault(str(key[0]), {name: 0 for name in VERDICTS})[verdict] += 1
        sizes.setdefault(int(key[1]), {name: 0 for name in VERDICTS})[verdict] += 1
    said = {law: law_verdict(row) for law, row in sorted(counted.items())}
    denied = {law for law, verdict in said.items() if verdict == Z.DENIED}
    laws = {str(law): prior.stripped(entry) for law, entry in (record_part.get("laws") or {}).items()}
    for law, entry in (mine.get("laws") or {}).items():
        laws[str(law)] = prior.stripped(entry) if str(law) in denied else entry
    chains = []
    for row in mine.get("chains") or []:
        verdict = verdicts.get(seed_key(row))
        chains.append(dict(row, heal=verdict, taken=str(row.get("law")) not in denied
                           and verdict in (VERIFIED, HEALED, None)))
    chains += [dict(row, heal=verdicts.get(seed_key(row)), taken=False) for row in record_part.get("chains") or []]
    log = {"contract": APPLIED, "rule": APPLIED_RULE, "words": WORDS, "record": record_part.get("name"),
           "record_study": record_part.get("study"), "folder": healed_part.get("name"),
           "folder_study": healed_part.get("study"), "seeds": len(verdicts),
           "by_size": {str(n): row for n, row in sorted(sizes.items())},
           "laws": {law: dict(counted[law], verdict=said[law]) for law in sorted(counted)},
           "law_verdicts": {name: sum(1 for verdict in said.values() if verdict == name)
                            for name in (Z.CONFIRMED, Z.DENIED, Z.UNMATCHED)},
           "denied": sorted(denied)}
    return dict(mine, laws=laws, chains=chains,
                rungs=[row for row in mine.get("rungs") or [] if str(row.get("law")) not in denied], heals=log)


STOPPED_BELOW, ABOVE_LEVEL, BEYOND_SEEDS, NOT_RUN, TO_COME = (
    "above the size its law stopped at here", "above the size the read-in reads to", "beyond the seeds a read-in takes",
    "its law not run here", "to come")
UNREAD_WHY = (STOPPED_BELOW, ABOVE_LEVEL, BEYOND_SEEDS, NOT_RUN, TO_COME)
UNREAD_WORDS = {
    STOPPED_BELOW: "its law was refused or ended here below this size, so this size is not run for it: the record's "
                   "reading stays unverified prior",
    ABOVE_LEVEL: "above the size the folder reads a dex again to: stays unverified prior unless the read-in goes deeper",
    BEYOND_SEEDS: "a seed of the record past those the read-in runs at its size: stays unverified prior",
    NOT_RUN: "its law never ran here (it cannot run here, or was let go)",
    TO_COME: "its law still climbs here: read once it reaches this size"}


def unread_why(record_part: dict, healed_part: dict, *, level: int | None, seeds: int | None,
               ended: set[str] | None) -> dict:
    record, here = _seeds(record_part.get("chains")), _seeds(run_here(record_part, healed_part))
    sizes_here: dict[str, set[int]] = {}
    for law, n, _seed, _replicate in here:
        sizes_here.setdefault(str(law), set()).add(int(n))
    taken: dict[tuple, list] = {}
    for law, n, seed, _replicate in record:
        taken.setdefault((str(law), int(n)), []).append(seed)
    lowest = {key: set(sorted(found, key=lambda value: (str(type(value)), value))[:int(seeds)])
              for key, found in taken.items()} if seeds else {}
    by_size: dict[str, dict[str, int]] = {}
    for key, chains in record.items():
        if judged(chains, here.get(key))["verdict"] != UNREAD:
            continue
        law, n, seed = str(key[0]), int(key[1]), key[2]
        ran = sizes_here.get(law) or set()
        if level and n > int(level):
            why = ABOVE_LEVEL
        elif seeds and seed not in lowest.get((law, n), set()):
            why = BEYOND_SEEDS
        elif not ran:
            why = NOT_RUN
        elif n > max(ran) and law in (ended or set()):
            why = STOPPED_BELOW
        else:
            why = TO_COME
        row = by_size.setdefault(str(n), {name: 0 for name in UNREAD_WHY})
        row[why] += 1
    return {"by_size": dict(sorted(by_size.items(), key=lambda item: int(item[0]))),
            "reasons": {name: sum(row[name] for row in by_size.values()) for name in UNREAD_WHY},
            "level": None if level is None else int(level), "seeds": None if seeds is None else int(seeds),
            "words": UNREAD_WORDS}


WRITE_RULE = ("at each write of the folder's dex, a record read in as unverified prior is read again seed by seed "
              "against the runs made here, as tools/dex.py heal reads it; a law with a seed that differs is held "
              "back, here and in the record, until it is read again; the record's rows stay apart, never taken")


def at_write(record_part: dict, own_part: dict, *, level: int | None = None, seeds: int | None = None,
             ended: set[str] | None = None) -> dict:
    from graph_scale_dynamics.operations import zone_choice as Z
    found = reading(record_part, own_part)
    said = found["law_verdicts"]
    unread = (unread_why(record_part, own_part, level=level, seeds=seeds, ended=ended)
              if level is not None or seeds is not None or ended is not None else None)
    return {**({"unread": unread} if unread is not None else {}), "contract": APPLIED, "rule": WRITE_RULE, "words": WORDS, "record": record_part.get("name"),
            "record_study": record_part.get("study"), "folder": own_part.get("name"),
            "folder_study": own_part.get("study"), "seeds": found["seeds"], "by_size": found["by_size"],
            "law_verdicts": {name: sum(1 for verdict in said.values() if verdict == name)
                             for name in (Z.CONFIRMED, Z.DENIED, Z.UNMATCHED)},
            "denied": sorted(law for law, verdict in said.items() if verdict == Z.DENIED),
            "differs_count": found["differs_count"], "apart_refused": found["apart_refused"],
            "zero_temperature_longer_here": found["zero_temperature_longer_here"]}


def write_words(log: dict) -> str:
    tally = {name: sum(int(row.get(name) or 0) for row in (log.get("by_size") or {}).values()) for name in VERDICTS}
    held = len(log.get("denied") or [])
    return (f"{log.get('record')} healed at this write: {int(log.get('seeds') or 0):,} seeds of the record, "
            + ", ".join(f"{tally[name]:,} {name}" for name in VERDICTS)
            + (f"; {held:,} law{'' if held == 1 else 's'} with a seed that differs held back until read again"
               if held else ""))


def price(found: dict, *, workers: int) -> dict:
    out, total = {}, 0.0
    for n, row in found["seconds"].items():
        record_work = row.get("record_work") or row.get("record_moves")
        here_work = row.get("here_work") if row.get("record_work") else row.get("here_moves")
        ratio = (here_work / record_work) if row["read"] and record_work else None
        left = row["unread_record"] * (ratio if ratio else 1.0)
        out[n] = {"record_hours": round(row["record"] / 3600, 2), "ratio_here": None if ratio is None else round(ratio, 3),
                  "seconds_here_to_record": (round(row["here"] / row["record_read"], 3)
                                             if row.get("record_read") else None),
                  "left_core_hours": round(left / 3600, 2)}
        total += left
    return {"workers": int(workers), "by_size": out, "left_core_hours": round(total / 3600, 1),
            "left_wall_hours": round(total / 3600 / max(1, int(workers)), 1),
            "said": ("each size's unread seeds priced at the record's own seconds, made on the host that ran it, scaled "
                     "by the work the seeds read here took against the record's work of them (every run of a seed "
                     "counted, a run continued past its first length too), where any was read at that size, else as "
                     "recorded; the chains' seconds alone, the analysis beside them not counted")}


__all__ = ["ABOVE_LEVEL", "APPLIED", "APPLIED_RULE", "BEYOND_SEEDS", "CONTRACT", "COUNTERS", "DIFFERS", "HEALED",
           "NOT_RUN", "REFUSED", "STOPPED_BELOW", "TO_COME", "UNREAD", "UNREAD_WHY", "UNREAD_WORDS", "VERDICTS",
           "VERIFIED", "WORDS", "WRITE_RULE", "applied", "at_write", "certified", "class_changes", "judged", "made_here",
           "part_here", "price", "reading", "run_here", "seed_key", "settled_at_both", "unread_why", "words_at",
           "write_words"]
