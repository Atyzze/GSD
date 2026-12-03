from __future__ import annotations

CONTRACT = "gsd-law-place-1"


def conditions_of(repo, state: dict | None, law: str, campaign: str | None) -> tuple[dict | None, str | None]:
    from graph_scale_dynamics.operations import dex_groups
    kept = dex_groups.conditions(repo).get(str(law))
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


def scores_of(repo, state: dict | None, law: str, found: dict | None) -> dict:
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import dex_check
    recorded = ((((state or {}).get(dex_check.STATE) or {}).get("laws") or {}).get(str(law)) or {}).get("score")
    both = S.both_scores({"recorded": recorded, "conditions": found})
    return {"frozen": dict(both["frozen"], said=S.said("scorer", "frozen")),
            "makes": dict(both["makes"], said=S.said("scorer", "makes"))}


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
        return {"listed": True, "to": push.ceiling_of(state, law), "by": entry.get("by"), "since": entry.get("since"),
                **({"room": entry["room"]} if entry.get("room") else {})}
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
    return sorted(n for n, rung in push_ladder.rungs(repo, str(camp), str(law),
                                                     kept=kept_runs.elsewhere(repo, str(camp), str(law))).items()
                  if int(rung.get("done") or 0) >= push_ladder.SEEDS)


def reading(repo, state: dict | None, law: str, campaign: str | None = None) -> dict:
    from graph_scale_dynamics.operations import dex_groups, focus, push, push_reach
    law = str(law)
    spec = focus._spec_of(repo, str(campaign), law) if campaign else None
    found, source = conditions_of(repo, state, law, campaign)
    held = dex_groups.class_of(state, law) if state else None
    return {"contract": CONTRACT, "law": law, "campaign": campaign, "name": ((state or {}).get("names") or {}).get(law),
            "terms": terms_of(spec),
            "class": class_of(found), "conditions_from": source, "scores": scores_of(repo, state, law, found),
            "dex": held, "place": focus.place_of(state, law) if state else None,
            "zones": zones_of(repo, state, law, spec) if state else [],
            "push": pushed_of(state, law), "cost": (cost := push.cost(repo, law, climbed=climbed_of(repo, state, law))),
            "ladder": list(push.LADDER), "base": list(push.BASE),
            "reach": push_reach.reading(repo, law, push.sizes(repo, law), push.LADDER, state),
            "runs": push.runs(push.run_rows(repo, law), {int(row["n"]): float(row["seconds"]) for row in cost["sizes"]
                                                         if not row.get("run") and row.get("seconds")},
                              prefer=push_campaign_of(state), probes=push.probe_prices(repo, law)),
            "focus": state is not None}


__all__ = ["CONTRACT", "class_of", "climbed_of", "push_campaign_of", "conditions_of", "pushed_of", "ranges_of", "reading", "scores_of", "zones_of"]
