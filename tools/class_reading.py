#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from graph_scale_dynamics.research import class_audit as A  # noqa: E402
from graph_scale_dynamics.research import class_prediction as P  # noqa: E402

READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
CRITERION = READINGS / "class_reading_criterion_1.json"
JUDGED = READINGS / "class_reading_1_judged.json"
CONTRACT = "gsd-class-reading-1"


def bundle_root(path: Path) -> Path:
    from read_bundle import scratch_dir, unpacked
    path = Path(path)
    return unpacked(path, scratch_dir("gsd-class-reading-")) if path.is_file() else unpacked(path, path)


def digest(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def table() -> dict:
    return A.load(ROOT / "calibration" / "seed_table.json")


def measured(bundle: Path, dex_path: Path, *, draws: int = 20, orders: int = 30) -> dict:
    root = bundle_root(bundle)
    words, specs = P.words_of_bundle(root)
    dex = A.load(dex_path)
    laws, refs = A.laws_of(dex), A.references(table())
    found = {"paper_and_starts": P.reading(words, specs), "probes": A.probes_decisive(laws, refs),
             "groupings": A.groupings(laws, refs, draws=draws, orders=orders)}
    found["grouping_chosen"] = chosen_grouping(found["groupings"], A.load(CRITERION))
    found["definitions"] = A.definitions(laws, refs, name=found["grouping_chosen"] or A.ANCHORED, draws=draws)
    found["audit"] = {"laws": len(laws), "words_back_from_numbers": A.words_back(laws), "noise": A.noise(laws),
                      "second_size": A.second_size(laws), "projection": A.projected(laws),
                      "zones": A.zones_apart(dex, laws, refs), "record": A.record_faults(dex)}
    found["inputs"] = {"bundle": root.name, "dex": Path(dex_path).name, "dex_sha256": digest(dex_path),
                       "table_cells": len(table().get("cells") or {})}
    return found


def chosen_grouping(groupings: dict, criterion: dict) -> str | None:
    del criterion
    for name in A.GROUPINGS:
        method = groupings["methods"][name]
        wide, pairs = method["pairs_further_than_the_rule"]
        if (max(method["laws_moved_by_order"]) == 0 and method["law_pairs_moved_by_noise"] <= 0.005
                and (pairs == 0 or wide / pairs <= 0.01)):
            return name
    return None


def chosen_definition(definitions: dict) -> str | None:
    found = definitions["definitions"]
    ceiling = 2.0 * found[A.SETTLED]["law_pairs_moved_by_noise"]
    for name in reversed(A.DEFINITIONS):
        if found[name]["projects_onto_916"] and found[name]["law_pairs_moved_by_noise"] <= ceiling:
            return name
    return None


def worth(probe: dict) -> bool:
    return (probe["words_changed"] >= 0.01 * probe["of_words"]
            or probe["anchors_changed"] >= 0.01 * max(1, probe["of_anchored_readings"]))


def judged(found: dict, criterion: dict) -> dict:
    starts = found["paper_and_starts"]["starts"]
    paper = {name: row["paper_and_terms"] for name, row in starts.items()}
    running = [name for name, row in starts.items() if row["the_other_seven_and_the_law"] < 0.95]
    probes = [name for name, row in found["probes"].items() if worth(row)]
    grouping, definition = found["grouping_chosen"], chosen_definition(found["definitions"])
    holds = {"B1": all(value >= 0.75 for value in paper.values()), "B2": len(running) == len(starts),
             "B4": grouping == A.ANCHORED, "B5": definition == A.OUTCOMES}
    return {"contract": CONTRACT, "criterion": criterion["contract"], "holds": holds,
            "passes": all(holds.values()), "failing": [name for name, value in holds.items() if not value],
            "starts_worth_running": running, "probes_worth_reading": probes, "grouping": grouping,
            "class": definition, "found": found}


def _share(part: int, whole: int) -> str:
    return f"{part:,} of {whole:,} ({part / whole:.1%})" if whole else "none"


def render(result: dict, criterion: dict) -> str:
    found = result["found"]
    said = {True: "holds", False: "fails"}
    lines = ["# What a class is: reading B, judged", "",
             f"Read by `tools/class_reading.py` from `{found['inputs']['bundle']}` and `{found['inputs']['dex']}` "
             f"against `graph_scale_dynamics/resources/readings/class_reading_criterion_1.json` (committed "
             f"{criterion['committed_utc']}, after the sandbox preview it names).", "",
             f"**{'Every part holds' if result['passes'] else 'Failing: ' + ', '.join(result['failing'])}.** The class "
             f"949 reads: **{result['class']}**, its outcomes grouped **{result['grouping']}**.", "",
             "| | expected | |", "|---|---|---|"]
    lines += [f"| {name} | {criterion['parts'][name]['expected']} | **{said[value]}** |"
              for name, value in result["holds"].items()]
    paper = found["paper_and_starts"]
    lines += ["", f"## B1 and B2: what the paper predicts and what each start adds ({paper['laws']:,} laws, N=4,096)", "",
              "| start | most common word | the paper's categories | nearest neighbours, paper and terms | "
              "from the other seven and the law |", "|---|---|---|---|---|"]
    lines += [f"| {name} | {row['most_common']:.3f} | {row['paper_categories']:.3f} | {row['paper_and_terms']:.3f} | "
              f"{row['the_other_seven_and_the_law']:.3f} |" for name, row in paper["starts"].items()]
    lines += ["", f"The role: {paper['role']['paper_and_terms']:.3f} by nearest neighbours against "
                  f"{paper['role']['most_common']:.3f} for the most common; all eight words at once "
                  f"{paper['all_eight']['paper_and_terms']:.3f} against {paper['all_eight']['most_common']:.3f}, "
                  f"over {paper['all_eight']['distinct']:,} distinct sets of eight.",
              "", "## B3: the probes", "", "| probe taken out | words changed | anchors changed | worth reading |",
              "|---|---|---|---|"]
    lines += [f"| {name} | {_share(row['words_changed'], row['of_words'])} | "
              f"{_share(row['anchors_changed'], row['of_anchored_readings'])} | "
              f"{'yes' if name in result['probes_worth_reading'] else 'no'} |" for name, row in found["probes"].items()]
    groups = found["groupings"]
    lines += ["", f"## B4: outcomes ({groups['readings']:,} settled readings; anchored by dimension "
                  f"{', '.join(f'{k} {v:,}' for k, v in groups['anchored_readings'].items())})", "",
              "| grouping | outcomes | law classes | pairs in one outcome further than the rule | law pairs moved by "
              "noise | laws moved by order |", "|---|---|---|---|---|---|"]
    for name, row in groups["methods"].items():
        wide, pairs = row["pairs_further_than_the_rule"]
        lines.append(f"| {name} | {row['outcomes']} | {row['law_classes']} | {_share(wide, pairs)} | "
                     f"{row['law_pairs_moved_by_noise']:.2%} | {row['laws_moved_by_order'][0]} to "
                     f"{row['laws_moved_by_order'][1]} |")
    defs = found["definitions"]
    lines += ["", f"## B5: the class of a law ({defs['laws']} laws of the dex, {defs['draws']} draws of noise)", "",
              "| class | classes | holding nine tenths | law pairs moved by noise | laws moved in a draw | inside "
              "scheme 916 |", "|---|---|---|---|---|---|"]
    lines += [f"| {name} | {row['classes']} | {row['classes_holding_nine_tenths']} | "
              f"{row['law_pairs_moved_by_noise']:.2%} | {row['laws_moved_in_a_draw']} | "
              f"{'yes' if row['projects_onto_916'] else 'no'} |" for name, row in defs["definitions"].items()]
    audit = found["audit"]
    second = audit["second_size"]
    lines += ["", "## The audit beside it (dex 185)", "",
              f"* Words back from the stored numbers: {audit['words_back_from_numbers']} of {audit['laws']} laws; "
              f"916 keys back: {audit['projection']['keys_916_from_numbers']}.",
              f"* Under one standard error of noise ({audit['noise']['trials']} draws), a word flips on "
              f"{audit['noise']['laws_a_word_flips']['0.05']} laws in at least 1 draw in 20 and on "
              f"{audit['noise']['laws_a_word_flips']['0.25']} in at least 1 in 4.",
              f"* At 16,384 ({', '.join(f'{v} laws on {k} seed' for k, v in second['seeds_above'].items())}), "
              f"{second['laws_a_word_changes']} of {second['laws_read_at_both']} laws change a word.",
              f"* Zones whose laws differ in anchored class: {audit['zones']['zones_whose_members_differ']} of "
              f"{audit['zones']['zones_with_two_or_more']}.",
              f"* The dex's class block: made {audit['record']['class_block_made']} for "
              f"{audit['record']['class_block_zones']} zones, the dex {audit['record']['dex_made']} with "
              f"{audit['record']['dex_zones']}; outcome names used twice: "
              f"{', '.join(audit['record']['outcome_names_used_twice']) or 'none'}.",
              "", f"What follows, as the criterion committed it: {criterion['what_follows']}.", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/class_reading.py: see docs/TOOLS.md")
    parser.add_argument("--bundle", required=True, help="study 185's bundle, a folder or its archive")
    parser.add_argument("--dex", required=True, help="dex 185's dex.json")
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--write", action="store_true", help="write the judged reading into the tree")
    parser.add_argument("--page", help="write the judged page here too")
    args = parser.parse_args(argv)
    criterion = A.load(CRITERION)
    result = judged(measured(Path(args.bundle), Path(args.dex), draws=args.draws), criterion)
    text = render(result, criterion)
    if args.write:
        JUDGED.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    if args.page:
        Path(args.page).write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
