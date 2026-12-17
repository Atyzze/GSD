from __future__ import annotations

import collections
import gzip
import json
from pathlib import Path

CONTRACT = "gsd-range-edges-reading-1"
SIZES = (64, 256, 1024, 4096, 16384, 65536)
JUDGE_N = 4096
CONFIRM_N = 16384
PROBES = ("d_s", "d_v", "d_b", "d_w")
STARTS = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
MOVED_PAST = 3.0
SHOWN = 8
PARTS = {"E": "edges", "V": "dex ranges read again", "P": "push", "N": "neighbours and seeds",
         "S": "neighbours and seeds"}
KINDS = {"blind": "blind draw", "seed": "dex read again"}
QUARTER = 0.25
RULE = ("where a study's engine hours go, by the part of the focus a campaign serves and by size, from the bundle's "
        "chains; what the edge search of a class's range buys (its edges read again at the confirming size, held or "
        "moved); what three choices would cost or save against all the hours: the edges no longer read again at the "
        "confirming size, every step read there too, or no edge map; and how a start's probe readings move along a "
        "line of steps the search judged alike, against its centre, past three combined errors; measured only")


def part_of(campaign: dict) -> str:
    design = campaign.get("study_design") or {}
    kind = design.get("kind")
    if kind in KINDS:
        return KINDS[kind]
    if kind == "focus":
        return PARTS.get(str((design.get("focus") or {}).get("part")), "other")
    return "other"


def parts_of(study: dict) -> dict[str, str]:
    return {str(c["campaign_id"]): part_of(c) for c in study.get("campaigns") or []}


def rows(root: Path, name: str):
    path = Path(root) / "tables" / name
    if not path.is_file():
        return
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def split(chains: list[dict], parts: dict[str, str]) -> dict:
    seconds: dict = collections.defaultdict(lambda: collections.defaultdict(float))
    total = 0.0
    for row in chains:
        spent = float(row.get("seconds") or 0.0)
        total += spent
        seconds[parts.get(str(row.get("campaign_id")), "other")][int(row.get("n") or 0)] += spent
    shares = {part: {"all": sum(by.values()) / total if total else 0.0,
                     "by_n": {str(n): s / total for n, s in sorted(by.items()) if total}}
              for part, by in seconds.items()}
    return {"hours": round(total / 3600.0, 2),
            "parts": dict(sorted(shares.items(), key=lambda kv: -kv[1]["all"]))}


def edge_costs(chains: list[dict], parts: dict[str, str]) -> dict:
    low: dict[str, float] = collections.defaultdict(float)
    high: dict[str, float] = collections.defaultdict(float)
    total = sum(float(row.get("seconds") or 0.0) for row in chains)
    for row in chains:
        if parts.get(str(row.get("campaign_id"))) != PARTS["E"]:
            continue
        n, spent, law = int(row.get("n") or 0), float(row.get("seconds") or 0.0), str(row.get("candidate_id"))
        if n <= JUDGE_N:
            low[law] += spent
        elif n == CONFIRM_N:
            high[law] += spent
    laws = set(low) | set(high)
    if not laws or not total:
        return {"laws": len(laws), "read_again": 0, "share": 0.0, "options": {}}
    now = sum(low.values()) + sum(high.values())
    mean_low = sum(low.values()) / max(1, len(low))
    mean_high = sum(high.values()) / max(1, len(high))
    every = len(low) * (mean_low + mean_high)
    options = {
        "no edge map": {"saves": now / total, "loses": "the range of each class in its term set: one law kept a class"},
        "the edges not read again at the confirming size": {
            "saves": sum(high.values()) / total, "loses": "whether an edge found at the judging size holds one size up"},
        "every step read at the confirming size too": {
            "saves": (now - every) / total, "loses": "nothing: it buys edges read where they hold, every step "
                                                      "bought to the confirming size"},
    }
    for option in options.values():
        option["worth_it"] = option["saves"] >= QUARTER
    return {"laws": len(laws), "read_again": len(high), "share": now / total,
            "seconds_a_law": {"to_judge": round(mean_low, 1), "at_confirm": round(mean_high, 1)}, "options": options}


def edges_held(focus: dict) -> dict:
    held = moved = reading = 0
    for region in focus.get("regions") or []:
        for zone in region.get("zones") or []:
            for edge in (zone.get("edges") or {}).values():
                if edge.get("held") is True:
                    held += 1
                elif edge.get("held") is False:
                    moved += 1
                else:
                    reading += 1
    return {"held": held, "moved": moved, "reading": reading}


def judged_readings(rung_rows) -> dict[tuple, dict]:
    found: dict[tuple, dict] = {}
    for row in rung_rows:
        if int(row.get("n") or 0) != JUDGE_N:
            continue
        key = (str(row.get("candidate_id")), str(row.get("start")))
        if key not in found or (row.get("d_v") is not None and found[key].get("d_v") is None):
            found[key] = row
    return found


def moved_past(centre: dict, other: dict, probe: str) -> float | None:
    if centre.get(probe) is None or other.get(probe) is None:
        return None
    errors = (float(centre.get(probe + "_se") or 0.0) ** 2 + float(other.get(probe + "_se") or 0.0) ** 2) ** 0.5
    if errors <= 0:
        return None
    return abs(float(other[probe]) - float(centre[probe])) / errors


def responses(focus: dict, readings: dict[tuple, dict]) -> dict:
    lines = {"moved": 0, "within": 0, "unread": 0}
    by_probe: collections.Counter = collections.Counter()
    shown: list[dict] = []
    for done in focus.get("done") or []:
        search = done.get("search") if isinstance(done.get("search"), dict) else None
        if search is None:
            continue
        centre = str(done.get("law"))
        for name, line in (search.get("lines") or {}).items():
            alike = sorted(((float(at), step) for at, step in (line.get("steps") or {}).items()
                            if step.get("verdict") == "alike"), key=lambda pair: abs(pair[0]))
            if line.get("inessential") or not alike:
                continue
            compared, moved = False, False
            for start in STARTS:
                base = readings.get((centre, start))
                if base is None:
                    continue
                for probe in PROBES:
                    for at, step in alike:
                        other = readings.get((str(step.get("law")), start))
                        z = None if other is None else moved_past(base, other, probe)
                        if z is None:
                            continue
                        compared = True
                        if z > MOVED_PAST:
                            moved = True
                            by_probe[probe] += 1
                            if len(shown) < SHOWN:
                                shown.append({"law": done.get("label"), "line": name, "start": start, "probe": probe,
                                              "centre": round(float(base[probe]), 3), "at": at,
                                              "read": round(float(other[probe]), 3), "errors": round(z, 1)})
            lines["unread" if not compared else "moved" if moved else "within"] += 1
    return {"lines": lines, "by_probe": dict(by_probe), "shown": shown}


def reading(root) -> dict:
    root = Path(root)
    study = json.loads((root / "study.json").read_text(encoding="utf-8"))
    focus = json.loads((root / "focus.json").read_text(encoding="utf-8")) if (root / "focus.json").is_file() else {}
    parts = parts_of(study)
    chains = [{"campaign_id": row.get("campaign_id"), "candidate_id": row.get("candidate_id"), "n": row.get("n"),
               "seconds": row.get("seconds")} for row in rows(root, "chains.ndjson.gz")]
    found = {"contract": CONTRACT, "rule": RULE, "study": str(study.get("study_id")), "split": split(chains, parts),
             "edges": edge_costs(chains, parts), "held": edges_held(focus),
             "responses": responses(focus, judged_readings(rows(root, "rung_readings.ndjson.gz")))}
    found["said"] = said(found)
    return found


def said(found: dict) -> str:
    edges, held, lines = found["edges"], found["held"], found["responses"]["lines"]
    text = (f"{found['split']['hours']:,} engine hours; the edge search {edges['share']:.0%} of them; of the edges read "
            f"again at N={CONFIRM_N:,}, {held['held']} held and {held['moved']} moved")
    for name, option in edges.get("options", {}).items():
        text += f"; {name}: {'saves' if option['saves'] >= 0 else 'costs'} {abs(option['saves']):.0%}"
    compared = lines["moved"] + lines["within"]
    if compared:
        text += (f"; along {compared} lines of steps judged alike, a probe moved past {MOVED_PAST:g} errors from its "
                 f"centre in {lines['moved']}")
    return text


__all__ = ["CONFIRM_N", "CONTRACT", "JUDGE_N", "MOVED_PAST", "PARTS", "PROBES", "QUARTER", "RULE", "edge_costs",
           "edges_held", "judged_readings", "moved_past", "part_of", "parts_of", "reading", "responses", "rows",
           "said", "split"]
