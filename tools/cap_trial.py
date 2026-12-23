#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from graph_scale_dynamics.operations import cap_trials as C  # noqa: E402


def policy_of(law: dict, start: str) -> dict:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling.job_creation import of_one_start, one_shot_policy
    design = SD.design_for(ROOT, C.POLICY_OF)
    spec = SD.campaign_spec(design, control.shipped_spec(), SD.entry_of(design, 0), 0)
    return dict(of_one_start(one_shot_policy(spec, C.AT_N, dsl.fingerprint(law), law), start), mean_degree_cap=float(C.CAP))


def run(law: dict, start: str) -> dict:
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.services.worker import engine_rs
    made = run_one_shot(law, C.AT_N, 0, one_shot=policy_of(law, start), simulate=engine_rs.run_simulation, initial_multiplier=16)
    final = next(chain for chain in made["sampling_checkpoint"]["chains"] if chain.get("start") == start)
    degrees = [0] * C.AT_N
    for one, two in final["edge_list"]:
        degrees[one] += 1
        degrees[two] += 1
    return {"at_96": made["rung_terminal"]["reason"] == "mean_degree_cap", "mean_degree": round(sum(degrees) / C.AT_N, 2), "largest_degree": max(degrees),
            "ended": made["rung_terminal"]["reason"]}


def owed(dex: str) -> dict[str, tuple[dict, list[str]]]:
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import retired
    part = D.read_part(dex)
    capped = C.at_the_cap(part["chains"], retired.AT_N)
    return {law: (part["laws"][law]["spec"], capped[law]) for law, why in retired.of_rows(part["laws"], part["rungs"], part["chains"]).items()
            if law in capped and law not in C.trials() and not retired.space_read([row for row in part["rungs"] if str(row.get("law")) == law])}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tools/cap_trial.py: see docs/TOOLS.md")
    parser.add_argument("dex", help="a dex: its .zip or its folder")
    parser.add_argument("--json", type=Path, help="write the trials here, in the form of cap_trials.json")
    args = parser.parse_args(argv)
    made = {}
    for law, (spec, starts) in sorted(owed(args.dex).items()):
        ends = {start: run(spec, start) for start in starts}
        made[law] = {"same": C.same(ends), "starts": ends}
        print(f"{law[:12]}: {'only runs away' if made[law]['same'] else 'ends otherwise'}: "
              + ", ".join(f"{start} {end['ended']} at mean degree {end['mean_degree']}, largest {end['largest_degree']}" for start, end in ends.items()), flush=True)
    print(f"{len(made)} laws tried")
    if args.json:
        args.json.write_text(json.dumps({"contract": C.CONTRACT, "n": C.AT_N, "caps": [32, C.CAP], "laws": made}, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
