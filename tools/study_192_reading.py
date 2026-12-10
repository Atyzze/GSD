#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import study_188_reading as R  # noqa: E402
from tools import study_191_reading as R191  # noqa: E402

CONTRACT = "gsd-study-192-reading-1"
STUDY = "192"
CRITERION = "graph_scale_dynamics/resources/readings/study_192_criterion.json"
PREDICTED = ("E1", "E2", "E3", "E4", "E5", "E6", "E7")
RUNS = "tables/runs.ndjson.gz"
JUDGED_FROM_HOURS = 12.0
BLIND, SEED = "blind", "seed"


def kinds_of(study: dict) -> dict[str, str]:
    return {str(c["campaign_id"]): str(((c.get("study_design") or {}).get("kind")) or "")
            for c in study.get("campaigns") or []}


def own(kinds: dict[str, str], campaign: str) -> bool:
    return kinds.get(str(campaign)) not in (None, SEED)


def began_of(study: dict) -> str | None:
    found = sorted(str(c.get("created_utc")) for c in study.get("campaigns") or []
                   if ((c.get("study_design") or {}).get("kind")) == BLIND and c.get("created_utc"))
    return found[0] if found else None


def e1(focus: dict | None, study: dict) -> dict:
    from graph_scale_dynamics.operations import study_seed
    uploads = R191.uploads_of(focus)
    first = str(uploads[0]["at"]) if uploads else None
    named = {upload["name"] for upload in uploads}
    records = [(str(record.get("bundle")), str(record.get("at") or "")) for record in study_seed.records(focus or {})]
    unasked = sorted(name for name, _at in records if name not in named)
    early = sorted(name for name, at in records if first is None or at < first)
    seeded = sorted(str(c.get("created_utc") or "") for c in study.get("campaigns") or []
                    if ((c.get("study_design") or {}).get("kind")) == SEED)
    before = [at for at in seeded if first is None or at < first]
    blind = sum(1 for kind in kinds_of(study).values() if kind == BLIND)
    holds = not unasked and not early and not before and blind > 0
    return R._judge(holds, f"{blind} blind campaigns; {len(records)} dex read in, "
                           f"{len(unasked)} of them never uploaded, {len(early)} before the first upload; "
                           f"{len(seeded)} dex campaigns, {len(before)} made before the first upload"
                           + (f" (the first upload at {first})" if first else " (nothing uploaded yet)"))


def e3(focus: dict | None) -> dict:
    from graph_scale_dynamics.operations import register
    taken = register.modes(focus)
    if not taken:
        return R._judge(None, "no dex read in yet")
    good = (register.AS_RECORDED, register.ONE_A_ZONE)
    return R._judge(all(mode in good for mode in taken.values()),
                    "; ".join(f"{name} read in {mode}" for name, mode in sorted(taken.items())))


def _first_late_runs(root: Path, kinds: dict[str, str]) -> dict[tuple, str]:
    from graph_scale_dynamics.research import early_gate as G
    first: dict[tuple, str] = {}
    with gzip.open(root / RUNS, "rt", encoding="utf-8") as handle:
        for line in handle:
            run = json.loads(line)
            key = (str(run["campaign_id"]), str(run["candidate_id"]))
            if own(kinds, key[0]) and int(run.get("n") or 0) == G.LATE and run.get("finished_utc"):
                first[key] = min(first.get(key, "~"), str(run["finished_utc"]))
    return first


def _hours(began: str | None, until: str | None) -> float | None:
    start, end = R191._utc(began), R191._utc(until)
    return None if start is None or end is None else (end - start).total_seconds() / 3600.0


def classes_of(uploaded: Path) -> list[dict]:
    from graph_scale_dynamics.operations import dex as D
    part = D.read_part(uploaded)
    made = D.merge([part], science=dict(part.get("science") or {}),
                   made_by={"study": part.get("study"), "folder": "tools/study_192_reading.py"})
    table = (D.with_classes(D.with_trails(made)).get("classes") or {}).get("table") or {}
    return [{"name": str(row["name"]), "words": dict(row.get("words") or {}), "laws": len(row.get("members") or [])}
            for row in table.get("classes") or []]


def reached(root: Path, study: dict) -> tuple[dict, dict]:
    from graph_scale_dynamics.research import class_prediction as P
    words, _specs = P.words_of_bundle(root, at_n=4096)
    return words, _first_late_runs(root, kinds_of(study))


def found_by_itself(root: Path, study: dict, classes: list[dict], until: str | None,
                    read: tuple[dict, dict] | None = None) -> dict:
    from graph_scale_dynamics.observability import conditions as C
    kinds = kinds_of(study)
    words, first = read if read is not None else reached(root, study)
    seen: dict[tuple, str] = {}
    for key, word in words.items():
        at = first.get(key)
        if not own(kinds, key[0]) or at is None or (until is not None and at > until):
            continue
        told = tuple(word[name] for name in C.ORDER)
        seen[told] = min(seen.get(told, "~"), at)
    found = [dict(row, since=seen[told]) for row in classes
             if (told := tuple(str(row["words"].get(name)) for name in C.ORDER)) in seen]
    return {"classes": len(classes), "found": len(found), "laws": sum(row["laws"] for row in classes),
            "laws_found": sum(row["laws"] for row in found), "words_here": len(seen),
            "hours": _hours(began_of(study), until or study.get("built_utc")),
            "by_class": sorted(({"class": row["name"], "laws": row["laws"], "since": row["since"]} for row in found),
                               key=lambda row: row["since"])}


def entered_at(focus: dict | None) -> str | None:
    from graph_scale_dynamics.operations import study_seed
    uploads = R191.uploads_of(focus)
    if uploads:
        return str(uploads[0]["at"])
    read_in = sorted(str(record.get("at")) for record in study_seed.records(focus or {}) if record.get("at"))
    return read_in[0] if read_in else None


def e4(root: Path | None, focus: dict | None, study: dict, uploaded: Path | None) -> tuple[dict, dict | None]:
    if root is None or uploaded is None:
        return R._judge(None, "the bundle's folder and dex 191 are needed: a folder or archive and --uploaded"), None
    until = entered_at(focus)
    found = found_by_itself(root, study, classes_of(uploaded), until)
    when = (f"when the dex entered, {found['hours']:.1f} hours into the blind draw" if until and found["hours"] is not None
            else f"so far, {found['hours']:.1f} hours into the blind draw" if found["hours"] is not None else "so far")
    said = (f"{when}: the folder's own laws reached {found['words_here']} words at N=4,096; {found['found']} of dex "
            f"191's {found['classes']} classes among them, holding {found['laws_found']} of its {found['laws']} "
            f"classed laws ({found['laws_found'] / found['laws']:.0%})" if found["laws"] else f"{when}: dex 191 holds no class")
    if not until:
        return R._judge(None, said + "; no dex uploaded or read in yet"), found
    if found["hours"] is None or found["hours"] < JUDGED_FROM_HOURS:
        return R._judge(None, said + f"; the dex entered before {JUDGED_FROM_HOURS:.0f} hours in: read, not judged"), found
    holds = 2 * found["laws_found"] > found["laws"] and 2 * found["found"] < found["classes"]
    return R._judge(holds, said), found


def e5(folder_dex: Path | None, uploaded: Path | None) -> dict:
    if folder_dex is None or uploaded is None:
        return R._judge(None, "the folder's dex and dex 191 are needed: --dex and --uploaded")
    from graph_scale_dynamics.operations import dex as D
    raw = json.loads(D.files(folder_dex, (D.NAME,)).get(D.NAME) or b"{}")
    part = D.read_part(folder_dex)
    held_back = int(((raw.get("held_back") or {}).get("laws")) or 0)
    wanted = set(D.read_part(uploaded)["laws"])
    missing = sorted(wanted - set(part["laws"]))
    lost = missing if len(missing) > held_back else []
    without = sum(1 for row in part.get("chains") or [] if row.get("certified") is None or not row.get("certified_under"))
    numbers = R191._class_numbers(folder_dex)
    twice = len(numbers) != len(set(numbers.values()))
    return R._judge(not lost and not without and not twice,
                    f"{len(part['laws']):,} laws in the folder's dex, {len(missing):,} of dex 191's {len(wanted):,} not "
                    f"in it and {held_back:,} held back with a reason; {without:,} runs without a verdict; "
                    f"{len(numbers):,} classes{', two with the same words' if twice else ', no two with the same words'}")


def e7(root: Path | None, study: dict) -> tuple[dict, dict | None]:
    if root is None:
        return R._judge(None, "the bundle's folder is needed"), None
    from graph_scale_dynamics.research import early_gate as G
    kinds = kinds_of(study)
    rows = [row for row in G.rows_of_bundle(root) if own(kinds, row["campaign"])]
    key, hits, agree = G.CHOSEN
    found = G.replay(rows, key=key, hits=hits, agree=agree)
    said = (f"{found['laws']:,} of the folder's own laws read at N=1,024 and 4,096; the chosen setting would have "
            f"held {found['held']:,} ({found['spared']:.0%} of the hours at 4,096 and above) and missed "
            f"{found['misses']:,}; measured only, it held none")
    if not rows:
        return R._judge(None, "no law of the folder's own read at N=1,024 and 4,096 yet"), found
    return R._judge(found["misses"] == 0, said), found


def bundle_folder(path: Path) -> Path:
    if Path(path).is_dir():
        return root_of(Path(path))
    from tools import read_bundle as RB
    return root_of(RB.unpacked(Path(path), RB.scratch_dir("gsd-study-192-")))


def root_of(path: Path) -> Path:
    if (path / "study.json").is_file():
        return path
    found = sorted(p.parent for p in path.glob("*/study.json"))
    if len(found) != 1:
        raise ValueError(f"{path} holds {len(found)} study bundles: name one")
    return found[0]


def read(path: Path, *, folder_dex: Path | None = None, uploaded: Path | None = None, whole: bool = True) -> dict:
    root = bundle_folder(Path(path)) if whole else None
    from graph_scale_dynamics.operations import dex as D
    found = D.files(root or Path(path), R191.MEMBERS)
    if "study.json" not in found:
        raise ValueError(f"{path} is no study bundle")
    study = json.loads(found["study.json"])
    focus = json.loads(found["focus.json"]) if "focus.json" in found else None
    runs = list(R._rows(found[RUNS])) if RUNS in found else None
    fourth, by_itself = e4(root, focus, study, uploaded)
    seventh, gate = e7(root, study)
    judged = {"E1": e1(focus, study), "E2": R191.m1(focus), "E3": e3(focus), "E4": fourth,
              "E5": e5(folder_dex, uploaded), "E6": R191.m6(runs, study), "E7": seventh}
    ours = str(study.get("study_id")) == STUDY
    return {"contract": CONTRACT, "bundle": Path(path).name, "study": str(study.get("study_id")),
            "build_number": study.get("build_number"), "built_utc": study.get("built_utc"), "judged": ours,
            "said": None if ours else f"this bundle is study {study.get('study_id')}'s, not 192's: read, not judged",
            "uploads": R191.uploads_of(focus), "found_by_itself": by_itself,
            "early_gate": None if gate is None else {k: v for k, v in gate.items() if k != "missed"},
            "predictions": {name: judged[name] for name in PREDICTED}}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_192_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", help="a study bundle, its .tar.zst or its folder")
    parser.add_argument("--dex", help="the dex the folder wrote, for E5")
    parser.add_argument("--uploaded", help="dex 191 in contract 4 as uploaded (or before), for E4 and E5")
    parser.add_argument("--json", help="write the reading as JSON here")
    args = parser.parse_args(argv)
    found = read(Path(args.bundle), folder_dex=Path(args.dex) if args.dex else None,
                 uploaded=Path(args.uploaded) if args.uploaded else None)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    print(f"{found['bundle']}: study {found['study']}, build {found['build_number']}, built {found['built_utc']}")
    if found["said"]:
        print(found["said"])
    for name in PREDICTED:
        verdict = found["predictions"][name]
        word = {True: "holds", False: "fails", None: "not yet"}[verdict["holds"]] if found["judged"] else "read"
        print(f"{name} {word}: {verdict['read']}")
    by_class = collections.OrderedDict((row["class"], row) for row in (found["found_by_itself"] or {}).get("by_class") or [])
    for name, row in by_class.items():
        print(f"  {name:>5} {row['laws']:>4} laws, reached here at {row['since']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
