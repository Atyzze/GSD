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
MODE = "measured"
SHOWN_MISSES = 8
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


def pattern_of(row: dict, key: str):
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
        settled = seen >= hits and told[1] / seen >= agree
        if settled and not let_through(row["law"], share_of(clean[pattern])):
            held += 1
            held_seconds += float(row.get("seconds") or 0)
            held_words.add(row["late"])
            if row["late"] != told[0]:
                misses += 1
                missed.append({"law": row["law"], "told": list(told[0]), "read": list(row["late"]),
                               "class": row.get("class")})
            continue
        let_on.add(row["late"])
        if settled:
            clean[pattern] = clean[pattern] + 1 if row["late"] == told[0] else 0
        counts[row["late"]] += 1
    hidden = sorted(held_words - let_on)
    return {"key": key, "hits": int(hits), "agree": float(agree), "laws": len(rows), "patterns": len(tally),
            "held": held, "held_share": held / len(rows) if rows else 0.0,
            "held_seconds": round(held_seconds, 1), "seconds": round(seconds, 1),
            "spared": held_seconds / seconds if seconds else 0.0, "misses": misses,
            "missed_classes": len({m["class"] for m in missed if m.get("class") is not None}),
            "hidden_words": len(hidden), "missed": missed[:SHOWN_MISSES]}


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
    found = {"contract": CONTRACT, "mode": MODE, "rule": RULE, "laws": len(rows),
             "settings": [{k: v for k, v in one.items() if k != "missed"} for one in settings], "chosen": chosen,
             "safe": [one["key"] + f" {one['hits']} {one['agree']:.2f}" for one in settings
                      if one["held"] and not one["misses"]]}
    found["said"] = said(found)
    return found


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
    return text + "; measured only, the gate holds nothing"


def short(found: dict) -> dict:
    return {key: found.get(key) for key in ("contract", "mode", "rule", "laws", "settings", "chosen", "said", "safe")}


def of_dex(dex: dict) -> dict:
    try:
        return short(reading(rows_of_dex(dex)))
    except Exception as exc:  # noqa: BLE001
        return {"contract": CONTRACT, "mode": MODE, "failed": f"{type(exc).__name__}: {exc}"[:300]}


__all__ = ["CHOSEN", "CONTRACT", "EARLY", "FIRST", "GATE", "KEYS", "LATE", "MODE", "RULE", "SETTINGS",
           "SHOWN_MISSES", "let_through", "of_dex", "share_of", "terms_of", "pattern_of", "reading", "replay", "rows_of_bundle", "rows_of_dex",
           "said", "short"]
