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

from graph_scale_dynamics.research import healing_longer as L  # noqa: E402
from graph_scale_dynamics.research import healing_screen as H  # noqa: E402
from graph_scale_dynamics.research import mender_screen as S  # noqa: E402

HELD = ROOT / "graph_scale_dynamics" / "resources" / "readings"
CRITERION = HELD / L.CRITERION
LAWS = HELD / "healing_longer_1_laws.json"
SOURCES = {"healing": HELD / "healing_screen_1_judged.json", "mender": HELD / "mender_screen_1_judged.json",
           "central": HELD / "healing_screen_1_laws.json", "keepers": HELD / "mender_screen_1_keepers.json"}


def criterion() -> dict:
    return json.loads(CRITERION.read_text(encoding="utf-8"))


SEEDS = criterion()["seeds"]


def chosen() -> dict:
    return json.loads(LAWS.read_text(encoding="utf-8"))


def _read(name: str) -> dict:
    return json.loads(SOURCES[name].read_text(encoding="utf-8"))


def write_laws(args) -> int:
    pairs = L.chosen(_read("healing"), _read("mender"))
    specs = {law["law"]: law for law in _read("keepers")["laws"]}
    specs.update({law["law"]: law for law in _read("central")["laws"]})
    for pair in pairs:
        pair["spec"] = specs[pair["law"]]["spec"]
        pair["zone"] = specs[pair["law"]].get("zone")
    out = {"contract": "gsd-healing-longer-laws-1", "pairs": pairs,
           "from": {f"graph_scale_dynamics/resources/readings/{path.name}": hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in SOURCES.values()}}
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(pairs)} pairs of {len({pair['law'] for pair in pairs})} laws: "
          + "; ".join(f"{pair['label']} on {pair['start']} (cleared 1 in {pair['cleared_at']}, {pair['from']})"
                      for pair in pairs))
    return 0


def control(found: dict) -> dict:
    named = found["control"]
    laws = json.loads((HELD / named["from"]).read_text(encoding="utf-8"))["laws"]
    spec = next(law for law in laws if law["label"] == named["label"])["spec"]
    return {"law": named["label"], "label": named["label"], "start": named["start"], "spec": spec,
            "control": named["label"], "zone": None}


def jobs(found: dict, pairs: list[dict]) -> list[tuple]:
    out = []
    for arm in found["arms"]:
        for pair in [control(found)] + list(pairs):
            for seed in found["seeds"]:
                out.append((arm["name"], pair["law"], pair["start"], int(seed), seed == found["seeds"][0]))
    return out


def _one(job: tuple) -> dict:
    arm_name, law_id, start, seed, probe = job
    found = criterion()
    arm = next(arm for arm in found["arms"] if arm["name"] == arm_name)
    pair = next(p for p in [control(found)] + chosen()["pairs"] if p["law"] == law_id and p["start"] == start)
    record = H.run_law(pair["spec"], start, arm["n"], seed, arm["sweeps"], found["damages"], probe=probe)
    record.update(arm=arm_name, law=pair["law"], label=pair["label"], control=pair.get("control"),
                  zone=pair.get("zone"))
    return record


def run(args) -> int:
    from multiprocessing import Pool
    found = criterion()
    wanted = jobs(found, chosen()["pairs"])
    out = Path(args.out)
    done = json.loads(out.read_text(encoding="utf-8"))["records"] if out.is_file() else []
    have = {L.key_of(record) for record in done}
    left = sorted((job for job in wanted if job[:4] not in have), key=lambda job: job[0] != "both")
    print(f"{len(wanted)} runs named by the criterion, {len(have)} done, {len(left)} to run on {args.jobs} cores",
          flush=True)
    with Pool(processes=int(args.jobs)) as pool:
        for record in pool.imap_unordered(_one, left):
            done.append(record)
            out.write_text(json.dumps({"contract": L.CONTRACT, "criterion": found["contract"], "records": done}) + "\n",
                           encoding="utf-8")
            said = "; ".join(f"1 in {k}: " + ("not read" if v.get("unread") else
                                              f"{v['damaged']['added_still_there']} of {v['rewired']} put in still "
                                              f"there, {v['damaged']['removed_back']} back"
                                              + (f", ended at {v['ended']}" if v.get("ended") else ""))
                             for k, v in (record.get("damages") or {}).items())
            print(f"{len(done)}/{len(wanted)} {record['arm']}: {record['label']} from {record['start']}, seed "
                  f"{record['seed']}: {record.get('unread') or said}", flush=True)
    return 0


def _share(value) -> str:
    return "none" if value is None else f"{100.0 * float(value):.1f}%"


def _said(cell: dict | None) -> str:
    if not cell:
        return "not run"
    if cell.get("word") is None:
        return "not read: not begun within the budget" if cell.get("unread") else "not read"
    whole = {True: ", read whole", False: ", not read whole", None: ""}[cell.get("reads_as_whole")]
    stopped = (f", stopped by the budget at {cell['sweeps_made']:,.0f} sweeps on {cell['stopped']} of "
               f"{len(SEEDS)} seeds" if cell.get("stopped") else "")
    unread = f", not begun on {cell['unread']} seeds" if cell.get("unread") else ""
    return f"{cell['word']} {cell['apart_of_put']:.2f}, {_share(cell['back'])} back{whole}{stopped}{unread}"


def render(judged: dict, found: dict, source: str) -> str:
    said = {True: "holds", False: "fails", None: "not read"}
    verdict = ("every prediction holds" if judged["passes"] else
               "not read: " + ", ".join(judged["not_read"]) if not judged["failing"] else
               "failing: " + ", ".join(judged["failing"]))
    arms = found["arms"]
    pairs = judged["pairs"]
    by = {(c["arm"], c["law"], c["start"], c["one_in"]): c for c in judged["cells"]}
    lines = ["# The laws that clear a damage, run longer and larger", "",
             f"Read by `tools/healing_longer.py judge` from `{source}` against "
             f"`graph_scale_dynamics/resources/readings/{L.CRITERION}` (committed {found['committed_utc']}, before any "
             f"run of its seeds), on the {len(pairs)} pairs of a law and a lattice that 940 and 926 found clearing a "
             "damage nearer the lattice than the damage put it.", "",
             f"**{verdict[0].upper()}{verdict[1:]}.**", "", "| | prediction | |", "|---|---|---|"]
    lines += [f"| {name} | {found['predictions'][name]} | **{said[judged['holds'][name]]}** |"
              for name in found["predictions"]]
    light = [(pair["law"], pair["label"], pair["start"]) for pair in pairs if pair["light"]]

    def clears(arm: str, law: str, start: str) -> bool:
        cell = by.get((arm, law, start, L.LIGHT)) or {}
        return cell.get("word") in H.HEALS and bool(cell.get("nearer"))
    held = [f"{label} on {start}" for law, label, start in light
            if all(clears(arm["name"], law, start) for arm in arms)]
    unread = [c for c in judged["cells"] if c["word"] is None]
    mends = [c for c in judged["cells"] if c["word"] == S.MENDS]
    lines += ["", "## Read so", "",
              f"Of the {len(light)} pairs that cleared 1 in 256 at 250 sweeps, still clearing it nearer the lattice than "
              "the damage put it: "
              + ", ".join(f"{sum(1 for law, _l, start in light if clears(arm['name'], law, start))} at "
                          f"{arm['n']:,} nodes and {arm['sweeps']:,} sweeps" for arm in arms)
              + "; in every arm, " + (", ".join(held) if held else "none") + ". "
              + (f"{len(mends)} of the {len(judged['cells'])} cells mend. " if mends else
                 f"None of the {len(judged['cells']) - len(unread)} cells read mends. ")
              + (f"{len(unread)} cells were not read, their damaged start not begun within the seed's budget of work: "
                 + ", ".join(f"{c['label']} on {c['start']} at 1 in {c['one_in']} "
                             f"({next(a['n'] for a in arms if a['name'] == c['arm']):,} nodes, "
                             f"{next(a['sweeps'] for a in arms if a['name'] == c['arm']):,} sweeps)" for c in unread)
                 + "." if unread else "")]
    lines += ["", "## Each pair", "",
              "Each cell: the word on the medians over the seeds, how far the damaged end lies from the whole start's "
              "end of the damage put (1 as far as the damage put it, 0.5 the edges put in gone, 0 mended), the median "
              "share of the edges taken out that are back, and whether the probes read the first seed's damaged end "
              "as the whole start's. The first column is 940's run (926's, for a pair 940 did not hold) at 4,096 "
              f"nodes and 250 sweeps on seeds 94001 to 94003; the others are this criterion's, on seeds "
              f"{found['seeds'][0]} to {found['seeds'][-1]}.", "",
              "| law | zone | lattice | damage | 4,096 nodes, 250 sweeps (before) | "
              + " | ".join(f"{arm['n']:,} nodes, {arm['sweeps']:,} sweeps" for arm in arms) + " |",
              "|---|---|---|---|---|" + "---|" * len(arms)]
    rows = [(pair["law"], pair["label"], pair.get("zone"), pair["start"]) for pair in pairs]
    rows.append((found["control"]["label"], f"{found['control']['label']} (the control)", None,
                 found["control"]["start"]))
    for law, label, zone, start in rows:
        for one_in in found["damages"]:
            earlier = judged["before"].get(f"{law}|{start}|{one_in}")
            first = (f"{_said(earlier)} ({earlier['from']})" if earlier else "not run")
            lines.append(f"| {label} | {'' if zone is None else zone} | {start} | 1 in {one_in} | {first} | "
                         + " | ".join(_said(by.get((arm["name"], law, start, one_in))) for arm in arms) + " |")
    lines += ["", "## Edges taken out that came back", "",
              "The median share of the edges taken out that are back at the end, over the pairs where anything moved "
              "(the control not counted): "
              + "; ".join(f"{arm['n']:,} nodes, {arm['sweeps']:,} sweeps: "
                          + ", ".join(f"{_share(v)} at 1 in {k}" for k, v in judged["lottery"][arm["name"]].items())
                          for arm in arms) + "."]
    lines += ["", "## The probes, on the first seed", "",
              "d_s and the half-volume radius of the whole start's end, then of the damaged end.", "",
              "| law | lattice | damage | " + " | ".join(f"{arm['n']:,}, {arm['sweeps']:,}: d_s | radius"
                                                       for arm in arms) + " |",
              "|---|---|---|" + "---|---|" * len(arms)]

    def _two(values) -> str:
        return " / ".join("none" if v is None else f"{v:.2f}" for v in values)
    for law, label, _zone, start in rows:
        for one_in in found["damages"]:
            parts = []
            for arm in arms:
                cell = by.get((arm["name"], law, start, one_in)) or {"d_s": [None, None], "radius": [None, None]}
                parts += [_two(cell["d_s"]), _two(cell["radius"])]
            lines.append(f"| {label} | {start} | 1 in {one_in} | " + " | ".join(parts) + " |")
    runs = judged["runs"]
    lines += ["", "Every run is called as a survey's job is, under its cap of mean degree and its budget of work for a "
                  "seed at its size. "
              + "; ".join(f"{arm['n']:,} nodes, {arm['sweeps']:,} sweeps: {runs[arm['name']]['all']} runs, "
                          f"{runs[arm['name']]['stopped_at_the_budget']} stopped by the budget, "
                          f"{runs[arm['name']]['unread']} not read, the whole start at the cap in "
                          f"{runs[arm['name']]['whole_ended_at_the_cap']}" for arm in arms) + "."]
    lines += ["", f"What follows, as the criterion committed it: {found['what_follows']}.", ""]
    return "\n".join(lines)


def judge(args) -> int:
    found = criterion()
    pairs = chosen()["pairs"]
    records = json.loads(Path(args.results).read_text(encoding="utf-8"))["records"]
    wanted = {job[:4] for job in jobs(found, pairs)}
    have = {L.key_of(record) for record in records}
    if wanted - have:
        print(f"{len(wanted - have)} of the criterion's {len(wanted)} runs are not in {args.results}: not judged")
        return 1
    held = {(pair["law"], pair["start"]) for pair in pairs} | {(found["control"]["label"], found["control"]["start"])}
    earlier = {key: value for key, value in L.before(_read("healing"), _read("mender")).items()
               if tuple(key.split("|")[:2]) in held}
    judged = L.judged([record for record in records if L.key_of(record) in wanted], found,
                      [{k: v for k, v in pair.items() if k != "spec"} for pair in pairs], earlier)
    text = render(judged, found, Path(args.results).name)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(judged, indent=1) + "\n", encoding="utf-8")
    print(text[:4000])
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/healing_longer.py: see docs/TOOLS.md")
    sub = parser.add_subparsers(dest="command", required=True)
    named = sub.add_parser("laws", help="write the pairs that cleared a damage in 940 and 926, with their specs")
    named.add_argument("--out", required=True)
    named.set_defaults(call=write_laws)
    ran = sub.add_parser("run", help="run the criterion's arms and seeds; a run already in the file is not run again")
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
