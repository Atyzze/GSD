from __future__ import annotations

import collections
import copy

from graph_scale_dynamics.observability import conditions as C

CONTRACT = "gsd-class-shadow-1"
BELOW = C.EARLY_N
SETTLED_WITHIN = C.QUARTER
UNSETTLED = "unsettled"
NOT_SETTLED, REACH_APART, BOTH, UNREAD_BELOW = "d_V not settled", "the reach grows otherwise", "both", "no 1,024"


def side_of(sides: dict, start: str) -> dict | None:
    if start in sides and start != "more_given":
        return sides[start]
    return (sides.get("more_given") or {}).get(start)


def _mean(side: dict | None, key: str) -> float | None:
    cell = (side or {}).get(key)
    value = cell.get("mean") if isinstance(cell, dict) else None
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def tested(before: dict | None, now: dict | None, *, below: int = BELOW, at: int = C.AT_N) -> dict:
    from graph_scale_dynamics.observability import law_score
    if before is None:
        return {"holds": False, "why": UNREAD_BELOW}
    d_before, d_now = _mean(before, "d_V"), _mean(now, "d_V")
    settled = d_before is not None and d_now is not None and abs(d_now - d_before) <= SETTLED_WITHIN
    reach = law_score.scale_at(before, now, int(below), int(at))
    why = None if settled and reach["holds"] else (BOTH if not settled and not reach["holds"]
                                                   else NOT_SETTLED if not settled else REACH_APART)
    return {"holds": why is None, "why": why, "d_V": [d_before, d_now], "reach": reach.get("reach"),
            "growth_d": reach.get("growth_d"), "d": reach.get("d")}


def shadowed(found: dict, by_n: dict, *, below: int = BELOW, at: int = C.AT_N) -> tuple[dict, dict]:
    from graph_scale_dynamics.observability import rung_starts
    sides_now = rung_starts.sides_of_per_start((by_n.get(at) or {}).get("per_start"))
    sides_before = rung_starts.sides_of_per_start((by_n.get(below) or {}).get("per_start")) if below in by_n else {}
    shadow = copy.deepcopy(found)
    tests = {}
    for name, cell in (shadow.get("starts") or {}).items():
        if cell.get("state") != C.IS_ANOTHER:
            continue
        found_test = tested(side_of(sides_before, name) if sides_before else None, side_of(sides_now, name),
                            below=below, at=at)
        tests[name] = found_test
        if not found_test["holds"]:
            cell["state"] = UNSETTLED
    return shadow, tests


def class_said(found: dict) -> str:
    said = C.class_name(C.class_of(found))
    unsettled = [name for name in C.names(found) if ((found.get("starts") or {}).get(name) or {}).get("state") == UNSETTLED]
    return said + (f"; unsettled on {C._listed(unsettled)}" if unsettled else "")


def read(dex: dict, *, scheme: str | None = None) -> dict:
    from graph_scale_dynamics.operations import dex_groups
    specs = {str(entry["law"]): entry.get("spec") for entry in dex.get("laws") or []}
    by_law = dex_groups.readings_by_law(dex.get("rungs") or [])
    rows, reasons, moved = [], collections.Counter(), collections.Counter()
    for law, by_n in sorted(by_law.items()):
        found = dex_groups.conditions_of_readings(by_n, specs.get(law), scheme)
        if not found:
            continue
        shadow, tests = shadowed(found, by_n)
        now, then = class_said(found), class_said(shadow)
        for test in tests.values():
            reasons[test["why"] or "holds"] += 1
        if now != then:
            moved[(now, then)] += 1
        rows.append({"law": law, "class": now, "shadow": then, "tests": tests,
                     "words": {name: cell.get("state") for name, cell in (found.get("starts") or {}).items()},
                     "shadow_words": {name: cell.get("state") for name, cell in (shadow.get("starts") or {}).items()}})
    classes_now = collections.Counter(row["class"] for row in rows)
    classes_shadow = collections.Counter(row["shadow"] for row in rows)
    another_now = sum(1 for row in rows if row["tests"])
    from graph_scale_dynamics.research import compression
    behaviours = compression.behaviours([{"class": row["class"], "words": row["words"]} for row in rows])
    in_shadow = compression.behaviours([{"class": row["shadow"], "words": row["shadow_words"]} for row in rows])
    return {"contract": CONTRACT, "laws": len(rows), "classes": len(classes_now), "classes_in_shadow": len(classes_shadow),
            "laws_moved": sum(moved.values()), "laws_with_another": another_now,
            "starts_another": sum(reasons.values()), "tests": dict(reasons),
            "behaviours": len(behaviours.get("behaviours") or []), "behaviours_in_shadow": len(in_shadow.get("behaviours") or []),
            "moves": [{"from": a, "to": b, "laws": count} for (a, b), count in moved.most_common()],
            "largest_now": classes_now.most_common(8), "largest_in_shadow": classes_shadow.most_common(8),
            "rows": rows}


__all__ = ["BELOW", "BOTH", "CONTRACT", "NOT_SETTLED", "REACH_APART", "SETTLED_WITHIN", "UNREAD_BELOW", "UNSETTLED",
           "class_said", "read", "shadowed", "side_of", "tested"]
