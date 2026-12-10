#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations import dex as D  # noqa: E402


def _science(args, parts: list[dict]) -> dict:
    if args.science_of:
        return dict(D.read_part(args.science_of)["science"])
    from graph_scale_dynamics.reporting import science_contract
    return science_contract.science()[0]


def matched(parts: list[dict], healed: dict) -> tuple[int, int]:
    from graph_scale_dynamics.operations import names
    first = D.registers_of(parts).get(names.KEY) or {}
    theirs = set((healed.get(names.KEY) or {}).get(names.NUMBERED) or {})
    held = set(first.get(names.NUMBERED) or {})
    return len(theirs & held), len(theirs - held)


def make(args) -> int:
    from graph_scale_dynamics.operations import prior
    parts = [D.read_in(path) for path in args.parts]
    healed = None
    if args.heal:
        from graph_scale_dynamics.operations import heal as H
        record, folder = (D.read_part(path) for path in args.heal)
        healed = H.applied(record, folder)
    if not parts and healed is None:
        raise SystemExit("name a dex or study bundle, or --heal a record and the dex of the folder that read it again")
    science = _science(args, parts + ([healed] if healed else []))
    every = parts + ([healed] if healed else [])
    label = args.label or "_".join(sorted({str(p.get("study") or "x") for p in every}))
    dex = D.merge(every, science=science, made_by={"study": label, "build": None, "folder": "tools/dex.py"},
                  verify_to=args.verify_to)
    kept_apart = prior.total(parts)
    if kept_apart:
        dex["held_back"] = {"prior": kept_apart}
        dex["changes"] = dict(dex.get("changes") or {}, words=list((dex.get("changes") or {}).get("words") or [])
                              + prior.words(kept_apart))
    D.with_classes(D.with_trails(dex))
    path = D.write(dex, Path(args.out), label)
    print(f"{path}: {len(dex['laws'])} laws, {len(dex['top'])} in the top, {len(dex['regions'])} regions, "
          f"{len(dex['chains'])} chains, from {len(dex['sources'])} sources"
          + (f", read again to N={dex['verify_to']:,}" if dex.get("verify_to") else ""))
    for line in prior.words(kept_apart):
        print(f"  {line}")
    if healed is not None:
        log = healed["heals"]
        tally = {}
        for row in log["by_size"].values():
            for name, count in row.items():
                tally[name] = tally.get(name, 0) + count
        print(f"  {log['record']} healed by {log['folder']}: {log['seeds']:,} seeds, "
              + ", ".join(f"{tally.get(name, 0):,} {name}" for name in H.VERDICTS) + "; laws "
              + ", ".join(f"{count:,} {name}" for name, count in log["law_verdicts"].items())
              + (f"; {len(log['denied']):,} taking no reading until read again" if log["denied"] else ""))
        if parts:
            both, new = matched(parts, healed)
            print(f"  classes of the healed record matched by their words: {both:,} to a class of the parts named, "
                  f"{new:,} new")
    table = (dex.get("classes") or {}).get("table") or {}
    print(f"  {len(table.get('classes') or [])} classes, each with its centre and bounds "
          f"(radius {table.get('radius')}), {int((table.get('not_classed') or {}).get('laws') or 0):,} laws not classed")
    return 0


def classes(args) -> int:
    part = D.read_part(args.dex)
    dex = D.merge([part], science=dict(part.get("science") or {}), made_by={"study": part.get("study"),
                                                                           "folder": "tools/dex.py"})
    table = ((D.with_classes(D.with_trails(dex)).get("classes") or {}).get("table") or {})
    rows = table.get("classes") or []
    rest = table.get("not_classed") or {}
    print(f"{part['name']}: {len(dex['laws'])} laws, {sum(r['laws'] for r in rows)} classed into {len(rows)} classes, "
          f"{rest.get('laws', 0)} not classed")
    for row in sorted(rows, key=lambda r: (-r["laws"], r["number"]))[:args.top]:
        words = ", ".join(f"{start} {word}" for start, word in row["words"].items())
        print(f"  {row['name']:>5} {row['laws']:>4} laws · {words}"
              + (f" · regions {', '.join(row['regions'])}" if row["regions"] else ""))
    if args.json:
        Path(args.json).write_text(json.dumps(table, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


def heal(args) -> int:
    from graph_scale_dynamics.operations import heal as H
    record, healed = D.read_part(args.record), D.read_part(args.healed)
    found = H.reading(record, healed)
    here = H.part_here(record, healed)
    held = []
    for part in (record, here):
        dex = D.merge([part], science=dict(part.get("science") or {}),
                      made_by={"study": part.get("study"), "folder": "tools/dex.py"})
        held.append(D.conditions_of(dex))
    changes = H.class_changes(held[0], held[1])
    cost = H.price(found, workers=args.workers)
    print(f"{record['name']} read again in {healed['name']}: {found['seeds']:,} seeds of the record")
    for n, row in found["by_size"].items():
        print(f"  N={int(n):>9,}: " + ", ".join(f"{row[name]:,} {name}" for name in H.VERDICTS))
    print(f"  differs at the record's own length: {found['differs_count']:,} certified here, "
          f"{found['apart_refused']:,} refused here (H1 holds where both are 0); zero-temperature seeds certified at "
          f"their first length here and longer than the record: {found['zero_temperature_longer_here']:,} (H2)")
    for n, row in cost["by_size"].items():
        print(f"  N={int(n):>9,}: the record {row['record_hours']:,} core-hours; the work here against the record's "
              f"{row['ratio_here'] if row['ratio_here'] is not None else '-'}, this machine's seconds against the "
              f"host's {row['seconds_here_to_record'] if row['seconds_here_to_record'] is not None else '-'}; "
              f"left about {row['left_core_hours']:,} core-hours")
    print(f"  classes at N={changes['at_n']:,} (the criterion's): {changes['read_here']:,} laws read here, "
          f"{changes['compared']:,} beside a reading of the record, {changes['changed']:,} with another word here"
          + "".join(f"; {one['law'][:12]} {', '.join(f'{s} {one['record'][s]} to {one['here'][s]}' for s in one['starts'])}"
                    for one in changes["laws"][:5])
          + f"; settled at 4,096 and 16,384: {changes['settled_compared']:,} compared, {changes['settled_changed']:,} changed")
    print(f"  the rest on {cost['workers']} workers: about {cost['left_core_hours']:,} core-hours, "
          f"{cost['left_wall_hours']:,} hours ({cost['said']})")
    if args.json:
        Path(args.json).write_text(json.dumps({"reading": found, "classes": changes, "price": cost}, indent=1,
                                              sort_keys=True) + "\n", encoding="utf-8")
    return 0


def show(args) -> int:
    part = D.read_part(args.dex)
    sha = (part.get("science") or {}).get("sha256")
    order = D.ranked(part["laws"], sha)
    print(f"{part['name']} ({part['kind']}): {len(part['laws'])} laws, science {str(sha)[:16]}, "
          f"{len(part.get('regions') or [])} regions, {len(part.get('chains') or [])} chains"
          + (f", read again to N={part['verify_to']:,}" if part.get("verify_to") else ""))
    for source in part.get("sources") or []:
        print(f"  from {source.get('name')} ({source.get('kind')}, study {source.get('study')}, "
              f"{source.get('laws')} laws, science {str(source.get('science'))[:16]})")
    for place, law in enumerate(order[:args.top]):
        entry = part["laws"][law]
        here = D.standing(entry, sha)
        checks = entry.get("verified") or []
        said = ", ".join(f"{v.get('agree')} agree {v.get('differ')} differ by {v.get('by')}" for v in checks)
        print(f"  {place + 1:>4} {law[:12]} score {here if here is not None else '-':>3} "
              f"best {D.best_score(entry):>3} {', '.join(entry.get('codes') or [])[:60]}"
              + (f" · verified: {said}" if said else ""))
    if args.json:
        Path(args.json).write_text(json.dumps({"laws": [part["laws"][law] for law in order]}, indent=1, default=str))
    return 0


def zones(args) -> int:
    from graph_scale_dynamics.operations import dex_check, zone_search
    from graph_scale_dynamics.operations import zone_choice as Z
    part = D.read_part(args.dex)
    sha = (part.get("science") or {}).get("sha256")
    held = dex_check.controls()
    laws = {}
    for law, entry in part["laws"].items():
        checks = entry.get("verified") or []
        verdict = (Z.CONFIRMED if args.as_verified else
                   dex_check.verdict_of({"agree": sum(int(v.get("agree") or 0) for v in checks),
                                         "differ": sum(int(v.get("differ") or 0) for v in checks)}))
        laws[law] = {"spec": entry["spec"], "verdict": verdict, "code": (entry.get("codes") or [law[:10]])[0],
                     "score": D.standing(entry, sha), "control": law in held}
    mapped = [zone for region in part.get("regions") or [] for zone in region.get("zones") or []]
    over = zone_search.passed_over(mapped, {law: entry["spec"] for law, entry in laws.items()})
    for zone in mapped:
        edges = zone.get("edges") or {}
        print(f"  {zone.get('region') or '-'} {zone.get('label')}: {zone.get('stage')}, {zone.get('kind')}, "
              f"{len(zone.get('members') or [])} laws alike, {sum(1 for e in edges.values() if e.get('held'))} of "
              f"{len(edges)} edges held to {zone.get('held_to') or '-'}, central law "
              f"{(zone.get('central') or {}).get('label') or '-'}")
    laws = {law: entry for law, entry in laws.items() if law not in over}
    found = Z.first(laws, radius=args.radius)
    tally = found["counts"]
    print(f"{part['name']}: {tally['laws']} laws, {tally[Z.CONFIRMED]} confirmed, {tally[Z.DENIED]} denied, "
          f"{tally[Z.UNMATCHED]} unmatched" + (" (every law taken as confirmed)" if args.as_verified else "")
          + f", {tally['controls']} of known answer")
    for place, group in enumerate(Z.groups(laws, args.radius)[:args.top]):
        print(f"  {place + 1:>3} {group['near']:>3} within {args.radius:g} of {group['code']} ({group['laws']} of "
              f"{', '.join(group['terms'])}, {group['dynamics']}; mean {group['mean']:.3f}, widest "
              f"{group['widest']:.3f}, best score {group['best']})")
    said = f" ({len(over)} laws passed over: inside or at the centre of a zone the dex holds)" if over else ""
    print(f"the next zone: {found['chosen']['code'] if found['chosen'] else 'none'}{said}: {found['why']}")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str))
    return 0


def register_of(path) -> dict:
    found = D.files(path, (D.NAME,))
    if D.NAME not in found:
        raise ValueError(f"{path} is not a dex: it holds no {D.NAME}")
    document = json.loads(found[D.NAME])
    if document.get("contract") == D.CONTRACT:
        return document
    part = D.read_part(path)
    dex = D.merge([part], science=part["science"],
                  made_by={"study": part.get("study"), "build": part.get("build"), "folder": None})
    return dict(D.document(dex), contract=part.get("contract"))


def register(args) -> int:
    document = register_of(args.dex)
    counts = document.get("counts") or {}
    older = document.get("contract") != D.CONTRACT
    print(f"{D.name_of(args.dex)} ({document.get('contract')}"
          + (": an older dex, its laws put into zones by its mapped regions, the rest each alone" if older else "")
          + f"): {counts.get('zones', 0):,} zones ({counts.get('mapped', 0):,} mapped, "
          f"{counts.get('not_mapped', 0):,} not mapped, {counts.get('parked', 0):,} parked, "
          f"{counts.get('one_reading', 0):,} of one reading) holding {counts.get('laws', 0):,} laws; "
          f"{counts.get('readings', 0):,} readings, {counts.get('here', 0):,} run by the folder that wrote it, "
          f"{counts.get('imported', 0):,} imported; {counts.get('verified_zones', 0):,} zones verified there")
    check = document.get("check") or {}
    for read in check.get("reads") or ([check] if check.get("mode") else []):
        print(f"  {read.get('bundle') or 'the dex it read in'} was taken {read.get('mode')}: {read.get('why')}")
    by_size: dict[int, list[int]] = {}
    for zone in document.get("zones") or []:
        for n, entry in (zone.get("sizes") or {}).items():
            held = by_size.setdefault(int(n), [0, 0, 0])
            held[0] += int(entry.get("readings") or 0)
            held[1] += int(entry.get("here") or 0)
            held[2] += int(entry.get("imported") or 0)
    for n in sorted(by_size):
        print(f"  N={n:>9,}: {by_size[n][0]:>6,} readings, {by_size[n][1]:>6,} run there, {by_size[n][2]:>6,} imported")
    order = sorted(document.get("zones") or [], key=lambda z: (-(z.get("deepest") or 0), z.get("zone") or 0))
    for zone in order[:args.top]:
        laws = zone.get("laws") or {}
        centre = zone.get("central") or {}
        name = centre.get("label") or next((codes[0] for codes in (e.get("codes") or [] for e in laws.values())
                                            if codes), zone.get("key"))
        verified = zone.get("verified") or {}
        print(f"  zone {zone.get('zone'):>4} {zone.get('status'):<11} {len(laws):>3} laws, to N="
              f"{int(zone.get('deepest') or 0):>9,}, {(zone.get('readings') or {}).get('here', 0):>4} run there, "
              f"{(zone.get('readings') or {}).get('imported', 0):>5} imported, "
              f"{'verified ' + str(verified.get('how')) if verified.get('here') else 'not verified there'}: "
              f"{name} · {(zone.get('class') or {}).get('name') or 'not classed'}"
              + (f" · {(zone.get('found') or {}).get('class')}" if (zone.get('found') or {}).get('class') else ""))
    found = (document.get("classes") or {}).get("found") or {}
    if found.get("said"):
        print(f"classes found: {found['said']}")
        for entry in sorted(found.get("outcomes") or [], key=lambda o: -int(o.get("readings") or 0))[:args.top]:
            print(f"  {entry['name']:>4} {int(entry['readings']):>6,} readings of {int(entry['laws']):>4,} laws: "
                  f"{entry['said']}")
        for entry in (found.get("classes") or [])[:args.top]:
            print(f"  {entry['name']:>4} {len(entry.get('zones') or []):>4} zones, {int(entry['laws']):>4,} laws, "
                  f"{int(entry['term_sets']):>3} term sets: {entry['said']}")
    if args.json:
        Path(args.json).write_text(json.dumps(document, indent=1, default=str))
    return 0


def law(args) -> int:
    from graph_scale_dynamics.operations import dex_law
    found = dex_law.of_law(dex_law.held(args.dex), args.law)
    print(f"{found['law']}: {found['readings']:,} readings in {found['dex']['name']}, {found['imported']:,} imported, "
          f"{found['here']:,} run by the folder that wrote it"
          + (f"; zone {found['zone']}, {'its central law' if found['central'] else found['role']}" if found["zone"] else ""))
    for group in found["sources"]:
        print(f"  {'the folder that wrote it' if group['here'] else group['source']}"
              f"{', campaign ' + str(group['campaign_id']) if group['campaign_id'] else ''}: to N={int(group['to_n'] or 0):,}")
        for row in group["rows"]:
            values = " ".join(f"{key}={row[key]:.3f}" if isinstance(row.get(key), (int, float)) else f"{key}=-"
                              for key in ("d_s", "d_V", "d_B", "d_w", "mean_degree"))
            print(f"    N={row['n']:>9,} {row['seeds']} seeds: {values}")
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1, default=str))
    return 0


def convert(args) -> int:
    from graph_scale_dynamics.operations import dex3
    table = Path(args.table).read_bytes() if args.table else None
    from graph_scale_dynamics.operations import dex_contracts
    contract = dex_contracts.written_as(args.to)
    path = D.converted(args.dex, Path(args.out), contract=contract, table=table)
    part = D.read_part(path)
    carried = D.table_in(path) if contract in dex3.CONTRACTS else None
    print(f"{path}: contract {contract}, {len(part['laws'])} laws, {len(part.get('zones') or [])} zones, "
          f"{len(part.get('chains') or [])} chains, {path.stat().st_size:,} bytes"
          + ("" if contract not in dex3.CONTRACTS else
             f"; its calibration table {'inside' if carried is not None else 'not carried'}"))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/dex.py")
    sub = parser.add_subparsers(dest="command", required=True)
    made = sub.add_parser("make", help="merge dexes and study bundles into one new dex")
    made.add_argument("parts", nargs="*")
    made.add_argument("--heal", nargs=2, metavar=("RECORD", "FOLDER_DEX"),
                      help="a record and the dex of the folder that read it again: the record healed by it (each "
                           "seed's verdict applied) merged after the parts named, whose class numbers come first")
    made.add_argument("--out", required=True)
    made.add_argument("--label")
    made.add_argument("--science-of", help="a part whose science the dex is read under (default: this tree's)")
    made.add_argument("--verify-to", type=int,
                      help="the size a study reading the dex in runs its laws again to (default: the ladder's base, "
                           "N=4,096); a level below the base is the base")
    classed = sub.add_parser("classes", help="a dex's laws by their class: each law's eight settled words, read from its "
                                             "own readings where the folder did not read them")
    classed.add_argument("dex")
    classed.add_argument("--top", type=int, default=25)
    classed.add_argument("--json")
    healing = sub.add_parser("heal", help="a dex read again in a folder of its own: each seed of the record verified, "
                                          "healed, apart, refused or unread, by size; the classes that change; the "
                                          "rest priced")
    healing.add_argument("record")
    healing.add_argument("healed", help="the dex the folder that read the record again wrote")
    healing.add_argument("--workers", type=int, default=16)
    healing.add_argument("--json")
    shown = sub.add_parser("show", help="a dex's or a study bundle's laws, best first")
    shown.add_argument("dex")
    shown.add_argument("--top", type=int, default=25)
    shown.add_argument("--json")
    zoned = sub.add_parser("zones", help="the zones the dex holds, its other laws grouped by term set, and the next "
                                         "zone the rule chooses")
    zoned.add_argument("dex")
    zoned.add_argument("--radius", type=float, default=0.1)
    zoned.add_argument("--as-verified", action="store_true",
                       help="every law taken as confirmed, as a study reading the dex in will find it if none differs")
    zoned.add_argument("--top", type=int, default=10)
    zoned.add_argument("--json")
    registered = sub.add_parser("register", help="the dex as the register of zones: every zone with its status, its "
                                                 "laws, its readings by size, run by the folder that wrote it or "
                                                 "imported, whether it was verified there, and the classes found")
    registered.add_argument("dex")
    registered.add_argument("--top", type=int, default=25)
    registered.add_argument("--json")
    one = sub.add_parser("law", help="one law's readings in a dex, by the folder or bundle that ran it, as the law "
                                     "page's tab 'in the dex' shows them")
    one.add_argument("dex")
    one.add_argument("law", help="its id, or its first eight characters or more")
    one.add_argument("--json")
    turned = sub.add_parser("convert", help="write a dex in contract 3, 3r or 4 (its calibration table inside) or 2, "
                                            "from a dex of either; nothing in it changes")
    turned.add_argument("dex")
    turned.add_argument("--out", required=True, help="the folder the converted dex is written into, under its own name")
    turned.add_argument("--to", choices=("3", "3r", "4", "2"), default="3")
    turned.add_argument("--table", help="the calibration table to carry (default: the dex's own, else this folder's "
                                        "when its cells are the ones the dex's science names)")
    args = parser.parse_args(argv)
    try:
        return {"make": make, "classes": classes, "heal": heal, "show": show, "zones": zones, "register": register, "law": law,
                "convert": convert}[args.command](args)
    except ValueError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
