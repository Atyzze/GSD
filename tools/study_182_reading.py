#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.observability import conditions as C  # noqa: E402
from tools import conditions_reading as R  # noqa: E402
from tools.study_181_reading import minutes  # noqa: E402

CONTRACT = "gsd-study-182-reading-1"
CRITERION = "graph_scale_dynamics/resources/readings/study_182_criterion.json"
KEEPERS_FROM, KEEPERS_TO = 0.54, 0.67
OFFERED_FROM, OFFERED_TO = 30, 55
HELD_SHARE, EDGES_AT_LEAST = 0.70, 10
BOTH_SHARE, BLIND_TO_THE_STARTS = 0.95, 0.10
ZONES_HOURS = 20.0
JUDGE_N, CONFIRM_N = 4096, 16384
DIRECT, FROM_THE_TABLES = "read directly", "read from the bundle's tables"
PREDICTED = ("P1", "P2", "P3", "P4", "P5", "P6", "P7")


def _judge(holds, read: str, how: str = DIRECT, **more) -> dict:
    return {"holds": holds, "read": read, "how": how, **more}


def groups_of(focus: dict) -> dict:
    return focus.get("dex_groups") or {}


def parked_laws(focus: dict) -> set[str]:
    return {str(law) for zone in groups_of(focus).get("zones") or [] if zone.get("parked") for law in zone.get("laws") or []}


def p1(focus: dict) -> dict:
    groups = groups_of(focus)
    classes = [entry for entry in groups.get("classes") or [] if entry.get("role")]
    laws = int(groups.get("laws") or 0)
    if not classes or not laws:
        return _judge(None, "the dex is not classed yet")
    if int(((focus.get("dex_check") or {}).get("counts") or {}).get("owed") or 0):
        return _judge(None, f"the check is under way: {laws} laws classed so far")
    by_role = Counter()
    for entry in classes:
        by_role[entry["role"]] += int(entry.get("laws") or 0)
    share = by_role[C.KEEPS] / laws
    said = "; ".join(f"{C.ROLE_WORDS[role]}: {by_role[role]}" for role in C.ROLES if by_role[role])
    return _judge(KEEPERS_FROM <= share <= KEEPERS_TO,
                  f"{by_role[C.KEEPS]} of {laws} laws classed keep a lattice, {share:.0%} ({KEEPERS_FROM:.0%} to "
                  f"{KEEPERS_TO:.0%} predicted); {said}; {len(classes)} classes", by_role=dict(by_role))


def p2(focus: dict) -> dict:
    groups = groups_of(focus)
    zones = groups.get("zones") or []
    if not zones or "offered" not in groups:
        return _judge(None, "the dex is not classed yet")
    if int(((focus.get("dex_check") or {}).get("counts") or {}).get("owed") or 0):
        return _judge(None, f"the check is under way: {int(groups['offered'])} zones offered so far")
    offered = int(groups["offered"])
    parked = groups.get("parked") or {}
    return _judge(OFFERED_FROM <= offered <= OFFERED_TO,
                  f"{offered} zones offered to the search ({OFFERED_FROM} to {OFFERED_TO} predicted, against 112 in 181); "
                  f"{int(parked.get('zones') or 0)} zones holding {int(parked.get('laws') or 0)} laws parked in "
                  f"{int(parked.get('classes') or 0)} classes; {int(groups.get('alone') or 0)} offered zones of one law")


def p3(focus: dict) -> dict:
    zones = focus.get("zones") or []
    resting = parked_laws(focus)
    if "offered" not in groups_of(focus):
        return _judge(None, "the dex is not classed yet")
    stepped = [z for z in zones if ((z.get("class") or {}).get("parked") or str(z.get("centre")) in resting)
               and (int(z.get("steps") or 0) or z.get("stage") == "mapped")]
    ended_parked = [z for z in zones if z.get("stage") == "parked"]
    of_parked = {str(z.get("label")) for z in zones if (z.get("class") or {}).get("parked")}
    listed = list(focus.get("pushed") or []) + list(focus.get("pushed_done") or [])
    pushed = [e for e in listed if str(e.get("law")) in resting
              or str(e.get("by") or "").replace("zone ", "") in of_parked]
    return _judge(not stepped and not pushed,
                  f"{len(stepped)} zones stepped or mapped around a centre of a parked class "
                  f"({', '.join(str(z.get('label')) for z in stepped) or 'none'}); {len(ended_parked)} centres read, "
                  f"classed and parked with no step ({', '.join(str(z.get('label')) for z in ended_parked) or 'none'}); "
                  f"{len(pushed)} of {len(listed)} laws on the push list parked or put there by a parked zone")


def p4(focus: dict) -> dict:
    edges = [edge for zone in focus.get("zones") or [] if zone.get("stage") == "mapped"
             for edge in (zone.get("edges") or {}).values() if edge.get("held") is not None]
    held = sum(1 for edge in edges if edge["held"])
    changed = sum(1 for edge in edges if edge.get("changed"))
    by_curves = sum(1 for edge in edges if edge.get("curves"))
    if len(edges) < EDGES_AT_LEAST:
        return _judge(None, f"{len(edges)} edges read at N={CONFIRM_N:,} so far, {held} held; judged from "
                            f"{EDGES_AT_LEAST} edges")
    share = held / len(edges)
    return _judge(share >= HELD_SHARE,
                  f"{held} of {len(edges)} edges found at N={JUDGE_N:,} held at {CONFIRM_N:,}, {share:.0%} "
                  f"({HELD_SHARE:.0%} predicted; 181: 45% by the curves); a start's condition still differs across "
                  f"{changed}; the curves alone would have held {by_curves}")


def p5(focus: dict) -> dict:
    tallies = [zone.get("judges") or {} for zone in focus.get("zones") or [] if int((zone.get("judges") or {}).get("steps") or 0)]
    steps = sum(int(t.get("steps") or 0) for t in tallies)
    both = sum(int(t.get("both") or 0) for t in tallies)
    blind = sum(int(t.get("curves_alike_conditions_other") or 0) for t in tallies)
    other = sum(int(t.get("curves_other_conditions_alike") or 0) for t in tallies)
    if not steps:
        return _judge(None, "no step is judged yet")
    return _judge(both >= BOTH_SHARE * steps and blind >= BLIND_TO_THE_STARTS * both,
                  f"{both} of {steps} steps carry both judges' verdicts ({BOTH_SHARE:.0%} predicted); on {blind} of them "
                  f"the curves say alike where a start's condition differs, {blind / max(1, both):.0%} "
                  f"({BLIND_TO_THE_STARTS:.0%} or more predicted; 181: 111 of 552), and on {other} the curves say other "
                  f"where none does")


def blind_runs(study: dict) -> int | None:
    found = [int(c.get("graphs") or 0) for c in study.get("campaigns") or []
             if ((c.get("study_design") or {}).get("kind")) == "blind"]
    return sum(found) if found else None


def p6(focus: dict, study: dict, now) -> dict:
    check_done = (focus.get("dex_check") or {}).get("done_utc")
    if not check_done:
        return _judge(None, "the check is not done")
    zone = focus.get("zone_chosen") or {}
    mapped = [z for z in focus.get("zones") or [] if z.get("stage") == "mapped"]
    offered = int(groups_of(focus).get("offered") or 0)
    blind = blind_runs(study)
    if zone.get("chosen") is None and not (focus.get("current") or {}).get("search"):
        took = minutes(check_done, zone.get("at"))
        hours = None if took is None else round(took / 60.0, 1)
        holds = hours is not None and hours <= ZONES_HOURS and bool(blind)
        return _judge(holds, f"no zone is left {hours} hours after the check's end ({ZONES_HOURS:g} predicted): "
                             f"{len(mapped)} zones mapped of {offered} offered, the rest passed over or written on paper; "
                             f"the blind draw has run {blind} graphs since (more than none predicted)")
    waited = minutes(check_done, now)
    hours = None if waited is None else round(waited / 60.0, 1)
    late = hours is not None and hours > ZONES_HOURS
    return _judge(False if late else None,
                  f"zones are still being searched {hours} hours after the check's end ({ZONES_HOURS:g} predicted): "
                  f"{len(mapped)} mapped of {offered} offered; the blind draw has run {blind} graphs")


def p7(root: Path, focus: dict) -> dict:
    camps = focus.get("campaigns") or {}
    wanted = [c for c in ((focus.get("dex_check") or {}).get("campaign"), camps.get("E"), camps.get("S"), camps.get("N"))
              if c is not None]
    loaded = R.load(root, wanted) if wanted else {}
    refs = C.references()
    above, held, unread, laws = [], [], [], 0
    for campaign, found in loaded.items():
        for law, entry in found.items():
            at = R.conditions_of(entry, JUDGE_N, refs)
            if not at:
                continue
            laws += 1
            for name in C.TWINS:
                cell = (at["starts"].get(name) or {})
                if cell.get("state") != C.IS_ANOTHER:
                    continue
                row = {"law": law, "code": entry.get("code"), "campaign": campaign, "start": C.said(name),
                       "d": cell.get("d"), "made": cell.get("did")}
                above.append(row)
                deeper = R.conditions_of(entry, CONFIRM_N, refs)
                then = ((deeper or {}).get("starts") or {}).get(name)
                if then is None:
                    unread.append(row)
                elif then.get("state") == C.IS_ANOTHER:
                    held.append(dict(row, d_at_16384=then.get("d")))
    if not laws:
        return _judge(None, "no law is read to N=4,096 in the bundle's tables", FROM_THE_TABLES)
    return _judge(not held, f"of {laws} laws read to N={JUDGE_N:,}, {len(above)} read above a line from empty or random "
                            f"there; {len(held)} still do at {CONFIRM_N:,} (none predicted, a prediction the study would "
                            f"be glad to see fail); {len(unread)} of them not read at {CONFIRM_N:,}",
                  FROM_THE_TABLES, above=above, held=held)


def beyond(focus: dict) -> dict:
    zones = focus.get("zones") or []
    by_role: Counter = Counter()
    hours: Counter = Counter()
    for zone in zones:
        role = (zone.get("class") or {}).get("role") or "not classed"
        by_role[(role, str(zone.get("stage")))] += 1
        hours[role] += float((zone.get("cost") or {}).get("core_hours") or 0.0)
    control = next((z for z in zones if str(z.get("label") or "").split("-")[-1] == "G1"
                    and str(z.get("of")) == str((focus.get("campaigns") or {}).get("S"))), None)
    members = [{"zone": z.get("label"), "its_laws": len(z.get("members") or []) + 1}
               for z in zones if z.get("stage") == "mapped"]
    return {"zones": {f"{role}, {stage}": count for (role, stage), count in sorted(by_role.items())},
            "core_hours": {role: round(value, 1) for role, value in hours.items()},
            "lattice_control": None if control is None else {"label": control.get("label"), "stage": control.get("stage"),
                                                             "class": (control.get("class") or {}).get("name")},
            "alike_to_their_centre": members}


def read(root: Path) -> dict:
    root = Path(root)
    focus = R.focus_of(root)
    study = json.loads((root / "study.json").read_text(encoding="utf-8")) if (root / "study.json").is_file() else {}
    now = study.get("built_utc") or ((focus.get("zone_now") or {}).get("at"))
    return {"contract": CONTRACT, "conditions": C.CONTRACT, "study": str(focus.get("study")), "build": study.get("build_number"),
            "read_utc": now, "criterion": CRITERION, "beyond": beyond(focus),
            "predictions": {"P1": p1(focus), "P2": p2(focus), "P3": p3(focus), "P4": p4(focus), "P5": p5(focus),
                            "P6": p6(focus, study, now), "P7": p7(root, focus)}}


def verdict(found: dict) -> str:
    judged = [found["predictions"][name]["holds"] for name in PREDICTED]
    return "fails" if False in judged else "passes" if all(h is True for h in judged) else "is not judged yet"


def render(found: dict) -> str:
    said = {True: "holds", False: "fails", None: "not yet"}
    judged = [found["predictions"][name]["holds"] for name in PREDICTED]
    lines = [f"Study {found['study']} on build {found['build']} at {found['read_utc']}: by study 182's criterion it "
             f"{verdict(found)} ({sum(1 for h in judged if h is True)} of {len(PREDICTED)} hold, "
             f"{sum(1 for h in judged if h is False)} fail, {sum(1 for h in judged if h is None)} not yet)", ""]
    for name in PREDICTED:
        p = found["predictions"][name]
        lines.append(f"{name} {said[p['holds']]}{'' if p['how'] == DIRECT else ' (' + p['how'] + ')'}: {p['read']}")
    for row in found["predictions"]["P7"].get("above") or []:
        lines.append(f"   {row['code'] or row['law'][:12]} (campaign {row['campaign']}): the {row['start']} start reads "
                     f"{row['d']} at N={JUDGE_N:,}, {row['made']}")
    more = found.get("beyond") or {}
    lines.append(f"Beyond the criterion: zones by their centre's class and how they ended {more.get('zones')}; core-hours "
                 f"{more.get('core_hours')}; the lattice control {more.get('lattice_control')}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_182_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a bundle of study 182, unpacked or its .tar.zst")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    from tools.replay_bundle import study_root
    root = args.bundle if args.bundle.is_dir() else study_root(args.bundle)
    found = read(root)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(render(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
