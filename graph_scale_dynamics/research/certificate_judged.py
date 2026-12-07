from __future__ import annotations

import collections
import json

from graph_scale_dynamics.research import certificate_audit as A

CERTIFIED = frozenset({"completed", "frozen"})
SIGMAS = 4.0
HELD_MEAN_DEGREE = 0.1
HELD_FRACTIONS = {"connected_fraction": 0.25, "two_core_fraction": 0.25}
BARELY = 0.01
SLOW = (0.01, 0.5)


def _criterion() -> dict:
    from graph_scale_dynamics.resources import committed
    return json.loads(committed.path(A.CRITERION).read_text(encoding="utf-8"))


def _codes(row: dict) -> collections.Counter:
    last = (row.get("checks") or [{}])[-1]
    return collections.Counter({code: count for code, count in last.get("codes") or []})


def _least_samples(row: dict) -> float | None:
    last = (row.get("checks") or [{}])[-1]
    values = [chain.get("effective_samples") for chain in (last.get("chains") or {}).values()
              if isinstance(chain.get("effective_samples"), (int, float))]
    return min(values) if values else None


def part_k(runs: list[dict]) -> dict:
    cells, worst_z, codes = {}, 0.0, collections.Counter()
    for row in runs:
        known = A.er_known(row["n"], A.er_c0(row["n"], row["mean_degree"]))
        z = max(abs(float(end["mean_degree"]) - known["mean_degree"]) / known["sd"]
                for end in row["ends"].values() if isinstance(end.get("mean_degree"), (int, float)))
        worst_z = max(worst_z, z)
        cell = cells.setdefault(f"{row['n']}/{row['mean_degree']:g}", {"n": row["n"], "mean_degree": row["mean_degree"],
                                                                     "runs": 0, "certified": 0, "worst_z": 0.0,
                                                                     "least_samples": [], "codes": collections.Counter()})
        cell["runs"] += 1
        cell["certified"] += int(row["reason"] in CERTIFIED)
        cell["worst_z"] = round(max(cell["worst_z"], z), 2)
        cell["least_samples"].append(None if _least_samples(row) is None else round(_least_samples(row), 1))
        if row["reason"] not in CERTIFIED:
            cell["codes"].update(_codes(row).keys())
            codes.update(_codes(row).keys())
    for cell in cells.values():
        cell["codes"] = dict(sorted(cell["codes"].items()))
    k1 = worst_z <= SIGMAS
    k2 = all(cell["certified"] >= 5 for cell in cells.values())
    verdict = "sound" if k1 and k2 else ("too_strict" if k1 else "not_converging")
    return {"cells": dict(sorted(cells.items(), key=lambda kv: (kv[1]["n"], kv[1]["mean_degree"]))),
            "runs": len(runs), "certified": sum(c["certified"] for c in cells.values()),
            "worst_z": round(worst_z, 2), "K1": k1, "K2": k2, "verdict": verdict,
            "refused_by_code": dict(codes.most_common())}


def _held(before: dict, after: dict) -> bool:
    for name, end in after.items():
        was = before.get(name) or {}
        if not isinstance(end.get("mean_degree"), (int, float)) or not isinstance(was.get("mean_degree"), (int, float)):
            continue
        if abs(end["mean_degree"] - was["mean_degree"]) > max(HELD_MEAN_DEGREE * abs(was["mean_degree"]), 0.1):
            return False
        for key, limit in HELD_FRACTIONS.items():
            if isinstance(end.get(key), (int, float)) and isinstance(was.get(key), (int, float)):
                if abs(end[key] - was[key]) > limit:
                    return False
    return True


def _pairs(runs: list[dict]) -> dict:
    out = {}
    for row in runs:
        out.setdefault((row["law"], row["seed"]), {})[int(row["cap"])] = row
    return out


def part_b(runs: list[dict]) -> dict:
    pairs = _pairs(runs)
    short = [p[64] for p in pairs.values() if 64 in p]
    long = [p[256] for p in pairs.values() if 256 in p]
    again = sum(row["reason"] == "ceiling" for row in short)
    codes = collections.Counter()
    for row in long:
        if row["reason"] not in CERTIFIED:
            codes.update(_codes(row).keys())
    moved, held = [], []
    for (law, seed), pair in sorted(pairs.items()):
        if 64 in pair and 256 in pair and pair[256]["reason"] in CERTIFIED and pair[64]["reason"] not in CERTIFIED:
            (held if _held(pair[64]["ends"], pair[256]["ends"]) else moved).append(
                f"{pair[64].get('code') or law[:12]} seed {seed}")
    early_held, early_moved = [], []
    for (law, seed), pair in sorted(pairs.items()):
        if 64 in pair and 256 in pair and pair[64]["reason"] in CERTIFIED:
            (early_held if _held(pair[64]["ends"], pair[256]["ends"]) else early_moved).append(
                f"{pair[64].get('code') or law[:12]} seed {seed}")
    return {"runs_at_x64": len(short), "ceiling_again_at_x64": again, "B1": again >= 30,
            "certified_at_x64": sum(row["reason"] in CERTIFIED for row in short),
            "runs_at_x256": len(long), "certified_at_x256": sum(row["reason"] in CERTIFIED for row in long),
            "refused_at_x256_by_code": dict(codes.most_common()),
            "T7_held": held, "T7_moved": moved,
            "certified_at_x64_then_held": early_held, "certified_at_x64_then_moved": early_moved}


def _rest_kind(row: dict) -> collections.Counter:
    kinds = collections.Counter()
    checks = row.get("checks") or []
    if not checks:
        return kinds
    last = checks[-1]
    before = checks[-2] if len(checks) > 1 else None
    for name, rest in (last.get("rest") or {}).items():
        if rest.get("at_rest") is not False:
            continue
        whole, share = rest.get("whole_descent"), rest.get("late_descent_share")
        end = ((row.get("ends") or {}).get(name) or {})
        energy = end.get("energy")
        scale = abs(float(energy)) if isinstance(energy, (int, float)) and energy else None
        if isinstance(whole, (int, float)) and ((scale and whole <= BARELY * scale) or
                                                (not scale and whole <= BARELY * row["n"])):
            kinds["barely_drops"] += 1
            continue
        earlier = ((before or {}).get("rest") or {}).get(name) or {}
        shares = [share, earlier.get("late_descent_share")]
        if all(isinstance(s, (int, float)) and SLOW[0] < s <= SLOW[1] for s in shares):
            kinds["coarsens_slowly"] += 1
        else:
            kinds["other"] += 1
    return kinds


def part_c(runs: list[dict]) -> dict:
    pairs = _pairs(runs)
    short = [p[64] for p in pairs.values() if 64 in p]
    long = [p[256] for p in pairs.values() if 256 in p]
    kinds = collections.Counter()
    for row in short + long:
        if row["reason"] not in CERTIFIED:
            kinds.update(_rest_kind(row))
    codes = collections.Counter()
    for row in long:
        if row["reason"] not in CERTIFIED:
            codes.update(_codes(row).keys())
    return {"runs_at_x64": len(short), "certified_at_x64": sum(row["reason"] in CERTIFIED for row in short),
            "runs_at_x256": len(long), "certified_at_x256": sum(row["reason"] in CERTIFIED for row in long),
            "refused_at_x256_by_code": dict(codes.most_common()), "rest_refusals": dict(kinds),
            "C2": kinds["barely_drops"] > 0 and kinds["coarsens_slowly"] > 0}


def compact(found: dict) -> dict:
    runs = []
    for row in found.get("runs") or []:
        checks = [dict(check, details=list(check.get("details") or [])[:3]) for check in (row.get("checks") or [])[-2:]]
        runs.append(dict(row, checks=checks, checks_made=len(row.get("checks") or [])))
    return dict(found, runs=runs, kept="each run's last two checks, three failures' words a check")


def judged_window(runs: list[dict]) -> dict:
    by_part = collections.defaultdict(list)
    for row in runs:
        by_part[row["part"]].append(row)
    k, b, c = part_k(by_part["K"]), part_b(by_part["B"]), part_c(by_part["C"])
    return {"K": k, "B": b, "C": c,
            "verdicts": {"C10": k["verdict"], "K1": k["K1"], "K2": k["K2"], "B1": b["B1"], "C2_R5": c["C2"],
                         "T7_held": len(b["T7_held"]), "T7_moved": len(b["T7_moved"])}}


def judged(found: dict) -> dict:
    windows = collections.defaultdict(list)
    for row in found.get("runs") or []:
        window, structure = row.get("window") or A.LAST_CHUNK, row.get("structure") or A.ABSOLUTE
        drift = row.get("drift") or A.LAG_ONE
        windows[", ".join([window] + ([structure] if structure != A.ABSOLUTE else [])
                          + ([drift] if drift != A.LAG_ONE else []))].append(row)
    out = {window: judged_window(rows) for window, rows in sorted(windows.items())}
    return {"contract": "gsd-certificate-audit-judged-1", "criterion": _criterion()["committed_utc"],
            "windows": out, "verdicts": {window: block["verdicts"] for window, block in out.items()}}


def _markdown_window(window: str, block: dict) -> list[str]:
    k, b, c = block["K"], block["B"], block["C"]
    counted, *rest = window.split(", ")
    lines = [f"## Counted over the {counted.replace('_', ' ')}"
             + (", the cycle-rank split set from the chains' own spread" if A.SPREAD in rest else "")
             + (", the drift widened by its own correlation time" if A.BY_TAU in rest else ""), "",
             f"**C10: {k['verdict'].replace('_', ' ')}.** The known-answer law reached its answer in every run "
             f"(worst {k['worst_z']} standard deviations; K1 {'holds' if k['K1'] else 'fails'}); the certificate "
             f"certified {k['certified']} of {k['runs']} runs (K2 {'holds' if k['K2'] else 'fails'}).", "",
             "| N | mean degree | certified | worst z | least effective samples a run | refused by |",
             "|---|---|---|---|---|---|"]
    for cell in k["cells"].values():
        lines.append(f"| {cell['n']:,} | {cell['mean_degree']:g} | {cell['certified']} of {cell['runs']} | "
                     f"{cell['worst_z']} | {', '.join(str(v) for v in cell['least_samples'])} | "
                     f"{', '.join(f'{code} ({count})' for code, count in cell['codes'].items()) or '-'} |")
    if b["runs_at_x64"] or b["runs_at_x256"]:
        lines += ["", f"**B, 187's equilibrium laws at N=256.** At x64, {b['ceiling_again_at_x64']} of "
                      f"{b['runs_at_x64']} end at the ceiling (B1 {'holds' if b['B1'] else 'fails'}); at x256, "
                      f"{b['certified_at_x256']} of {b['runs_at_x256']} are certified. T7: of the seeds certified only "
                      f"at x256, {len(b['T7_held'])} held their structure and {len(b['T7_moved'])} moved. Of the "
                      f"{b['certified_at_x64']} certified already at x64, {len(b['certified_at_x64_then_held'])} held "
                      f"their structure to x256 and {len(b['certified_at_x64_then_moved'])} moved."]
    if c["runs_at_x64"] or c["runs_at_x256"]:
        lines += ["", f"**C, 187's zero-temperature laws at N=256.** {c['certified_at_x64']} of {c['runs_at_x64']} "
                      f"certify at x64 and {c['certified_at_x256']} of {c['runs_at_x256']} at x256. Rest refusals by "
                      f"kind: {json.dumps(c['rest_refusals'])} (R5 {'borne out' if c['C2'] else 'not borne out'})."]
    return lines + [""]


def markdown(found: dict) -> str:
    lines = ["# The certificate audited on known answers (992)", "",
             f"Criterion: `graph_scale_dynamics/resources/readings/{A.CRITERION}` (committed {found['criterion']}).", ""]
    for window, block in found["windows"].items():
        lines += _markdown_window(window, block)
    return "\n".join(lines) + "\n"


__all__ = ["compact", "judged", "judged_window", "markdown", "part_b", "part_c", "part_k"]
