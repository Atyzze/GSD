#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import conditions_reading as R  # noqa: E402
from tools import study_185_reading as B  # noqa: E402

CONTRACT = "gsd-study-187-reading-2"
JUDGED_CONTRACT = "gsd-study-187-judged-1"
CRITERION = "graph_scale_dynamics/resources/readings/study_187_criterion_4.json"
FIRST_SEED = 3
LAW_SHARE, EDGES_AT_LEAST = 0.5, 20
WORDS_AT, LAWS_AT_LEAST = 4096, 10
OFFERED_FROM, OFFERED_TO = 26, 43
PREDICTED = B.PREDICTED + ("P10", "P11")
STABLE = ("S1", "S2", "S3")
JUDGED = STABLE + PREDICTED
NO_DEX = "the dex this folder writes was not given (--dex <187's dex>, beside --recorded <186's dex>)"


def _judge(holds, read: str) -> dict:
    return {"holds": holds, "read": read}


def seeds_by_campaign(root: Path) -> dict[str, set[int]]:
    path = Path(root) / "tables" / "chains.ndjson.gz"
    found: dict[str, set[int]] = {}
    if not path.is_file():
        return found
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                row = json.loads(line)
                found.setdefault(str(row.get("campaign_id")), set()).add(int(row.get("seed") or 0))
    return found


def verifying_campaigns(focus: dict) -> list[str]:
    home = str((focus.get("dex_check") or {}).get("campaign") or "")
    again = str((focus.get("campaigns") or {}).get("V") or "")
    return [campaign for campaign in dict.fromkeys((home, again)) if campaign]


def controls_campaigns(root: Path) -> list[str]:
    from graph_scale_dynamics.operations import standing_controls
    path = Path(root) / "study.json"
    if not path.is_file():
        return []
    held = json.loads(path.read_text(encoding="utf-8")).get("campaigns") or []
    return [str(entry.get("campaign_id")) for entry in held if str(entry.get("name")) == standing_controls.NAME]


def p10(focus: dict, seeds: dict[str, set[int]], controls=()) -> dict:
    verifying, controls = verifying_campaigns(focus), [str(c) for c in controls]
    if not seeds:
        return _judge(None, "no chain has run yet")
    own = {campaign: held for campaign, held in seeds.items() if campaign not in verifying and campaign not in controls}
    below = {campaign: sorted(s for s in held if s < FIRST_SEED) for campaign, held in own.items()}
    below = {campaign: held for campaign, held in below.items() if held}
    record = sorted(set().union(*(seeds.get(campaign, set()) for campaign in verifying)))
    beside = {campaign: sorted(seeds[campaign]) for campaign in controls if seeds.get(campaign)}
    said = (f"{len(own)} campaigns of the study besides those that verify the record ran chains, "
            + ("every one on seeds from 3" if not below else
               "on seeds below 3: " + "; ".join(f"campaign {c} on {s}" for c, s in sorted(below.items())))
            + f"; the campaigns that verify the record ({', '.join(verifying) or 'not named'}) on seeds "
            f"{record or 'none yet'}, the record's own"
            + "".join(f"; the standing controls (campaign {c}) on seeds {s}, not judged"
                      for c, s in sorted(beside.items())))
    if not record:
        return _judge(None if not below else False, said)
    if below or not all(s < FIRST_SEED for s in record):
        return _judge(False, said)
    if not own:
        return _judge(None, f"{said}; judged once another campaign of the study has run a chain")
    return _judge(True, said)


def p3(focus: dict) -> dict:
    groups = focus.get("dex_groups") or {}
    if not B.B.B.second_of(focus).get("done_utc"):
        return _judge(None, "the second size is not read yet")
    offered = int(groups.get("offered") or 0)
    return _judge(OFFERED_FROM <= offered <= OFFERED_TO,
                  f"{offered} zones offered once the second size is read ({OFFERED_FROM} to {OFFERED_TO} predicted, "
                  f"33 in study 186); {(groups.get('parked') or {}).get('laws')} laws parked")


def _class(zone: dict) -> str | None:
    return (zone.get("class") or {}).get("name")


def p11(focus: dict, found_before: list[dict] | None, root: Path, recorded: list[dict] | None = None) -> dict:
    from graph_scale_dynamics.operations import seed_edges, zone_search
    if found_before is None:
        return _judge(None, "the bundle of the study it is read against was not given (--control <186's last bundle>)")
    zones = focus.get("zones") or []
    here = {seed_edges.key_of(zone): zone for zone in zones if seed_edges.key_of(zone)}
    kept, apart = [], []
    for zone in found_before:
        mine = here.get(seed_edges.key_of(zone))
        (apart if mine is not None and _class(zone) != _class(mine) else kept).append(zone)
    found = seed_edges.compare(kept, zones, n=zone_search.JUDGE_N)
    said = seed_edges.words(found)
    if apart:
        said += (f"; said apart and not judged, the {len(apart)} zones that read another class here: "
                 f"{seed_edges.words(seed_edges.compare(apart, zones, n=zone_search.JUDGE_N))}")
    if recorded is not None:
        said += ("; beside, not judged, the edges the dex records: "
                 f"{seed_edges.words(seed_edges.compare(recorded, zones, n=zone_search.JUDGE_N))}")
    if found["judged"] < EDGES_AT_LEAST:
        return _judge(None, f"{said}; judged from {EDGES_AT_LEAST}")
    return _judge(found["law_share"] >= LAW_SHARE, f"{said} ({LAW_SHARE:.0%} or more the law's predicted)")


def criterion() -> dict:
    return json.loads((ROOT / CRITERION).read_text(encoding="utf-8"))


def _code(part: dict, law: str) -> str:
    codes = ((part.get("laws") or {}).get(law) or {}).get("codes") or []
    return str(codes[-1]) if codes else str(law)[:12]


def s1(new: dict, was: dict, study: str) -> dict:
    from graph_scale_dynamics.research import study_compare as SC
    found = SC.chains(new, was, new_study=study)
    said = (f"{found['same']:,} of {found['compared']:,} chains of the dex read in, run again here under the same "
            f"execution, the same to the bit; {found['same_under_another_execution']:,} more the same to the bit "
            f"under an execution recorded otherwise; {found['apart_under_another_execution']:,} run here under "
            f"another execution and {found['alone']:,} run here alone, neither compared")
    if found["apart"]:
        said += "; apart: " + ", ".join(f"{_code(new, row['law'])} N={row['n']:,} seed {row['seed']} {row['start']} "
                                         f"({', '.join(row['what'])})" for row in found["apart"][:5])
    return _judge(None if not found["compared"] else found["apart_count"] == 0, said)


def rung_readings(new: dict, was: dict, study: str) -> dict:
    import collections

    from graph_scale_dynamics.research import study_compare as SC
    mine_sets, their_sets = SC.chain_sets(new, study), SC.chain_sets(was)
    held = collections.defaultdict(list)
    for row in was.get("rungs") or []:
        held[(str(row["law"]), int(row["n"]))].append(row)
    compared, unmatched, second, apart = 0, 0, 0, []
    for row in SC.own(new.get("rungs"), study):
        law, n = str(row["law"]), int(row["n"])
        mine = mine_sets.get((law, n, str(row.get("source")), str(row.get("campaign_id"))))
        if not mine:
            continue
        alike = [other for other in held.get((law, n), [])
                 if their_sets.get((law, n, str(other.get("source")), str(other.get("campaign_id")))) == mine
                 and other.get("seeds") == row.get("seeds")
                 and other.get("analysis_version") == row.get("analysis_version")]
        if not alike:
            unmatched += 1
            continue
        compared += 1
        differ = [[key for key in sorted((set(row) & set(other)) - set(SC.RUNG_IDENTITY))
                   if not SC.same(row[key], other[key], SC.DIGITS)] for other in alike]
        if all(differ):
            apart.append({"law": law, "n": n, "what": min(differ, key=len)[:8]})
        elif differ[0]:
            second += 1
    return {"compared": compared, "same": compared - len(apart), "on_other_chains": unmatched,
            "same_as_another_reading": second, "apart": apart[:40], "apart_count": len(apart)}


def s2(new: dict, was: dict, study: str) -> dict:
    from graph_scale_dynamics.research import study_compare as SC
    found = rung_readings(new, was, study)
    said = (f"{found['same']:,} of {found['compared']:,} rung readings both dexes hold of the same seeds under the "
            f"same executions the same to {SC.DIGITS} digits ({found['same_as_another_reading']:,} of them as "
            f"another reading than the first the dex lists of those chains); {found['on_other_chains']:,} read here "
            "on other chains, not compared")
    if found["apart"]:
        said += "; apart: " + ", ".join(f"{_code(new, row['law'])} N={row['n']:,} ({', '.join(row['what'][:3])})"
                                         for row in found["apart"][:5])
    return _judge(None if not found["compared"] else found["apart_count"] == 0, said)


def _words(conditions: dict) -> tuple:
    from graph_scale_dynamics.observability import conditions as C
    return tuple(str((conditions.get("starts") or {}).get(name, {}).get("state")) for name in C.ORDER)


def s3(new: dict, was: dict, study: str, named: dict[str, str]) -> dict:
    from graph_scale_dynamics.research import study_compare as SC
    alike, apart, of_the_rule, others, as_recorded = 0, [], [], [], 0
    for law in sorted(SC.read_by(new, study, WORDS_AT) or ()):
        mine = ((new.get("laws") or {}).get(law) or {}).get("conditions") or {}
        theirs = ((was.get("laws") or {}).get(law) or {}).get("conditions") or {}
        if int(mine.get("n") or 0) != WORDS_AT or int(theirs.get("n") or 0) != WORDS_AT or not theirs.get("numbers"):
            continue
        if mine.get("taken"):
            as_recorded += 1
            continue
        if mine.get("numbers") != theirs.get("numbers"):
            (of_the_rule if law in named else others).append(law)
            continue
        alike += 1
        if _words(mine) != _words(theirs):
            apart.append(law)
    said = (f"{alike - len(apart):,} of {alike:,} laws read here at {WORDS_AT:,} on the dex's own numbers have the "
            f"dex's eight words; not judged, {len(of_the_rule) + len(others):,} laws whose numbers here are not the "
            f"dex's: {len(of_the_rule)} of the one reading's {len(named)}"
            + (f" ({', '.join(named[law] for law in of_the_rule)})" if of_the_rule else "")
            + f" and {len(others):,} others" + (f" ({', '.join(_code(new, law) for law in others[:8])}"
                                                  f"{', ...' if len(others) > 8 else ''})" if others else ""))
    if as_recorded:
        said += f"; {as_recorded:,} laws held as the dex records them, not read here"
    if apart:
        said += "; words apart: " + ", ".join(named.get(law) or _code(new, law) for law in apart[:8])
    causes = SC.numbers(new, was, WORDS_AT, new_study=study, own_study=SC.study_of_dex(was)).get("causes") or {}
    if causes:
        said += "; their starts apart: " + ", ".join(f"{held['starts']:,} {name} ({held['laws']:,} laws)"
                                                    for name, held in causes.items())
    if alike < LAWS_AT_LEAST:
        return _judge(False if apart else None, f"{said}; judged from {LAWS_AT_LEAST} laws")
    return _judge(not apart, said)


def stable(new: dict | None, was: dict | None, study: str, named: dict[str, str]) -> dict:
    if new is None or was is None:
        return {name: _judge(None, NO_DEX) for name in STABLE}
    return {"S1": s1(new, was, study), "S2": s2(new, was, study), "S3": s3(new, was, study, named)}


def read(root: Path, recorded: list[dict] | None = None, *, control: list[dict] | None = None,
         new: dict | None = None, was: dict | None = None) -> dict:
    root = Path(root)
    focus = R.focus_of(root)
    found = B.read(root)
    found.update(contract=CONTRACT, criterion=CRITERION)
    found["predictions"].update(stable(new, was, str(found["study"]), criterion()["one_reading"]["laws"]),
                                P3=p3(focus), P10=p10(focus, seeds_by_campaign(root), controls_campaigns(root)),
                                P11=p11(focus, control, root, recorded))
    return found


def verdict(found: dict) -> str:
    judged = [found["predictions"][name]["holds"] for name in JUDGED]
    return "fails" if False in judged else "passes" if all(h is True for h in judged) else "is not judged yet"


def judged(found: dict, read_on: dict[str, str]) -> dict:
    missing = sorted(name for name in ("bundle", "recorded", "dex", "control") if not read_on.get(name))
    if missing:
        raise ValueError(f"a judged reading is read on all four files; not given: {', '.join(missing)}")
    return {"contract": JUDGED_CONTRACT, "study": str(found["study"]), "criterion": CRITERION,
            "reader": CONTRACT, "study_build": found.get("build"), "read_utc": found.get("read_utc"),
            "read_on": dict(read_on), "verdict": verdict(found), "said_first": list(STABLE),
            "predictions": {name: found["predictions"][name] for name in JUDGED},
            "not_predicted": found.get("not_predicted") or {}}


def render(found: dict) -> str:
    said = {True: "holds", False: "fails", None: "not yet"}
    judged = [found["predictions"][name]["holds"] for name in JUDGED]
    head = (f"Study {found['study']} on build {found['build']} at {found['read_utc']}: by study 187's criterion it "
            f"{verdict(found)} ({sum(1 for h in judged if h is True)} of {len(JUDGED)} hold, "
            f"{sum(1 for h in judged if h is False)} fail, {sum(1 for h in judged if h is None)} not yet)")
    lines = B.render(found).splitlines()
    body = [line for line in lines[1:] if not line.startswith(("P10 ", "P11 ") + tuple(f"{n} " for n in STABLE))]

    def line(name: str) -> str:
        return f"{name} {said[found['predictions'][name]['holds']]}: {found['predictions'][name]['read']}"
    at = next((i for i, text in enumerate(body) if text.startswith("P9 ")), len(body) - 1) + 1
    return "\n".join([head] + [line(name) for name in STABLE] + body[:at] + [line("P10"), line("P11")] + body[at:])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/study_187_reading.py: see docs/TOOLS.md")
    parser.add_argument("bundle", type=Path, help="a bundle of study 187, unpacked or its .tar.zst")
    parser.add_argument("--recorded", type=Path, help="the dex the folder read in (186's), for S1 to S3")
    parser.add_argument("--dex", type=Path, help="the dex this folder writes (187's), for S1 to S3")
    parser.add_argument("--control", type=Path, help="the last bundle of the study it is read against (186's), for P11")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--judged", type=Path, help="write the judged reading here: needs all four files")
    args = parser.parse_args(argv)
    from tools.replay_bundle import study_root
    from tools.seed_edges import zones_of
    root = args.bundle if args.bundle.is_dir() else study_root(args.bundle)
    new = was = None
    if args.dex and args.recorded:
        from graph_scale_dynamics.research import study_compare as SC
        new, was = SC.part_of(args.dex, ROOT), SC.part_of(args.recorded, ROOT)
    found = read(root, zones_of(args.recorded) if args.recorded else None,
                 control=zones_of(args.control) if args.control else None, new=new, was=was)
    if args.json:
        args.json.write_text(json.dumps(found, indent=1, default=str) + "\n", encoding="utf-8")
    if args.judged:
        given = {"bundle": args.bundle, "recorded": args.recorded, "dex": args.dex, "control": args.control}
        held = judged(found, {name: Path(path).name for name, path in given.items() if path})
        args.judged.write_text(json.dumps(held, indent=1, default=str) + "\n", encoding="utf-8")
    print(render(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
