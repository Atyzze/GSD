#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.domain.model import utc_now  # noqa: E402
from graph_scale_dynamics.operations import dex as D  # noqa: E402
from graph_scale_dynamics.research import compression as K  # noqa: E402
from tools.class_rules import classed  # noqa: E402

READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
CRITERION = "study_192_behaviour_rules_criterion.json"
CONTRACT = "gsd-behaviour-rules-criterion-1"
LEAST_ZONES = 10


def predictions(floor: float, beat: float) -> dict:
    return {"C1": f"of 192's classed laws that dex 191 does not hold, in zones whose words agree with a behaviour of dex "
                  f"191, each zone counted once, the frozen rules tell the behaviour of at least {floor:.0%}",
            "C2": f"they tell it for at least {beat * 100:.0f} points more of those zones than dex 191's most common "
                  f"behaviour alone"}


def verdicts(found: dict, criterion: dict) -> dict:
    floor, beat = float(criterion["floor"]), float(criterion["beat"])
    if found["zones"] < LEAST_ZONES:
        said = f"{found['zones']} zones of 192 agree with a behaviour of dex 191 so far: judged from {LEAST_ZONES}"
        return {"C1": {"verdict": "not yet", "said": said}, "C2": {"verdict": "not yet", "said": said}}
    told, common = float(found["told_by_zone"]), float(found["common_by_zone"])
    return {"C1": {"verdict": "holds" if told >= floor else "fails",
                   "said": f"{told:.0%} of {found['zones']} zones told (the floor {floor:.0%})"},
            "C2": {"verdict": "holds" if told - common >= beat else "fails",
                   "said": f"{told:.0%} against {common:.0%} for the most common behaviour alone "
                           f"({(told - common) * 100:+.0f} points, the bar {beat * 100:.0f})"}}


def freeze(args) -> int:
    rules = K.frozen(classed(args.dex), rules=args.rules, source=D.name_of(args.dex))
    criterion = {"contract": CONTRACT, "study": "192", "committed_utc": utc_now(),
                 "committed_before": ("any bundle or dex of study 192 was read: 192 started empty on 1041 on the "
                                      "evening of 2026-12-10, dex 191 to be uploaded into it on the 11th"),
                 "floor": args.floor, "beat": args.beat, "predictions": predictions(args.floor, args.beat),
                 "measured_on": args.measured or None,
                 "not_predicted": ("how many of 192's zones read a behaviour dex 191 never showed; how many of its "
                                   "laws carry a term the rules never saw; the share counted law by law"),
                 "read_on": "python3 tools/compression_prediction.py read <the dex of 192's folder>",
                 "behaviour_rules": rules}
    text = json.dumps(criterion, indent=1, sort_keys=True) + "\n"
    if args.write:
        (READINGS / args.name).write_text(text, encoding="utf-8")
    print(f"{rules['rules']} rules over {rules['laws']} classed laws of {rules['source']} in "
          f"{len(rules['behaviours'])} behaviours{'; written ' + args.name if args.write else ''}")
    return 0


def read(args) -> int:
    criterion = json.loads(Path(args.criterion).read_text(encoding="utf-8")) if args.criterion else json.loads(
        (READINGS / CRITERION).read_text(encoding="utf-8"))
    found = K.judged(criterion["behaviour_rules"], classed(args.dex), with_trained=args.with_trained)
    said = verdicts(found, criterion)
    print(f"{D.name_of(args.dex)}: {found['laws']} classed laws judged ({'the rules own laws included' if args.with_trained else 'dex 191 left out'}), "
          f"{found['known']} in a behaviour of dex 191 over {found['zones']} zones, {found['new']} in none "
          f"({found['new_zones']} zones), {found['unseen_terms']} with a term the rules never saw")
    if found["known"]:
        print(f"  told: {found['told']:.0%} of the laws, {found['told_by_zone']:.0%} of the zones each counted once; "
              f"the most common behaviour ({found['common']}) alone {found['common_by_zone']:.0%} of the zones")
    for key, verdict in said.items():
        print(f"  {key} {verdict['verdict']}: {verdict['said']}")
    if args.json:
        Path(args.json).write_text(json.dumps(dict(found, verdicts=said), indent=1, default=str) + "\n",
                                   encoding="utf-8")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="tools/compression_prediction.py")
    sub = parser.add_subparsers(dest="command", required=True)
    made = sub.add_parser("freeze", help="grow the behaviours' rules on a dex and write them as a criterion")
    made.add_argument("dex")
    made.add_argument("--rules", type=int, default=18)
    made.add_argument("--floor", type=float, default=0.35)
    made.add_argument("--beat", type=float, default=0.15)
    made.add_argument("--measured", default="", help="what the floor and the bar were read from")
    made.add_argument("--name", default=CRITERION)
    made.add_argument("--write", action="store_true")
    made.set_defaults(run=freeze)
    judge = sub.add_parser("read", help="judge the frozen rules on a dex")
    judge.add_argument("dex")
    judge.add_argument("--criterion", default=None)
    judge.add_argument("--with-trained", action="store_true", help="judge the laws the rules were grown on too")
    judge.add_argument("--json")
    judge.set_defaults(run=read)
    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    raise SystemExit(main())
