from __future__ import annotations

import collections

CONTRACT = "gsd-healing-scaling-1"
WORDS = ("restores", "eases", "spreads", "frozen", "collapses")
FIRST = "healing of the law's own space"
LONGER = "healing of the law's own space, ten times longer"
LENGTHS = {FIRST: (250, 2500), LONGER: (250, 2500, 25000)}
SAID = ("the healing read in a dex's central section as a finite-size reading: each cell (a central law, a size, a "
        "start and a damage that took an edge out) by its word after each length; the share of each word by size and "
        "length, cells matched across sizes, the restoring share by the word the start holds in its law's class, and "
        "for each class whether the cells that ease at 2,500 sweeps restore given ten times longer: counts, no bar")


def cells(readings: list[dict]) -> list[dict]:
    out = []
    for reading in readings:
        name = str(reading.get("requirement"))
        lengths = LENGTHS.get(name)
        if lengths is None:
            continue
        for entry in reading.get("said") or []:
            if entry.get("left"):
                continue
            for damage, words in (entry.get("words") or {}).items():
                kept = [k for k in ((entry.get("kept") or {}).get(damage) or []) if k]
                removed = max((int(k.get("removed") or 0) for k in kept), default=0)
                out.append({"requirement": name, "law": str(reading["law"]), "n": int(reading["n"]),
                            "start": str(entry["start"]), "damage": str(damage), "removed": removed,
                            "words": {int(length): word for length, word in zip(lengths, words, strict=True)}})
    return out


def share(rows: list[dict], length: int) -> dict:
    found = collections.Counter(r["words"].get(length) for r in rows if r["words"].get(length))
    total = sum(found.values())
    return {"cells": total, "laws": len({r["law"] for r in rows}),
            **{w: round(found.get(w, 0) / total, 4) if total else None for w in WORDS},
            "counts": {w: found.get(w, 0) for w in WORDS}}


def by_size(rows: list[dict]) -> list[dict]:
    out = []
    for n in sorted({r["n"] for r in rows}):
        mine = [r for r in rows if r["n"] == n]
        for length in sorted({k for r in mine for k in r["words"]}):
            out.append({"n": n, "length": length, **share(mine, length)})
    return out


def matched(rows: list[dict], length: int = 2500) -> list[dict]:
    held = {(r["law"], r["start"], r["damage"], r["n"]): r["words"].get(length) for r in rows}
    sizes = sorted({r["n"] for r in rows})
    out = []
    for i, a in enumerate(sizes):
        for b in sizes[i + 1:]:
            both = collections.Counter((held[k], held[(k[0], k[1], k[2], b)]) for k in held
                                       if k[3] == a and held[k] and held.get((k[0], k[1], k[2], b)))
            if both:
                out.append({"from": a, "to": b, "length": length, "cells": sum(both.values()),
                            "kept_restoring": both.get(("restores", "restores"), 0),
                            "restoring_at_from": sum(v for (x, _), v in both.items() if x == "restores"),
                            "pairs": {f"{x}>{y}": v for (x, y), v in sorted(both.items())}})
    return out


def by_word(rows: list[dict], start_words: dict[tuple[str, str], str], length: int = 2500) -> dict:
    out: dict[str, dict] = {}
    for r in rows:
        word = start_words.get((r["law"], r["start"]))
        if word is None or r["words"].get(length) is None:
            continue
        held = out.setdefault(word, {}).setdefault(str(r["n"]), {"cells": 0, "restores": 0})
        held["cells"] += 1
        held["restores"] += int(r["words"][length] == "restores")
    return out


def by_class(first: list[dict], longer: list[dict], classes: dict[str, str]) -> list[dict]:
    later = {(r["law"], r["n"], r["start"], r["damage"]): r["words"] for r in longer}
    out = []
    for name in sorted({classes.get(r["law"]) for r in first if classes.get(r["law"])}):
        mine = [r for r in first if classes.get(r["law"]) == name]
        sizes = {str(n): share([r for r in mine if r["n"] == n], 2500) for n in sorted({r["n"] for r in mine})}
        easing = [r for r in mine if r["words"].get(2500) == "eases"]
        read = [later[k] for k in ((r["law"], r["n"], r["start"], r["damage"]) for r in easing) if k in later]
        restored = sum(1 for words in read if words.get(25000) == "restores")
        if not read:
            word = "open: not read ten times longer"
        elif restored:
            word = f"slower: {restored} of {len(read)} easing cells restore given ten times longer"
        else:
            word = f"stopped: none of {len(read)} easing cells restore given ten times longer"
        out.append({"class": name, "laws": len({r["law"] for r in mine}),
                    "restoring_by_size": {n: s["restores"] for n, s in sizes.items()}, "easing": len(easing),
                    "read_longer": len(read), "restored_longer": restored, "word": word})
    return out


def reading(readings: list[dict], start_words: dict[tuple[str, str], str], classes: dict[str, str]) -> dict:
    every = [r for r in cells(readings) if r["removed"] > 0]
    first = [r for r in every if r["requirement"] == FIRST]
    longer = [r for r in every if r["requirement"] == LONGER]
    lengths = collections.Counter()
    for r in first + longer:
        ordered = [r["words"][k] for k in sorted(r["words"])]
        for at in range(len(ordered) - 1):
            lengths[f"{ordered[at]}>{ordered[at + 1]}"] += 1
    return {"contract": CONTRACT, "said": SAID, "cells": len(every),
            "vacuous": sum(1 for r in cells(readings) if r["removed"] == 0),
            "by_size": by_size(first), "by_size_longer": by_size(longer), "matched": matched(first),
            "by_word": by_word(first, start_words), "by_class": by_class(first, longer, classes),
            "along_lengths": dict(lengths.most_common())}


def lines(found: dict) -> list[str]:
    out = [f"{found['cells']:,} cells where the damage took an edge out ({found['vacuous']:,} where it took none, left out)"]
    out.append("N | sweeps | cells | laws | " + " | ".join(WORDS))
    for row in found["by_size"] + found["by_size_longer"]:
        out.append(f"{row['n']:,} | {row['length']:,} | {row['cells']:,} | {row['laws']} | " + " | ".join(
            "-" if row[w] is None else f"{100 * row[w]:.1f}%" for w in WORDS))
    for m in found["matched"]:
        out.append(f"matched {m['from']:,} to {m['to']:,}: {m['cells']:,} cells, {m['kept_restoring']} of "
                   f"{m['restoring_at_from']} restoring at {m['from']:,} still restore")
    for word, sizes in sorted(found["by_word"].items()):
        out.append(f"  a start its class calls {word}: " + ", ".join(
            f"N={int(n):,} {s['restores']} of {s['cells']} restore" for n, s in sorted(sizes.items(), key=lambda kv: int(kv[0]))))
    words = collections.Counter(c["word"].split(":")[0] for c in found["by_class"])
    out.append(f"classes: {dict(words)}")
    return out


__all__ = ["CONTRACT", "FIRST", "LENGTHS", "LONGER", "SAID", "WORDS", "by_class", "by_size", "by_word", "cells",
           "lines", "matched", "reading", "share"]
