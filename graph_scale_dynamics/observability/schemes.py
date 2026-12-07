from __future__ import annotations

import math

from graph_scale_dynamics.observability import conditions as C

CONTRACT = "gsd-schemes-1"
FLAG = "scheme_in_force"
KINDS = ("reader", "steadier", "shaper", "classer", "judge", "zoner", "scorer", "forecaster")
ALIKE, OTHER = "alike", "other"
QUANTITIES = ("mean_degree", "giant_fraction", "d_s", "d_V", "d_B", "d_w", "reach", "kappa", "triangles_per_node")
STRUCTURE = ("mean_degree", "giant_fraction")
SIGMAS = 3.0
DEGREE_RELATIVE, DEGREE_FLOOR = 0.10, 0.05
GIANT_APART = 0.10
PROBE_TOLERANCES, PROBE_FLOOR = 1.0, 0.10
CLUMPS, TRIANGLED, FLAT, BRANCHING, WEB = "clumps", "triangled", "flat", "branching", "a web"
SHAPES = (CLUMPS, TRIANGLED, FLAT, BRANCHING, WEB)
SHAPE_FROM = ((0.6, CLUMPS), (0.2, TRIANGLED), (-0.1, FLAT), (-1.0, BRANCHING))
SHAPE_WORDS = {CLUMPS: "complete clumps: kappa near 1, every edge inside a small complete graph",
               TRIANGLED: "a lattice with triangles, as the triangular and fcc starts are built: kappa near a third",
               FLAT: "a grid or a line: kappa near 0", BRANCHING: "branching: a grid losing its squares",
               WEB: "a web with no short loops: kappa near -2 + 4 / degree"}
NO_EDGES_BELOW = 0.02
MADE_FROM_NOTHING, MADE_A_LINE, CHANGED, TO_A_LINE = 6.0, 1.0, 2.0, 0.5
APART_SHARE, NOT_LASTING = 0.5, 0.5
LATE_EACH, LATE_MOST = 1.0, 2.0
MAKES_OF = 2 * MADE_FROM_NOTHING + 6 * CHANGED + LATE_MOST

_PARTS: dict[str, dict[str, dict]] = {kind: {} for kind in KINDS}


def part(kind: str, name: str, said: str):
    if kind not in KINDS:
        raise ValueError(f"a part is one of {', '.join(KINDS)}, not {kind!r}")

    def register(function):
        if name in _PARTS[kind]:
            raise ValueError(f"the {kind} {name!r} is registered twice")
        _PARTS[kind][name] = {"name": name, "kind": kind, "said": said, "function": function}
        return function
    return register


def of(kind: str, name: str):
    try:
        return _PARTS[kind][str(name)]["function"]
    except KeyError:
        raise ValueError(f"no {kind} named {name!r}: there is {', '.join(names(kind)) or 'none'}") from None


def said(kind: str, name: str) -> str:
    of(kind, name)
    return str(_PARTS[kind][str(name)]["said"])


def names(kind: str) -> list[str]:
    return sorted(_PARTS[kind])


SCHEMES = {
    "913": {"reader": "quarter", "steadier": "none", "shaper": "none", "classer": "kept-changed-line", "judge": "conditions",
            "zoner": "class-in-term-set", "scorer": "frozen", "forecaster": "persist",
            "said": "build 913's: a start read against the calibration table within a quarter, a step other where "
                    "any start's word differs"},
    "915": {"reader": "quarter", "steadier": "margin", "shaper": "curvature", "classer": "kept-changed-line", "judge": "margin",
            "zoner": "class-in-term-set", "scorer": "makes", "forecaster": "persist",
            "said": "913's reading and classes, a step other only where a start's word differs and its numbers are "
                    "apart by more than the seeds account for; the curvature's word beside; the second score"},
    "curves": {"reader": "quarter", "steadier": "none", "shaper": "none", "classer": "kept-changed-line", "judge": "curves",
               "zoner": "class-in-term-set", "scorer": "frozen", "forecaster": "persist",
               "said": "904 to 912's judge: the chain from empty alone, its curves over the sizes"},
    "half": {"reader": "half", "steadier": "margin", "shaper": "curvature", "classer": "kept-changed-line", "judge": "margin",
             "zoner": "class-in-term-set", "scorer": "makes", "forecaster": "persist",
             "said": "915's with a start its own within a half, not a quarter: a tesseract thinned by an eighth is "
                     "kept"},
    "coarse": {"reader": "quarter", "steadier": "margin", "shaper": "curvature", "classer": "role", "judge": "margin", "zoner": "class",
               "scorer": "makes", "forecaster": "persist",
               "said": "915's with a class its role alone and a zone a class over every term set"},
    "916": {"reader": "quarter", "steadier": "margin", "shaper": "curvature", "classer": "settled", "judge": "margin",
            "zoner": "settled-class-in-term-set", "scorer": "makes", "forecaster": "persist",
            "said": "915's reading and judge; a class only the words that hold at two sizes: what empty and random "
                    "make, which lattices are kept, what the rest end as; a start whose word differs one size up is "
                    "unsettled and names nothing"},
}
DEFAULT = "913"
UNSETTLED = "unsettled"


def scheme(name: str | None) -> dict:
    name = DEFAULT if name is None else str(name)
    if name not in SCHEMES:
        raise ValueError(f"no scheme named {name!r}: there is {', '.join(sorted(SCHEMES))}")
    found = dict(SCHEMES[name], name=name)
    for kind in KINDS:
        of(kind, found[kind])
    return found


def in_force(state: dict | None) -> str:
    found = (((state or {}).get("plan") or {}).get("search") or {}).get("scheme")
    return DEFAULT if found is None else str(scheme(found)["name"])


def here(repo) -> str:
    getter = getattr(repo, "get_flag", None)
    found = getter(FLAG, "") if callable(getter) else ""
    return str(found) if found in SCHEMES else DEFAULT


def keep(repo, state: dict | None) -> str:
    name = in_force(state)
    getter, setter = getattr(repo, "get_flag", None), getattr(repo, "set_flag", None)
    if callable(getter) and callable(setter) and getter(FLAG, "") != name:
        setter(FLAG, name)
    return name


def described(name: str | None = None) -> dict:
    found = scheme(name)
    return {"contract": CONTRACT, "name": found["name"], "said": found["said"],
            "parts": {kind: {"name": found[kind], "said": said(kind, found[kind])} for kind in KINDS}}


def catalogue() -> dict:
    return {"contract": CONTRACT, "kinds": list(KINDS), "default": DEFAULT,
            "parts": {kind: {name: said(kind, name) for name in names(kind)} for kind in KINDS},
            "schemes": {name: described(name) for name in sorted(SCHEMES)}}


@part("reader", "quarter", "a lattice start reads its own where each probe is within a quarter of the calibration "
                           "table's untouched reading at that size (913)")
def read_quarter() -> dict | None:
    return None


@part("reader", "half", "the same within a half: a lattice thinned a little still reads its own")
def read_half() -> dict | None:
    from graph_scale_dynamics.observability import catalogue as K
    return dict(K.rule(), own_within=0.5)


def conditions(name: str | None, chains: dict | None, at_n: int = C.AT_N, *, wanted: float | None = None,
               refs: dict | None = None) -> dict | None:
    return C.of_chains(chains, int(at_n), wanted=wanted, refs=refs, given=of("reader", scheme(name)["reader"])())


def _number(block, key: str = "mean") -> float | None:
    value = block.get(key) if isinstance(block, dict) else None
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) \
        else None


def numbers_of_side(side: dict | None) -> dict[str, list]:
    out = {}
    for quantity in QUANTITIES:
        mean = _number((side or {}).get(quantity))
        if mean is not None:
            spread = _number((side or {}).get(quantity), "se")
            out[quantity] = [round(mean, 5), None if spread is None else round(spread, 5)]
    return out


def numbers_of(chains: dict | None, at_n: int) -> dict | None:
    rung = next((r for r in (chains or {}).get("rungs") or [] if int(r.get("n") or 0) == int(at_n)), None)
    if rung is None:
        return None
    return {"n": int(at_n), "starts": {name: numbers_of_side(side) for name, side in sorted(C.sides_of(rung).items())}}


def enriched(name: str | None, chains: dict | None, at_n: int = C.AT_N, *, wanted: float | None = None,
             refs: dict | None = None) -> dict | None:
    found = conditions(name, chains, at_n, wanted=wanted, refs=refs)
    if not found:
        return None
    numbers = numbers_of(chains, at_n) or {"starts": {}}
    sizes = sorted(int(r.get("n") or 0) for r in (chains or {}).get("rungs") or [] if int(r.get("n") or 0) < int(at_n))
    before = conditions(name, chains, sizes[-1], wanted=wanted, refs=refs) if sizes else None
    found["numbers"] = numbers["starts"]
    found["shapes"] = shapes(name, numbers)
    found["below"] = None if not before else {"n": sizes[-1], "states": {start: cell["state"]
                                                                        for start, cell in before["starts"].items()}}
    found["scheme"] = scheme(name)["name"]
    return found


def reading_of(found: dict | None) -> dict | None:
    if not found:
        return None
    return {"conditions": found, "numbers": {"n": found.get("n"), "starts": found.get("numbers") or {}}}


@part("steadier", "none", "a law read again is classed from its new reading alone")
def steady_none(found: dict | None, before: dict | None) -> dict | None:
    return found


@part("steadier", "margin", "a start whose word differs from the reading recorded before keeps the recorded word "
                            "where its numbers are inside their margins of the recorded ones: a law on a threshold "
                            "is classed the same on a second reading")
def steady_by_margin(found: dict | None, before: dict | None) -> dict | None:
    if not found or not before or not found.get("numbers") or not before.get("numbers"):
        return found
    out, kept = dict(found, starts=dict(found["starts"])), []
    for name, cell in found["starts"].items():
        was = (before.get("starts") or {}).get(name)
        if was is None or was["state"] == cell["state"]:
            continue
        if not apart(before["numbers"].get(name) or {}, found["numbers"].get(name) or {}, int(found.get("n") or C.AT_N)):
            out["starts"][name] = dict(was)
            kept.append(name)
    if kept:
        out["steadied"] = kept
    return out


def steadied(name: str | None, found: dict | None, before: dict | None) -> dict | None:
    return of("steadier", scheme(name)["steadier"])(found, before)


@part("shaper", "none", "no word for a start's shape")
def shape_none(numbers: dict | None) -> str | None:
    return None


@part("shaper", "curvature", "the mean curvature of a start's edges as one of five words: complete clumps near 1, a "
                             "lattice with triangles near a third, a grid or a line near 0, branching below it, a web "
                             "with no short loops near -1.4; the one probe that reads at 64 and 256")
def shape_by_curvature(numbers: dict | None) -> str | None:
    kappa, degree = (numbers or {}).get("kappa"), (numbers or {}).get("mean_degree")
    if not kappa or (degree and degree[0] < NO_EDGES_BELOW):
        return None
    return next((word for least, word in SHAPE_FROM if kappa[0] >= least), WEB)


def shapes(name: str | None, numbers: dict | None) -> dict[str, str | None]:
    shaper = of("shaper", scheme(name)["shaper"])
    return {start: shaper(found) for start, found in ((numbers or {}).get("starts") or {}).items()}


@part("classer", "kept-changed-line", "what a law keeps, changes or turns into a line, lattice by lattice (913)")
def class_by_lattice(found: dict | None) -> list:
    return C.class_of(found)


@part("classer", "role", "a law's role alone: grows, changes, turns into a line, makes a line, keeps, or nothing reads")
def class_by_role(found: dict | None) -> list:
    return [C.role(found)]


def above_of(found: dict | None) -> dict:
    return ((found or {}).get("above") or {}).get("states") or {}


def settled(found: dict | None) -> dict | None:
    above = above_of(found)
    if not found or not above:
        return found
    starts = {}
    for name, cell in (found.get("starts") or {}).items():
        later = above.get(name)
        starts[name] = cell if later is None or later == cell["state"] else dict(cell, state=UNSETTLED, was=cell["state"],
                                                                                 then=later)
    return dict(found, starts=starts)


def unsettled(found: dict | None) -> list[str]:
    view = settled(found) or {}
    return [name for name in C.names(view) if (view.get("starts") or {})[name]["state"] == UNSETTLED]


@part("classer", "settled", "only the words that hold at the size above: what empty and random make, which lattices "
                            "are kept, what the rest end as; a start whose word differs one size up names nothing")
def class_settled(found: dict | None) -> list:
    view = settled(found) or {}
    if C.refused_names(found):
        return [C.UNREAD_CLASS, [], [], []]
    starts = view.get("starts") or {}
    made = sorted({cell["state"] for name, cell in starts.items()
                   if name in C.TWINS and cell["state"] in (C.IS_LINE, C.IS_ANOTHER)})
    held = [name for name in C.names(view) if name not in C.TWINS and C.kept(starts[name])]
    ends = sorted({cell["state"] for name, cell in starts.items()
                   if name not in C.TWINS and cell["state"] in (C.IS_LINE, C.IS_ANOTHER)})
    return [C.role(view), made, held, ends]


def settled_name(key: list) -> str:
    role, made, held, ends = key
    if role == C.UNREAD_CLASS:
        return C.ROLE_WORDS[C.UNREAD_CLASS]
    parts = []
    if C.IS_ANOTHER in made:
        parts.append("makes more than a line from empty or random")
    elif C.IS_LINE in made:
        parts.append("makes a line from empty or random")
    if held:
        parts.append(f"keeps {C._listed(held)}")
    if ends == [C.IS_LINE, C.IS_ANOTHER]:
        parts.append("the rest a line or another dimension")
    elif ends == [C.IS_ANOTHER]:
        parts.append("the rest another dimension")
    elif ends == [C.IS_LINE]:
        parts.append("the rest a line")
    return "; ".join(parts) if parts else "nothing holds at both sizes"


def class_of(name: str | None, found: dict | None) -> list:
    return of("classer", scheme(name)["classer"])(found)


def class_name(key: list) -> str:
    if len(key) == 4:
        return settled_name(key)
    return C.class_name(key) if len(key) > 1 or key[0] == C.NO_START_READS else C.ROLE_WORDS[key[0]]


def named(name: str | None, found: dict | None) -> str:
    return class_name(class_of(name, found))


def _tolerance(quantity: str, n: int) -> float:
    from graph_scale_dynamics.observability import law_score as L
    found = L.margin(quantity, max(int(n), L.LADDER[0]))
    return float(found) if found is not None else float(L.tau())


def margin_of(quantity: str, a: list, b: list, n: int) -> float:
    spreads = [float(x[1]) for x in (a, b) if x[1] is not None]
    noise = SIGMAS * math.sqrt(sum(s * s for s in spreads)) if spreads else 0.0
    size = max(abs(float(a[0])), abs(float(b[0])))
    if quantity == "mean_degree":
        floor = max(DEGREE_FLOOR, DEGREE_RELATIVE * size)
    elif quantity == "giant_fraction":
        floor = GIANT_APART
    else:
        floor = max(PROBE_FLOOR, PROBE_TOLERANCES * _tolerance(quantity, n) * size)
    return max(noise, floor)


def apart(a: dict, b: dict, n: int) -> list[dict]:
    out = []
    for quantity in STRUCTURE + C.SPACE_PROBES:
        if quantity in a and quantity in b:
            gap, margin = abs(a[quantity][0] - b[quantity][0]), margin_of(quantity, a[quantity], b[quantity], n)
            if gap > margin:
                out.append({"what": quantity, "centre": a[quantity][0], "other": b[quantity][0],
                            "margin": round(margin, 4)})
    return out


def _conditions_and_numbers(reading: dict | None) -> tuple[dict, dict, int | None]:
    reading = reading or {}
    return ((reading.get("conditions") or {}).get("starts") or {}, (reading.get("numbers") or {}).get("starts") or {},
            (reading.get("numbers") or {}).get("n") or (reading.get("conditions") or {}).get("n"))


@part("judge", "conditions", "a step is other where any of the eight starts is in another state than the centre's; "
                             "the curves decide where no condition is read (913)")
def judge_by_conditions(centre: dict | None, other: dict | None) -> tuple[str | None, str]:
    if (centre or {}).get("conditions") and (other or {}).get("conditions"):
        same, why = C.alike(centre["conditions"], other["conditions"])
        if same is not None:
            return (ALIKE if same else OTHER), why
    return judge_by_curves(centre, other)


@part("judge", "curves", "a step is other where a curve of the chain from empty differs in form, or by more than "
                         "twice what the seeds tell apart at the largest size read (904 to 912)")
def judge_by_curves(centre: dict | None, other: dict | None) -> tuple[str | None, str]:
    from graph_scale_dynamics.observability import likeness
    found = likeness.alike(centre, other)
    return (None if found["alike"] is None else ALIKE if found["alike"] else OTHER), found["why"]


@part("judge", "margin", "a start differs between two laws only where its word differs and a number both read is "
                         "apart by more than three of the seeds' standard errors and its floor (a tenth of the mean "
                         "degree, a tenth of the graph in the largest piece, a probe's own tolerance); a word that "
                         "differs on numbers inside their margins is a threshold a law sits on, not an edge")
def judge_by_margin(centre: dict | None, other: dict | None) -> tuple[str | None, str]:
    ours, our_numbers, n = _conditions_and_numbers(centre)
    theirs, their_numbers, _n = _conditions_and_numbers(other)
    both = [name for name in C.ORDER if name in ours and name in theirs]
    if not both or not our_numbers or not their_numbers:
        return judge_by_conditions(centre, other)
    differing, on_a_threshold = [], []
    for name in both:
        if ours[name]["state"] == theirs[name]["state"]:
            continue
        found = apart(our_numbers.get(name) or {}, their_numbers.get(name) or {}, int(n or C.AT_N))
        if found:
            first = found[0]
            differing.append(f"{C.said(name)} {ours[name]['state']} to {theirs[name]['state']} ({first['what']} "
                             f"{first['centre']:g} against {first['other']:g}, margin {first['margin']:g})")
        else:
            on_a_threshold.append(f"{C.said(name)} {ours[name]['state']} to {theirs[name]['state']}")
    if differing:
        return OTHER, "; ".join(differing)
    if on_a_threshold:
        return ALIKE, ("every start alike: " + "; ".join(on_a_threshold)
                       + " in word only, their numbers inside their margins")
    return ALIKE, f"all {len(both)} starts in the centre's state"


def judged(name: str | None, centre: dict | None, other: dict | None) -> tuple[str | None, str]:
    return of("judge", scheme(name)["judge"])(centre, other)


def needs_numbers(name: str | None) -> bool:
    return scheme(name)["judge"] == "margin"


@part("zoner", "class-in-term-set", "a candidate zone is one class inside one term set; a class that keeps a lattice "
                                    "is parked (913)")
def zone_by_class_in_term_set(found: dict[str, dict], families: dict[str, str], best: dict[str, int] | None,
                              key_of=None) -> dict:
    return C.consolidated(found, families, best, key_of=key_of, name_of=class_name)


@part("zoner", "settled-class-in-term-set", "a candidate zone is one settled class inside one term set; a class that "
                                            "only keeps, or in which nothing holds at both sizes, is parked")
def zone_by_settled_class(found: dict[str, dict], families: dict[str, str], best: dict[str, int] | None,
                          key_of=None) -> dict:
    return C.consolidated(found, families, best, key_of=key_of or class_settled, name_of=class_name)


@part("zoner", "class", "a candidate zone is one class over every term set")
def zone_by_class(found: dict[str, dict], families: dict[str, str], best: dict[str, int] | None,
                  key_of=None) -> dict:
    return C.consolidated(found, {law: "every term set" for law in families}, best, key_of=key_of,
                          name_of=class_name)


def zoned(name: str | None, found: dict[str, dict], families: dict[str, str], best: dict[str, int] | None = None) -> dict:
    held = scheme(name)
    return of("zoner", held["zoner"])(found, families, best, of("classer", held["classer"]))


@part("scorer", "frozen", "the score a law was recorded with: points for probes that settle between sizes (the frozen "
                          "source, observability/law_score.py)")
def score_frozen(law: dict) -> dict:
    recorded = law.get("recorded")
    return {"score": None if recorded is None else float(recorded), "of": 27.0, "parts": {}}


def _below(found: dict) -> dict[str, str]:
    return ((found.get("below") or {}).get("states")) or {}


@part("scorer", "makes", "what a law makes or changes at the largest size read: 6 for a start from empty or random "
                         "that reads above a line, 1 where it makes a line, 2 for a lattice changed into another "
                         "dimension, a half for one turned into a line, nothing for a lattice kept; half of each "
                         "where d_s and d_V are apart or the size below did not read the same state; and 1, to 2 at "
                         "most, for each such start the size below read otherwise: it shows late")
def score_makes(law: dict) -> dict:
    top = law.get("conditions")
    if not top:
        return {"score": None, "of": MAKES_OF, "parts": {}}
    below, parts, late = _below(top), {}, []
    for name, cell in top["starts"].items():
        twin = name in C.TWINS
        points = ((MADE_FROM_NOTHING if twin else CHANGED) if cell["state"] == C.IS_ANOTHER else
                  (MADE_A_LINE if twin else TO_A_LINE) if cell["state"] == C.IS_LINE else 0.0)
        if points:
            if C.APART in (cell.get("flags") or []):
                points *= APART_SHARE
            if below.get(name) != cell["state"]:
                points *= NOT_LASTING
                if name in below:
                    late.append(name)
            parts[name] = round(points, 2)
    if late:
        parts["late"] = min(LATE_MOST, LATE_EACH * len(late))
    return {"score": round(sum(parts.values()), 2), "of": MAKES_OF, "parts": parts, "late": late}


def scored(name: str | None, law: dict) -> dict:
    return of("scorer", scheme(name)["scorer"])(law)


def both_scores(law: dict) -> dict:
    return {"frozen": score_frozen(law), "makes": score_makes(law)}


@part("forecaster", "persist", "a start's state at the next size is its state at the largest size read")
def forecast_persist(by_n: dict[int, dict], name: str, target: int, reader: str = "quarter", **_given) -> str | None:
    sizes = sorted(n for n in by_n if n < int(target) and name in (by_n[n].get("conditions") or {}))
    return None if not sizes else by_n[sizes[-1]]["conditions"][name]["state"]


def _extended(by_n: dict[int, dict], name: str, target: int) -> dict | None:
    sizes = sorted(n for n in by_n if n < int(target) and (by_n[n].get("numbers") or {}).get(name))
    if not sizes:
        return None
    last = by_n[sizes[-1]]["numbers"][name]
    before = by_n[sizes[-2]]["numbers"][name] if len(sizes) > 1 else {}
    side = {}
    for quantity, (value, _spread) in last.items():
        if quantity in before:
            steps = math.log(int(target) / sizes[-1]) / math.log(sizes[-1] / sizes[-2])
            value = value + (value - before[quantity][0]) * steps
            if quantity == "giant_fraction":
                value = min(1.0, max(0.0, value))
            if quantity == "mean_degree":
                value = max(0.0, value)
        side[quantity] = {"mean": value}
    return side


@part("forecaster", "trend", "each number a start reads at the two largest sizes below is carried on along its line "
                             "in log N to the next size, and the start read there as any start is; where one size "
                             "is read, the state stays")
def forecast_trend(by_n: dict[int, dict], name: str, target: int, reader: str = "quarter", *, wanted=None,
                   refs: dict | None = None) -> str | None:
    side = _extended(by_n, name, target)
    sizes = sorted(n for n in by_n if n < int(target) and name in (by_n[n].get("conditions") or {}))
    if side is None or not sizes:
        return forecast_persist(by_n, name, target)
    last = by_n[sizes[-1]]["conditions"][name]
    if last["did"] in (C.UNTOUCHED, C.FULL, C.EMPTIED, C.NOTHING):
        return last["state"]
    side["moved"] = {"median": last.get("moved")}
    side["ended_at_cap"] = {"seeds": 0, "of": 1}
    return C.of_start(name, side, int(target), wanted=wanted, refs=refs, given=of("reader", reader)())["state"]


def forecast(name: str | None, by_n: dict[int, dict], start: str, target: int, *, by: str | None = None,
             **given) -> str | None:
    found = scheme(name)
    return of("forecaster", by or found["forecaster"])(by_n, start, int(target), found["reader"], **given)


def told_from(name: str | None, by_n: dict[int, dict], start: str, target: int, **given) -> int | None:
    actual = ((by_n.get(int(target)) or {}).get("conditions") or {}).get(start)
    if actual is None:
        return None
    sizes = sorted(n for n in by_n if n < int(target) and start in (by_n[n].get("conditions") or {}))
    told = None
    for size in reversed(sizes):
        upto = {n: by_n[n] for n in by_n if n <= size}
        if forecast(name, upto, start, target, **given) != actual["state"]:
            break
        told = size
    return told


def late_starts(name: str | None, by_n: dict[int, dict], target: int, **given) -> list[str]:
    actual = (by_n.get(int(target)) or {}).get("conditions") or {}
    below = {n: by_n[n] for n in by_n if n < int(target)}
    if not below:
        return []
    return [start for start in C.ORDER if start in actual
            and forecast(name, below, start, target, **given) not in (None, actual[start]["state"])]


def by_size(name: str | None, chains: dict | None, *, wanted: float | None = None, refs: dict | None = None) -> dict:
    out = {}
    for rung in (chains or {}).get("rungs") or []:
        n = int(rung.get("n") or 0)
        found = conditions(name, chains, n, wanted=wanted, refs=refs)
        if found:
            out[n] = {"conditions": found["starts"], "numbers": (numbers_of(chains, n) or {}).get("starts") or {}}
    return out


__all__ = ["ALIKE", "CONTRACT", "DEFAULT", "KINDS", "MAKES_OF", "OTHER", "QUANTITIES", "SCHEMES", "SHAPES",
           "SHAPE_WORDS", "apart", "both_scores", "by_size", "catalogue", "class_name", "class_of", "conditions",
           "described", "enriched", "forecast", "here", "keep", "reading_of", "steadied", "FLAG", "in_force", "judged", "late_starts", "margin_of", "names", "needs_numbers",
           "numbers_of", "numbers_of_side", "of", "part", "said", "scheme", "scored", "shapes", "told_from", "zoned"]
