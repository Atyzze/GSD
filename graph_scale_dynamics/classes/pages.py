from __future__ import annotations

import collections
import json
import statistics

from graph_scale_dynamics.classes import links, nearest, regions
from graph_scale_dynamics.classes.reader import NOT_READ
from graph_scale_dynamics.observability.central_held import by_law
from graph_scale_dynamics.research import class_limits, limit_sweep

CONTRACT = "gsd-class-pages-6"
LIST, PAGE = "class_list", "class_page"
QUANTITIES = ("mean_degree", "giant_fraction", "d_s", "d_V", "d_B", "d_w")
FAR, FROM_LAWS, ERRORS, NARROW, FROM_N = 3.0, 8, 3.0, 0.02, 1024
FITS_NAMED, TAGS_SHOWN = 12, 24
SAID = {"whole": "a class is what each of a law's eight starts ends as, each word the same at two sizes; a law with a start that was not read "
                 "has no class yet and stands beside the ones it fits",
        "far": f"a law stands apart where, at its largest size from {FROM_N:,}, a start's value lies more than {FAR:g} times the middle half's "
               f"width outside that half (a width of {NARROW:.0%} of the middle at the least), {FROM_LAWS} laws or more of the class read there, "
               f"and more than {ERRORS:g} of its own errors; its row says where it lies the most of those widths outside, the rest in its last column",
        "near": nearest.SAID, "links": links.SAID, "region": regions.SAID}


def fits(words: dict, other: dict) -> bool:
    return all(word in NOT_READ or word == other.get(start) for start, word in words.items())


def term_said(term: dict) -> str:
    params = ", ".join(f"{key}={value}" for key, value in sorted((term.get("params") or {}).items()))
    return str(term.get("op")) + (f" {params}" if params else "")


def spread(values: list[float]) -> dict:
    return {"laws": len(values), "least": min(values), "middle": statistics.median(values), "most": max(values)}


def _number(value) -> float | None:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def terms_of(specs: dict[str, dict]) -> list[dict]:
    held: dict[str, list[float]] = collections.defaultdict(list)
    for spec in specs.values():
        for term in spec.get("terms") or []:
            weight = _number((term.get("coeff") or {}).get("c0"))
            held[term_said(term)].append(0.0 if weight is None else weight)
    return [{"term": term, "weights": spread(weights)} for term, weights in
            sorted(held.items(), key=lambda one: (-len(one[1]), one[0]))]


def dynamics_of(specs: dict[str, dict]) -> dict:
    zero = [law for law, spec in specs.items() if (spec.get("dynamics") or {}).get("zero_temperature")]
    out: dict = {"laws": len(specs), "zero_temperature": len(zero)}
    for name, held in (("beta", [spec for law, spec in specs.items() if law not in set(zero)]), ("locality", list(specs.values()))):
        values = [value for spec in held if (value := _number((spec.get("dynamics") or {}).get(name))) is not None]
        if values:
            out[name] = spread(values)
    swaps = [value for spec in specs.values()
             if (value := _number(((spec.get("dynamics") or {}).get("move_mix") or {}).get("swap"))) is not None]
    return dict(out, **({"swap": spread(swaps)} if swaps else {}))


def deepest(rungs) -> dict[tuple[str, int], dict]:
    out: dict[tuple[str, int], dict] = {}
    for row in rungs:
        key = (str(row["law"]), int(row["n"]))
        if row.get("per_start") and int(row.get("seeds") or 0) >= int((out.get(key) or {}).get("seeds") or 0):
            out[key] = row
    return out


def starts_of(laws: list[str], read: dict[tuple[str, int], dict], sizes: list[int]) -> tuple[dict, list[dict]]:
    out: dict[str, dict[str, dict]] = {}
    apart: list[dict] = []
    top = {law: max((n for one, n in read if one == law), default=None) for law in laws}
    for n in sizes:
        cells: dict[tuple[str, str], list[tuple[str, float, float]]] = collections.defaultdict(list)
        for law in laws:
            for start, found in ((read.get((law, n)) or {}).get("per_start") or {}).items():
                for quantity in QUANTITIES:
                    value, error = (list((found or {}).get(quantity) or []) + [None, None])[:2]
                    if _number(value) is not None:
                        cells[(str(start), quantity)].append((law, float(value), _number(error) or 0.0))
        for (start, quantity), held in cells.items():
            values = [value for _law, value, _error in held]
            out.setdefault(start, {}).setdefault(str(n), {})[quantity] = spread(values)
            if len(values) < FROM_LAWS or n < FROM_N:
                continue
            low, middle, high = statistics.quantiles(values, n=4)
            room = FAR * max(high - low, NARROW * max(1.0, abs(middle)))
            for law, value, error in held:
                out_by = max(low - value, value - high)
                if top[law] == n and out_by > max(room, ERRORS * error):
                    apart.append({"law": law, "start": start, "n": n, "what": quantity, "value": value, "middle": middle, "widths": round(out_by * FAR / room, 2)})
    return out, a_row_a_law(apart)


def a_row_a_law(apart: list[dict]) -> list[dict]:
    by_law: dict[str, list[dict]] = collections.defaultdict(list)
    for one in sorted(apart, key=lambda one: (-one["widths"], one["start"], one["what"])):
        by_law[one["law"]].append(one)
    rows = [dict(found[0], also=[{key: one[key] for key in ("start", "what", "value", "middle")} for one in found[1:]]) for found in by_law.values()]
    return sorted(rows, key=lambda row: (-len(row["also"]), -row["widths"], row["law"]))


def of_the_table(row: dict, held: dict[str, dict]) -> dict:
    group = (row.get("groups") or [{}])[0]
    return {"centre": row.get("centre"), "regions": list(row.get("regions") or []),
            "tags": dict(list((row.get("tags") or {}).items())[:TAGS_SHOWN]), "held": held.get(str(row.get("centre"))) or {},
            "signatures": len(row.get("groups") or []),
            "largest": {key: group[key] for key in ("laws", "near", "widest", "terms", "dynamics", "bounds") if key in group}}


def made(dex: dict) -> tuple[dict, dict[int, dict]]:
    entries = {str(entry["law"]): entry for entry in (dex["laws"].values() if isinstance(dex["laws"], dict) else dex["laws"])}
    found = dex.get("classes") or {}
    rows = {int(row["number"]): row for row in (found.get("table") or {}).get("classes") or []}
    members: dict[int, list[str]] = collections.defaultdict(list)
    for law, number in (found.get("numbers") or {}).items():
        members[int(number)].append(str(law))
    read = deepest(dex.get("rungs") or [])
    sizes = sorted({n for _law, n in read})
    central = dex.get("central") or {}
    held = by_law(central)
    asked = [{key: need.get(key) for key in ("name", "sizes", "seeds", "version")} for need in central.get("requirements") or []]
    specs_of = {number: [entries[law].get("spec") or {} for law in sorted(members.get(number) or []) if law in entries] for number in rows}
    joined = [(number, rows[number]["words"], links.set_of(spec)) for number, specs in specs_of.items() for spec in specs]
    of_class, of_ends = links.of_classes([(number, one) for number, _words, one in joined]), links.of_ends([(words, one) for _number, words, one in joined])
    in_regions, own_region = regions.table([(number, rows[number]["words"], spec) for number, specs in specs_of.items() for spec in specs])
    pages, listed = {}, []
    for number, row in sorted(rows.items()):
        laws = sorted(members.get(number) or [])
        specs = {law: entries[law].get("spec") or {} for law in laws if law in entries}
        starts, apart = starts_of(laws, read, sizes)
        far = {one["law"]: one for one in apart}
        named = [{"law": law, "score": int(entries[law].get("score") or 0), "code": (entries[law].get("codes") or [None])[-1],
                  "terms": [term_said(term) for term in specs[law].get("terms") or []],
                  "zero_temperature": bool((specs[law].get("dynamics") or {}).get("zero_temperature")),
                  "to_n": max((n for one, n in read if one == law), default=None),
                  "apart": 1 + len(far[law]["also"]) if law in far else 0} for law in specs]
        named.sort(key=lambda one: (-one["score"], one["law"]))
        terms = terms_of(specs)
        page = {"contract": CONTRACT, "number": number, "words": row["words"], "laws": len(laws), "terms": terms,
                "shared": [one["term"] for one in terms if one["weights"]["laws"] >= len(specs) > 0], "dynamics": dynamics_of(specs),
                "sizes": sizes, "starts": starts, "apart": apart, "members": named, "near": nearest.nearest(number, rows, specs_of), "said": SAID,
                "asked": asked, "links": of_class.get(number), "region": own_region.get(number), **of_the_table(row, held)}
        if (specs.get(str(row.get("centre"))) or {}).get("terms"):
            ran = entries[str(row["centre"])].get("limits") or limit_sweep.committed().get(str(row["centre"]))
            page["limits"] = dict(class_limits.page(specs[str(row["centre"])]), **({"run": ran, "run_rule": limit_sweep.RULE} if ran else {}))
        pages[number] = page
        listed.append({"number": number, "words": row["words"], "laws": len(laws), "best": named[0]["score"] if named else 0,
                       "zero_temperature": page["dynamics"]["zero_temperature"], "shared": page["shared"],
                       "terms": [{"term": one["term"], "laws": one["weights"]["laws"]} for one in terms],
                       "tags": list(page["tags"]), "apart": len(apart), "ends": ends_of(starts, sizes)})
    waiting = []
    for row in (found.get("table") or {}).get("waiting") or []:
        near = [one["number"] for one in listed if fits(row["words"], one["words"])]
        waiting.append({"words": row["words"], "laws": row["members"], "fits": near[:FITS_NAMED], "fits_in_all": len(near)})
    listed.sort(key=lambda one: (-one["laws"], one["number"]))
    return {"contract": CONTRACT, "made_utc": dex.get("made_utc"), "study": dex.get("study") or (dex.get("made_by") or {}).get("study"), "said": SAID, "laws": len(entries),
            "classes": listed, "waiting": waiting, "links": links.by_term(joined, of_ends), "regions": in_regions,
            "not_classed": int(((found.get("table") or {}).get("not_classed") or {}).get("laws") or 0)}, pages


def ends_of(starts: dict, sizes: list[int]) -> dict[str, dict]:
    out = {}
    for start, by_n in starts.items():
        laws = {n: max(cell["laws"] for cell in by_n[str(n)].values()) for n in sizes if by_n.get(str(n))}
        at = max((n for n, count in laws.items() if 2 * count >= max(laws.values())), default=None)
        if at is not None:
            out[start] = {"n": at, **{quantity: [round(cell["least"], 3), round(cell["middle"], 3), round(cell["most"], 3)]
                                      for quantity, cell in by_n[str(at)].items() if 2 * cell["laws"] >= laws[at]}}
    return out


def kept(repo, dex: dict, told: dict | None = None) -> dict:
    listed, pages = made(dex)
    listed["told"] = told
    repo.put_study_state(LIST, json.dumps(listed, sort_keys=True, separators=(",", ":")))
    for number, page in pages.items():
        repo.put_study_state(f"{PAGE}:{number}", json.dumps(page, sort_keys=True, separators=(",", ":")))
    held = [f"{PAGE}:{number}" for number in pages]
    repo.conn.execute(f"DELETE FROM study_state WHERE key LIKE '{PAGE}:%'"
                      + (f" AND key NOT IN ({','.join('?' for _ in held)})" if held else ""), tuple(held))
    return listed


def _row(repo, key: str) -> dict | None:
    return repo.conn.execute("SELECT body_json, digest, written_utc FROM study_state WHERE key=?", (key,)).fetchone()


def _answer(row: dict, since: str | None) -> dict:
    if since and since == row["digest"]:
        return {"contract": CONTRACT, "unchanged": True, "digest": row["digest"]}
    return dict(json.loads(row["body_json"]), digest=row["digest"], written_utc=row["written_utc"])


def listing(repo, since: str | None = None) -> dict:
    row = _row(repo, LIST)
    if row is None:
        return {"contract": CONTRACT, "classes": [], "waiting": [], "digest": None, "said": SAID}
    return _answer(row, since)


def page(repo, number, since: str | None = None) -> dict:
    if not str(number or "").strip().isdigit():
        raise ValueError("name the class by its number: /api/focus/class?number=<n>")
    row = _row(repo, f"{PAGE}:{int(number)}")
    if row is None:
        raise ValueError(f"no class C{int(number)} in the last dex written here: a class is numbered once all eight of its starts are read")
    return _answer(row, since)


__all__ = ["listing", "page", "CONTRACT", "LIST", "PAGE", "deepest", "fits", "kept", "made", "term_said"]
