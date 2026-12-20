#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.research import behaviours as B  # noqa: E402
from graph_scale_dynamics.resources import committed  # noqa: E402

TABLES = ("study.json", "tables/laws.ndjson.gz", "tables/rungs.ndjson.gz", "tables/chains.ndjson.gz")
LAWS_CONTRACT = "gsd-study-laws-1"


def lines_of(raw: bytes):
    return (json.loads(line) for line in gzip.decompress(raw).decode("utf-8").splitlines() if line.strip())


NO_TABLE = ("this tree has no calibration table in force ({where} is missing or of another suite): a lattice start would be "
            "read against its whole dimension, and kept and another would be other words than the folder's; install "
            "the table {name} carries, or the tree's calibration/seed_table.json, and read again")
ANOTHER_TABLE = ("this tree's calibration table is not the one {name} was read on (cells {here} here, {there} there): its "
                 "words would be read on other references; install the table {name} carries and read again")


def table_refusal(name: str, raw_there: bytes | None, root: Path | None = None) -> str | None:
    from graph_scale_dynamics import calibration
    from graph_scale_dynamics.reporting import science_contract
    held = Path(calibration.durable_artifact_path(root))
    if calibration.table_in_force(root) is None:
        return NO_TABLE.format(where=held.name, name=name)
    here, there = science_contract.cells_sha256(held.read_bytes()), science_contract.cells_sha256(raw_there)
    if there is not None and there != here:
        return ANOTHER_TABLE.format(name=name, here=here[:12], there=there[:12])
    return None


def on_its_table(name: str, raw_there: bytes | None) -> None:
    why = table_refusal(name, raw_there)
    if why:
        raise ValueError(why)


def opened(path: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.reporting.science_contract import TABLE_IN_BUNDLE
    found = D.files(Path(path), TABLES)
    missing = [name for name in TABLES if name not in found]
    if missing:
        raise ValueError(f"{path} is no study bundle with tables: {', '.join(missing)} missing")
    on_its_table(Path(path).name, D.files(Path(path), (TABLE_IN_BUNDLE,)).get(TABLE_IN_BUNDLE))
    study = json.loads(found["study.json"])
    kinds = {str(c.get("campaign_id")): str((c.get("study_design") or {}).get("kind")) for c in study.get("campaigns") or []}
    specs: dict[str, dict] = {}
    blind: dict[str, str | None] = {}
    seeded: set[str] = set()
    for row in lines_of(found["tables/laws.ndjson.gz"]):
        law = str(row["candidate_id"])
        if row.get("spec"):
            specs.setdefault(law, row["spec"])
        if kinds.get(str(row.get("campaign_id"))) == "blind":
            blind[law] = row.get("code")
        elif kinds.get(str(row.get("campaign_id"))) == "seed":
            seeded.add(law)
    by_law = B.deepest_rows(lines_of(found["tables/rungs.ndjson.gz"]))
    ends = B.deepest_rows(lines_of(found["tables/rungs.ndjson.gz"]), field="start_ends")
    return {"study": str(study.get("study_id")), "name": Path(path).name, "specs": specs, "blind": blind, "seeded": seeded, "by_law": by_law,
            "held": B.read(by_law, specs), "ends": ends, "seconds": seconds_of(lines_of(found["tables/chains.ndjson.gz"]))}


def seconds_of(rows) -> dict[tuple[str, int, str], float]:
    out: dict[tuple[str, int, str], float] = collections.defaultdict(float)
    for row in rows:
        if isinstance(row.get("seconds"), (int, float)):
            start = "given" if str(row.get("chain")) == "random" else str(row.get("chain"))
            out[(str(row["candidate_id"]), int(row["n"]), start)] += float(row["seconds"])
    return dict(out)


def of_dex(path: Path) -> dict:
    from graph_scale_dynamics.operations import dex as D
    on_its_table(Path(path).name, D.table_in(Path(path)))
    part = D.read_in(Path(path))
    specs = {str(law): entry.get("spec") for zone in part.get("zones") or [] for law, entry in (zone.get("laws") or {}).items()}
    by_law = B.deepest_rows(part.get("rungs") or [])
    return {"name": Path(path).name, "specs": specs, "by_law": by_law, "held": B.read(by_law, specs)}


def said(found: dict) -> list[str]:
    out = [f"{found['laws']:,} laws; read to " + ", ".join(f"{n:,}: {count:,}" for n, count in found["read_to"].items())]
    for row in found["kept"]:
        words = ", ".join(f"{word} {a} of {b}" for word, (a, b) in row["by_word"].items())
        out.append(f"  N={row['n']:,} to {row['to']:,}: {row['same']} of {row['starts']} starts ({100 * row['share']:.1f}%), "
                   f"{row['classes_same']} of {row['classes']} whole classes; {words}")
    for rule in found["rules"]:
        if not rule["starts"]:
            continue
        spared = (f", {rule['hours_spared']} of {rule['hours']} h at N={rule['to']:,} spared" if rule.get("hours") else "")
        out.append(f"  the {rule['rule']} rule from {rule['from'][0]:,} and {rule['from'][1]:,}: wrong on {rule['wrong']} of "
                   f"{rule['starts']} starts ({100 * rule['share_wrong']:.2f}%), {rule['laws_wrong']} of {rule['laws']} "
                   f"laws{spared}")
    for n, row in found["classes"].items():
        out.append(f"  N={int(n):,}: {row['classes']} classes over {row['laws']} laws, {row['once']} seen once, the next law "
                   f"new {100 * row['next_new']:.1f}%, ten hold {100 * row['top_ten']:.1f}%")
    out.append(f"  words outside the six: {found['other_words'] or 'none'}")
    return out


def was_of(law: str, blind: dict) -> dict | None:
    key = B.class_key((blind.get(law) or {}).get(1024))
    return {"n": 1024, "class": key} if key else None


def laws_file(bundle: dict, dex: dict, *, study: str, draw: int, each: int, sources: dict) -> dict:
    used = {law for source in (bundle, dex) for law, held in source["held"].items() if B.TO_N in held}
    blind = {law: bundle["held"].get(law) or {} for law in bundle["blind"] if law not in dex["specs"]}
    parts = B.chosen(blind, used=used, salt=f"study {study}", draw=draw, each=each)
    laws = [{"candidate_id": law, "label": law[:12], "part": part, "was": was_of(law, blind), "spec": bundle["specs"][law]}
            for law, part in sorted(parts.items())]
    new = sorted(law for law in dex["specs"] if law not in used)
    return {"contract": LAWS_CONTRACT, "study": study, "from": sources,
            "said": (f"{draw} laws drawn by hash from the blind draw, then at most {each} of every class of eight words the blind "
                     f"draw read at 1,024, drawn by hash; no law of the dex, whose laws all run again beside the list, and no law "
                     "the folder or its dex had read at 65,536, where the rule was found and checked"),
            "left_out": len(used), "parts": dict(collections.Counter(law["part"] for law in laws)),
            "dex": {"name": sources["dex"], "laws": len(dex["specs"]), "read_at_65536": len(dex["specs"]) - len(new),
                    "said": "the laws of the dex neither the folder nor the dex had read at 65,536: judged beside the list",
                    "not_read_at_65536": new}, "laws": laws}


def sha_of(path: Path) -> str | None:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest() if Path(path).is_file() else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/behaviour_reading.py: see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="do", required=True)
    read = sub.add_parser("read", help="the words by size, the rules and the classes of a study bundle or a dex")
    read.add_argument("path")
    read.add_argument("--json", help="write the reading as JSON here")
    read.add_argument("--dex", action="store_true", help="the path is a dex")
    choose = sub.add_parser("choose", help="the laws a next study runs, drawn by hash")
    choose.add_argument("bundle")
    choose.add_argument("dex")
    choose.add_argument("--study", required=True)
    choose.add_argument("--draw", type=int, default=200)
    choose.add_argument("--each", type=int, default=3)
    choose.add_argument("--write", action="store_true", help="write study_<study>_laws.json into the tree")
    args = parser.parse_args(argv)
    if args.do == "read":
        held = of_dex(Path(args.path)) if args.dex else opened(Path(args.path))
        found = dict(B.reading(held["by_law"], held["held"], seconds=held.get("seconds")), source=held["name"])
        if args.json:
            Path(args.json).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
        print("\n".join(said(found)))
        return 0
    bundle, dex = opened(Path(args.bundle)), of_dex(Path(args.dex))
    sources = {"bundle": bundle["name"], "bundle_sha256": sha_of(args.bundle), "dex": dex["name"], "dex_sha256": sha_of(args.dex)}
    found = laws_file(bundle, dex, study=str(args.study), draw=args.draw, each=args.each, sources=sources)
    if args.write:
        committed.path(f"study_{args.study}_laws.json").write_text(json.dumps(found, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"laws": len(found["laws"]), "parts": found["parts"], "left_out": found["left_out"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
