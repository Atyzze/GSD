from __future__ import annotations

import collections
import hashlib

CONTRACT = "gsd-behaviours-1"
SIZES = (64, 256, 1024, 4096, 16384, 65536)
TO_N = 65536
SCHEME = "916"
EMPTY, DARK, LINE, ANOTHER = "empty", "dark", "a line", "another"
FULL = "full"
KEPT = "kept"
AT_CLASS = 4096
OFF_ITS_DEGREE = ("thinned", "thickened", "breaking", "in pieces")
UNREAD = "refused"
KNOWN = ("empty", "kept", "a line", "another", "dark", "full", "still moving")
GROWN, HELD = 2.0, 0.5
PLAIN, SHARP = "plain", "sharp"
PAIRS = ((256, 1024), (1024, 4096), (4096, 16384))
MAIN = (SHARP, (1024, 4096))
SAID = {
    PLAIN: "a start with one word at both sizes, other than another, keeps it at {to:,}",
    SHARP: ("a start with one word at both sizes, other than another, keeps it at {to:,}: a line only where its reach "
            "more than doubled between them, a dark start only where its mean degree did not fall by more than half"),
}


def cells(by_n: dict[int, dict], spec: dict | None) -> dict[int, dict[str, dict]]:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability import rung_starts
    from graph_scale_dynamics.observability import schemes as S
    chains = {"rungs": [dict(rung_starts.sides_of_per_start(by_n[n]), n=int(n)) for n in sorted(by_n)]}
    wanted = C.wanted_degree(spec)
    out = {}
    for n in by_n:
        found = S.conditions(SCHEME, chains, int(n), wanted=wanted) or {}
        held = {name: dict(cell) for name, cell in (found.get("starts") or {}).items()}
        if held:
            out[int(n)] = held
    return out


def words(by_n: dict[int, dict], spec: dict | None) -> dict[int, dict[str, str]]:
    return {n: {name: cell["state"] for name, cell in held.items()} for n, held in cells(by_n, spec).items()}


def shadow_state(cell: dict) -> str:
    from graph_scale_dynamics.observability import conditions as C
    state, did = cell.get("state"), cell.get("did")
    if state == LINE and did == C.IN_PIECES:
        return DARK
    if state == KEPT and did in OFF_ITS_DEGREE:
        return ANOTHER
    return state


def capped(ends: dict | None) -> set[str]:
    from graph_scale_dynamics.observability import rung_starts
    out = set()
    for start, end in (ends or {}).items():
        at = (end or {}).get(rung_starts.AT_CAP) if isinstance(end, dict) else None
        if isinstance(at, (list, tuple)) and len(at) == 2 and int(at[1]) > 0 and int(at[0]) == int(at[1]):
            out.add(str(start))
    return out


def with_ends(words_at: dict[str, str] | None, ends: dict | None) -> dict[str, str]:
    out = dict(words_at or {})
    out.update({start: FULL for start in capped(ends)})
    return out


def shadow_words(by_n: dict[int, dict], ends_by_n: dict[int, dict], spec: dict | None) -> dict[int, dict[str, str]]:
    found = cells(by_n, spec) if by_n else {}
    shadow = {n: {name: shadow_state(cell) for name, cell in held.items()} for n, held in found.items()}
    return {n: said for n in sorted({*shadow, *ends_by_n}) if (said := with_ends(shadow.get(n), ends_by_n.get(n)))}


def class_at_the_largest(by_n_words: dict[int, dict[str, str]]) -> tuple[int, str] | None:
    for n in sorted(by_n_words, reverse=True):
        key = class_key(by_n_words[n])
        if key is not None:
            return int(n), key
    return None


def shadow_classes(held: dict, by_law: dict, ends: dict, specs: dict, *, laws=None, at: int = AT_CLASS) -> dict:
    rows, moved = [], collections.Counter()
    for law in sorted(held if laws is None else laws):
        now = class_key((held.get(law) or {}).get(int(at)))
        shadow = class_at_the_largest(shadow_words(by_law.get(law) or {}, ends.get(law) or {}, specs.get(law)))
        then = (shadow or (None, None))[1]
        if now == then:
            continue
        words_alone = class_key(shadow_words(by_law.get(law) or {}, ends.get(law) or {}, specs.get(law)).get(int(at)))
        size_alone = (class_at_the_largest(held.get(law) or {}) or (None, None))[1]
        rows.append({"law": law, "now": now, "at": int(at), "shadow": then, "shadow_at": (shadow or (None, None))[0],
                     "by_the_words": words_alone != now, "by_the_size": size_alone != now})
        moved[("read" if now else "unread", "read" if then else "unread")] += 1
    return {"laws": len(list(held if laws is None else laws)), "changed": len(rows), "rows": rows,
            "by_kind": {f"{a} to {b}": count for (a, b), count in sorted(moved.items())},
            "by_the_words": sum(1 for one in rows if one["by_the_words"]), "by_the_size": sum(1 for one in rows if one["by_the_size"])}


def deepest_rows(rows, *, keep=lambda row: True, field: str = "per_start") -> dict[str, dict[int, dict]]:
    out: dict[str, dict[int, dict]] = collections.defaultdict(dict)
    seeds: dict[tuple[str, int], int] = {}
    for row in rows:
        law, n = str(row.get("candidate_id") or row.get("law") or ""), int(row.get("n") or 0)
        if not law or not row.get(field) or not keep(row):
            continue
        ran = int(row.get("seeds") or 0)
        if ran >= seeds.get((law, n), 0):
            out[law][n], seeds[(law, n)] = row[field], ran
    return dict(out)


def read(by_law: dict[str, dict[int, dict]], specs: dict[str, dict]) -> dict[str, dict[int, dict[str, str]]]:
    return {law: words(by_n, specs.get(law)) for law, by_n in by_law.items()}


def order() -> tuple[str, ...]:
    from graph_scale_dynamics.observability import conditions as C
    return tuple(C.ORDER)


def number(by_n: dict[int, dict], n: int, start: str, key: str) -> float | None:
    cell = ((by_n.get(int(n)) or {}).get(start) or {}).get(key)
    return float(cell[0]) if isinstance(cell, (list, tuple)) and cell and cell[0] is not None else None


def goes_on(by_n: dict[int, dict], start: str, word: str, low: int, high: int) -> bool:
    if word == LINE:
        small, large = number(by_n, low, start, "reach"), number(by_n, high, start, "reach")
        return not small or large is None or large <= GROWN * small
    if word == DARK:
        small, large = number(by_n, low, start, "mean_degree"), number(by_n, high, start, "mean_degree")
        return bool(small) and large is not None and large < HELD * small
    return False


def calls(by_n: dict[int, dict], held: dict[int, dict[str, str]], rule: str, low: int, high: int) -> dict[str, str]:
    out = {}
    for start, word in (held.get(low) or {}).items():
        if word in (ANOTHER, UNREAD) or (held.get(high) or {}).get(start) != word:
            continue
        if rule == SHARP and goes_on(by_n, start, word, low, high):
            continue
        out[start] = word
    return out


def judged(by_law: dict, held: dict, rule: str, low: int, high: int, *, to: int = TO_N, laws=None,
           seconds: dict[tuple[str, int, str], float] | None = None) -> dict:
    starts, wrong, of_laws, spared, whole = 0, [], set(), 0.0, 0.0
    by_word: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    for law in sorted(held if laws is None else laws):
        ends = (held.get(law) or {}).get(to) or {}
        called = calls(by_law.get(law) or {}, held.get(law) or {}, rule, low, high)
        whole += sum((seconds or {}).get((law, to, start), 0.0) for start in ends)
        for start, word in called.items():
            end = ends.get(start)
            if end is None or end == UNREAD:
                continue
            starts += 1
            of_laws.add(law)
            by_word[word][1] += 1
            spared += (seconds or {}).get((law, to, start), 0.0)
            if end != word:
                by_word[word][0] += 1
                wrong.append({"law": law, "start": start, "word": word, "end": end})
    out = {"rule": rule, "from": [low, high], "to": to, "starts": starts, "laws": len(of_laws), "wrong": len(wrong),
           "laws_wrong": len({one["law"] for one in wrong}), "share_wrong": round(len(wrong) / starts, 5) if starts else None,
           "by_word": {word: list(count) for word, count in sorted(by_word.items())}, "exceptions": wrong}
    if seconds:
        out.update(hours=round(whole / 3600, 1), hours_spared=round(spared / 3600, 1),
                   share_spared=round(spared / whole, 4) if whole else None)
    return out


def kept(held: dict, *, to: int = TO_N, laws=None) -> list[dict]:
    out = []
    for n in [size for size in SIZES if size < to]:
        same = starts = classes = whole = 0
        by_word: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
        for law in held if laws is None else laws:
            low, high = (held.get(law) or {}).get(n) or {}, (held.get(law) or {}).get(to) or {}
            both = [(low[s], high[s]) for s in low if s in high and UNREAD not in (low[s], high[s])]
            for a, b in both:
                by_word[a][0] += a == b
                by_word[a][1] += 1
            same += sum(a == b for a, b in both)
            starts += len(both)
            if len(both) == len(order()):
                whole += 1
                classes += all(a == b for a, b in both)
        if starts:
            out.append({"n": n, "to": to, "same": same, "starts": starts, "share": round(same / starts, 4),
                        "classes_same": classes, "classes": whole,
                        "by_word": {word: list(count) for word, count in sorted(by_word.items())}})
    return out


def class_key(states: dict[str, str] | None) -> str | None:
    from graph_scale_dynamics.research import study_record
    if not states or any(states.get(name) in (None, UNREAD) for name in order()):
        return None
    return study_record.letters(states, order())


def classes_at(held: dict, n: int, *, laws=None) -> dict[str, str]:
    found = {law: class_key((held.get(law) or {}).get(int(n))) for law in (held if laws is None else laws)}
    return {law: key for law, key in found.items() if key}


def listed(keys) -> dict:
    count = collections.Counter(keys)
    laws, once = sum(count.values()), sum(1 for v in count.values() if v == 1)
    top = count.most_common(10)
    return {"laws": laws, "classes": len(count), "once": once, "next_new": round(once / laws, 4) if laws else None,
            "top_ten": round(sum(v for _key, v in top) / laws, 4) if laws else None,
            "named": [[key, v] for key, v in count.most_common()]}


def other_words(held: dict) -> dict[str, int]:
    found = collections.Counter(word for sizes in held.values() for states in sizes.values() for word in states.values())
    return {word: count for word, count in sorted(found.items()) if word not in KNOWN and word != UNREAD}


def counted(held: dict, laws=None) -> dict[int, dict[str, int]]:
    out: dict[int, dict[str, int]] = {}
    for n in SIZES:
        found = collections.Counter(word for law in (held if laws is None else laws)
                                    for word in ((held.get(law) or {}).get(n) or {}).values())
        if found:
            out[n] = dict(sorted(found.items()))
    return out


def read_to(held: dict, laws=None) -> dict[int, int]:
    return {n: sum(1 for law in (held if laws is None else laws) if n in (held.get(law) or {})) for n in SIZES}


def reading(by_law: dict, held: dict, *, laws=None, seconds=None, judged_on=None) -> dict:
    ruled = laws if judged_on is None else judged_on
    return {"contract": CONTRACT, "laws": len(held if laws is None else list(laws)), "read_to": read_to(held, laws),
            "words": counted(held, laws), "kept": kept(held, laws=laws),
            "rules": [judged(by_law, held, rule, low, high, laws=ruled, seconds=seconds)
                      for low, high in PAIRS for rule in (PLAIN, SHARP)],
            "classes": {n: listed(classes_at(held, n, laws=laws).values()) for n in SIZES if classes_at(held, n, laws=laws)},
            "other_words": other_words({law: held[law] for law in (held if laws is None else laws) if law in held})}


def drawn(laws, salt: str) -> list[str]:
    return sorted((str(law) for law in laws), key=lambda law: hashlib.sha256(f"{salt}:{law}".encode("utf-8")).hexdigest())


def chosen(blind: dict, *, used: set[str], salt: str, draw: int, each: int) -> dict[str, str]:
    out: dict[str, str] = {law: "draw" for law in drawn([law for law in blind if law not in used], f"{salt}:draw")[:draw]}
    by_class: dict[str, list[str]] = collections.defaultdict(list)
    for law, key in classes_at(blind, 1024).items():
        if law not in used:
            by_class[key].append(law)
    for key in sorted(by_class):
        for law in drawn(by_class[key], f"{salt}:classes")[:each]:
            out.setdefault(law, "classes")
    return out


__all__ = ["AT_CLASS", "CONTRACT", "FULL", "KEPT", "KNOWN", "MAIN", "OFF_ITS_DEGREE", "PAIRS", "PLAIN", "SAID",
           "SHARP", "SIZES", "TO_N", "calls", "capped", "cells", "chosen", "class_at_the_largest", "class_key",
           "classes_at", "counted", "deepest_rows", "drawn", "goes_on", "judged", "kept", "listed", "order",
           "other_words", "read", "read_to", "reading", "shadow_classes", "shadow_state", "shadow_words",
           "with_ends", "words"]
