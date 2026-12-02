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

from graph_scale_dynamics.research import mender_screen as S  # noqa: E402

HELD = ROOT / "graph_scale_dynamics" / "resources" / "readings"
CRITERION = HELD / S.CRITERION
KEEPERS = HELD / "mender_screen_1_keepers.json"
LATTICES = ("square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def criterion() -> dict:
    return json.loads(CRITERION.read_text(encoding="utf-8"))


def kept_laws() -> dict:
    return json.loads(KEEPERS.read_text(encoding="utf-8"))


def write_keepers(args) -> int:
    source = Path(args.dex)
    dex = S.load_dex(source)
    laws = S.keepers(dex)
    out = {"contract": "gsd-mender-screen-keepers-1", "dex": source.parent.name,
           "dex_made_utc": dex.get("made_utc"), "dex_json_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
           "laws": laws, "pairs": sum(len(law["kept"]) for law in laws)}
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(laws)} laws that keep a lattice, {out['pairs']} pairs of a law and a lattice it keeps")
    return 0


def control_law(found: dict) -> dict:
    named = found["control"]
    laws = json.loads((HELD / named["from"]).read_text(encoding="utf-8"))["laws"]
    spec = next(law for law in laws if law["label"] == named["label"])["spec"]
    return {"law": named["label"], "label": named["label"], "class": "the control", "kept": [named["start"]],
            "spec": spec, "control": named["label"]}


def jobs(found: dict, laws: list[dict]) -> list[tuple]:
    out = []
    for law in [control_law(found)] + list(laws):
        for start in law["kept"]:
            for seed in found["seeds"]:
                out.append((law["law"], start, int(seed), seed == found["seeds"][0]))
    return out


def key_of(record: dict) -> tuple:
    return (str(record["law"]), str(record["start"]), int(record["seed"]))


def _one(job: tuple) -> dict:
    law_id, start, seed, probe = job
    found = criterion()
    law = next(law for law in [control_law(found)] + kept_laws()["laws"] if law["law"] == law_id)
    record = S.run_pair(law["spec"], start, found["n"], seed, found["sweeps"], found["one_in"], probe=probe)
    record.update(law=law["law"], label=law["label"], control=law.get("control"))
    record["class"] = law["class"]
    return record


def run(args) -> int:
    from multiprocessing import Pool
    found = criterion()
    wanted = jobs(found, kept_laws()["laws"])
    out = Path(args.out)
    done = json.loads(out.read_text(encoding="utf-8"))["records"] if out.is_file() else []
    have = {key_of(record) for record in done}
    left = [job for job in wanted if job[:3] not in have]
    print(f"{len(wanted)} runs named by the criterion, {len(have)} done, {len(left)} to run on {args.jobs} cores", flush=True)
    with Pool(processes=int(args.jobs)) as pool:
        for record in pool.imap_unordered(_one, left):
            done.append(record)
            out.write_text(json.dumps({"contract": S.CONTRACT, "criterion": found["contract"], "records": done}) + "\n",
                           encoding="utf-8")
            if record.get("unread"):
                print(f"{record['label']} from {record['start']}, seed {record['seed']}: not read, {record['unread']}",
                      flush=True)
                continue
            hurt = record["damaged"]
            ends = "".join(f"; the {name} start ended at {why}" for name, why in (record.get("ended") or {}).items())
            print(f"{record['label']} from {record['start']}, seed {record['seed']}: of {record['rewired']} edges put in "
                  f"{hurt['added_still_there']} are still there, of as many taken out {hurt['removed_back']} are back; "
                  f"{hurt['kept']} of {record['edges']} lattice edges kept, {hurt['other']} others{ends}"
                  f"{'; stopped at the budget in the chain from ' + record['stopped_in'] if record.get('stopped_in') else ''}",
                  flush=True)
    return 0


def _share(value) -> str:
    return "none" if value is None else f"{100.0 * float(value):.1f}%"


def _probe(probes: dict | None, key: str, digits: int) -> str:
    if not probes:
        return ""
    def one(name: str) -> str:
        value = probes[name].get(key)
        return "refused" if value is None else f"{value:.{digits}f}"
    return f"{one(S.WHOLE)} to {one(S.DAMAGED)}"


def render(judged: dict, found: dict, source: str) -> str:
    said = {True: "holds", False: "fails", None: "not read"}
    verdict = ("every prediction holds" if judged["passes"] else
               "not read: " + ", ".join(judged["not_read"]) if not judged["failing"] else
               "failing: " + ", ".join(judged["failing"]))
    counts = judged["counts"]
    total = {word: sum(by.get(word, 0) for by in counts.values()) for word in S.ORDER}
    lines = ["# The parked keepers, tested for mending", "",
             f"Read by `tools/mender_screen.py judge` from `{source}` against "
             f"`graph_scale_dynamics/resources/readings/{S.CRITERION}` (committed {found['committed_utc']}, before any "
             "run of its seeds).", "", f"**{verdict[0].upper()}{verdict[1:]}.** "
             f"Of {judged['pairs']} pairs of a law and a lattice it keeps ({judged['laws']} laws), "
             f"{total[S.MENDS]} mend.", "",
             "| | prediction | |", "|---|---|---|"]
    lines += [f"| {name} | {found['predictions'][name]} | **{said[judged['holds'][name]]}** |"
              for name in found["predictions"]]
    lines += ["", "## What each keeper does with its lattice damaged", "",
              f"Each law started at the lattice it keeps, whole and with 1 in {found['one_in']} of its edges taken out "
              f"and as many put between random pairs, at N={found['n']:,}, {found['sweeps']} sweeps, "
              f"{len(found['seeds'])} seeds; the word is given on the medians.", "",
              "| lattice | pairs | " + " | ".join(S.ORDER) + " |", "|---|---|" + "---|" * len(S.ORDER)]
    for start in sorted(counts, key=lambda name: LATTICES.index(name) if name in LATTICES else len(LATTICES)):
        by = counts[start]
        lines.append(f"| {start} | {sum(by.values())} | " + " | ".join(str(by.get(word, 0)) for word in S.ORDER) + " |")
    lines.append(f"| all | {judged['pairs']} | " + " | ".join(str(total[word]) for word in S.ORDER) + " |")
    lines += [""] + [f"* **{word}**: {S.WORDS[word]}." for word in S.ORDER]
    back = judged["back"]
    lines += ["", f"Of the edges taken out, the median share back at the end: {_share(back['without_triangles'])} on "
                  f"the lattices without triangles ({', '.join(found['without_triangles'])}), "
                  f"{_share(back['with_triangles'])} on those with ({', '.join(found['with_triangles'])}), over the "
                  "pairs where anything moved.",
              "", f"On the first seed the probes read the damaged start's end as they read the whole start's end "
                  f"(half-volume radius at least {found['bands']['radius_at_least_of_whole']:g} of it, d_s within "
                  f"{found['bands']['d_s_within']:g}, the same largest component) on "
                  f"{judged['reads_as_whole']['as_whole']} of {judged['reads_as_whole']['read']} pairs."]
    runs = judged["runs"]
    lines += ["", f"Every run is called as a survey's job is, under its cap of mean degree and its budget of work "
                  f"for a seed. Of {runs['all']} runs, the damaged start ended at the cap in "
                  f"{runs['damaged_ended_at_the_cap']} and the whole start in {runs['whole_ended_at_the_cap']}; the "
                  f"budget stopped {runs['stopped_at_the_budget']}, of which {runs['unread']} before the damaged start "
                  "began, which are not read."
                  + ("" if not judged["not_read_pairs"] else " Pairs with no seed read: " + ", ".join(
                      f"{row['label']} from {row['start']}" for row in judged["not_read_pairs"]) + ".")]
    if judged["menders"]:
        lines += ["", "## The laws that mend", ""] + [
            f"* {row['label']} from {row['start']} (`{row['law'][:12]}`)." for row in judged["menders"]]
    lines += ["", "## The ten that end nearest their lattice", "",
              "By the edges in which the damaged start's end differs from the lattice, beyond those of the whole "
              "start's end, as a multiple of the edges the damage changed: below 1 it ends nearer than it was put.", "",
              "| law | lattice | word | apart, of the damage put |", "|---|---|---|---|"]
    lines += [f"| {row['label']} | {row['start']} | {row['word']} | {row['apart_of_put']:.2f} |" for row in judged["nearest"]]
    lines += ["", "## Every pair", "",
              "| law | its class in the dex | lattice | word | whole: lattice edges kept | whole: others | damaged: "
              "lattice edges kept | damaged: others | put in, still there | taken out, back (present in the whole "
              "start's end) | apart, of the damage put | d_s, whole to damaged | half-volume radius, whole to damaged "
              "| read as the whole | seeds whose damaged start ended at the cap |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    order = {word: i for i, word in enumerate(S.ORDER)}
    for row in sorted(judged["summary"], key=lambda r: (not r.get("control"), order.get(r["word"], len(order)),
                                                         r["start"], r["label"])):
        if row["word"] is None:
            lines.append(f"| {row['label']} | {row['class']} | {row['start']} | not read |" + " |" * 11)
            continue
        whole = "" if row["reads_as_whole"] is None else "yes" if row["reads_as_whole"] else "no"
        lines.append(f"| {row['label']}{' (the control)' if row.get('control') else ''} | {row['class']} | "
                     f"{row['start']} | {row['word']} | {_share(row['kept_whole'])} | {_share(row['other_whole'])} | "
                     f"{_share(row['kept_damaged'])} | {_share(row['other_damaged'])} | {_share(row['still_there'])} | "
                     f"{_share(row['back'])} ({_share(row['back_in_whole'])}) | {row['apart_of_put']:.2f} | "
                     f"{_probe(row['probes'], 'local_d_s', 2)} | {_probe(row['probes'], 'half_volume_radius', 1)} | "
                     f"{whole} | {row['capped'] or ''} |")
    lines += ["", "The shares of edges are of the lattice's own edges. A law that keeps its lattice by the probes may "
                  "still move its edges, so the damaged start is held against the whole start's end under the same law "
                  "and seed, not against the lattice alone.", "",
              f"What follows, as the criterion committed it: {found['what_follows']}.", ""]
    return "\n".join(lines)


def judge(args) -> int:
    found = criterion()
    records = json.loads(Path(args.results).read_text(encoding="utf-8"))["records"]
    wanted = {job[:3] for job in jobs(found, kept_laws()["laws"])}
    have = {key_of(record) for record in records}
    if wanted - have:
        print(f"{len(wanted - have)} of the criterion's {len(wanted)} runs are not in {args.results}: not judged")
        return 1
    judged = S.judged([record for record in records if key_of(record) in wanted], found)
    text = render(judged, found, Path(args.results).name)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(judged, indent=1) + "\n", encoding="utf-8")
    print(text[:3000])
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/mender_screen.py: see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    kept = sub.add_parser("keepers", help="write the laws a dex classes as keeping a lattice, with their lattices")
    kept.add_argument("dex")
    kept.add_argument("--out", required=True)
    kept.set_defaults(call=write_keepers)
    ran = sub.add_parser("run", help="run the criterion's seeds; a run already in the file is not run again")
    ran.add_argument("--out", required=True)
    ran.add_argument("--jobs", type=int, default=2)
    ran.set_defaults(call=run)
    read = sub.add_parser("judge", help="judge a file of runs against the criterion")
    read.add_argument("results")
    read.add_argument("--out")
    read.add_argument("--json")
    read.set_defaults(call=judge)
    args = parser.parse_args(argv)
    return int(args.call(args))


if __name__ == "__main__":
    raise SystemExit(main())
