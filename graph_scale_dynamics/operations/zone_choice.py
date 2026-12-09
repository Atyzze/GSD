from __future__ import annotations

from graph_scale_dynamics.operations import focus_regions as R
from graph_scale_dynamics.research import degree_screen as D
from graph_scale_dynamics.research import neighbourhood as N

CONTRACT = "gsd-zone-choice-3"
CONFIRMED, DENIED, UNMATCHED = "confirmed", "denied", "unmatched"
CARRIED = "carried"
READ = "read"
STANDING = (CONFIRMED, CARRIED, READ)
SHOWN = 5
KNOWN_FIRST = ("P1",)
JUDGE_N = 4096


def term_set(spec: dict) -> list[str]:
    return sorted(R.term_name(term) for term in (spec or {}).get("terms") or [])


def dynamics_of(spec: dict) -> str:
    return "zero temperature" if ((spec or {}).get("dynamics") or {}).get("zero_temperature") else "finite temperature"


def _centre(members: list[str], laws: dict[str, dict], radius: float) -> dict:
    far: dict[tuple[str, str], float] = {}
    for a in members:
        for b in members:
            if a < b:
                found = N.distance(laws[a]["spec"], laws[b]["spec"])
                far[(a, b)] = far[(b, a)] = float("inf") if found is None else float(found)

    def reading(law: str) -> dict:
        away = [far[(law, other)] for other in members if other != law]
        near = sorted(other for other in members if other != law and far[(law, other)] <= float(radius) + 1e-12)
        return {"law": law, "near": near, "mean": sum(away) / len(away) if away else 0.0,
                "widest": max(away) if away else 0.0}

    found = [reading(law) for law in members]
    found.sort(key=lambda r: (-len(r["near"]), r["mean"], -int(laws[r["law"]].get("score") or 0), r["law"]))
    return found[0]


def groups(laws: dict[str, dict], radius: float, zone_of: dict[str, int] | None = None,
           order: dict[str, int] | None = None) -> list[dict]:
    by_signature: dict[tuple, list[str]] = {}
    for law in sorted(laws):
        entry = laws[law]
        if entry.get("verdict") not in STANDING or entry.get("control"):
            continue
        by_signature.setdefault((N.signature(entry["spec"]), (zone_of or {}).get(law)), []).append(law)
    out = []
    for members in by_signature.values():
        centre = _centre(members, laws, radius)
        spec = laws[centre["law"]]["spec"]
        paper = D.screen(spec, n=JUDGE_N)
        out.append({"centre": centre["law"], "code": laws[centre["law"]].get("code") or centre["law"][:10],
                    "terms": term_set(spec), "dynamics": dynamics_of(spec), "laws": len(members),
                    "members": members, "near": len(centre["near"]) + 1, "near_laws": [centre["law"]] + centre["near"],
                    "mean": round(centre["mean"], 6), "widest": round(centre["widest"], 6),
                    "best": max(int(laws[m].get("score") or 0) for m in members),
                    "paper": paper, "rank": int(paper["rank"]),
                    **({"candidate": int(zone_of[centre["law"]])} if (zone_of or {}).get(centre["law"]) else {})})
    last = len(order or {}) + 1
    out.sort(key=lambda g: ((order or {}).get(g["centre"], last), g["rank"], -g["laws"], -g["near"], g["mean"],
                            -g["best"], g["centre"]) if zone_of
             else (g["rank"], -g["near"], -g["laws"], g["mean"], -g["best"], g["centre"]))
    return out


def on_paper(group: dict) -> bool:
    return ((group.get("paper") or {}).get("verdict")) in D.ON_PAPER


def counts(laws: dict[str, dict]) -> dict[str, int]:
    out = {CONFIRMED: 0, DENIED: 0, UNMATCHED: 0, "controls": 0, "laws": len(laws)}
    for entry in laws.values():
        if entry.get("verdict") in out or entry.get("verdict") in (CARRIED, READ):
            out[entry["verdict"]] = out.get(entry["verdict"], 0) + 1
        if entry.get("control"):
            out["controls"] += 1
    return out


def _said(group: dict, radius: float) -> str:
    if group.get("candidate"):
        return (f"candidate zone {group['candidate']}, {group['laws']} law{'' if group['laws'] == 1 else 's'} that "
                f"read alike, {group['near']} within {radius:g} of {group['code']} ({', '.join(group['terms'])}, "
                f"{group['dynamics']})")
    return (f"{group['near']} verified law{'' if group['near'] == 1 else 's'} within {radius:g} of {group['code']} "
            f"({group['laws']} of its term set: {', '.join(group['terms'])}, {group['dynamics']})")


def first(laws: dict[str, dict], *, radius: float, zone_of: dict[str, int] | None = None,
          order: dict[str, int] | None = None) -> dict:
    found = groups(laws, radius, zone_of, order)
    tally = counts(laws)
    paper = [g for g in found if on_paper(g)]
    zone = next((g for g in found if not on_paper(g)), None)
    written = (f"; {len(paper)} term set{'' if len(paper) == 1 else 's'} written on paper, no run: "
               f"{paper[0]['code']}'s {paper[0]['paper']['words']}" if paper else "")
    if zone is None:
        return {"contract": CONTRACT, "radius": float(radius), "chosen": None, "counts": tally,
                "groups": found[:SHOWN], "paper": [_paper_entry(g) for g in paper],
                "why": (f"no verified law left whose degree terms leave its structure open "
                        f"({tally[CONFIRMED]} confirmed{_carried_words(tally)} of {tally['laws']}): no zone to "
                        f"choose, the focus takes the best free scoring law as before{written}")}
    rest = [g for g in found if g is not zone and not on_paper(g)]
    how = ("the first zone of the dex's classes not yet searched" if zone.get("candidate") and order
           else "the largest candidate zone not yet searched" if zone.get("candidate")
           else "the most verified laws of one term set nearest one centre")
    why = (f"{zone['paper']['verdict']} on paper ({zone['paper']['words']}), then {how}: {_said(zone, radius)}, "
           f"mean distance {zone['mean']:.3f}, widest {zone['widest']:.3f}")
    if rest:
        why += f"; the next, {_said(rest[0], radius)}, {rest[0]['paper']['verdict']} on paper"
    why += written
    if tally["controls"]:
        why += f"; {tally['controls']} law{'' if tally['controls'] == 1 else 's'} of known answer never chosen here"
    return {"contract": CONTRACT, "radius": float(radius), "chosen": zone, "counts": tally, "groups": found[:SHOWN],
            "paper": [_paper_entry(g) for g in paper], "why": why}


def _carried_words(tally: dict) -> str:
    return ((f", {tally[CARRIED]} as recorded" if tally.get(CARRIED) else "")
            + (f", {tally[READ]} read here beside an unverified prior record" if tally.get(READ) else ""))


def _paper_entry(group: dict) -> dict:
    return {"centre": group["centre"], "code": group["code"], "laws": group["laws"], "terms": group["terms"],
            "paper": group["paper"], "edges": D.edges_words(group["paper"])}


def known_first(controls: list[dict], *, done: set[str], labels=KNOWN_FIRST) -> dict | None:
    for label in labels or ():
        law = next((c for c in controls if c.get("label") == label and c.get("candidate_id") not in done), None)
        if law is None:
            continue
        paper = D.screen(law["spec"], n=JUDGE_N)
        return {"centre": law["candidate_id"], "code": label, "terms": term_set(law["spec"]),
                "dynamics": dynamics_of(law["spec"]), "laws": 1, "members": [law["candidate_id"]], "near": 1,
                "near_laws": [law["candidate_id"]], "mean": 0.0, "widest": 0.0, "best": 0, "paper": paper,
                "rank": int(paper["rank"]), "control": label, "spec": law["spec"]}
    return None


__all__ = ["CARRIED", "CONFIRMED", "CONTRACT", "DENIED", "JUDGE_N", "KNOWN_FIRST", "READ", "STANDING", "UNMATCHED", "counts",
           "dynamics_of", "first", "groups", "known_first", "on_paper", "term_set"]
