from __future__ import annotations

import collections
import gzip
import hashlib
import json
from pathlib import Path

CONTRACT = "gsd-early-gate-1"
FIRST = 256
EARLY = 1024
LATE = 4096
GATE = "early_word"
KEYS = ("1024", "256 and 1024", "256 and 1024 in its term set")
SETTINGS = ((20, 0.97), (50, 0.98), (50, 1.0))
CHOSEN = ("256 and 1024 in its term set", 50, 1.0)
DEFERRED = ("1024", 50, 0.98)
MODE = "measured"
SHOWN_MISSES = 8
DEX_CONTRACT = "gsd-dex-gates-1"
TWINS_KEY = "the twins at 1024"
DEX_KEYS = (TWINS_KEY,)
QUIET = ("empty", "dark")
SQUARES = "induced_square_count"
TRIANGULAR = "triangular"
KEPT_SIZES = (4096, 16384)
COUNTED = ("count", "none_grew", "kept_stays_kept")
DEX_RULE = ("a key the dex of 192 suggests, read as the early gate reads its own: the twins at 1024 takes the words of "
            "the chain from empty and the random start's at N=1,024 as the pattern and judges only those two words at "
            "4,096, so a law whose twins have settled would be held whatever its lattice starts do, a kept lattice "
            "included; a held law grew where either twin reads anything but empty or dark at 4,096; and beside it a "
            "rule on paper: a law whose energy penalises induced squares keeps the triangular lattice; measured only, "
            "holding nothing, and read apart from the early gate the dex writes")
RULE = ("a law's eight words at N=1,024 (and at 256, and its term set: which terms it has and whether it runs at zero "
        "temperature) are its pattern; once a pattern has been followed to N=4,096 by "
        "enough laws, all or nearly all of them reading the same there, the gate would hold a law that shows it at "
        "1,024 and not run it on; the one let-through rule lets a tenth of such laws on all the same, a hundredth once "
        "a hundred let on in a row read as told, a tenth again after one reads otherwise, so a pattern that turns is "
        "still caught; the gate is measured only: it holds nothing, it says what it would have held, the hours that would have "
        "spared, and which of those laws read otherwise at 4,096 (a miss), above all a word no law let on showed")


def let_through(law: str, share: float) -> bool:
    from graph_scale_dynamics.decisions import gates as G
    return G.die(str(law), GATE, EARLY) < float(share)


def share_of(clean: int) -> float:
    from graph_scale_dynamics.decisions import gates as G
    return G.CONFIRMED_SHARE if int(clean) >= G.CONFIRM_AFTER else G.TESTING_SHARE


def terms_of(spec: dict | None) -> tuple:
    spec = spec or {}
    return (tuple(sorted({str(term.get("op")) for term in spec.get("terms") or []}))
            + (bool((spec.get("dynamics") or {}).get("zero_temperature")),))


def squares_penalised(spec: dict | None) -> bool:
    return sum(float((term.get("coeff") or {}).get("c0") or 0.0) for term in (spec or {}).get("terms") or []
               if term.get("op") == SQUARES) > 0


def twins_of(words) -> tuple | None:
    from graph_scale_dynamics.domain.names import TWINS
    return None if words is None else tuple(words[:len(TWINS)])


def target_of(row: dict, key: str):
    return twins_of(row["late"]) if key == TWINS_KEY else row["late"]


def acts_on(key: str, told) -> bool:
    return key != TWINS_KEY or all(word in QUIET for word in told or ())


def pattern_of(row: dict, key: str):
    if key == TWINS_KEY:
        return twins_of(row["early"])
    if key == KEYS[0]:
        return row["early"]
    if key == KEYS[1]:
        return (row.get("first"), row["early"])
    return (row.get("terms"), row.get("first"), row["early"])


def replay(rows: list[dict], *, key: str = CHOSEN[0], hits: int = CHOSEN[1], agree: float = CHOSEN[2]) -> dict:
    tally: dict = collections.defaultdict(collections.Counter)
    clean: collections.Counter = collections.Counter()
    held = misses = 0
    held_seconds = seconds = 0.0
    missed, let_on, held_words = [], set(), set()
    for row in rows:
        seconds += float(row.get("seconds") or 0)
        pattern = pattern_of(row, key)
        counts = tally[pattern]
        seen = sum(counts.values())
        told = counts.most_common(1)[0] if counts else (None, 0)
        settled = seen >= hits and told[1] / seen >= agree and acts_on(key, told[0])
        if settled and not let_through(row["law"], share_of(clean[pattern])):
            held += 1
            held_seconds += float(row.get("seconds") or 0)
            held_words.add(target_of(row, key))
            if target_of(row, key) != told[0]:
                misses += 1
                missed.append({"law": row["law"], "told": list(told[0]), "read": list(target_of(row, key)),
                               "class": row.get("class")})
            continue
        let_on.add(target_of(row, key))
        if settled:
            clean[pattern] = clean[pattern] + 1 if target_of(row, key) == told[0] else 0
        counts[target_of(row, key)] += 1
    hidden = sorted(held_words - let_on)
    return {"key": key, "hits": int(hits), "agree": float(agree), "laws": len(rows), "patterns": len(tally),
            "held": held, "held_share": held / len(rows) if rows else 0.0,
            "held_seconds": round(held_seconds, 1), "seconds": round(seconds, 1),
            "spared": held_seconds / seconds if seconds else 0.0, "misses": misses,
            "missed_classes": len({m["class"] for m in missed if m.get("class") is not None}),
            "hidden_words": len(hidden), "missed": missed[:SHOWN_MISSES]}


DEFER_RULE = ("deferring, not holding: a law the gate would hold is queued last instead of never, so every law is read; "
              "the hours at 4,096 and above are taken as one queue in the study's own order, the laws the gate lets on "
              "read first in that order and the held ones after them in theirs; a law's reading comes when the hours "
              "before it and its own are spent; measured only, the fleet's order is not changed")
SHARES_SEEN = (0.25, 0.5, 0.75)


def gate_rows(rows: list[dict], *, key: str = CHOSEN[0], hits: int = CHOSEN[1],
              agree: float = CHOSEN[2]) -> tuple[set[int], set[int]]:
    tally: dict = collections.defaultdict(collections.Counter)
    clean: collections.Counter = collections.Counter()
    held: set[int] = set()
    let_on: set[int] = set()
    for place, row in enumerate(rows):
        pattern = pattern_of(row, key)
        counts = tally[pattern]
        seen = sum(counts.values())
        told = counts.most_common(1)[0] if counts else (None, 0)
        settled = seen >= hits and told[1] / seen >= agree and acts_on(key, told[0])
        if settled and not let_through(row["law"], share_of(clean[pattern])):
            held.add(place)
            continue
        if settled:
            let_on.add(place)
            clean[pattern] = clean[pattern] + 1 if target_of(row, key) == told[0] else 0
        counts[target_of(row, key)] += 1
    return held, let_on


def held_rows(rows: list[dict], *, key: str = CHOSEN[0], hits: int = CHOSEN[1], agree: float = CHOSEN[2]) -> set[int]:
    return gate_rows(rows, key=key, hits=hits, agree=agree)[0]


def deferred(rows: list[dict], *, key: str = CHOSEN[0], hits: int = CHOSEN[1], agree: float = CHOSEN[2]) -> dict:
    import statistics
    held = held_rows(rows, key=key, hits=hits, agree=agree)
    total = sum(float(row.get("seconds") or 0) for row in rows)
    spent, before = 0.0, {}
    for place, row in enumerate(rows):
        spent += float(row.get("seconds") or 0)
        before[place] = spent
    spent, after = 0.0, {}
    for place in [place for place in range(len(rows)) if place not in held] + sorted(held):
        spent += float(rows[place].get("seconds") or 0)
        after[place] = spent
    free = [place for place in range(len(rows)) if place not in held]
    sooner = [(before[place] - after[place]) / total for place in free] if total else []

    def read_by(share: float, when: dict) -> float:
        return sum(1 for place in free if when[place] <= share * total + 1e-9) / len(free) if free else 0.0

    return {"rule": DEFER_RULE, "key": key, "hits": int(hits), "agree": float(agree), "laws": len(rows),
            "held": len(held), "let_on": len(free), "every_law_read": len(after) == len(rows),
            "hours": round(total / 3600.0, 2),
            "sooner_median": round(statistics.median(sooner), 4) if sooner else 0.0,
            "sooner_mean": round(statistics.fmean(sooner), 4) if sooner else 0.0,
            "read_by": {f"{int(share * 100)}%": {"now": round(read_by(share, before), 4),
                                                 "deferred": round(read_by(share, after), 4)}
                        for share in SHARES_SEEN},
            "held_from": round(1.0 - sum(float(rows[place].get("seconds") or 0) for place in held) / total, 4)
            if total else 1.0}


def _words(found: dict | None) -> tuple | None:
    from graph_scale_dynamics.observability import conditions as C
    starts = (found or {}).get("starts") or {}
    if not all(name in starts for name in C.ORDER):
        return None
    return tuple(str(starts[name]["state"]) for name in C.ORDER)


def rows_of_dex(dex: dict, scheme: str | None = None) -> list[dict]:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import rung_starts
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import dex_groups
    specs = {str(entry["law"]): entry.get("spec") for entry in dex.get("laws") or []}
    numbers = (dex.get("classes") or {}).get("numbers") or {}
    when: dict[str, str] = {}
    seconds: collections.Counter = collections.Counter()
    for chain in dex.get("chains") or []:
        law, n = str(chain.get("law") or ""), int(chain.get("n") or 0)
        if n >= LATE:
            seconds[law] += float(chain.get("seconds") or 0)
        if n == LATE and chain.get("recorded_utc"):
            when[law] = max(when.get(law, ""), str(chain["recorded_utc"]))
    rows = []
    for law, by_n in dex_groups.readings_by_law(dex.get("rungs") or []).items():
        if not all(n in by_n for n in (FIRST, EARLY, LATE)):
            continue
        chains = {"rungs": [dict(rung_starts.sides_of_per_start(by_n[n]["per_start"]), n=int(n))
                            for n in sorted(by_n) if n <= LATE]}
        wanted = C.wanted_degree(specs.get(law))
        words = {n: _words(S.conditions(scheme, chains, n, wanted=wanted)) for n in (FIRST, EARLY, LATE)}
        if words[EARLY] is None or words[LATE] is None:
            continue
        number = numbers.get(law)
        rows.append({"law": law, "first": words[FIRST], "early": words[EARLY], "late": words[LATE],
                     "terms": terms_of(specs.get(law)),
                     "seconds": seconds[law], "when": when.get(law, ""),
                     "class": None if number is None else f"C{int(number)}"})
    rows.sort(key=lambda row: (row["when"] or "~", hashlib.sha256(row["law"].encode()).hexdigest()))
    return rows


def rows_of_bundle(root) -> list[dict]:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.research import class_prediction as P
    root = Path(root)
    late, specs = P.words_of_bundle(root, at_n=LATE)
    early, _ = P.words_of_bundle(root, at_n=EARLY)
    first, _ = P.words_of_bundle(root, at_n=FIRST)
    when: dict[tuple, str] = {}
    seconds: collections.Counter = collections.Counter()
    with gzip.open(root / "tables" / "runs.ndjson.gz", "rt", encoding="utf-8") as handle:
        for line in handle:
            run = json.loads(line)
            key = (str(run["campaign_id"]), str(run["candidate_id"]))
            if int(run.get("n") or 0) >= LATE:
                seconds[key] += float(run.get("wall_seconds") or 0)
                if run.get("finished_utc"):
                    when[key] = min(when.get(key, "~"), str(run["finished_utc"]))
    word = lambda words, key: tuple(words[key][name] for name in C.ORDER)  # noqa: E731
    rows = [{"law": key[1], "campaign": key[0], "first": word(first, key) if key in first else None,
             "early": word(early, key), "late": word(late, key), "terms": terms_of(specs.get(key)),
             "seconds": seconds[key], "when": when.get(key, "~")}
            for key in late if key in early]
    rows.sort(key=lambda row: (row["when"], row["campaign"], row["law"]))
    return rows


def reading(rows: list[dict]) -> dict:
    settings = [replay(rows, key=key, hits=hits, agree=agree) for key in KEYS for hits, agree in SETTINGS]
    chosen = next(found for found in settings if (found["key"], found["hits"], found["agree"]) == CHOSEN)
    later = deferred(rows, key=DEFERRED[0], hits=DEFERRED[1], agree=DEFERRED[2])
    found = {"contract": CONTRACT, "mode": MODE, "rule": RULE, "laws": len(rows), "deferred": later,
             "settings": [{k: v for k, v in one.items() if k != "missed"} for one in settings], "chosen": chosen,
             "safe": [one["key"] + f" {one['hits']} {one['agree']:.2f}" for one in settings
                      if one["held"] and not one["misses"]]}
    found["said"] = said(found)
    return found


def grew(row: dict) -> bool:
    return any(word not in QUIET for word in twins_of(row["late"]) or ())


def held_grew(rows: list[dict], *, key: str, hits: int, agree: float) -> dict:
    held, let_on = gate_rows(rows, key=key, hits=hits, agree=agree)
    grown = [rows[place]["law"] for place in sorted(held) if grew(rows[place])]
    stopped = sorted(held | let_on)
    stopped_grown = [{"law": rows[place]["law"], "how": "held" if place in held else "let on",
                      "read": list(twins_of(rows[place]["late"]) or ())} for place in stopped if grew(rows[place])]
    return {"held": len(held), "grew": len(grown), "grew_laws": grown[:SHOWN_MISSES], "let_on": len(let_on),
            "stopped": len(stopped), "stopped_grew": len(stopped_grown), "stopped_grew_laws": stopped_grown[:SHOWN_MISSES]}


def twin_patterns(rows: list[dict]) -> list[dict]:
    found: dict = {}
    seconds = sum(float(row.get("seconds") or 0) for row in rows)
    for row in rows:
        pattern = twins_of(row["early"])
        one = found.setdefault(pattern, {"twins": list(pattern or ()), "laws": 0, "quiet": 0, "grew": 0,
                                         "first_grower": None, "seconds": 0.0})
        one["laws"] += 1
        one["seconds"] += float(row.get("seconds") or 0)
        if grew(row):
            one["grew"] += 1
            one["first_grower"] = one["first_grower"] or one["laws"]
        else:
            one["quiet"] += 1
    for one in found.values():
        one["hours_share"] = one.pop("seconds") / seconds if seconds else 0.0
        one["quiet_at_1024"] = all(word in QUIET for word in one["twins"])
    return sorted(found.values(), key=lambda one: (-one["laws"], one["twins"]))


def kept_stays_kept(laws: list[dict], sizes: tuple[int, ...] = KEPT_SIZES) -> dict:
    from graph_scale_dynamics.domain.names import LATTICES
    kept = read = 0
    seen: dict = {str(size): {"read": 0, "kept": 0} for size in sizes}
    keepers: set[str] = set()
    turned: list[dict] = []
    for law in laws:
        conditions = law.get("conditions") or {}
        below = (conditions.get("below") or {}).get("states") or {}
        at = {str(conditions.get("n")): {start: (one or {}).get("state")
                                         for start, one in (conditions.get("starts") or {}).items()}}
        above = conditions.get("above") or {}
        if above.get("read"):
            at[str(above.get("n"))] = above.get("states") or {}
        for start in LATTICES:
            if below.get(start) != "kept":
                continue
            kept += 1
            keepers.add(str(law["law"]))
            for size in seen:
                word = (at.get(size) or {}).get(start)
                if word is None:
                    continue
                read += 1
                seen[size]["read"] += 1
                if word == "kept":
                    seen[size]["kept"] += 1
                else:
                    turned.append({"law": str(law["law"]), "start": start, "at": int(size), "read": word})
    return {"kept_at_1024": kept, "laws": len(keepers), "read": read, "sizes": seen, "turned": len(turned),
            "turned_starts": turned[:SHOWN_MISSES]}


def paper_rule(laws: list[dict]) -> dict:
    penalised = [law for law in laws if squares_penalised(law.get("spec")) and law.get("words")]
    kept = [law for law in penalised if (law.get("words") or {}).get(TRIANGULAR) == "kept"]
    keepers = [law for law in laws if (law.get("words") or {}).get(TRIANGULAR) == "kept"]
    return {"classed": sum(1 for law in laws if law.get("words")), "penalised": len(penalised), "kept": len(kept),
            "keepers": len(keepers), "found": sum(1 for law in keepers if squares_penalised(law.get("spec"))),
            "otherwise": [str(law["law"]) for law in penalised if law not in kept][:SHOWN_MISSES]}


def classed_laws(dex: dict) -> list[dict]:
    out = []
    for entry in dex.get("laws") or []:
        classes = (entry.get("entry") or entry).get("classes") or []
        out.append({"law": str(entry.get("law")), "spec": (entry.get("entry") or entry).get("spec"),
                    "words": (classes[-1].get("words") if classes else None),
                    "conditions": (entry.get("entry") or entry).get("conditions")})
    return out


def dex_reading(rows: list[dict], criterion: dict | None = None, laws: list[dict] | None = None) -> dict:
    settings = [replay(rows, key=key, hits=hits, agree=agree) for key in DEX_KEYS for hits, agree in SETTINGS]
    for one in settings:
        one.update(held_grew(rows, key=one["key"], hits=one["hits"], agree=one["agree"]))
    found = {"contract": DEX_CONTRACT, "mode": MODE, "rule": DEX_RULE, "laws": len(rows),
             "settings": [{k: v for k, v in one.items() if k != "missed"} for one in settings],
             "missed": {f"{one['key']} {one['hits']} {one['agree']:.2f}": one["missed"] for one in settings
                        if one["missed"]},
             "patterns": twin_patterns(rows),
             "paper": None if laws is None else paper_rule(laws),
             "kept": None if laws is None else kept_stays_kept(laws)}
    if criterion is not None:
        found["verdicts"] = dex_verdicts(settings, found["paper"], criterion, found["kept"])
    return found


def _not_yet(seen: int, least: int, what: str) -> dict:
    return {"verdict": "not yet", "said": f"{seen:,} {what}: judged from {least:,}"}


def _setting(settings: list[dict], bar: dict) -> dict | None:
    return next((s for s in settings if (s["key"], s["hits"], round(s["agree"], 2))
                 == (bar["key"], int(bar["hits"]), round(float(bar["agree"]), 2))), None)


def _counted(name: str, bar: dict, settings: list[dict], paper: dict | None, kept: dict | None) -> dict:
    kind = bar["kind"]
    if kind == "paper":
        if paper is None:
            return {"verdict": "not read", "said": "no dex read"}
        otherwise = paper["penalised"] - paper["kept"]
        return {"verdict": "holds" if otherwise <= int(bar["otherwise_at_most_laws"]) else "fails",
                "said": f"{paper['kept']:,} of {paper['penalised']:,} classed laws that penalise induced squares keep "
                        f"the triangular lattice; {otherwise:,} do not"
                        + (f": {', '.join(law[:12] for law in paper['otherwise'])}" if paper["otherwise"] else "")}
    if kind == "kept_stays_kept":
        if kept is None:
            return {"verdict": "not read", "said": "no dex read"}
        sizes = "; ".join(f"{seen['kept']:,} of {seen['read']:,} kept at {int(size):,}"
                          for size, seen in kept["sizes"].items())
        return {"verdict": "holds" if kept["turned"] <= int(bar["turned_at_most_starts"]) else "fails",
                "said": f"{kept['kept_at_1024']:,} lattice starts on {kept['laws']:,} laws kept at 1,024: {sizes}"
                        + "".join(f"; {one['law'][:12]} {one['start']} reads {one['read']} at {one['at']:,}"
                                  for one in kept["turned_starts"])}
    one = _setting(settings, bar)
    if one is None:
        return {"verdict": "not read", "said": f"{name}'s setting is not among those read"}
    if kind == "count":
        return {"verdict": "counted", "said": f"would hold {one['held']:,} of {one['laws']:,} laws "
                                              f"({one['held_share']:.0%}), {one['spared']:.0%} of the hours at 4,096 "
                                              f"and above; its let-through runs on {one['let_on']:,} more"}
    return {"verdict": "holds" if one["stopped_grew"] <= int(bar["grew_at_most_laws"]) else "fails",
            "said": (f"{one['stopped_grew']:,} of the {one['stopped']:,} laws it stops ({one['held']:,} held, "
                     f"{one['let_on']:,} let on) grew from empty or random at 4,096"
                     + ("; it stopped no law yet" if not one["stopped"] else "")
                     + "".join(f"; {law['law'][:12]} ({law['how']}) reads {'|'.join(law['read'])}"
                               for law in one["stopped_grew_laws"]))}


def dex_verdicts(settings: list[dict], paper: dict | None, criterion: dict, kept: dict | None = None) -> dict:
    out = {}
    for name, bar in (criterion.get("bars") or {}).items():
        if bar.get("kind") in COUNTED or "otherwise_at_most_laws" in bar:
            out[name] = _counted(name, bar, settings, paper, kept)
            continue
        if bar.get("kind") == "paper":
            seen = 0 if paper is None else paper["penalised"]
            if seen < int(bar["least_laws"]):
                out[name] = _not_yet(seen, int(bar["least_laws"]), "classed laws that penalise induced squares")
                continue
            share = paper["kept"] / paper["penalised"]
            out[name] = {"verdict": "holds" if share >= float(bar["kept_at_least"]) else "fails",
                         "said": f"{paper['kept']:,} of {paper['penalised']:,} keep the triangular lattice "
                                 f"({share:.0%}, the bar {float(bar['kept_at_least']):.0%})"}
            continue
        one = _setting(settings, bar)
        if one is None or one["laws"] < int(bar["least_laws"]):
            out[name] = _not_yet(0 if one is None else one["laws"], int(bar["least_laws"]),
                                 "laws read at 1,024 and 4,096")
            continue
        if "held_at_least" in bar:
            out[name] = {"verdict": "holds" if one["held_share"] >= float(bar["held_at_least"]) else "fails",
                         "said": f"would hold {one['held']:,} of {one['laws']:,} laws ({one['held_share']:.0%}, the bar "
                                 f"{float(bar['held_at_least']):.0%}), {one['spared']:.0%} of the hours at 4,096 "
                                 f"and above"}
        else:
            share = one["grew"] / one["held"] if one["held"] else 0.0
            out[name] = {"verdict": "holds" if share <= float(bar["grew_at_most"]) else "fails",
                         "said": f"{one['grew']:,} of the {one['held']:,} laws it would hold grew from empty or "
                                 f"random at 4,096 ({share:.1%}, the bar {float(bar['grew_at_most']):.1%})"}
    return out


def said(found: dict) -> str:
    one = found["chosen"]
    if not found["laws"]:
        return "no law read at both N=1,024 and N=4,096 yet"
    text = (f"{found['laws']:,} law{'' if found['laws'] == 1 else 's'} read at N=1,024 and at 4,096; with the words at "
            f"{one['key']} as the pattern, "
            f"{one['hits']} laws a pattern and {one['agree']:.0%} of them alike: the gate would have held "
            f"{one['held']:,} laws ({one['held_share']:.0%}), {one['spared']:.0%} of the hours at 4,096 and above, ")
    text += (f"and missed {one['misses']:,} that read otherwise there"
             + (f", {one['hidden_words']} of their words seen in no law let on" if one["hidden_words"] else "")
             if one["misses"] else "and missed none")
    later = found.get("deferred") or {}
    if later.get("held"):
        half = later["read_by"]["50%"]
        text += (f"; deferring instead of holding at {later['key']} {later['hits']} {later['agree']:.0%} "
                 f"({later['held']:,} laws queued last): the laws let on read a median {later['sooner_median']:.0%} "
                 f"of the hours sooner, {half['deferred']:.0%} of them read in the first half of the hours against "
                 f"{half['now']:.0%}, every law read")
    return text + "; measured only, the gate holds nothing"


def short(found: dict) -> dict:
    return {key: found.get(key) for key in ("contract", "mode", "rule", "laws", "settings", "chosen", "said", "safe",
                                            "deferred")}


def of_dex(dex: dict) -> dict:
    try:
        return short(reading(rows_of_dex(dex)))
    except Exception as exc:  # noqa: BLE001
        return {"contract": CONTRACT, "mode": MODE, "failed": f"{type(exc).__name__}: {exc}"[:300]}


__all__ = ["COUNTED", "KEPT_SIZES", "gate_rows", "kept_stays_kept", "twin_patterns", "acts_on", "DEX_CONTRACT", "DEX_KEYS", "DEX_RULE", "QUIET", "SQUARES", "TRIANGULAR", "TWINS_KEY", "classed_laws",
           "dex_reading", "dex_verdicts", "grew", "held_grew", "paper_rule", "squares_penalised", "target_of",
           "twins_of", "DEFERRED", "DEFER_RULE", "SHARES_SEEN", "deferred", "held_rows", "CHOSEN", "CONTRACT", "EARLY", "FIRST", "GATE", "KEYS", "LATE", "MODE", "RULE", "SETTINGS",
           "SHOWN_MISSES", "let_through", "of_dex", "share_of", "terms_of", "pattern_of", "reading", "replay", "rows_of_bundle", "rows_of_dex",
           "said", "short"]
