from __future__ import annotations

from graph_scale_dynamics.observability import law_score as L
from graph_scale_dynamics.observability.reading_comparison import apart, compare, shared_starts, sides_of
from graph_scale_dynamics.domain.names import SPACE_PROBES, TWINS as NEVER_MOVED

CONTRACT = "gsd-fingerprint-2"
AT_N = 4096
POINTS = 3
PROBES = L.PROBES
EMPTY, CAP, UNMOVED, MOVED, UNREAD = "empty", "cap", "unmoved", "moved", "unread"
STATES = (EMPTY, CAP, UNMOVED, MOVED, UNREAD)
NONE, LOST, APPEARS, STEADY, RISING, FALLING, TURNING = ("none", "lost", "appears", "steady", "rising", "falling",
                                                         "turning")
TRENDS = (NONE, LOST, APPEARS, STEADY, RISING, FALLING, TURNING)
EMPTY_BELOW = 0.05
TOLERANCE_AT = L.LADDER[2]
DIGITS = 3
LADDER_SHOWN = 4
QUARTER = 0.25


def tolerance(probe: str, table: dict | None = None) -> float:
    found = L.margin(probe, TOLERANCE_AT, table)
    return float(found) if found is not None else float(L.tau(table))


def _mean(block) -> float | None:
    value = (block or {}).get("mean") if isinstance(block, dict) else None
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def state_of(name: str, side: dict | None) -> str:
    side = side or {}
    capped = side.get("ended_at_cap") or {}
    if int(capped.get("of") or 0) and 2 * int(capped.get("seeds") or 0) > int(capped["of"]):
        return CAP
    degree = _mean(side.get("mean_degree"))
    if degree is None:
        return UNREAD
    if degree < EMPTY_BELOW:
        return EMPTY
    moved = (side.get("moved") or {}).get("median")
    if name not in NEVER_MOVED and isinstance(moved, (int, float)) and float(moved) == 0.0:
        return UNMOVED
    return MOVED


def _read(side: dict | None, probe: str) -> float | None:
    value = L.reading((side or {}).get(probe))
    return None if value is None else round(float(value), DIGITS)


def quarter(value: float | None) -> str | None:
    if value is None:
        return None
    whole = round(float(value))
    if abs(float(value) - whole) <= QUARTER:
        return str(int(whole))
    below = int(float(value) // 1)
    return f"{below}-{below + 1}"


def readout(top: dict | None) -> dict | None:
    read = sorted(v for v in (_read(top, probe) for probe in SPACE_PROBES) if v is not None)
    if not read:
        return None
    middle = read[len(read) // 2] if len(read) % 2 else (read[len(read) // 2 - 1] + read[len(read) // 2]) / 2.0
    apart = read[-1] - read[0] > QUARTER
    return {"d": round(middle, DIGITS), "step": None if apart else quarter(middle),
            **({"apart": [read[0], read[-1]]} if apart else {})}


def _step(a: float, b: float, allowed: float) -> int:
    gap = (float(b) - float(a)) / max(abs(float(a)), abs(float(b)), 1e-12)
    return 0 if abs(gap) <= allowed else 1 if gap > 0 else -1


def trend_of(values: list, allowed: float) -> dict:
    if not values or values[-1] is None:
        return {"trend": LOST if any(v is not None for v in values[:-1]) else NONE, "at": None, "points": 0}
    run = [values[-1]]
    for value in reversed(values[:-1]):
        if value is None:
            break
        run.insert(0, value)
    steps = [_step(a, b, allowed) for a, b in zip(run, run[1:], strict=False)]
    trend = (APPEARS if len(run) < POINTS else STEADY if not any(steps) else RISING if min(steps) >= 0
             else FALLING if max(steps) <= 0 else TURNING)
    return {"trend": trend, "at": values[-1], "points": len(run)}


def steady_from(sizes: list[int], values: list, allowed: float) -> int | None:
    if not values or values[-1] is None:
        return None
    since = sizes[-1]
    for index in range(len(values) - 1, 0, -1):
        if values[index - 1] is None or _step(values[index - 1], values[index], allowed):
            break
        since = sizes[index - 1]
    return int(since)


def of_chains(chains: dict | None, at_n: int = AT_N, table: dict | None = None) -> dict | None:
    by_n = {int(r.get("n") or 0): r for r in (chains or {}).get("rungs") or [] if int(r.get("n") or 0) <= int(at_n)}
    if at_n not in by_n:
        return None
    every = sorted(by_n)
    sizes = every[-POINTS:]
    sides = {n: sides_of(by_n[n]) for n in every}
    starts = {}
    for name in sorted(sides[at_n]):
        top = sides[at_n][name]
        degree = _mean(top.get("mean_degree"))
        probes = {}
        for probe in PROBES:
            allowed = tolerance(probe, table)
            read = [_read(sides[n].get(name), probe) for n in every]
            found = trend_of(read[-POINTS:], allowed)
            probes[probe] = dict(found, values=read[-POINTS:],
                                 since=steady_from(every, read, allowed) if found["trend"] == STEADY else None)
        shown = every[-LADDER_SHOWN:]
        starts[name] = {"state": state_of(name, top), "degree": None if degree is None else round(degree, DIGITS),
                        "probes": probes,
                        "lit": [sum(1 for probe in PROBES if _read(sides[n].get(name), probe) is not None) for n in shown],
                        "readout": readout(top)}
    return {"contract": CONTRACT, "n": int(at_n), "sizes": [int(n) for n in sizes],
            "ladder": [int(n) for n in every[-LADDER_SHOWN:]], "starts": starts}


def compared(a: dict | None, b: dict | None) -> list[str]:
    return list(shared_starts(a, b))


def alike(a: dict | None, b: dict | None, table: dict | None = None) -> tuple[bool | None, str]:
    found = compare(a, b, PROBES, lambda probe: tolerance(probe, table), trends=True)
    if not found.names:
        return None, "no start read on both"
    if not found.same_size:
        return None, f"read to N={int(a.get('n') or 0):,} and to N={int(b.get('n') or 0):,}: not compared"
    for diff in found.differences:
        name, what, x, y = (diff[k] for k in ('start', 'what', 'recorded', 'read'))
        if what == 'state':
            return False, f"the {name} start ends {x} on one and {y} on the other"
        if what.endswith(' trend'):
            return False, f"{what.removesuffix(' trend')} on the {name} start is {x} on one and {y} on the other"
        if x is None or y is None:
            return False, f"{what} on the {name} start reads on only one"
        return False, (f"{what} on the {name} start reads {float(x):.2f} and {float(y):.2f}, "
                       f"more than {diff['tolerance']:.0%} apart")
    if found.missing:
        return None, "incomplete probe record"
    sizes = ", ".join(f"{int(n):,}" for n in (a or {}).get("sizes") or [])
    return True, f"every probe of every start keeps one trend and one level over N={sizes}"


def gathered(laws: list[str], prints: dict[str, dict], table: dict | None = None) -> list[list[str]]:
    parent = {law: law for law in laws}

    def root(law: str) -> str:
        while parent[law] != law:
            parent[law] = parent[parent[law]]
            law = parent[law]
        return law

    for index, a in enumerate(laws):
        for b in laws[index + 1:]:
            if root(a) != root(b) and alike(prints[a], prints[b], table)[0]:
                parent[root(a)] = root(b)
    out: dict[str, list[str]] = {}
    for law in laws:
        out.setdefault(root(law), []).append(law)
    return sorted((sorted(members) for members in out.values()), key=lambda m: (-len(m), m[0]))


def words(print_: dict | None) -> str:
    starts = (print_ or {}).get("starts") or {}
    said = []
    for name in sorted(starts):
        cell = starts[name]
        read = [f"{probe} {found['trend']}" + (f" at {found['at']:g}" if found.get("at") is not None else "")
                for probe, found in cell["probes"].items() if found["trend"] != NONE]
        said.append(f"{name}: {cell['state']}" + (f", {', '.join(read)}" if read else ", no probe reads"))
    return "; ".join(said)


def consolidated(prints: dict[str, dict], families: dict[str, str], table: dict | None = None) -> dict:
    laws = sorted(law for law in prints if prints[law] and law in families)
    classes = gathered(laws, prints, table)
    class_of = {law: number + 1 for number, members in enumerate(classes) for law in members}
    zones = []
    for family in sorted(set(families[law] for law in laws)):
        for members in gathered([law for law in laws if families[law] == family], prints, table):
            zones.append({"family": family, "laws": members, "class": class_of[members[0]]})
    zones.sort(key=lambda z: (-len(z["laws"]), z["laws"][0]))
    for number, zone in enumerate(zones):
        zone["number"] = number + 1
    return {"contract": CONTRACT, "n": AT_N, "laws": len(laws), "families": len(set(families[law] for law in laws)),
            "zones": zones,
            "classes": [{"number": number + 1, "laws": len(members),
                         "families": len({families[law] for law in members}), "of": members[0]}
                        for number, members in enumerate(classes)],
            "alone": sum(1 for zone in zones if len(zone["laws"]) == 1)}


def differs(recorded: dict | None, ours: dict | None, *, relative: float = 1e-6) -> list[dict]:
    found = compare(recorded, ours, PROBES, lambda _: relative, trends=True, scale_floor=1.0, any_size=True)
    return [{k: v for k, v in row.items() if k != "tolerance"} for row in apart(found)]


__all__ = ["APPEARS", "AT_N", "CAP", "CONTRACT", "EMPTY", "FALLING", "LADDER_SHOWN", "LOST", "MOVED", "NONE", "POINTS",
           "PROBES", "QUARTER", "RISING", "SPACE_PROBES", "STATES", "STEADY", "TRENDS", "TURNING", "UNMOVED", "UNREAD",
           "alike", "compared", "consolidated", "differs", "gathered", "of_chains", "quarter", "readout", "sides_of",
           "state_of", "steady_from", "tolerance", "trend_of", "words"]
