#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import conditions_reading as R  # noqa: E402
from tools import study_184_reading as B  # noqa: E402

CONTRACT = "gsd-study-185-reading-1"
CRITERION = "graph_scale_dynamics/resources/readings/study_185_criterion.json"
TO_THE_BIT_SHARE = 0.95
OFFERED_FROM, OFFERED_TO = 18, 30
PREDICTED = B.PREDICTED
CONFIRMED, TO_THE_BIT, OTHERWISE = "confirmed", "to the bit", "otherwise"


def _judge(holds, read: str) -> dict:
    return {"holds": holds, "read": read}


def zones_of(focus: dict) -> list[dict]:
    return list(((focus.get("dex_groups") or {}).get("zones")) or [])


def before(at, ended) -> bool:
    return bool(at) and bool(ended) and str(at) <= str(ended)


def verified_zones(focus: dict) -> dict:
    check = focus.get("dex_check") or {}
    ended = check.get("done_utc")
    judged = check.get("laws") or {}
    noted = ((focus.get("register") or {}).get("verified")) or {}
    cannot = B.cannot_of(focus)
    out = {"zones": 0, "read": 0, "bit": 0, "within": 0, "otherwise": 0, "late": 0, "cannot": 0, "where": []}
    for zone in zones_of(focus):
        laws = [str(law) for law in zone.get("laws") or []]
        if laws and all(law in cannot for law in laws):
            out["cannot"] += 1
            continue
        out["zones"] += 1
        entries = [dict(noted[law], law=law) for law in laws if law in noted]
        confirmed = [law for law in laws if (judged.get(law) or {}).get("verdict") == CONFIRMED]
        if not entries and not confirmed:
            continue
        out["read"] += 1
        hows = {entry.get("how") for entry in entries}
        if OTHERWISE in hows:
            out["otherwise"] += 1
            out["where"] += [{"zone": zone.get("number"), "law": entry["law"][:12], "where": entry.get("where")}
                             for entry in entries if entry.get("how") == OTHERWISE][:1]
        elif TO_THE_BIT in hows or confirmed:
            out["bit"] += 1
        else:
            out["within"] += 1
        times = [entry.get("at") for entry in entries] + [(judged.get(law) or {}).get("at") for law in confirmed]
        if not any(before(at, ended) for at in times):
            out["late"] += 1
    return out


def p1(focus: dict) -> dict:
    check = focus.get("dex_check") or {}
    if not check.get("done_utc"):
        return _judge(None, "no zone is chosen yet: the dex's zones are still being verified")
    found = verified_zones(focus)
    zones = max(1, found["zones"])
    holds = (found["read"] == found["zones"] and found["late"] == 0 and found["otherwise"] == 0
             and found["bit"] / zones >= TO_THE_BIT_SHARE)
    where = "; ".join(f"zone {w['zone']} ({w['law']}): {w['where']}" for w in found["where"][:3])
    return _judge(holds, f"{found['read']} of {found['zones']} zones this folder can run had one reading run here and "
                         f"compared with the dex ({found['zones'] - found['late']} before the first zone was chosen, "
                         f"every one predicted): {found['bit']} to the bit ({found['bit'] / zones:.0%}; "
                         f"{TO_THE_BIT_SHARE:.0%} predicted), {found['within']} within the probes' tolerances, "
                         f"{found['otherwise']} read otherwise (none predicted); {found['cannot']} zones it cannot run"
                         + (f"; read otherwise: {where}" if where else ""))


def p3(focus: dict) -> dict:
    groups = focus.get("dex_groups") or {}
    if not B.B.second_of(focus).get("done_utc"):
        return _judge(None, "the second size is not read yet")
    offered = int(groups.get("offered") or 0)
    return _judge(OFFERED_FROM <= offered <= OFFERED_TO,
                  f"{offered} zones offered once the second size is read ({OFFERED_FROM} to {OFFERED_TO} predicted, "
                  f"23 in study 184); {(groups.get('parked') or {}).get('laws')} laws parked")


def read(root: Path) -> dict:
    root = Path(root)
    focus = R.focus_of(root)
    found = B.read(root)
    found.update(contract=CONTRACT, criterion=CRITERION)
    found["predictions"].update(P1=p1(focus), P3=p3(focus))
    found["not_predicted"]["ticks"] = (focus.get("ticks") or {}).get("ever") or {}
    return found


def verdict(found: dict) -> str:
    return B.verdict(found)


def render(found: dict) -> str:
    said = B.render(found).replace("by study 184's criterion", "by study 185's criterion", 1)
    ticks = (found.get("not_predicted") or {}).get("ticks") or {}
    if ticks.get("times"):
        said += (f"\n  the controller's other ticks failed {int(ticks['times'])} times, the last {ticks.get('tick')}: "
                 f"{ticks.get('error')} at {ticks.get('where')}")
    return said


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_185_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a bundle of study 185, unpacked or its .tar.zst")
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
