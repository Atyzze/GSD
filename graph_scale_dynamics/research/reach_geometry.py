from __future__ import annotations

from graph_scale_dynamics.research import damaged_torus as D

CONTRACT = "gsd-reach-geometry-1"
CRITERION = "reach_geometry_criterion_1.json"
EMPTY, WHOLE = D.EMPTY, D.WHOLE


def law(arm: dict) -> dict:
    spec = D.law(float(arm["beta"]), int(arm["sweeps"]))
    if arm.get("from_beta") is not None:
        spec["dynamics"]["cooling"] = {"from_beta": float(arm["from_beta"]), "over_sweeps": int(arm["sweeps"])}
    return spec


def run_one(n: int, seed: int, arm: dict, *, simulate=None, engine: str | None = None, probe: bool = False) -> dict:
    from graph_scale_dynamics.engine import engine as E
    if simulate is None:
        from graph_scale_dynamics.services.worker.engine_registry import resolve_engine
        engine, simulate, _fingerprint = resolve_engine({})
    whole = D.torus_of(n)
    spec = law(arm)
    given = D.starts(n, [None], seed, D.OWN)
    out = simulate(spec, int(n), int(seed), given_start=given[0], more_given=[])
    begun = {EMPTY: [], D.GIVEN: given[0]["edges"]}
    chains = {}
    for block in out["sampling_checkpoint"]["chains"]:
        start = block["start"]
        found, edges = D.reading(n, whole, set(begun[start]), block, E.configuration_energy(spec, int(n), begun[start]))
        if probe:
            found.update(D.probed(n, edges, seed))
        chains[WHOLE if start == D.GIVEN else start] = found
    record = {"n": int(n), "seed": int(seed), "arm": arm["name"], "engine": engine, "torus_edges": len(whole),
              "torus_energy": float(E.configuration_energy(spec, int(n), sorted(whole))), "chains": chains}
    if probe:
        record["plain"] = D.probed(n, whole, seed)
    return record


def jobs(criterion: dict) -> list[tuple]:
    out = []
    for arm in criterion["arms"]:
        for n in arm["sizes"]:
            seeds = criterion["seeds"][: int(arm.get("seeds_at", {}).get(str(n), len(criterion["seeds"])))]
            for seed in seeds:
                out.append((int(n), int(seed), arm["name"], seed == criterion["seeds"][0]))
    return sorted(out, key=lambda job: (-job[0] * next(a["sweeps"] for a in criterion["arms"] if a["name"] == job[2]),
                                        job[2], job[1]))


def key_of(record: dict) -> tuple:
    return int(record["n"]), int(record["seed"]), record["arm"]


def median(values: list[float]) -> float | None:
    ordered = sorted(values)
    if not ordered:
        return None
    middle = len(ordered) // 2
    return float(ordered[middle]) if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2.0


def summary(records: list[dict], criterion: dict) -> list[dict]:
    names = [arm["name"] for arm in criterion["arms"]]
    out = []
    for arm, n in sorted({(r["arm"], r["n"]) for r in records}, key=lambda k: (names.index(k[0]), k[1])):
        rows = sorted((r for r in records if (r["arm"], r["n"]) == (arm, n)), key=lambda r: r["seed"])
        for start in (EMPTY, WHOLE):
            ends = [r["chains"][start] for r in rows]
            shares = [e["energy"] / float(r["torus_energy"]) for e, r in zip(ends, rows, strict=True)]
            probed = next((e for e in ends if "local_d_s" in e), None)
            plain = next((r.get("plain") for r in rows if r.get("plain")), None) or {}
            out.append({"arm": arm, "n": int(n), "start": start, "seeds": len(rows),
                        "energy_share": round(median(shares), 4), "energy_share_least": round(min(shares), 4),
                        "energy_share_most": round(max(shares), 4),
                        "at_the_torus_energy": sum(1 for e, r in zip(ends, rows, strict=True)
                                                   if abs(e["energy"] - float(r["torus_energy"])) < 0.5),
                        "squares_a_node": round(median([e["squares"] / n for e in ends]), 4),
                        "squares_a_node_least": round(min(e["squares"] / n for e in ends), 4),
                        "degree_four_share": round(median([e["degree_four"] / n for e in ends]), 4),
                        "mean_degree": round(median([2.0 * e["edges"] / n for e in ends]), 4),
                        "d_s": None if probed is None else probed.get("local_d_s"),
                        "radius": None if probed is None else probed.get("half_volume_radius"),
                        "giant": None if probed is None else probed.get("giant_fraction"),
                        "plain_d_s": plain.get("local_d_s"), "plain_radius": plain.get("half_volume_radius")})
    return out


def _row(rows: list[dict], arm: str, n: int, start: str = EMPTY) -> dict | None:
    return next((r for r in rows if r["arm"] == arm and r["n"] == n and r["start"] == start), None)


def reached(row: dict | None, bands: dict) -> bool:
    return (row is not None and row["energy_share_least"] >= bands["reached_share_at_least"]
            and row["squares_a_node_least"] >= bands["reached_squares_at_least"])


def checks(rows: list[dict], criterion: dict) -> dict[str, list]:
    bands, names = criterion["bands"], [arm["name"] for arm in criterion["arms"]]
    fleet, longer, cooled, coldest = criterion["roles"]["as_run"], criterion["roles"]["longer"], \
        criterion["roles"]["cooled"], criterion["roles"]["coldest"]
    sizes = sorted({r["n"] for r in rows if r["arm"] == fleet})
    out: dict[str, list] = {"R1": [], "R2": [], "R3": [], "R4": [], "R5": []}
    for n in sizes:
        row = _row(rows, fleet, n)
        out["R1"].append((row is not None and row["energy_share_most"] < bands["as_run_below"],
                          {"n": n, "found": None if row is None else row["energy_share_most"]}))
        torus = _row(rows, fleet, n, WHOLE)
        out["R1"].append((torus is not None and torus["energy_share_least"] >= bands["torus_kept_at_least"],
                          {"n": n, "start": WHOLE, "found": None if torus is None else torus["energy_share_least"]}))
        line = [_row(rows, name, n) for name in longer]
        shares = [None if r is None else r["energy_share"] for r in line]
        out["R2"].append((None not in shares and all(a < b for a, b in zip(shares, shares[1:], strict=False)),
                          {"n": n, "found": shares}))
        warm, cold = _row(rows, cooled, n), _row(rows, longer[-1], n)
        out["R3"].append((warm is not None and cold is not None and warm["energy_share"] > cold["energy_share"],
                          {"n": n, "found": [None if cold is None else cold["energy_share"],
                                             None if warm is None else warm["energy_share"]]}))
        out["R4"].append((not any(reached(_row(rows, name, n), bands) for name in names),
                          {"n": n, "found": [name for name in names if reached(_row(rows, name, n), bands)]}))
    deep = sorted((r for r in rows if r["arm"] == coldest and r["start"] == EMPTY), key=lambda r: r["n"])
    shares = [r["energy_share"] for r in deep]
    out["R5"].append((len(shares) >= 2 and all(a > b for a, b in zip(shares, shares[1:], strict=False)),
                      {"n": [r["n"] for r in deep], "found": shares}))
    return out


def judged(records: list[dict], criterion: dict) -> dict:
    rows = summary(records, criterion)
    found = checks(rows, criterion)
    holds = {name: (None if not each else all(ok for ok, _ in each)) for name, each in found.items()}
    names = [arm["name"] for arm in criterion["arms"]]
    best = {}
    for n in sorted({r["n"] for r in rows}):
        here = [r for r in rows if r["n"] == n and r["start"] == EMPTY]
        top = max(here, key=lambda r: r["energy_share"])
        best[str(n)] = {"arm": top["arm"], "energy_share": top["energy_share"], "squares_a_node": top["squares_a_node"],
                        "reached_by": [name for name in names if reached(_row(rows, name, n), criterion["bands"])]}
    return {"contract": CONTRACT, "criterion": criterion.get("contract"), "holds": holds,
            "failing": [name for name, value in holds.items() if value is False],
            "not_read": [name for name, value in holds.items() if value is None],
            "found": {name: [where for _ok, where in each] for name, each in found.items()},
            "best": best, "summary": rows}
