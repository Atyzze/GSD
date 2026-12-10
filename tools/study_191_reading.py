#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import study_188_reading as R  # noqa: E402
from tools import study_190_reading as R190  # noqa: E402

CONTRACT = "gsd-study-191-reading-1"
STUDY = "191"
CRITERION = "graph_scale_dynamics/resources/readings/study_191_criterion.json"
PREDICTED = ("M1", "M2", "M3", "M4", "M5", "M6")
MEMBERS = ("study.json", "focus.json", R190.RUNS)
READ_IN_SECONDS = 120.0
RECORDED_DEX, PRIOR_DEX = "dex_190", "dex_187"


def _utc(text) -> datetime | None:
    try:
        return datetime.strptime(str(text), "%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError):
        return None


def uploads_of(focus: dict | None) -> list[dict]:
    from graph_scale_dynamics.operations import dex as D
    found: dict[str, dict] = {}
    for event in [*((focus or {}).get("uploads") or []), *((focus or {}).get("events") or [])]:
        if isinstance(event, dict) and event.get("uploaded"):
            found.setdefault(D.name_of(event["uploaded"]), {"name": D.name_of(event["uploaded"]), "at": event.get("at")})
    return sorted(found.values(), key=lambda upload: str(upload.get("at") or ""))


def m1(focus: dict | None) -> dict:
    from graph_scale_dynamics.operations import study_seed
    uploads = uploads_of(focus)
    if not uploads:
        return R._judge(None, "no dex uploaded yet")
    read_at = {str(record.get("bundle")): record.get("at") for record in study_seed.records(focus or {})}
    said, late, waiting = [], [], []
    for upload in uploads:
        began, ended = _utc(upload["at"]), _utc(read_at.get(upload["name"]))
        if ended is None:
            waiting.append(upload["name"])
            continue
        seconds = (ended - began).total_seconds() if began else None
        said.append(f"{upload['name']} read in {seconds:,.0f} s after its upload" if seconds is not None
                    else f"{upload['name']} read in, its upload's time unknown")
        if seconds is None or seconds > READ_IN_SECONDS:
            late.append(upload["name"])
    if late:
        return R._judge(False, "; ".join(said) + f"; past {READ_IN_SECONDS:.0f} s: {', '.join(late)}")
    if waiting:
        return R._judge(None, "; ".join(said + [f"{name} not read in yet" for name in waiting]))
    return R._judge(True, "; ".join(said))


def _laws_of(focus: dict | None, prefix: str) -> tuple[str | None, set[str]]:
    from graph_scale_dynamics.operations import study_seed
    for record in study_seed.records(focus or {}):
        if str(record.get("bundle") or "").startswith(prefix):
            return str(record["bundle"]), {str(law) for law in [*(record.get("laws") or {}),
                                                                 *(record.get("laws_only") or {})]}
    return None, set()


def m2(focus: dict | None) -> dict:
    from graph_scale_dynamics.operations import register
    recorded, recorded_laws = _laws_of(focus, RECORDED_DEX)
    prior, prior_laws = _laws_of(focus, PRIOR_DEX)
    if recorded is None or prior is None:
        return R._judge(None, "not both dexes read in yet")
    modes = register.modes(focus)
    judged = (((focus or {}).get("dex_check") or {}).get("laws")) or {}
    beside = sorted(law for law in recorded_laws if (judged.get(law) or {}).get("prior"))
    unmarked = sorted(law for law in prior_laws if law in judged and not judged[law].get("prior"))
    read = sum(1 for law in prior_laws if law in judged)
    holds = (modes.get(recorded) == register.AS_RECORDED and modes.get(prior) == register.PRIOR
             and not beside and not unmarked)
    return R._judge(holds, f"{recorded} {modes.get(recorded)}, {prior} {modes.get(prior)}; {len(beside)} of "
                           f"{len(recorded_laws)} laws of {recorded} judged beside a prior record; {read} of "
                           f"{len(prior_laws)} laws of {prior} judged, {len(unmarked)} of them not beside their record")


def m3_m4(record: Path | None, folder_dex: Path | None) -> tuple[dict, dict]:
    if record is None or folder_dex is None:
        none = R._judge(None, "the folder's dex and dex 187 are needed: --dex and --record")
        return none, none
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import heal as H
    found = H.reading(D.read_part(record), D.read_part(folder_dex))
    read = sum(row[name] for row in found["by_size"].values() for name in H.VERDICTS if name != H.UNREAD)
    if not read:
        none = R._judge(None, "no seed of dex 187 read here yet")
        return none, none
    sizes = ", ".join(f"N={int(n):,} {row[H.DIFFERS]:,}" for n, row in found["by_size"].items())
    return (R._judge(found["differs_count"] == 0 and found["apart_refused"] == 0,
                     f"{found['differs_count']:,} seeds differ at the record's own length ({sizes}); "
                     f"{found['apart_refused']:,} refused here with a counter apart; {read:,} of {found['seeds']:,} "
                     "seeds of the record read"),
            R._judge(found["zero_temperature_longer_here"] == 0,
                     f"{found['zero_temperature_longer_here']:,} zero-temperature seeds certified at their first length "
                     "here ran longer than the record"))


def _class_numbers(dex_path: Path) -> dict[str, str]:
    from graph_scale_dynamics.operations import dex as D
    part = D.read_part(dex_path)
    made = D.merge([part], science=dict(part.get("science") or {}), made_by={"study": part.get("study"),
                                                                            "folder": "tools/study_191_reading.py"})
    table = ((D.with_classes(D.with_trails(made)).get("classes") or {}).get("table") or {})
    return {"|".join(f"{start}:{word}" for start, word in sorted(row["words"].items())): str(row["name"])
            for row in table.get("classes") or []}


def m5(folder_dex: Path | None, recorded: Path | None, record: Path | None) -> dict:
    if folder_dex is None or recorded is None or record is None:
        return R._judge(None, "the folder's dex and both dexes are needed: --dex, --recorded and --record")
    from graph_scale_dynamics.operations import dex as D
    raw = json.loads(D.files(folder_dex, (D.NAME,)).get(D.NAME) or b"{}")
    part = D.read_part(folder_dex)
    held_back = int(((raw.get("held_back") or {}).get("laws")) or 0)
    wanted = set(D.read_part(recorded)["laws"]) | set(D.read_part(record)["laws"])
    missing = sorted(wanted - set(part["laws"]))
    lost = missing if len(missing) > held_back else []
    without = sum(1 for row in part.get("chains") or [] if row.get("certified") is None or not row.get("certified_under"))
    numbers = _class_numbers(folder_dex)
    twice = len(numbers) != len(set(numbers.values()))
    theirs = _class_numbers(recorded)
    renamed = sorted(name for words, name in theirs.items() if numbers.get(words) not in (None, name))
    holds = not lost and not without and not twice and not renamed
    return R._judge(holds, f"{len(part['laws']):,} laws in the folder's dex, {len(missing):,} of the two dexes' "
                           f"{len(wanted):,} not in it and {held_back:,} held back with a reason; {without:,} runs without a "
                           f"verdict; {len(numbers):,} classes{' (two with the same words)' if twice else ''}; "
                           f"{len(renamed):,} of dex 190's {len(theirs):,} classes numbered otherwise than dex 190 "
                           "numbered them" + (f" ({', '.join(renamed[:6])})" if renamed else ""))


def m6(runs: list[dict] | None, study: dict) -> dict:
    idle, lost = R190.p7(runs, study), R190.p10(runs)
    holds = None if idle["holds"] is None or lost["holds"] is None else bool(idle["holds"] and lost["holds"])
    return R._judge(holds, f"{idle['read']}; {lost['read']}")


def read(path: Path, *, folder_dex: Path | None = None, recorded: Path | None = None,
         record: Path | None = None) -> dict:
    from graph_scale_dynamics.operations import dex as D
    found = D.files(Path(path), MEMBERS)
    if "study.json" not in found:
        raise ValueError(f"{path} is no study bundle")
    study = json.loads(found["study.json"])
    focus = json.loads(found["focus.json"]) if "focus.json" in found else None
    runs = list(R._rows(found[R190.RUNS])) if R190.RUNS in found else None
    h1, h2 = m3_m4(record, folder_dex)
    judged = {"M1": m1(focus), "M2": m2(focus), "M3": h1, "M4": h2, "M5": m5(folder_dex, recorded, record),
              "M6": m6(runs, study)}
    ours = str(study.get("study_id")) == STUDY
    return {"contract": CONTRACT, "bundle": Path(path).name, "study": str(study.get("study_id")),
            "build_number": study.get("build_number"), "built_utc": study.get("built_utc"), "judged": ours,
            "said": None if ours else f"this bundle is study {study.get('study_id')}'s, not 191's: read, not judged",
            "uploads": uploads_of(focus), "predictions": {name: judged[name] for name in PREDICTED}}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_191_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle, its .tar.zst or its folder")
    parser.add_argument("--dex", help="the dex the folder wrote, for M3 to M5")
    parser.add_argument("--recorded", help="dex 190 as uploaded, for M5")
    parser.add_argument("--record", help="dex 187 as uploaded, for M3 to M5")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = read(Path(args.bundle), folder_dex=Path(args.dex) if args.dex else None,
                 recorded=Path(args.recorded) if args.recorded else None,
                 record=Path(args.record) if args.record else None)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(f"{found['bundle']}: study {found['study']}, build {found['build_number']}, built {found['built_utc']}")
    if found["said"]:
        print(found["said"])
    for name in PREDICTED:
        verdict = found["predictions"][name]
        word = {True: "holds", False: "fails", None: "not yet"}[verdict["holds"]] if found["judged"] else "read"
        print(f"{name} {word}: {verdict['read']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
