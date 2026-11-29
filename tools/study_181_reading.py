#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CONTRACT = "gsd-study-181-reading-2"
CRITERION = "graph_scale_dynamics/resources/readings/study_181_criterion.json"
SYNC_MINUTES, GROUPED_MINUTES = 75.0, 2.0
ZONES_FROM, ZONES_TO, LARGEST_ZONE = 76, 160, 7
STEP_MINUTES, STEPS_MINUTES, EDGES_MINUTES = 3.0, 25.0, 20.0
LINE_STEPS_AT_MOST = 8
DIRECT, PROXY, NOT_IN_A_BUNDLE = "read directly", "read by proxy", "not in a bundle"


def _rows(root: Path, name: str):
    path = Path(root) / "tables" / name
    if not path.is_file():
        return
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def when(text) -> datetime | None:
    if not text:
        return None
    try:
        return datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None


def minutes(a, b) -> float | None:
    first, last = when(a), when(b)
    return None if first is None or last is None else round((last - first).total_seconds() / 60.0, 1)


def searches(focus: dict) -> list[dict]:
    found: dict[str, dict] = {}
    for event in focus.get("events") or []:
        label = event.get("law")
        if not label:
            continue
        if event.get("search") == "begun":
            found.setdefault(str(label), {"label": str(label), "began": event.get("at"), "lines": event.get("lines")})
        elif str(label) in found:
            entry = found[str(label)]
            if event.get("search") == "edges found":
                entry["edges_found"], entry["edges"] = event.get("at"), event.get("edges")
            elif event.get("zone"):
                entry["ended"], entry["stage"] = event.get("at"), event.get("zone")
    zones = {str(z.get("label")): z for z in focus.get("zones") or []}
    ended = {str(d.get("label")): d["search"] for d in focus.get("done") or [] if isinstance(d.get("search"), dict)}
    current = focus.get("current") or {}
    out = []
    for entry in found.values():
        zone = zones.get(entry["label"])
        search = (current.get("search") or {}) if str(current.get("label")) == entry["label"] else {}
        kept = ((ended.get(entry["label"]) or {}).get("benchmark") or {}).get("judges")
        out.append(dict(entry, zone=zone, search=search, judges=kept))
    return sorted(out, key=lambda e: str(e.get("began") or ""))


def _steps(search: dict) -> list[dict]:
    return [step for line in (search.get("lines") or {}).values() for step in (line.get("steps") or {}).values()]


def _judge(holds, read: str, how: str = DIRECT) -> dict:
    return {"holds": holds, "read": read, "how": how}


def p1(focus: dict) -> dict:
    check = focus.get("dex_check") or {}
    judged = [law.get("at") for law in (check.get("laws") or {}).values() if law.get("at")]
    groups = focus.get("dex_groups") or {}
    if not judged:
        return _judge(None, "no law of a dex is judged yet")
    owed = int((check.get("counts") or {}).get("owed") or 0)
    sync = minutes(focus.get("began_utc"), max(judged))
    after = minutes(max(judged), groups.get("at"))
    laws, unread = int(groups.get("laws") or 0), len(groups.get("unread") or [])
    counts = check.get("counts") or {}
    wanted = int(counts.get("confirmed") or 0) + int(counts.get("unmatched") or 0)
    if owed:
        return _judge(None, f"the check is under way: {owed} laws owed, {sync} minutes in")
    holds = sync is not None and sync <= SYNC_MINUTES and after is not None and after <= GROUPED_MINUTES \
        and laws + unread == wanted
    return _judge(holds, f"the check took {sync} minutes of the {SYNC_MINUTES:g} allowed; grouped {after} minutes after its "
                         f"last law; {laws} laws grouped and {unread} with no reading at the size, of {wanted} confirmed or "
                         f"unmatched")


def p2(focus: dict) -> dict:
    groups = focus.get("dex_groups") or {}
    zones = groups.get("zones") or []
    if not zones:
        return _judge(None, "the dex is not grouped yet")
    classes = groups.get("classes")
    classes = len(classes) if isinstance(classes, list) else int(classes or 0)
    sets: dict[tuple, list[int]] = defaultdict(list)
    for zone in zones:
        sets[(tuple(zone.get("terms") or []), zone.get("dynamics"))].append(len(zone.get("laws") or []))
    largest = sorted(sets.values(), key=lambda sizes: -sum(sizes))[:3]
    tops = [max(sizes) for sizes in largest]
    holds = ZONES_FROM <= len(zones) <= ZONES_TO and classes < len(zones) and all(top >= LARGEST_ZONE for top in tops)
    return _judge(holds, f"{len(zones)} candidate zones ({ZONES_FROM} to {ZONES_TO} predicted), {classes} classes; the three "
                         f"largest term sets hold {[sum(s) for s in largest]} laws, their largest zones {tops} "
                         f"({LARGEST_ZONE} or more predicted)")


def p3(found: list[dict]) -> dict:
    timed = [(step.get("put_utc"), step.get("read_utc")) for entry in found for step in _steps(entry["search"])
             if step.get("put_utc") and step.get("read_utc")]
    paces = [(entry["zone"] or {}).get("pace") for entry in found if (entry["zone"] or {}).get("pace")]
    medians = [float(p["steps"]["median_seconds"]) / 60.0 for p in paces if (p.get("steps") or {}).get("median_seconds") is not None]
    if timed:
        waits = sorted(minutes(a, b) for a, b in timed)
        medians.append(waits[len(waits) // 2])
    if medians:
        worst = round(max(medians), 1)
        return _judge(worst <= STEP_MINUTES, f"a step is read a median of {worst} minutes after it is bought in the "
                                             f"slowest search of {len(medians)} ({STEP_MINUTES:g} predicted)")
    rounds = [(entry["label"], minutes(entry.get("began"), entry.get("edges_found")),
               max((len(line.get("steps") or {}) for line in (entry["search"].get("lines") or {}).values()),
                   default=LINE_STEPS_AT_MOST)) for entry in found if entry.get("edges_found")]
    if not rounds:
        return _judge(None, "no search has found its edges yet, and a step of 910 keeps no time", NOT_IN_A_BUNDLE)
    label, took, steps = rounds[0]
    each = round(took / max(1, steps), 1)
    return _judge(each <= STEP_MINUTES, f"a step of 910 keeps no time; {label}'s lines were read in {took} minutes, its "
                                        f"longest line {steps} steps one after another: about {each} minutes a step if "
                                        f"that line set the pace ({STEP_MINUTES:g} predicted)", PROXY)


def p4(found: list[dict], now) -> dict:
    if not found:
        return _judge(None, "no search has begun")
    first = found[0]
    steps = minutes(first.get("began"), first.get("edges_found"))
    if steps is None:
        return _judge(None, f"{first['label']}'s steps are not all read, {minutes(first.get('began'), now)} minutes in")
    edges = minutes(first.get("edges_found"), first.get("ended"))
    pace = ((first["zone"] or {}).get("pace") or {}).get("edges") or {}
    if pace.get("longest_seconds") is not None:
        edges = round(float(pace["longest_seconds"]) / 60.0, 1)
    if edges is None:
        waited = minutes(first.get("edges_found"), now)
        holds = False if waited is not None and waited > EDGES_MINUTES or steps > STEPS_MINUTES else None
        return _judge(holds, f"{first['label']}'s steps were read in {steps} minutes ({STEPS_MINUTES:g} predicted); its "
                             f"edges are not read at the bundle's time, {waited} minutes after the last step "
                             f"({EDGES_MINUTES:g} predicted)")
    return _judge(steps <= STEPS_MINUTES and edges <= EDGES_MINUTES,
                  f"{first['label']}'s steps were read in {steps} minutes ({STEPS_MINUTES:g} predicted) and its edges "
                  f"{edges} minutes after ({EDGES_MINUTES:g} predicted)")


def p5(root: Path, focus: dict, found: list[dict]) -> dict:
    campaigns = focus.get("campaigns") or {}
    edges, zone = str(campaigns.get("E") or ""), str(campaigns.get("N") or "")
    if not edges:
        return _judge(None, "no search has made its campaign yet")
    decisions = sum(1 for row in _rows(root, "decisions.ndjson.gz") if str(row.get("campaign_id")) == edges)
    runs: Counter = Counter()
    for row in _rows(root, "chains.ndjson.gz"):
        if str(row.get("campaign_id")) == edges and row.get("ran"):
            runs[(row.get("candidate_id"), row.get("chain"), int(row["n"]), int(row.get("seed") or 0))] += 1
    twice = sum(1 for count in runs.values() if count > 1)
    confirm = {str(law) for entry in found
               for edge in (((entry["zone"] or {}).get("edges") or entry["search"].get("edges") or {}).values())
               for law in (edge.get("lo_law"), edge.get("hi_law")) if law}
    in_zone = {str(row["candidate_id"]) for row in _rows(root, "laws.ndjson.gz") if str(row.get("campaign_id")) == zone}
    moved = len(confirm & in_zone)
    return _judge(decisions == 0 and twice == 0 and moved == 0,
                  f"campaign {edges}, the search's own: {decisions} decisions, {len(runs)} chains run and {twice} of them "
                  f"more than once; {moved} of {len(confirm)} laws either side of an edge are in the zone campaign {zone}")


def p6(focus: dict, found: list[dict], now) -> dict:
    groups = (focus.get("dex_groups") or {}).get("zones") or []
    zone_of = {str(law): zone for zone in groups for law in zone.get("laws") or []}
    told = []
    agree = steps = 0
    for entry in found:
        zone = entry["zone"] or {}
        judges = zone.get("judges") or entry.get("judges")
        if not judges:
            lit = [(s.get("verdict") == "alike", bool((s.get("light") or {}).get("alike"))) for s in _steps(entry["search"])
                   if isinstance(s.get("light"), dict) and s.get("verdict") in ("alike", "other")]
            judges = {"steps": len(lit), "agree": sum(1 for a, b in lit if a == b)} if lit else None
        if judges:
            steps += int(judges.get("steps") or 0)
            agree += int(judges.get("agree") or 0)
        candidate = zone_of.get(str(zone.get("centre") or ""))
        told.append({"law": entry["label"], "stage": entry.get("stage"), "judges": judges,
                     "candidate_zone": (candidate or {}).get("number"), "its_laws": len((candidate or {}).get("laws") or []),
                     "alike_to_its_centre": len(set(zone.get("members") or []) & set((candidate or {}).get("laws") or []))
                     if candidate else None})
    mapped = [e for e in found if e.get("stage") == "mapped"]
    hours = minutes(found[0].get("began"), now) / 60.0 if found and minutes(found[0].get("began"), now) else None
    return {"holds": None, "how": "reported",
            "read": (f"the two judges agree on {agree} of {steps} steps; {len(mapped)} zones mapped of {len(found)} searches "
                     f"in {None if hours is None else round(hours, 1)} hours; the share of a search's minutes with fewer than "
                     f"half the workers on it is {NOT_IN_A_BUNDLE}"),
            "searches": told}


def beyond(root: Path, focus: dict) -> dict:
    judged = sorted(((law.get("at"), int(law.get("score") or 0)) for law in ((focus.get("dex_check") or {}).get("laws")
                     or {}).values() if law.get("at")), key=lambda pair: str(pair[0]))
    seeds_campaign = str((focus.get("campaigns") or {}).get("S") or "")
    seeds: dict[int, set] = defaultdict(set)
    laws = set()
    for row in _rows(root, "chains.ndjson.gz"):
        if seeds_campaign and str(row.get("campaign_id")) == seeds_campaign and row.get("ran"):
            seeds[int(row["n"])].add(int(row.get("seed") or 0))
            laws.add(str(row.get("candidate_id")))
    if not judged:
        return {"best_first": None, "seeds_campaign": {"laws": len(laws), "seeds": {}}}
    top = max(score for _at, score in judged)
    last_top = max(str(at) for at, score in judged if score == top)
    place = [index + 1 for index, (_at, score) in enumerate(judged) if score == top]
    return {"best_first": {"top_score": top, "its_laws": len(place), "their_places": place[:5], "of": len(judged),
                           "confirmed_minutes_in": minutes(focus.get("began_utc"), last_top)},
            "seeds_campaign": {"laws": len(laws), "seeds": {str(n): sorted(found) for n, found in sorted(seeds.items())}}}


def read(root: Path) -> dict:
    root = Path(root)
    focus = json.loads((root / "focus.json").read_text(encoding="utf-8"))
    study = json.loads((root / "study.json").read_text(encoding="utf-8")) if (root / "study.json").is_file() else {}
    now = study.get("built_utc") or ((focus.get("zone_now") or {}).get("at"))
    found = searches(focus)
    return {"contract": CONTRACT, "study": str(focus.get("study")), "build": study.get("build_number"), "read_utc": now,
            "criterion": CRITERION, "searches": len(found), "beyond": beyond(root, focus),
            "predictions": {"P1": p1(focus), "P2": p2(focus), "P3": p3(found), "P4": p4(found, now),
                            "P5": p5(root, focus, found), "P6": p6(focus, found, now)}}


def render(found: dict) -> str:
    said = {True: "holds", False: "fails", None: "not yet"}
    judged = [p["holds"] for name, p in found["predictions"].items() if name != "P6"]
    verdict = ("fails" if False in judged else "passes" if all(h is True for h in judged) else "is not judged yet")
    lines = [f"Study {found['study']} on build {found['build']} at {found['read_utc']}: by study 181's criterion it {verdict} "
             f"({sum(1 for h in judged if h is True)} of 5 hold, {sum(1 for h in judged if h is False)} fail, "
             f"{sum(1 for h in judged if h is None)} not yet); {found['searches']} searches begun", ""]
    for name, p in found["predictions"].items():
        mark = "reported" if name == "P6" else said[p["holds"]]
        lines.append(f"{name} {mark}{'' if p['how'] in (DIRECT, 'reported') else ' (' + p['how'] + ')'}: {p['read']}")
    for row in found["predictions"]["P6"].get("searches") or []:
        lines.append(f"   {row['law']}: {row['stage'] or 'under way'}; judges {row['judges']}; candidate zone "
                     f"{row['candidate_zone']} of {row['its_laws']} laws, {row['alike_to_its_centre']} read alike to its centre")
    best, seeds = (found.get("beyond") or {}).get("best_first"), (found.get("beyond") or {}).get("seeds_campaign") or {}
    if best:
        lines.append(f"Beyond 181's criterion (182's P1 and P2): the {best['its_laws']} laws of the dex's top score "
                     f"{best['top_score']} were judged at places {best['their_places']} of {best['of']}, the last "
                     f"{best['confirmed_minutes_in']} minutes in; the seeds campaign ran {seeds.get('laws')} laws on seeds "
                     f"{seeds.get('seeds')}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_181_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a bundle of study 181 or 182, unpacked or its .tar.zst")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    from tools.replay_bundle import study_root
    root = args.bundle if args.bundle.is_dir() else study_root(args.bundle)
    found = read(root)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(render(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
