from __future__ import annotations

import collections

from graph_scale_dynamics.domain.names import PROBES

CONTRACT = "gsd-low-n-1"
TWINS = ("empty", "given", "random")
FROM_SIZES = (1024, 4096, 16384)
WITHIN = 0.1
NAMED = 12
DARK = "a start that no probe reads at N reads none at 4N"
HOLDS = "a probe read at N and at 4N reads within {within} at 4N"
SAID = ("what a start's reading at N says of the same law and start at 4N, in one folder's readings: whether a start "
        "no probe reads stays so, and whether a probe's reading holds within {within}; each rule grown on the readings "
        "a dex imported from other studies, frozen with its counts, then judged on the readings run in the dex's own "
        "folder by its count of exceptions, each named; a rule holds where it has none").format(within=WITHIN)


def family(start: str) -> str:
    return "twin" if str(start) in TWINS else "lattice"


def source_of(study) -> str:
    return f"study {study}'s folder"


def cells(rungs: list[dict]) -> dict[tuple[str, str, str], dict[int, dict]]:
    out: dict[tuple[str, str, str], dict[int, dict]] = {}
    for row in rungs:
        for start, held in (row.get("per_start") or {}).items():
            probes = {p: float(held[p][0]) for p in PROBES
                      if isinstance(held.get(p), (list, tuple)) and held[p] and held[p][0] is not None}
            out.setdefault((str(row.get("law")), str(row.get("source")), str(start)), {})[int(row["n"])] = probes
    return out


def pairs(found: dict[tuple[str, str, str], dict[int, dict]]) -> list[dict]:
    out = []
    for (law, source, start), sizes in found.items():
        for n in FROM_SIZES:
            if n in sizes and 4 * n in sizes:
                out.append({"law": law, "source": source, "start": start, "family": family(start), "n": n,
                            "at": sizes[n], "above": sizes[4 * n]})
    return out


def _dark_rows(rows: list[dict]) -> dict[tuple[str, int], dict]:
    out: dict[tuple[str, int], dict] = {}
    for row in rows:
        if row["at"]:
            continue
        held = out.setdefault((row["family"], row["n"]), {"pairs": 0, "exceptions": []})
        held["pairs"] += 1
        if row["above"]:
            held["exceptions"].append(row)
    return out


def _probe_rows(rows: list[dict]) -> dict[tuple[str, int], dict]:
    out: dict[tuple[str, int], dict] = {}
    for row in rows:
        for probe in PROBES:
            if probe not in row["at"] or probe not in row["above"]:
                continue
            held = out.setdefault((probe, row["n"]), {"pairs": 0, "exceptions": []})
            held["pairs"] += 1
            if abs(row["above"][probe] - row["at"][probe]) > WITHIN:
                held["exceptions"].append(dict(row, probe=probe))
    return out


def named(rows: list[dict]) -> list[str]:
    out = []
    for row in rows[:NAMED]:
        moved = (f" {row['probe']} {row['at'][row['probe']]:.2f} to {row['above'][row['probe']]:.2f}"
                 if row.get("probe") else f" reads {', '.join(sorted(row['above']))}")
        out.append(f"{row['law'][:12]} {row['start']} N={row['n']:,}:{moved}")
    return out


def rules(rows: list[dict]) -> list[dict]:
    out = []
    for (fam, n), held in sorted(_dark_rows(rows).items()):
        out.append({"rule": DARK, "key": f"dark|{fam}|{n}", "family": fam, "n": n, "pairs": held["pairs"],
                    "exceptions": len(held["exceptions"]), "laws": len({r["law"] for r in held["exceptions"]}),
                    "named": named(held["exceptions"])})
    for (probe, n), held in sorted(_probe_rows(rows).items()):
        out.append({"rule": HOLDS.format(within=WITHIN), "key": f"holds|{probe}|{n}", "probe": probe, "n": n,
                    "pairs": held["pairs"], "exceptions": len(held["exceptions"]),
                    "laws": len({r["law"] for r in held["exceptions"]}), "named": named(held["exceptions"])})
    return out


def split(rows: list[dict], own: str) -> tuple[list[dict], list[dict]]:
    return [r for r in rows if r["source"] != own], [r for r in rows if r["source"] == own]


def criterion(rungs: list[dict], *, own: str, dex: str, sha256: str) -> dict:
    grown, _ = split(pairs(cells(rungs)), own)
    return {"contract": CONTRACT, "said": SAID, "dex": dex, "dex_sha256": sha256, "own": own,
            "grown_on": dict(sorted(collections.Counter(r["source"] for r in grown).items())),
            "verdict": "a rule holds on the folder's own readings where it has no exception; else it fails, its "
                       "exceptions counted and named",
            "rules": rules(grown)}


def spared(rows: list[dict], seconds: dict[tuple[str, int, str], float]) -> dict[str, float]:
    out: dict[str, float] = collections.defaultdict(float)
    for row in rows:
        if not row["at"]:
            out[f"dark|{row['family']}|{row['n']}"] += seconds.get((row["law"], 4 * row["n"], row["start"]), 0.0)
    return dict(out)


def judged(frozen: dict, rungs: list[dict], seconds: dict[tuple[str, int, str], float] | None = None) -> dict:
    _, own = split(pairs(cells(rungs)), str(frozen["own"]))
    now = {rule["key"]: rule for rule in rules(own)}
    saved = spared(own, seconds or {})
    total = sum(seconds.values()) if seconds else 0.0
    out = []
    for rule in frozen["rules"]:
        found = now.get(rule["key"])
        if found is None:
            out.append(dict(rule, verdict="not read", own_pairs=0))
            continue
        verdict = "holds" if found["exceptions"] == 0 else "fails"
        hours = saved.get(rule["key"])
        out.append({**{k: rule[k] for k in ("rule", "key", "n") if k in rule}, **({"family": rule["family"]}
                    if "family" in rule else {"probe": rule["probe"]}),
                    "grown": {"pairs": rule["pairs"], "exceptions": rule["exceptions"]},
                    "own_pairs": found["pairs"], "exceptions": found["exceptions"], "laws": found["laws"],
                    "named": found["named"], "verdict": verdict,
                    **({"hours_spared": round(hours / 3600, 2), "share_spared": round(hours / total, 4) if total else None}
                       if hours is not None else {})})
    return {"contract": CONTRACT, "criterion": frozen.get("dex"), "own": frozen["own"], "rules": out,
            "holds": sum(1 for r in out if r["verdict"] == "holds"), "fails": sum(1 for r in out if r["verdict"] == "fails")}


def lines(found: dict) -> list[str]:
    out = [f"{found['own']}: {found['holds']} rules hold, {found['fails']} fail (the criterion grown on {found['criterion']})"]
    for rule in found["rules"]:
        what = (f"{rule.get('family')} starts dark at N={rule['n']:,}" if rule["key"].startswith("dark")
                else f"{rule.get('probe')} within {WITHIN} from N={rule['n']:,}")
        if rule["verdict"] == "not read":
            out.append(f"  {what}: not read here")
            continue
        grown = rule["grown"]
        tail = (f"; would spare {rule['hours_spared']} h ({100 * rule['share_spared']:.1f}% of the hours)"
                if rule.get("share_spared") is not None else "")
        out.append(f"  {what}: {rule['verdict']}, {rule['exceptions']} of {rule['own_pairs']} here "
                   f"({rule['laws']} laws), {grown['exceptions']} of {grown['pairs']} where it was grown{tail}")
        out += [f"      {one}" for one in rule["named"][:3]]
    return out


__all__ = ["CONTRACT", "DARK", "FROM_SIZES", "HOLDS", "NAMED", "PROBES", "SAID", "TWINS", "WITHIN", "cells",
           "criterion", "family", "judged", "lines", "named", "pairs", "rules", "source_of", "spared", "split"]
