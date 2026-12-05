from __future__ import annotations

from copy import deepcopy

CONTRACT = "gsd-beside-1"
KIND = "beside"
STARTS = ("ladder", "ring")
POLICY = "islands"
SAID = ("the read-in's laws run again from the new starts, in a campaign of their own, beside the read-in: to the "
        "size the read-in reads to, on its seeds, its random start beside them so a seed's chains are read as one; "
        "the fleet gives it what the zone search and the push leave free, and nothing it reads steers the study: no "
        "score, no zone, no class and no push is taken from it, its readings only go into the dex")


def design_of(spec: dict | None) -> dict:
    found = ((spec or {}).get("study_design") or {}).get(KIND)
    return found if isinstance(found, dict) else {}


def _ordered(found: list[str]) -> list[str]:
    return sorted(found, key=lambda c: (not c.isdigit(), int(c) if c.isdigit() else 0, c))


def campaigns(repo, study: str) -> list[str]:
    lister = getattr(repo, "all_campaigns", None)
    if not callable(lister):
        return []
    return _ordered([str(c["campaign_id"]) for c in lister()
                     if str(design_of(c.get("spec")).get("study")) == str(study)])


def spec_for(read_in_spec: dict, *, study: str, read_in: str, starts=STARTS) -> dict:
    from graph_scale_dynamics.operations import start_registry
    spec = deepcopy(read_in_spec)
    sampling = dict(spec.get("sampling_contract") or {})
    given = list(sampling.get("given_starts") or [])
    if not given:
        raise ValueError("the read-in's campaign names no given start: the new starts run beside its first one")
    names = [str(name) for name in starts]
    taken = {str(start.get("name")) for start in given if isinstance(start, dict)}
    if taken & set(names):
        raise ValueError(f"the read-in runs {sorted(taken & set(names))} already: nothing to run beside it")
    sampling["given_starts"] = [dict(given[0])] + start_registry.declared(names)
    sampling["seed_policy"] = POLICY
    spec["sampling_contract"] = sampling
    design = {key: value for key, value in (spec.get("study_design") or {}).items()
              if key not in ("study", "kind", "dex", "focus")}
    design["kind"] = KIND
    design[KIND] = {"contract": CONTRACT, "study": str(study), "of": str(read_in), "starts": names}
    spec["study_design"] = design
    to = design.get("verify_to")
    spec["name"] = (f"study {study}: the {' and the '.join(names)} beside its read-in's laws"
                    f"{f', each to N={int(to):,}' if to else ''}, steering nothing")
    spec["description"] = spec["name"]
    return spec


def run(repo, state: dict | None, *, starts=STARTS) -> dict:
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import focus, study_seed
    if not state:
        raise ValueError("this folder has no study in focus: there is no read-in to run beside")
    study = str(state["study"])
    read_in = study_seed.campaign_of(state)
    held = (repo.campaign(str(read_in)) or {}) if read_in else {}
    if not held:
        raise ValueError(f"study {study} has read no dex in: the new starts run beside the read-in's laws")
    made = next((c for c in campaigns(repo, study)
                 if list(design_of((repo.campaign(c) or {}).get("spec")).get("starts") or []) == list(starts)), None)
    created = made is None
    if created:
        spec = spec_for(held.get("spec") or {}, study=study, read_in=str(read_in), starts=starts)
        made = str(control.create_campaign(repo, spec, search_seed=int(held.get("search_seed") or 0),
                                           reason=f"study {study}: {' and '.join(starts)} beside the read-in, "
                                                  "asked on the Dex page")["campaign_id"])
    there = {str(row["candidate_id"]) for row in repo.conn.execute(
        "SELECT candidate_id FROM campaign_candidates WHERE campaign_id=?", (str(made),)).fetchall()}
    added = 0
    for row in repo.conn.execute("SELECT candidate_id FROM campaign_candidates WHERE campaign_id=? ORDER BY candidate_id",
                                 (str(read_in),)).fetchall():
        law = str(row["candidate_id"])
        if law in there:
            continue
        spec = focus._spec_of(repo, str(read_in), law)
        if spec:
            focus._insert(repo, str(made), spec)
            added += 1
    return {"contract": CONTRACT, "campaign": str(made), "created": created, "added": added,
            "laws": len(there) + added, "of": str(read_in), "starts": list(starts)}


def reading(repo, state: dict | None) -> dict | None:
    if not state:
        return None
    from graph_scale_dynamics.operations import study_seed
    study, read_in = str(state["study"]), study_seed.campaign_of(state)
    found = []
    for campaign in campaigns(repo, study):
        design = design_of((repo.campaign(campaign) or {}).get("spec"))
        counts = {str(row["state"]): int(row["c"]) for row in repo.conn.execute(
            "SELECT state, COUNT(*) AS c FROM campaign_candidates WHERE campaign_id=? GROUP BY state",
            (campaign,)).fetchall()}
        done = repo.conn.execute(
            "SELECT COUNT(DISTINCT candidate_id) AS c FROM engine_decisions_latest WHERE campaign_id=? "
            "AND rule='ladder_complete'", (campaign,)).fetchone()
        found.append({"campaign": campaign, "starts": list(design.get("starts") or []), "laws": sum(counts.values()),
                      "read": int((done or {})["c"] or 0) if done else 0, "states": counts,
                      "status": str((repo.campaign(campaign) or {}).get("status") or "")})
    return {"contract": CONTRACT, "read_in": read_in, "starts": list(STARTS), "campaigns": found, "said": SAID}


__all__ = ["CONTRACT", "KIND", "POLICY", "SAID", "STARTS", "campaigns", "design_of", "reading", "run", "spec_for"]
