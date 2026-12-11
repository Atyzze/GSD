from __future__ import annotations

import collections

CONTRACT = "gsd-class-compression-1"
MOST_RULES = 48
LEAST_LAWS = 2
SHARES = (0.9, 1.0)
BRANCHES = 12
RULE = ("a rule is one leaf of a tree grown over a law's own numbers (its dynamics, each term's presence, the sign and "
        "size of its coupling, and an anchor's degree), each split the one that best separates the laws' classes "
        "(Gini), the leaf that gains most split first, a leaf of fewer than two laws never made; a class is told by the "
        "rules that name it; the rules a share of the laws needs are counted on the laws they were grown on, and "
        "checked on laws held out, five folds, each fold's tree grown without it")


def feature_names(ops: list[str]) -> list[str]:
    names = ["beta", "zero temperature", "locality", "add", "swap"]
    for op in ops:
        names += [op, f"{op} coupling", f"{op} k"]
    return names


def zones_of(dex: dict) -> dict[str, tuple]:
    from graph_scale_dynamics.operations import dex as D
    out = {}
    for zone in D.registered(dex).get("zones") or []:
        central = str(((zone.get("central") or {}).get("law")) or "")
        for law in zone.get("laws") or {}:
            out[str(law)] = (str(zone.get("zone")), central)
    return out


def rows_of(dex: dict, *, one_a_zone: bool = False) -> list[dict]:
    table = (dex.get("classes") or {}).get("table") or {}
    specs = {str(entry["law"]): entry.get("spec") for entry in dex.get("laws") or []}
    out = []
    for row in table.get("classes") or []:
        for law in row.get("members") or []:
            if isinstance(specs.get(str(law)), dict):
                out.append({"law": str(law), "class": str(row["name"]), "words": dict(row.get("words") or {}),
                            "spec": specs[str(law)]})
    out.sort(key=lambda row: row["law"])
    if not one_a_zone:
        return out
    zones, kept = zones_of(dex), {}
    for row in out:
        zone, central = zones.get(row["law"], (row["law"], ""))
        held = kept.get(zone)
        if held is None or (row["law"] == central and held["law"] != central):
            kept[zone] = row
    return sorted(kept.values(), key=lambda row: row["law"])


UNREAD = ("unsettled", "refused")
UNKNOWN = "unknown"
BEHAVIOUR_RULE = ("a behaviour is the classes that agree on every start both of them read: a start's word "
                  "'unsettled' or 'refused' is no reading and agrees with any word; the classes are taken largest first "
                  "(then by number), each into the first behaviour every class of which it agrees with, else a "
                  "behaviour of its own; a behaviour's word at a start is the one its classes read there, 'unknown' "
                  "where none read it")
ZONE_RULE = ("held out by zone: the five folds are made of whole zones, the largest zones placed first each into the "
             "fold that holds fewest laws, so a searched zone's near copies are never both grown on and held out; a law "
             "in no zone is a zone of its own")
SHOWN_BEHAVIOURS = 12


def _number(name: str) -> int:
    digits = "".join(ch for ch in str(name) if ch.isdigit())
    return int(digits) if digits else 0


def agree(first: dict, second: dict) -> bool:
    return all(first.get(start) == second.get(start) or first.get(start) in UNREAD or second.get(start) in UNREAD
               for start in set(first) | set(second))


def behaviours(rows: list[dict]) -> dict:
    sizes = collections.Counter(row["class"] for row in rows)
    words = {row["class"]: dict(row.get("words") or {}) for row in rows}
    groups: list[list[str]] = []
    for name in sorted(sizes, key=lambda name: (-sizes[name], _number(name), name)):
        for group in groups:
            if all(agree(words[name], words[member]) for member in group):
                group.append(name)
                break
        else:
            groups.append([name])
    groups.sort(key=lambda group: (-sum(sizes[name] for name in group), _number(group[0])))
    starts = sorted({start for found in words.values() for start in found})
    out, of_class, two_ways = [], {}, 0
    for place, group in enumerate(groups, start=1):
        name = f"B{place}"
        merged = {}
        for start in starts:
            read = sorted({words[member].get(start) for member in group} - set(UNREAD) - {None})
            two_ways += len(read) > 1
            merged[start] = read[0] if len(read) == 1 else (UNKNOWN if not read else "/".join(read))
        out.append({"name": name, "laws": sum(sizes[member] for member in group),
                    "classes": sorted(group, key=lambda member: (_number(member), member)), "words": merged})
        of_class.update({member: name for member in group})
    return {"behaviours": out, "of_class": of_class, "two_ways": two_ways}


def zone_folds(zones: list[str], folds: int | None = None) -> list:
    import numpy as np
    from graph_scale_dynamics.research import class_prediction as P
    folds = P.FOLDS if folds is None else int(folds)
    sizes = collections.Counter(zones)
    load, held = [0] * folds, [set() for _ in range(folds)]
    for zone in sorted(sizes, key=lambda zone: (-sizes[zone], str(zone))):
        place = min(range(folds), key=lambda index: (load[index], index))
        held[place].add(zone)
        load[place] += sizes[zone]
    return [np.array([index for index, zone in enumerate(zones) if zone in held[place]], dtype=int)
            for place in range(folds)]


FROZEN_CONTRACT = "gsd-behaviour-rules-1"
JUDGED_CONTRACT = "gsd-behaviour-rules-judged-1"
WILD = UNREAD + (UNKNOWN,)


def matrix_of(rows: list[dict], ops: list[str]):
    import numpy as np
    from graph_scale_dynamics.research import class_prediction as P
    return np.array([P.law_numbers(row["spec"], ops) for row in rows], dtype=float)


def frozen(dex: dict, *, rules: int, source: str) -> dict:
    import hashlib

    import numpy as np
    rows = rows_of(dex)
    ops = sorted({term["op"] for row in rows for term in row["spec"].get("terms") or []})
    features = feature_names(ops)
    made = behaviours(rows)
    named = [made["of_class"][row["class"]] for row in rows]
    names = sorted(set(named))
    codes = np.array([names.index(name) for name in named])
    steps = grow(matrix_of(rows, ops), codes, len(names), most=int(rules))
    leaves = steps[min(int(rules), len(steps)) - 1]
    trained = sorted(row["law"] for row in rows)
    return {"contract": FROZEN_CONTRACT, "source": source, "rule": RULE, "behaviour_rule": BEHAVIOUR_RULE,
            "rules": len(leaves), "ops": ops, "features": features,
            "leaves": [{"path": [[features[feature], side, float(threshold)] for feature, side, threshold in leaf["path"]],
                        "behaviour": names[leaf["label"]], "laws": leaf["laws"], "right": leaf["right"]}
                       for leaf in leaves],
            "behaviours": made["behaviours"], "laws": len(rows),
            "trained_on": {"count": len(trained), "sha256": hashlib.sha256("\n".join(trained).encode()).hexdigest(),
                           "laws": trained}}


def told_by(rules: dict, spec: dict) -> str:
    from graph_scale_dynamics.research import class_prediction as P
    numbers = dict(zip(rules["features"], P.law_numbers(spec, rules["ops"]), strict=True))
    for leaf in rules["leaves"]:
        if all((numbers[name] <= threshold) if side == "<=" else (numbers[name] > threshold)
               for name, side, threshold in leaf["path"]):
            return leaf["behaviour"]
    return rules["leaves"][0]["behaviour"]


def agreeing(rules: dict, words: dict) -> list[str]:
    return [one["name"] for one in rules["behaviours"]
            if all(words.get(start) in (word, None) or words.get(start) in WILD or word in WILD
                   for start, word in one["words"].items())]


def judged(rules: dict, dex: dict, *, with_trained: bool = False) -> dict:
    trained = set(rules["trained_on"]["laws"])
    common = max(rules["behaviours"], key=lambda one: one["laws"])["name"]
    out = []
    zones = zones_of(dex)
    for row in rows_of(dex):
        if row["law"] in trained and not with_trained:
            continue
        found = agreeing(rules, row["words"])
        told = told_by(rules, row["spec"])
        ops = {term["op"] for term in row["spec"].get("terms") or []}
        out.append({"law": row["law"], "class": row["class"], "zone": zones.get(row["law"], (row["law"], ""))[0],
                    "central": zones.get(row["law"], ("", ""))[1] == row["law"], "agrees_with": found, "told": told,
                    "right": told in found, "common_right": common in found,
                    "unseen_terms": sorted(ops - set(rules["ops"]))})
    known = [one for one in out if one["agrees_with"]]
    by_zone: dict[str, list[dict]] = collections.defaultdict(list)
    for one in known:
        by_zone[str(one["zone"])].append(one)

    def zone_share(key: str) -> float | None:
        if not by_zone:
            return None
        return round(sum(sum(1 for one in held if one[key]) / len(held) for held in by_zone.values()) / len(by_zone), 4)

    return {"contract": JUDGED_CONTRACT, "rules": rules["rules"], "source": rules["source"],
            "laws": len(out), "known": len(known), "new": len(out) - len(known),
            "new_zones": len({str(one["zone"]) for one in out if not one["agrees_with"]}),
            "zones": len(by_zone), "unseen_terms": sum(1 for one in out if one["unseen_terms"]),
            "told": round(sum(1 for one in known if one["right"]) / len(known), 4) if known else None,
            "told_by_zone": zone_share("right"), "common_by_zone": zone_share("common_right"),
            "common": common, "with_trained": with_trained, "rows": out}


def _held_points(points: list[dict], other: list[dict]) -> list[dict]:
    by = {point["rules"]: point["held_out"] for point in other}
    return [dict(point, held_out_by_zone=by.get(point["rules"])) for point in points]


def _best(points: list[dict], key: str) -> dict:
    found = max(points, key=lambda point: (point.get(key) or 0.0, -point["rules"]))
    return {"rules": found["rules"], "held_out": found.get(key), "share": found["share"]}


def _impurity(counts) -> float:
    total = counts.sum()
    return 0.0 if total <= 0 else float(1.0 - ((counts / total) ** 2).sum())


def _best_split(matrix, codes, rows, kinds: int, least: int):
    import numpy as np
    count = len(rows)
    if count < 2 * least:
        return None
    here = np.bincount(codes[rows], minlength=kinds).astype(float)
    parent = _impurity(here) * count
    best = None
    for feature in range(matrix.shape[1]):
        values = matrix[rows, feature]
        order = np.argsort(values, kind="stable")
        ordered, labels = values[order], codes[rows][order]
        if ordered[0] == ordered[-1]:
            continue
        hot = np.zeros((count, kinds))
        hot[np.arange(count), labels] = 1.0
        left = np.cumsum(hot, axis=0)[:-1]
        right = here[None, :] - left
        sizes = np.arange(1, count, dtype=float)
        apart = ordered[:-1] != ordered[1:]
        allowed = apart & (sizes >= least) & (count - sizes >= least)
        if not allowed.any():
            continue
        gini_left = 1.0 - ((left / sizes[:, None]) ** 2).sum(1)
        gini_right = 1.0 - ((right / (count - sizes)[:, None]) ** 2).sum(1)
        cost = np.where(allowed, gini_left * sizes + gini_right * (count - sizes), np.inf)
        at = int(np.argmin(cost))
        if not np.isfinite(cost[at]):
            continue
        gain = parent - float(cost[at])
        if gain > 1e-12 and (best is None or gain > best[0] + 1e-12):
            threshold = float((ordered[at] + ordered[at + 1]) / 2.0)
            chosen = rows[order[:at + 1]], rows[order[at + 1:]]
            best = (gain, feature, threshold, chosen)
    return best


def grow(matrix, codes, kinds: int, *, most: int = MOST_RULES, least: int = LEAST_LAWS,
         rows=None) -> list[list[dict]]:
    import numpy as np
    rows = np.arange(len(codes)) if rows is None else np.asarray(rows)
    leaves = [{"rows": rows, "path": []}]
    grown = [_leaves(leaves, codes, kinds)]
    splits: dict[int, object] = {}
    while len(leaves) < most:
        for index, leaf in enumerate(leaves):
            if index not in splits:
                splits[index] = _best_split(matrix, codes, leaf["rows"], kinds, least)
        candidates = [(found[0], index) for index, found in splits.items() if found is not None]
        if not candidates:
            break
        _gain, index = max(candidates, key=lambda item: (item[0], -item[1]))
        _gain, feature, threshold, (low, high) = splits[index]
        leaf = leaves[index]
        leaves[index] = {"rows": low, "path": leaf["path"] + [(feature, "<=", threshold)]}
        leaves.append({"rows": high, "path": leaf["path"] + [(feature, ">", threshold)]})
        splits.pop(index)
        grown.append(_leaves(leaves, codes, kinds))
    return grown


def _leaves(leaves: list[dict], codes, kinds: int) -> list[dict]:
    import numpy as np
    out = []
    for leaf in leaves:
        counts = np.bincount(codes[leaf["rows"]], minlength=kinds)
        label = int(np.argmax(counts))
        out.append({"path": list(leaf["path"]), "label": label, "laws": int(len(leaf["rows"])),
                    "right": int(counts[label])})
    return out


def predict(leaves: list[dict], vector) -> int:
    for leaf in leaves:
        if all((vector[feature] <= threshold) if side == "<=" else (vector[feature] > threshold)
               for feature, side, threshold in leaf["path"]):
            return leaf["label"]
    return leaves[0]["label"]


def curve(matrix, labels: list[str], *, most: int = MOST_RULES, folds=None) -> dict:
    import numpy as np
    from graph_scale_dynamics.research import class_prediction as P
    names = sorted(set(labels))
    codes = np.array([names.index(label) for label in labels])
    whole = grow(matrix, codes, len(names), most=most)
    folds = P.folds_of(len(labels)) if folds is None else folds
    held = collections.defaultdict(int)
    for fold in folds:
        train = np.setdiff1d(np.arange(len(labels)), np.asarray(fold))
        steps = grow(matrix, codes, len(names), most=most, rows=train)
        for size in range(1, len(whole) + 1):
            leaves = steps[min(size, len(steps)) - 1]
            held[size] += sum(1 for index in fold if predict(leaves, matrix[int(index)]) == codes[int(index)])
    points = [{"rules": size, "laws": int(sum(leaf["right"] for leaf in leaves)),
               "share": round(sum(leaf["right"] for leaf in leaves) / len(labels), 4),
               "held_out": round(held[size] / len(labels), 4)} for size, leaves in enumerate(whole, start=1)]
    return {"labels": names, "points": points, "leaves": whole}


def needed(points: list[dict], share: float) -> dict | None:
    return next((point for point in points if point["share"] >= share - 1e-9), None)


def branches(leaves: list[dict], names: list[str], features: list[str], labels: list[str]) -> list[dict]:
    sizes = collections.Counter(labels)
    out = []
    for leaf in leaves:
        said = [f"{features[feature]} {side} {threshold:.4g}" for feature, side, threshold in leaf["path"]]
        name = names[leaf["label"]]
        out.append({"class": name, "rule": " and ".join(said) or "every law", "conditions": len(said),
                    "laws": leaf["laws"], "right": leaf["right"], "purity": round(leaf["right"] / max(1, leaf["laws"]), 3),
                    "of_class": round(leaf["right"] / max(1, sizes[name]), 3),
                    "laws_per_condition": round(leaf["right"] / max(1, len(said)), 2)})
    out.sort(key=lambda branch: (-branch["laws_per_condition"], -branch["purity"], branch["class"], branch["rule"]))
    return out


def by_class(leaves: list[dict], names: list[str], labels: list[str]) -> list[dict]:
    sizes = collections.Counter(labels)
    rules, right = collections.Counter(), collections.Counter()
    for leaf in leaves:
        rules[names[leaf["label"]]] += 1
        right[names[leaf["label"]]] += leaf["right"]
    out = [{"class": name, "laws": sizes[name], "rules": rules[name], "told": right[name],
            "laws_per_rule": round(right[name] / rules[name], 2) if rules[name] else 0.0}
           for name in sizes]
    out.sort(key=lambda row: (-row["laws_per_rule"], -row["laws"], row["class"]))
    return out


def reading(dex: dict, *, most: int = MOST_RULES, starts: bool = True, one_a_zone: bool = False) -> dict:
    import numpy as np
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.research import class_prediction as P
    rows = rows_of(dex, one_a_zone=one_a_zone)
    if len(rows) < 2 * LEAST_LAWS:
        return {"contract": CONTRACT, "rule": RULE, "laws": len(rows), "classes": len({row["class"] for row in rows}),
                "said": f"{len(rows)} classed laws: too few to grow a rule"}
    ops = sorted({term["op"] for row in rows for term in row["spec"].get("terms") or []})
    features = feature_names(ops)
    matrix = np.array([P.law_numbers(row["spec"], ops) for row in rows], dtype=float)
    labels = [row["class"] for row in rows]
    folds = P.folds_of(len(rows))
    found = curve(matrix, labels, most=most, folds=folds)
    at = {f"{int(share * 100)}%": needed(found["points"], share) for share in SHARES}
    best = max(found["points"], key=lambda point: (point["held_out"], -point["rules"]))
    chosen = needed(found["points"], SHARES[0]) or found["points"][-1]
    leaves = found["leaves"][chosen["rules"] - 1]
    if not one_a_zone:
        zones = zones_of(dex)
        by_zone = zone_folds([zones.get(row["law"], (row["law"], ""))[0] for row in rows])
        apart = curve(matrix, labels, most=most, folds=by_zone)
        found["points"] = _held_points(found["points"], apart["points"])
        made = behaviours(rows)
        named = [made["of_class"][row["class"]] for row in rows]
        told = curve(matrix, named, most=most, folds=folds)
        told_apart = curve(matrix, named, most=most, folds=by_zone)
        points = _held_points(told["points"], told_apart["points"])
        merged = {"rule": BEHAVIOUR_RULE, "count": len(made["behaviours"]),
                  "single": sum(1 for one in made["behaviours"] if one["laws"] == 1), "two_ways": made["two_ways"],
                  "behaviours": made["behaviours"], "points": points,
                  "best_held_out": _best(points, "held_out"), "best_by_zone": _best(points, "held_out_by_zone"),
                  "most_common": round(P.most_common(named), 4)}
        zoned = {"rule": ZONE_RULE, "zones": len(set(zones.get(row["law"], (row["law"], ""))[0] for row in rows)),
                 "largest": max(collections.Counter(zones.get(row["law"], (row["law"], ""))[0] for row in rows).values()),
                 "best_by_zone": _best(found["points"], "held_out_by_zone")}
    else:
        merged, zoned = None, None
    out = {"contract": CONTRACT, "rule": RULE, "laws": len(rows), "classes": len(found["labels"]),
           "terms": len(ops), "ops": ops, "most_common": round(P.most_common(labels), 4), "one_a_zone": one_a_zone,
           "single": sum(1 for count in collections.Counter(labels).values() if count == 1),
           "points": found["points"], "needed": at, "best_held_out": best, "chosen": chosen["rules"],
           "branches": branches(leaves, found["labels"], features, labels)[:BRANCHES],
           "by_class": by_class(leaves, found["labels"], labels),
           **({"by_zone": zoned, "behaviours": merged} if merged is not None else {})}
    if starts:
        per = {}
        for start in C.ORDER:
            words = [row["words"].get(start) or "?" for row in rows]
            each = curve(matrix, words, most=most, folds=folds)
            per[start] = {"words": len(each["labels"]), "most_common": round(P.most_common(words), 4),
                          "needed": {f"{int(share * 100)}%": needed(each["points"], share) for share in SHARES},
                          "best_held_out": max(each["points"], key=lambda point: (point["held_out"], -point["rules"]))}
        out["starts"] = per
        reached = [row["needed"]["90%"] for row in per.values() if row["needed"]["90%"]]
        out["starts_reached_90"] = len(reached)
        out["starts_rules_90"] = sum(int(point["rules"]) for point in reached)
    out["said"] = said(out)
    return out


def said(found: dict) -> str:
    ninety, every = (found.get("needed") or {}).get("90%"), (found.get("needed") or {}).get("100%")
    best = found.get("best_held_out") or {}
    kind = "zones, one law of each," if found.get("one_a_zone") else "classed laws"
    text = (f"{found['laws']:,} {kind} in {found['classes']:,} classes ({found['single']:,} of one), "
            f"{found['terms']:,} terms at play: ")
    text += (f"{ninety['rules']:,} rules tell 90% of the laws' classes ({ninety['held_out']:.0%} of laws held out)"
             if ninety else f"no {MOST_RULES} rules tell 90% of the laws' classes")
    text += (f", {every['rules']:,} tell them all" if every else "")
    text += (f"; held out, the best is {best.get('held_out', 0):.0%} with {best.get('rules', 0):,} rules "
             f"(the most common class alone {found['most_common']:.0%})")
    if found.get("starts_reached_90") is not None:
        text += (f"; each start's word alone: 90% told for {found['starts_reached_90']} of the 8 starts, by "
                 f"{found['starts_rules_90']:,} rules in all")
    zoned, merged = found.get("by_zone"), found.get("behaviours")
    if zoned:
        best = zoned["best_by_zone"]
        text += (f"; held out by zone ({zoned['zones']:,} zones, the largest {zoned['largest']:,} laws), the best is "
                 f"{best['held_out']:.0%} with {best['rules']:,} rules")
    if merged:
        best, apart = merged["best_held_out"], merged["best_by_zone"]
        text += (f"; the {found['classes']:,} classes are {merged['count']:,} behaviours where an unread start is "
                 f"unknown ({merged['single']:,} of one{', ' + str(merged['two_ways']) + ' starts read two ways' if merged['two_ways'] else ''}), "
                 f"held out the best {best['held_out']:.0%} with {best['rules']:,} rules, by zone "
                 f"{apart['held_out']:.0%} with {apart['rules']:,}")
    return text


SHOWN_POINTS = (1, 2, 4, 8, 16, 32)


def short(found: dict) -> dict:
    points = found.get("points") or []
    shown = [point for point in points if point["rules"] in SHOWN_POINTS]
    if points and points[-1] not in shown:
        shown.append(points[-1])
    return {"contract": found.get("contract"), "said": found.get("said"), "laws": found.get("laws"),
            "classes": found.get("classes"), "single": found.get("single"), "terms": found.get("terms"),
            "most_common": found.get("most_common"), "needed": found.get("needed"),
            "best_held_out": found.get("best_held_out"), "points": shown,
            "branches": (found.get("branches") or [])[:6],
            "starts": {start: {"words": row["words"], "most_common": row["most_common"],
                               "needed": row["needed"]["90%"], "best_held_out": row["best_held_out"]}
                       for start, row in (found.get("starts") or {}).items()},
            "starts_reached_90": found.get("starts_reached_90"), "starts_rules_90": found.get("starts_rules_90"),
            **({"by_zone": found["by_zone"]} if found.get("by_zone") else {}),
            **({"behaviours": dict(found["behaviours"], behaviours=found["behaviours"]["behaviours"][:SHOWN_BEHAVIOURS],
                                   points=[point for point in found["behaviours"]["points"]
                                           if point["rules"] in SHOWN_POINTS or point is found["behaviours"]["points"][-1]])}
               if found.get("behaviours") else {})}


def of_dex(dex: dict) -> dict:
    try:
        return {"contract": CONTRACT, "rule": RULE, "laws": short(reading(dex)),
                "zones": short(reading(dex, starts=False, one_a_zone=True))}
    except Exception as exc:  # noqa: BLE001
        return {"contract": CONTRACT, "failed": f"{type(exc).__name__}: {exc}"[:300]}


__all__ = ["FROZEN_CONTRACT", "JUDGED_CONTRACT", "WILD", "agreeing", "frozen", "judged", "matrix_of", "told_by",
           "BEHAVIOUR_RULE", "SHOWN_BEHAVIOURS", "UNKNOWN", "UNREAD", "ZONE_RULE", "agree", "behaviours", "zone_folds",
           "BRANCHES", "CONTRACT", "SHOWN_POINTS", "LEAST_LAWS", "MOST_RULES", "RULE", "SHARES", "branches", "by_class", "curve",
           "feature_names", "grow", "needed", "of_dex", "predict", "reading", "rows_of", "said", "short", "zones_of"]
