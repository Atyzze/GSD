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

from graph_scale_dynamics.research import healing_screen as H  # noqa: E402
from graph_scale_dynamics.research import mender_screen as S  # noqa: E402

HELD = ROOT / "graph_scale_dynamics" / "resources" / "readings"
CRITERION = HELD / H.CRITERION
LAWS = HELD / "healing_screen_1_laws.json"
SHORT = {"square": "sq", "triangular": "tri", "cubic": "cub", "bcc": "bcc", "fcc": "fcc", "tesseract": "tes"}
MARK = {S.MENDS: "M", S.CLEARS: "C", S.EASES: "e", S.FROZEN: "f", S.SPREADS: "s", S.COLLAPSES: "x", H.FILLS: "F",
        S.LOSES: "-", None: "?"}


def criterion() -> dict:
    return json.loads(CRITERION.read_text(encoding="utf-8"))


def central() -> dict:
    return json.loads(LAWS.read_text(encoding="utf-8"))


def write_laws(args) -> int:
    source = Path(args.dex)
    dex = H.load_dex(source)
    laws = H.central_laws(dex)
    out = {"contract": "gsd-healing-screen-laws-1", "dex": source.parent.name, "dex_made_utc": dex.get("made_utc"),
           "dex_json_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "laws": laws}
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(laws)} central laws of {len(dex.get('zones') or [])} zones, from {source.parent.name}")
    return 0


def control_law(found: dict) -> dict:
    named = found["control"]
    laws = json.loads((HELD / named["from"]).read_text(encoding="utf-8"))["laws"]
    spec = next(law for law in laws if law["label"] == named["label"])["spec"]
    return {"law": named["label"], "label": named["label"], "class": "the control", "starts": [named["start"]],
            "spec": spec, "control": named["label"]}


def jobs(found: dict, laws: list[dict]) -> list[tuple]:
    out = []
    for law in [control_law(found)] + list(laws):
        for start in law.get("starts_run") or (law["starts"] if law.get("control") else H.LATTICES):
            for seed in found["seeds"]:
                out.append((law["law"], start, int(seed), seed == found["seeds"][0]))
    return out


def key_of(record: dict) -> tuple:
    return (str(record["law"]), str(record["start"]), int(record["seed"]))


def _one(job: tuple) -> dict:
    law_id, start, seed, probe = job
    found = criterion()
    law = next(law for law in [control_law(found)] + central()["laws"] if law["law"] == law_id)
    record = H.run_law(law["spec"], start, found["n"], seed, found["sweeps"], found["damages"], probe=probe)
    record.update(law=law["law"], label=law["label"], control=law.get("control"), zone=law.get("zone"))
    record["class"] = law.get("class")
    return record


def run(args) -> int:
    from multiprocessing import Pool
    found = criterion()
    wanted = jobs(found, central()["laws"])
    out = Path(args.out)
    done = json.loads(out.read_text(encoding="utf-8"))["records"] if out.is_file() else []
    have = {key_of(record) for record in done}
    left = [job for job in wanted if job[:3] not in have]
    print(f"{len(wanted)} runs named by the criterion, {len(have)} done, {len(left)} to run on {args.jobs} cores",
          flush=True)
    with Pool(processes=int(args.jobs)) as pool:
        for record in pool.imap_unordered(_one, left):
            done.append(record)
            out.write_text(json.dumps({"contract": H.CONTRACT, "criterion": found["contract"], "records": done}) + "\n",
                           encoding="utf-8")
            said = "; ".join(f"1 in {k}: " + ("not read" if v.get("unread") else
                                              f"{v['damaged']['added_still_there']} of {v['rewired']} put in still "
                                              f"there, {v['damaged']['removed_back']} back"
                                              + (f", ended at {v['ended']}" if v.get("ended") else ""))
                             for k, v in (record.get("damages") or {}).items())
            print(f"{len(done)}/{len(wanted)} {record['label']} from {record['start']}, seed {record['seed']}: "
                  f"{record.get('unread') or said}", flush=True)
    return 0


def _share(value) -> str:
    return "none" if value is None else f"{100.0 * float(value):.1f}%"


def _cell(state: dict | None) -> str:
    if not state or not state.get("state"):
        return "not in the dex"
    return str(state["state"]) + (f" ({state['d']:.2f})" if state.get("d") is not None else "")


def render(judged: dict, found: dict, laws: dict, source: str) -> str:
    said = {True: "holds", False: "fails", None: "not read"}
    verdict = ("every prediction holds" if judged["passes"] else
               "not read: " + ", ".join(judged["not_read"]) if not judged["failing"] else
               "failing: " + ", ".join(judged["failing"]))
    damages = judged["damages"]
    board = judged["board"]
    healing = [row for row in board if row["heals"]]
    lines = ["# The central laws, ranked by what they heal", "",
             f"Read by `tools/healing_screen.py judge` from `{source}` against "
             f"`graph_scale_dynamics/resources/readings/{H.CRITERION}` (committed {found['committed_utc']}, before any "
             f"run of its seeds), on the {judged['laws']} central laws of `{laws['dex']}`.", "",
             f"**{verdict[0].upper()}{verdict[1:]}.** {len(healing)} of {judged['laws']} central laws heal (mend or "
             f"clear) a lattice at either damage; "
             f"{sum(1 for row in board if row['keeps'])} keep at least one lattice whole.", "",
             "| | prediction | |", "|---|---|---|"]
    lines += [f"| {name} | {found['predictions'][name]} | **{said[judged['holds'][name]]}** |"
              for name in found["predictions"]]
    lines += ["", "## The board", "",
              f"Each central law started at the six lattices, whole and with 1 in {damages[0]} and 1 in {damages[-1]} "
              f"of their edges rewired, at N={found['n']:,}, {found['sweeps']} sweeps, {len(found['seeds'])} seeds; "
              "the word is given on the medians. Ranked by points (mends 4, clears 3, eases 2, frozen 1, the rest "
              "0, summed over the lattices and both damages), then by the lattices it heals, then those it keeps "
              "whole, then by how near the nearest of its damaged ends comes back: how far it lies from the whole "
              "start's end, of the damage put (1 as far as the damage put it, 0.5 where the edges put in are gone, "
              "0 mended; below 0 where a law that churns its lattice leaves the damaged end nearer the lattice "
              "than the whole start's own, by chance). Beside it, from the dex, what its start from empty and its "
              "random start end as at N=4,096.", "",
              "Marks, a lattice each (" + ", ".join(SHORT[s] for s in H.LATTICES) + "): "
              + ", ".join(f"**{mark}** {word}" for word, mark in MARK.items() if word) + ".", "",
              "| rank | zone | law | class | points | heals | keeps whole | "
              + " | ".join(f"1 in {k}" for k in damages) + " | nearest | from empty | from random |",
              "|---|---|---|---|---|---|---|" + "---|" * len(damages) + "---|---|---|"]
    for row in board:
        marks = [" ".join(MARK.get(row["words"][str(k)].get(start)) for start in H.LATTICES) for k in damages]
        lines.append(f"| {row['rank']} | {row['zone'] if row['zone'] is not None else ''} | {row['label']} | "
                     f"{row.get('found') or ''} {row.get('class') or ''} | {row['points']} | "
                     f"{', '.join(row['heals']) or 'none'} | {', '.join(row['keeps']) or 'none'} | "
                     + " | ".join(f"`{m}`" for m in marks)
                     + f" | {'' if row['nearest'] is None else format(row['nearest'], '.2f')} | "
                     f"{_cell(row['from_empty'])} | {_cell(row['from_random'])} |")
    pairs = judged["healing"]
    clears = [pair for pair in pairs if pair["word"] == S.CLEARS]
    nearer = [pair for pair in pairs if pair["nearer"]]
    many = {}
    for pair in nearer:
        many.setdefault(pair["label"], set()).add(pair["start"])
    several = sorted((label, sorted(starts, key=H.LATTICES.index)) for label, starts in many.items() if len(starts) > 1)
    lost = [pair["kept_of_whole"] for pair in clears if not pair["nearer"] and pair["kept_of_whole"] is not None]
    lines += ["", "## The pairs that heal, read closer", "",
              "Read after the runs and not committed: a reading of the pairs the words call healed, beside the "
              "predictions, which stand as judged above. 926's word *clears* holds the edges put in and the others "
              "made; of the lattice's own edges it asks only that more than half are left, short of a collapse. So a "
              "pair is also read by how far its damaged end lies from the whole start's end, of the damage put: at "
              "most 1, it ends nearer the lattice than the damage put it.", "",
              f"Of {len(pairs)} pairs that heal, {len(clears)} clear and "
              f"{len(pairs) - len(clears)} mend; {len(nearer)} end nearer the lattice than the damage put them"
              + (f"; the other {len(clears) - sum(1 for pair in clears if pair['nearer'])} cleared the edges put in "
                 f"and lost more of the lattice's own edges than the damage took, keeping {_share(min(lost))} to "
                 f"{_share(max(lost))} of what the whole start kept" if lost else "")
              + ". Read so, "
              + ("no law heals more than one lattice." if not several else
                 f"{len(several)} law{'s heal' if len(several) > 1 else ' heals'} more than one: "
                 + "; ".join(f"{label} ({', '.join(starts)})" for label, starts in several) + "."), "",
              "The probes read the first seed's whole and damaged ends: d_s and the half-volume radius, whole then "
              "damaged.", "",
              "| law | zone | lattice | damage | word | lattice edges kept, of the whole start's | apart, of the damage "
              "put | nearer than put | d_s | radius | the probes read it whole |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    zone_of = {law["law"]: law.get("zone") for law in laws["laws"]}

    def _pair(values) -> str:
        return " / ".join("none" if v is None else f"{v:.2f}" for v in values)
    for pair in pairs:
        lines.append(f"| {pair['label']} | {zone_of.get(pair['law'], '')} | {pair['start']} | 1 in {pair['one_in']} | "
                     f"{pair['word']} | {_share(pair['kept_of_whole'])} | {pair['apart_of_put']:.2f} | "
                     f"{'yes' if pair['nearer'] else 'no'} | {_pair(pair['d_s'])} | {_pair(pair['radius'])} | "
                     f"{ {True: 'yes', False: 'no', None: 'not read'}[pair['reads_as_whole']]} |")
    lines += ["", "## Each lattice, each damage", "",
              "| damage | lattice | " + " | ".join(H.ORDER) + " |", "|---|---|" + "---|" * len(H.ORDER)]
    for k in damages:
        for start in H.LATTICES:
            by = judged["counts"][str(k)][start]
            lines.append(f"| 1 in {k} | {start} | " + " | ".join(str(by.get(word, 0)) for word in H.ORDER) + " |")
    lines += [""] + [f"* **{word}**: {H.WORDS[word]}." for word in H.ORDER]
    lines += ["", "Of the edges taken out, the median share back at the end, over the pairs where anything moved: "
              + "; ".join(f"1 in {k}: {_share(v['without_triangles'])} on the lattices without triangles, "
                          f"{_share(v['with_triangles'])} on those with" for k, v in judged["lottery"].items()) + "."]
    runs = judged["runs"]
    lines += ["", f"Every run is called as a survey's job is, under its cap of mean degree and its budget of work for "
                  f"a seed. Of {runs['all']} runs, the whole start ended at the cap in "
                  f"{runs['whole_ended_at_the_cap']}, the damaged starts in "
                  + ", ".join(f"{v} (1 in {k})" for k, v in runs["ended_at_the_cap"].items())
                  + f"; the budget stopped {runs['stopped_at_the_budget']}; {runs['unread']} never reached the "
                  "lattice, and "
                  + ", ".join(f"{v} damaged starts at 1 in {k}" for k, v in runs["damaged_unread"].items())
                  + " never began, which are not read."]
    lines += ["", "## Every pair", "",
              "| law | zone | lattice | damage | word | whole: lattice edges kept | whole: others | damaged: lattice "
              "edges kept | damaged: others | put in, still there | taken out, back (in the whole start's end) | apart, "
              "of the damage put | seeds whose whole start ended at the cap |", "|---|---|---|---|---|---|---|---|---|"
              "---|---|---|---|"]
    zones = {law["law"]: law.get("zone") for law in laws["laws"]}
    order = {word: i for i, word in enumerate(H.ORDER)}
    for row in sorted(judged["summary"], key=lambda r: (not r.get("control"), order.get(r["word"], len(order)),
                                                         r["start"], r["one_in"], r["label"] or "")):
        if row["word"] is None:
            lines.append(f"| {row['label']} | {zones.get(row['law'], '')} | {row['start']} | 1 in {row['one_in']} | "
                         "not read |" + " |" * 8)
            continue
        lines.append(f"| {row['label']}{' (the control)' if row.get('control') else ''} | "
                     f"{zones.get(row['law'], '')} | {row['start']} | 1 in {row['one_in']} | {row['word']} | "
                     f"{_share(row['kept_whole'])} | {_share(row['other_whole'])} | {_share(row['kept_damaged'])} | "
                     f"{_share(row['other_damaged'])} | {_share(row['still_there'])} | {_share(row['back'])} "
                     f"({_share(row['back_in_whole'])}) | {row['apart_of_put']:.2f} | {row['capped_whole'] or ''} |")
    lines += ["", f"What follows, as the criterion committed it: {found['what_follows']}.", ""]
    return "\n".join(lines)


def judge(args) -> int:
    found = criterion()
    laws = central()
    records = json.loads(Path(args.results).read_text(encoding="utf-8"))["records"]
    wanted = {job[:3] for job in jobs(found, laws["laws"])}
    have = {key_of(record) for record in records}
    if wanted - have:
        print(f"{len(wanted - have)} of the criterion's {len(wanted)} runs are not in {args.results}: not judged")
        return 1
    judged = H.judged([record for record in records if key_of(record) in wanted], found, laws["laws"])
    text = render(judged, found, laws, Path(args.results).name)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(judged, indent=1) + "\n", encoding="utf-8")
    print(text[:4000])
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/healing_screen.py: see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    named = sub.add_parser("laws", help="write every zone's central law of a dex, with what its starts end as")
    named.add_argument("dex")
    named.add_argument("--out", required=True)
    named.set_defaults(call=write_laws)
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
