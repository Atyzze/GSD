from __future__ import annotations

import math
from functools import lru_cache
from graph_scale_dynamics.domain.names import PROBES

CONTRACT = "gsd-law-place-7"


def conditions_of(repo, state: dict | None, law: str, campaign: str | None) -> tuple[dict | None, str | None]:
    from graph_scale_dynamics.operations import dex_groups
    kept = (dex_groups.condition_of(repo, str(law)) if hasattr(repo, "conn") else dex_groups.conditions(repo).get(str(law)))
    if kept:
        return kept, "as the dex's check read it"
    if campaign is None:
        return None, None
    try:
        found = dex_groups.conditions_of(repo, str(campaign), str(law))
    except (ArithmeticError, KeyError, TypeError, ValueError):
        found = None
    return found, ("read from its own runs in this campaign" if found else None)


def class_of(found: dict | None) -> dict | None:
    from graph_scale_dynamics.observability import conditions as C
    if not found:
        return None
    from graph_scale_dynamics.observability import schemes as S
    key = C.class_of(found)
    return {"name": C.class_name(key), "role": key[0], "role_words": C.ROLE_WORDS.get(key[0]),
            "parked": C.PARKED_WHOLE.get(key[0]), "said": C.words(found), "at_n": found.get("n"),
            "starts": C.strip(found), "shapes": found.get("shapes") or {}, "steadied": found.get("steadied") or [],
            "scheme": found.get("scheme") or S.DEFAULT}




@lru_cache(maxsize=1)
def _references() -> dict:
    from graph_scale_dynamics import calibration
    from graph_scale_dynamics.classes import outcomes as O
    return O.references(calibration.table_in_force())


def settled_of(found: dict | None, refs: dict | None = None) -> dict | None:
    from graph_scale_dynamics.classes import outcomes as O
    from graph_scale_dynamics.classes import reader as R
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.operations import universality as U
    if not found or len(found.get("starts") or {}) != len(C.ORDER):
        return None
    key = R.settled_words(found)
    refs = _references() if refs is None else refs
    anchors = {}
    for reading in U.observations(found):
        if reading["settled"] and reading["state"] in U.READ_STATES:
            dimension = O.anchor_of(reading, refs)
            anchors[reading["start"]] = None if dimension is None else f"d{dimension}"
    return {"contract": R.CONTRACT, "name": R.name_of(key), "words": dict(zip(C.ORDER, key, strict=True)),
            "did": R.sub_words(found), "projection_916": R.projection(found), "anchors": anchors,
            "unsettled": [name for name, word in zip(C.ORDER, key, strict=True) if word == R.UNSETTLED],
            "rule": R.RULE["class"]}


def curves_of(repo, law: str, campaign: str | None, references: dict | None = None) -> dict[str, list[dict]]:
    from graph_scale_dynamics.observability import starts_reading as SR
    from graph_scale_dynamics.operations import rows
    if campaign is None or not hasattr(repo, "conn"):
        return {}
    refs = SR.table_references() if references is None else references
    out: dict[str, list[dict]] = {}
    for row in rows.rung_readings(repo, law=str(law), campaign=str(campaign)):
        by_n = refs.get(SR.NAMED.get(str(row["start"]))) or {}
        control = None
        if by_n:
            near = min(by_n, key=lambda size: abs(math.log(size / int(row["n"]))))
            start = by_n[near].get("start") or {}
            control = {"n": int(near), **{probe: (start.get(probe) or {}).get("mean") for probe in PROBES}}
        out.setdefault(str(row["start"]), []).append({
            "n": int(row["n"]), "d_s": [row["d_s"], row["d_s_se"]], "d_V": [row["d_v"], row["d_v_se"]],
            "d_B": [row["d_b"], row["d_b_se"]], "d_w": [row["d_w"], row["d_w_se"]],
            "mean_degree": row["mean_degree"], "giant_fraction": row["giant_fraction"], "control": control})
    return out


def _listed(names: list[str]) -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def lacks_of(chains: dict | None) -> dict | None:
    from graph_scale_dynamics.classes.reader import SHORT
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.observability.reading_comparison import sides_of
    rungs = {int(rung["n"]): sides_of(rung) for rung in (chains or {}).get("rungs") or [] if rung.get("n")}
    found: dict[tuple, list[str]] = {}
    for start in C.ORDER:
        ran = [n for n in sorted(rungs) if start in rungs[n]]
        refused = {n for n in ran if (block := C.refused_start(rungs[n][start])) is not None and not (n >= C.AT_N and C.still_moving(block))}
        if any(n >= C.AT_N and n not in refused for n in ran):
            continue
        last = ran[-1] if ran else None
        found.setdefault(("not run",) if last is None else ("not at rest", last) if last in refused else ("read only to", last),
                         []).append(start)
    if not found:
        return None
    return {"starts": [{"start": start, "why": why[0], "n": why[1] if len(why) > 1 else None}
                       for why, starts in found.items() for start in starts],
            "said": "; ".join(f"{_listed([SHORT[start] for start in starts])} {why[0]}"
                              + ("" if len(why) == 1 else f" at N={why[1]:,}" if why[0] == "not at rest" else f" N={why[1]:,}")
                              for why, starts in found.items())}


def unclassed_of(repo, law: str, campaign: str | None, settled: dict | None) -> dict | None:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.operations import dex_groups
    if campaign is None or not hasattr(repo, "conn") or (settled and not settled["unsettled"]):
        return None
    lacks = lacks_of(dex_groups.chains_of(repo, str(campaign), str(law)))
    return lacks or {"starts": [], "said": f"every start is read at N={C.AT_N:,}; its word is settled once the size above reads the same"}


def ranges_of(zone: dict) -> list[dict]:
    out = []
    for name, edge in (zone.get("box") or {}).items():
        was = edge.get("from")
        low = None if was is None else float(was) * (1.0 - float(edge.get("down") or 0.0))
        high = None if was is None else float(was) * (1.0 + float(edge.get("up") or 0.0))
        edges = zone.get("edges") or {}
        out.append({"param": name, "from": was, "down": edge.get("down"), "up": edge.get("up"),
                    "low": low, "high": high, "inessential": bool(edge.get("inessential")),
                    "edge_down": (edges.get(f"{name} -") or {}).get("held"),
                    "edge_up": (edges.get(f"{name} +") or {}).get("held")})
    return out


def zones_of(repo, state: dict | None, law: str, spec: dict | None) -> list[dict]:
    from graph_scale_dynamics.operations import zone_search
    out = []
    for zone in zone_search.zones(state):
        central = str((zone.get("central") or {}).get("law") or "")
        how = ("its centre" if str(zone.get("centre")) == str(law) else
               "its central law" if central == str(law) else
               "one of its laws, read alike to its centre" if str(law) in (zone.get("members") or []) else
               "inside its edges" if zone_search.within(zone, spec) else None)
        if how is None:
            continue
        edges = list((zone.get("edges") or {}).values())
        out.append({"how": how, "label": zone.get("label"), "centre": zone.get("centre"), "of": zone.get("of"),
                    "region": zone.get("region"), "stage": zone.get("stage"),
                    "class": (zone.get("class") or {}).get("name"), "held_to": zone.get("held_to"),
                    "edges": len(edges), "held": sum(1 for e in edges if e.get("held")),
                    "central": zone.get("central"), "core": zone.get("core"), "ranges": ranges_of(zone)})
    return out


def pushed_of(state: dict | None, law: str) -> dict | None:
    from graph_scale_dynamics.operations import push
    entry = next((e for e in push.entries(state) if str(e["law"]) == str(law)), None)
    if entry is not None:
        from graph_scale_dynamics.operations import push_ladder
        waits = push_ladder.waits_of(state, law)
        return {"listed": True, "to": push.ceiling_of(state, law), "by": entry.get("by"), "since": push.since_of(entry),
                **({"room": entry["room"]} if entry.get("room") else {}), **({"waits": waits} if waits else {})}
    done = next((e for e in reversed((state or {}).get("pushed_done") or []) if str(e.get("law")) == str(law)), None)
    if done is not None:
        return {"listed": False, "ended_at": done.get("at_n"), "rule": done.get("rule"), "ended_utc": done.get("ended_utc")}
    return None


def terms_of(spec: dict | None) -> list[dict]:
    return [{"op": term.get("op"), "params": dict(term.get("params") or {}),
             "coeff": {"c0": (term.get("coeff") or {}).get("c0"), "scale": (term.get("coeff") or {}).get("scale")}}
            for term in (spec or {}).get("terms") or []]


def push_campaign_of(state: dict | None) -> str | None:
    from graph_scale_dynamics.operations import push_ladder
    camp = ((state or {}).get("campaigns") or {}).get(push_ladder.PUSH)
    return None if not camp else str(camp)


def climbed_of(repo, state: dict | None, law: str) -> list[int]:
    from graph_scale_dynamics.operations import push_ladder
    camp = push_campaign_of(state)
    if not camp:
        return []
    from graph_scale_dynamics.operations import kept_runs
    whole = push_ladder.runs_a_rung(repo, str(camp))
    return sorted(n for n, rung in push_ladder.rungs(repo, str(camp), str(law),
                                                     kept=kept_runs.elsewhere(repo, str(camp), str(law))).items()
                  if int(rung.get("done") or 0) >= whole)


def census_limits() -> dict:
    from graph_scale_dynamics.measurements.structure_census import GAP_MAX_N, SQUARE_WORK_BUDGET
    from graph_scale_dynamics.scaleflow.one_shot import COUNTED_TO
    return {"counts_to": int(COUNTED_TO), "gap_to": int(GAP_MAX_N), "square_work_budget": int(SQUARE_WORK_BUDGET)}


def least_of(repo, campaign: str | None, law_spec: dict | None):
    from graph_scale_dynamics.research import run_forecast
    from graph_scale_dynamics.scheduling.job_creation import initial_sweeps_multiplier
    asked = (repo.campaign(str(campaign)) or {}).get("spec") if campaign and hasattr(repo, "campaign") else None
    sweeps = ((law_spec or {}).get("dynamics") or {}).get("sweeps") or 1
    return lambda n: run_forecast.least(sweeps, initial_sweeps_multiplier(asked or {}, n))


def reading(repo, state: dict | None, law: str, campaign: str | None = None) -> dict:
    from graph_scale_dynamics.observability.law_score import given_family
    from graph_scale_dynamics.domain.campaign import start_names
    from graph_scale_dynamics.operations import (dex_groups, ends_shadow, films, focus, kept_runs, law_notes, limit_sweeps, told_ahead, push, push_reach, standing_controls,
                                                 start_costs)
    law = str(law)
    spec = focus._spec_of(repo, str(campaign), law) if campaign else None
    found, source = conditions_of(repo, state, law, campaign)
    held = dex_groups.class_of(state, law) if state else None
    camp = push_campaign_of(state)
    asked = (repo.campaign(str(camp or campaign)) or {}).get("spec") if hasattr(repo, "campaign") else None
    starts = start_names(asked)
    kept = kept_runs.elsewhere(repo, camp, law) if camp else {}
    rows, probes = push.run_rows(repo, law), push.probe_prices(repo, law)
    windows = push.seed_windows(push.counted(rows, prefer=camp, kept=kept), probes)
    reach = push_reach.reading(
        repo, law, [{"n": n, "peaks": sorted(found), "peak_bytes": max(found)} for n, found in sorted(
            push.seed_peaks(repo, law, camp, kept=kept, rows=rows).items())], push.LADDER, state)
    costs = start_costs.reading(repo, law, room_bytes=(reach.get("rooms") or {}).get(push_reach.BOTH), ladder=push.RUNGS, prices=told_ahead.kept(repo)["prices"],
                                least=least_of(repo, camp or campaign, spec)) if hasattr(repo, "conn") else None
    return {"contract": CONTRACT, "law": law, "campaign": campaign, "name": ((state or {}).get("names") or {}).get(law),
            "terms": terms_of(spec), "notes": law_notes.of_entry(law, None), "limits": limit_sweeps.shown(repo, law, spec),
            "settled": (settled := settled_of(found)), "class": class_of(found), "conditions_from": source,
            "unclassed": unclassed_of(repo, law, campaign, settled), "curves": curves_of(repo, law, campaign),
            "dex": held, "place": focus.place_of(state, law) if state else None,
            "zones": zones_of(repo, state, law, spec) if state else [],
            "push": pushed_of(state, law),
            "cost": (cost := push.cost(repo, law, starts=len(starts), climbed=climbed_of(repo, state, law), windows=windows)),
            "ladder": list(push.LADDER), "base": list(push.BASE),
            "reach": reach,
            "start_costs": costs,
            "runs": push.runs(rows, {int(row["n"]): float(row["seconds"]) for row in cost["sizes"]
                                     if not row.get("run") and row.get("seconds")},
                              prefer=camp, kept=kept, probes=probes, windows=windows, told=start_costs.told_seconds(costs)),
            "census": census_limits(),
            "presses": push.presses_refused(repo, state, law, campaign, [row["n"] for row in rows]),
            "control": standing_controls.said_of(repo, campaign, law),
<<<<<<< ours
            "starts": starts, "paper": told_ahead.of_law(spec), "told": ends_shadow.of_law(repo, law, spec) if hasattr(repo, "conn") else None,
=======
            "starts": starts, "given_start": given_family(asked, law, spec), "paper": told_ahead.of_law(spec),
>>>>>>> theirs
            "films": films.offers(repo, law) if hasattr(repo, "conn") else None,
            "focus": state is not None}


__all__ = ["CONTRACT", "census_limits", "class_of", "climbed_of", "curves_of", "push_campaign_of", "conditions_of", "pushed_of", "ranges_of",
           "lacks_of", "reading", "settled_of", "unclassed_of", "zones_of"]
