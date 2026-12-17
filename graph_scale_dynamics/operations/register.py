from __future__ import annotations

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.operations import names as N

CONTRACT = "gsd-register-1"
KEY = "register"
MAPPED, NOT_MAPPED, PARKED, ONE_READING = "mapped", "not mapped", "parked", "one reading"
STATUSES = (MAPPED, NOT_MAPPED, PARKED, ONE_READING)
STATUS_WORDS = {MAPPED: "searched: its centre, its edges at each size and its central law are in the dex",
                NOT_MAPPED: "a class in one term set, more than one law, not searched yet",
                PARKED: "its class keeps a lattice or reads nothing: no search, no central law, no push",
                ONE_READING: "one law with no zone drawn around it yet: a lucky hit or a law alone"}
AS_RECORDED, ONE_A_ZONE, EVERY_LAW = "as recorded", "one reading a zone", "every law"
PRIOR = "unverified prior"
MODES = (AS_RECORDED, ONE_A_ZONE, EVERY_LAW, PRIOR)
MODE_WORDS = {AS_RECORDED: "read in as recorded: the same science on this host model; one reading a zone is run "
                           "here again and compared chain by chain before the zoning begins",
              ONE_A_ZONE: "the same science from another host: one reading a zone is run here and compared with "
                          "the record",
              EVERY_LAW: "every law run again and compared, chain by chain",
              PRIOR: "read in as unverified prior: none of its readings is taken; every law is run again here and "
                     "read on its own certified seeds, the record kept beside as the baseline a heal is read against"}
RUNS_EVERY_LAW = (EVERY_LAW, PRIOR)
TO_THE_BIT, WITHIN_TOLERANCE, OTHERWISE = "to the bit", "within the probes' tolerances", "otherwise"
INSUFFICIENT = "insufficient evidence"
HELD_STATE = "DONE"
CENTRE, CENTRAL, MEMBER = "centre", "central", "member"
GROUPED, CARRIED_ZONE, REGION, ALONE = "this folder's grouping", "the register read in", "its mapped region", "alone"
LAW_KEPT = ("spec", "codes", "seen", "verified", "claim", "fingerprint", "conditions", "scores", "score", "rank",
            "sizes", "trail", "classes", "retired", "brought_back")
READING_ADDED = ("zone", "here", "hosts", "seed_list", "starts", "chains", "summary", "cut_short")


def host_here() -> str:
    from graph_scale_dynamics.operations import hosts
    return hosts.host_id(hosts.descriptor())


def has_reading(entry: dict | None) -> bool:
    held = (entry or {}).get("conditions")
    return (isinstance(held, dict) and bool(held.get("starts")) and bool(held.get("numbers"))
            and isinstance((entry or {}).get("fingerprint"), dict))


def one_seed(entry: dict | None) -> bool:
    if not has_reading(entry):
        return False
    errors = [value[1] for held in ((entry or {})["conditions"].get("numbers") or {}).values()
              for value in (held or {}).values() if isinstance(value, (list, tuple)) and len(value) > 1]
    return bool(errors) and all(error is None for error in errors)


def runs_every_law(mode: str | None) -> bool:
    return mode in RUNS_EVERY_LAW


def mode_for(*, same_science: bool, hosts: list[str] | None, recorded: int, here: str | None = None,
             asked: str | None = None, prior: int = 0, hand_fed: bool = False) -> dict:
    here = host_here() if here is None else str(here)
    named = sorted(str(host) for host in hosts or [])
    if hand_fed and not recorded:
        return {"mode": EVERY_LAW, "host": here, "hosts": named,
                "why": "hand fed: laws with no reading of their own, each run here as a law of a dex is"}
    if prior:
        plural = "" if int(prior) == 1 else "s"
        return {"mode": PRIOR, "host": here, "hosts": named, "prior": int(prior),
                "why": (f"made before every run carried its verdict: its {int(prior):,} law{plural} with readings "
                        f"{'is' if int(prior) == 1 else 'are'} unverified prior data, none of it taken; every law is "
                        f"run again here and read on its own certified seeds, the record kept beside as the baseline "
                        f"a heal is read against")}
    if asked in MODES and asked != PRIOR and (asked == EVERY_LAW or (same_science and recorded)):
        return {"mode": asked, "why": f"the study's plan asks for it: {MODE_WORDS[asked]}", "host": here,
                "hosts": named}
    if not same_science:
        return {"mode": EVERY_LAW, "host": here, "hosts": named,
                "why": "another science read it: nothing of it is carried, every law is run again"}
    if not recorded:
        return {"mode": EVERY_LAW, "host": here, "hosts": named,
                "why": "an older dex: it records no reading of its laws' starts to carry, every law is run again"}
    if named == [here]:
        return {"mode": AS_RECORDED, "host": here, "hosts": named,
                "why": f"the same science, and every chain it names a host for ran on this host model ({here}): "
                       f"read in as recorded, one reading a zone run here again and compared before the zoning"}
    where = ", ".join(named) if named else "no host named"
    return {"mode": ONE_A_ZONE, "host": here, "hosts": named,
            "why": f"the same science from another host ({where}; this one is {here}): one reading a zone is run "
                   f"here and compared with the dex"}


def held(state: dict | None) -> dict:
    return (state or {}).get(KEY) or {}


def verifying(state: dict | None) -> dict[str, dict]:
    return dict(held(state).get("verifying") or {})


READS = "reads"
READ_FIELDS = ("mode", "why", "host", "hosts", "since_utc", "held", "one_seed")


def reads(state: dict | None) -> list[dict]:
    kept = held(state)
    found = kept.get(READS)
    if isinstance(found, dict) and found:
        return [dict(found[name], bundle=name)
                for name in sorted(found, key=lambda name: (str(found[name].get("since_utc") or ""), name))]
    if kept.get("mode"):
        return [{"bundle": kept.get("bundle"), **{field: kept.get(field) for field in READ_FIELDS}}]
    return []


def latest(state: dict | None) -> dict:
    found = reads(state)
    return found[-1] if found else {}


def modes(state: dict | None) -> dict[str, str]:
    return {str(read.get("bundle")): str(read["mode"]) for read in reads(state) if read.get("mode")}


def sampled(state: dict | None) -> bool:
    return any(mode in SAMPLED for mode in modes(state).values())


def read_of_law(state: dict | None, law: str) -> dict:
    from graph_scale_dynamics.operations import study_seed
    by_bundle = {str(read.get("bundle")): read for read in reads(state)}
    for record in study_seed.records(state):
        if not study_seed.selected(record):
            continue
        if str(law) in (record.get("laws") or {}) or str(law) in (record.get("laws_only") or {}):
            return by_bundle.get(str(record.get("bundle"))) or {}
    return {}


def central_laws(state: dict | None) -> set[str]:
    from graph_scale_dynamics.operations import zone_search
    taken = modes(state)
    any_sampled = any(mode in SAMPLED for mode in taken.values())

    def sampled_here(zone: dict) -> bool:
        mode = taken.get(str((zone.get("imported_from") or {}).get("bundle")))
        return mode in SAMPLED or (mode is None and any_sampled)
    return {str(zone["central"]["law"]) for zone in zone_search.imported(state)
            if (zone.get("central") or {}).get("law") and sampled_here(zone)}


def hold(repo, campaign_id: str, spec: dict) -> str:
    from graph_scale_dynamics.operations import campaign_laws
    return campaign_laws.put(repo, campaign_id, spec, HELD_STATE)


def is_held(repo, state: dict | None, campaign_id: str, law: str) -> bool:
    if str(law) not in set(held(state).get("held_laws") or []):
        return False
    row = repo.conn.execute("SELECT state FROM campaign_candidates WHERE campaign_id=? AND candidate_id=?",
                            (str(campaign_id), str(law))).fetchone()
    return row is not None and str(row["state"]) == HELD_STATE


def bought_again(repo, state: dict, law: str) -> str | None:
    from graph_scale_dynamics.operations import dex_check, focus, study_seed, zone_search
    home = study_seed.campaign_of(state)
    spec = focus._spec_of(repo, home, law) if home else None
    if not spec:
        return None
    _sizes, level, seeds = dex_check.level_of((repo.campaign(str(home)) or {}).get("spec"))
    campaign = zone_search.verify_campaign(repo, state)
    zone_search.bought(repo, campaign, spec, int(level), seeds=int(seeds))
    return str(campaign)


def begin(state: dict, bundle: dict, found: dict, laws: list[str], one_seed: list[str] | None = None) -> dict:
    kept = state.setdefault(KEY, {"contract": CONTRACT, "verified": {}, "verifying": {}})
    if not isinstance(kept.get(READS), dict):
        kept[READS] = {str(read["bundle"]): {field: read.get(field) for field in READ_FIELDS}
                       for read in reads(state) if read.get("bundle")}
        for field in ("bundle", *READ_FIELDS):
            if field != "one_seed":
                kept.pop(field, None)
    thin = sorted(set(one_seed or []))
    why = found["why"] + (f"; {len(thin):,} law{'' if len(thin) == 1 else 's'} the record read from one seed "
                          f"{'is' if len(thin) == 1 else 'are'} run again here and read whole" if thin else "")
    kept[READS][str(bundle["name"])] = {"mode": found["mode"], "why": why, "host": found.get("host"),
                                         "hosts": found.get("hosts") or [], "since_utc": utc_now(),
                                         "held": len(laws), "one_seed": thin}
    kept.update(one_seed=sorted(set(kept.get("one_seed") or []) | set(thin)),
                held_laws=sorted(set(kept.get("held_laws") or []) | set(laws)))
    if found["mode"] in SAMPLED:
        kept["sample"] = "owed"
    return kept


SAMPLED = (AS_RECORDED, ONE_A_ZONE)
DRAWN_WHY = "a zone the second size drew apart has no reading here yet: one is run before the first zone is chosen"


def sample_owed(state: dict | None) -> bool:
    return held(state).get("sample") == "owed"


def to_read_again(state: dict | None) -> dict[str, dict]:
    found = verifying(state)
    if sample_owed(state):
        for law, zone in one_of_each(state or {}).items():
            found.setdefault(law, {"zone": zone, "owed": True})
    return found


def sample_why(state: dict | None) -> str:
    taken = [read for read in reads(state) if read.get("mode") in SAMPLED]
    named = f" ({', '.join(str(read.get('bundle')) for read in taken)})" if taken else ""
    if any(read.get("mode") == AS_RECORDED for read in taken):
        return f"a dex taken as recorded{named}: one reading a zone is run here again and compared before the zoning"
    return f"a dex of another host{named}: one reading a zone is run here"


def carried_verdict(bundle: dict, law: str) -> dict:
    from graph_scale_dynamics.operations import zone_choice as Z
    score = next((e["score"] for e in bundle.get("scoring") or [] if e["law"] == law), None)
    return {"verdict": Z.CARRIED, "agree": 0, "differ": 0, "other_length": 0, "sizes": [], "against": [bundle["name"]],
            "chains": 0, "at": utc_now(), "code": (bundle.get("codes") or {}).get(law), "score": score,
            "bundle": bundle["name"]}


def one_of_each(state: dict) -> dict[str, int]:
    from graph_scale_dynamics.operations import dex_check, dex_groups, retired
    from graph_scale_dynamics.operations import zone_choice as Z
    judged = ((state.get(dex_check.STATE) or {}).get("laws") or {})
    cannot = {**dex_check.cannot(state), **retired.here(state)}
    out: dict[str, int] = {}
    for zone in (state.get(dex_groups.STATE) or {}).get("zones") or []:
        ours = [str(law) for law in zone.get("laws") or []]
        if any((judged.get(law) or {}).get("verdict") == Z.CONFIRMED for law in ours):
            continue
        under_way, noted = verifying(state), held(state).get("verified") or {}
        if any(law in under_way or law in noted for law in ours):
            continue
        first = next((law for law in ours if (judged.get(law) or {}).get("verdict") == Z.CARRIED
                      and law not in cannot), None)
        if first is not None:
            out[first] = int(zone["number"])
    return out


def verify_again(repo, state: dict, *, why: str = "asked for on the Dex page") -> dict:
    kept = state.setdefault(KEY, {"contract": CONTRACT, "verified": {}, "verifying": {}})
    wanted = one_of_each(state)
    bought = []
    for law, number in sorted(wanted.items(), key=lambda item: item[1]):
        campaign = bought_again(repo, state, law)
        if campaign is None:
            continue
        kept.setdefault("verifying", {})[law] = {"zone": number, "campaign": campaign, "since_utc": utc_now()}
        bought.append(law)
    kept["asked_utc"] = utc_now()
    kept["asked_why"] = why
    kept.pop("sample", None)
    state.setdefault("events", []).append({"at": utc_now(), "verify_again": len(bought), "why": why})
    return {"released": len(bought), "zones": len(wanted), "laws": bought}


def comparison_of(recorded, ours):
    from graph_scale_dynamics.observability import fingerprint as F
    from graph_scale_dynamics.observability.reading_comparison import compare
    return compare(recorded, ours, F.PROBES, F.tolerance)


def reads_as(recorded: dict | None, ours: dict | None) -> list[dict]:
    from graph_scale_dynamics.observability import fingerprint as F
    from graph_scale_dynamics.observability.reading_comparison import apart, compare
    return apart(compare(recorded, ours, F.PROBES, F.tolerance, any_size=True))


def counter_agreement(check: dict | None) -> bool:
    return bool(check and int(check.get("agree") or 0) and not int(check.get("differ") or 0)
                and not check.get("conflicts"))


def verdict_of(check: dict | None, apart: list[dict] | None) -> str | None:
    if check and check.get('conflicts'):
        return OTHERWISE
    if counter_agreement(check):
        return TO_THE_BIT
    if apart is None:
        return None
    return OTHERWISE if apart else WITHIN_TOLERANCE


NOTHING_BESIDE = "no reading to set beside the record"


def note(state: dict, law: str, *, check: dict | None, recorded: dict | None, ours: dict | None,
         campaign: str | None, n: int | None, whole: bool = False) -> dict | None:
    kept = state.setdefault(KEY, {"contract": CONTRACT, "verified": {}, "verifying": {}})
    comparison = comparison_of(recorded, ours)
    apart = list(comparison.differences) if comparison.comparable else None
    if not comparison.complete and not apart:
        apart = None
    how = verdict_of(check, apart)
    if how is None and whole:
        how = INSUFFICIENT
        apart = [{"start": "every start", "what": NOTHING_BESIDE, "recorded": "a reading" if recorded else None,
                  "read": "a reading" if ours else None}]
    if how is None:
        return None
    found = {"how": how, "here": how in (TO_THE_BIT, WITHIN_TOLERANCE), "at": utc_now(), "campaign": campaign, "n": n,
             "agree": int((check or {}).get("agree") or 0), "differ": int((check or {}).get("differ") or 0),
             "where": (apart or [])[:12], "comparison": {"starts": list(comparison.names),
                 "missing_left": list(comparison.missing_left), "missing_right": list(comparison.missing_right),
                 "probes": comparison.compared_probes, "complete": comparison.complete},
             "counter_coverage": (check or {}).get("complete"), "conflicts": int((check or {}).get("conflicts") or 0),
             "basis": "recorded execution counters, not a graph digest" if how == TO_THE_BIT else "probe comparison"}
    kept.setdefault("verified", {})[str(law)] = found
    kept.setdefault("verifying", {}).pop(str(law), None)
    return found


def _searches(regions: list[dict]) -> dict[str, tuple[dict, dict]]:
    out: dict[str, tuple[dict, dict]] = {}
    for region in regions or []:
        for zone in region.get("zones") or []:
            centre = str(zone.get("centre") or "")
            if not centre:
                continue
            earlier = out.get(centre)
            if earlier is None or str(zone.get("ended_utc") or "") >= str(earlier[0].get("ended_utc") or ""):
                out[centre] = (zone, region)
    return out


def _class_of(zone: dict, scheme: str | None) -> dict:
    return {"name": zone.get("name"), "role": zone.get("role"), "parked": zone.get("parked") or None,
            "scheme": scheme}


def plans(dex: dict, state: dict | None, carried: list[dict] | None) -> list[dict]:
    from graph_scale_dynamics.operations import dex_groups
    from graph_scale_dynamics.operations import zone_choice as Z
    laws = {str(entry["law"]): entry for entry in dex.get("laws") or []}
    left = set(laws)
    out: list[dict] = []
    groups = (state or {}).get(dex_groups.STATE) or {}
    scheme = (groups.get("scheme") or {}).get("name")
    found = groups.get("found") or {}
    for zone in groups.get("zones") or []:
        ours = [str(law) for law in zone.get("laws") or [] if str(law) in left]
        if not ours:
            continue
        left -= set(ours)
        number = str(zone.get("number"))
        out.append({"laws": ours, "class": _class_of(zone, scheme), "terms": list(zone.get("terms") or []),
                    "dynamics": zone.get("dynamics"), "origin": GROUPED, "number": int(zone["number"]),
                    "found": ({"class": (found.get("zone_class") or {}).get(number)}
                              if (found.get("zone_class") or {}).get(number) else None)})
    for zone in carried or []:
        ours = [str(law) for law in (zone.get("laws") or {}) if str(law) in left]
        if not ours:
            continue
        left -= set(ours)
        out.append({"laws": ours, "class": dict(zone.get("class") or {}), "terms": list(zone.get("terms") or []),
                    "dynamics": zone.get("dynamics"), "origin": CARRIED_ZONE, "found": zone.get("found"),
                    "verified": zone.get("verified")})
    for region in dex.get("regions") or []:
        ours = [str(law) for law in region.get("holders") or region.get("laws") or [] if str(law) in left]
        if not ours:
            continue
        left -= set(ours)
        spec = laws[ours[0]].get("spec") or {}
        out.append({"laws": ours, "class": {"name": None, "role": None, "parked": None, "scheme": None},
                    "terms": Z.term_set(spec), "dynamics": Z.dynamics_of(spec), "origin": REGION, "found": None})
    for law in sorted(left, key=lambda name: (int(laws[name].get("rank") or 0), name)):
        spec = laws[law].get("spec") or {}
        out.append({"laws": [law], "class": {"name": None, "role": None, "parked": None, "scheme": None},
                    "terms": Z.term_set(spec), "dynamics": Z.dynamics_of(spec), "origin": ALONE, "found": None})
    return with_their_central_laws(out, _searches(dex.get("regions") or []))


def with_their_central_laws(found: list[dict], searches: dict[str, tuple[dict, dict]]) -> list[dict]:
    home = {law: plan for plan in found for law in plan["laws"]}
    for plan in list(found):
        search = next((searches[law][0] for law in plan["laws"] if law in searches), None)
        central = str(((search or {}).get("central") or {}).get("law") or "")
        other = home.get(central)
        if not central or other is None or other is plan or other["origin"] == GROUPED:
            continue
        other["laws"].remove(central)
        plan["laws"].append(central)
        home[central] = plan
    return [plan for plan in found if plan["laws"]]


def edges_by_size(search: dict | None) -> dict:
    edges = list(((search or {}).get("edges") or {}).values())
    if not edges:
        return {}
    from graph_scale_dynamics.operations import zone_search
    found = {str(zone_search.JUDGE_N): {"found": len(edges),
                                        "edges": [{k: e.get(k) for k in ("param", "sign", "lo", "hi")} for e in edges]}}
    read = [e for e in edges if e.get("held") is not None]
    above = int((search or {}).get("confirm_n") or (search or {}).get("held_to") or 4 * zone_search.JUDGE_N)
    if read:
        found[str(above)] = {"read": len(read), "held": sum(1 for e in read if e.get("held")),
                             "edges": [{k: e.get(k) for k in ("param", "sign", "held", "changed", "moved_to")
                                        if e.get(k) is not None} for e in read]}
    return found


def here_by(check: dict, own: str | None, own_id: str | None) -> bool:
    if not own or check.get("by") != own:
        return False
    return not own_id or not check.get("folder") or str(check["folder"]) == str(own_id)


def verified_of(plan: dict, laws: dict[str, dict], state: dict | None, own: str | None,
                own_id: str | None = None) -> dict:
    noted = held(state).get("verified") or {}
    best = None
    otherwise = 0
    for law in plan["laws"]:
        mine = noted.get(law)
        if mine and mine.get("how") == OTHERWISE:
            otherwise += 1
        if mine and mine.get("here") and (best is None or mine["how"] == TO_THE_BIT):
            best = dict(mine, law=law)
        for check in laws[law].get("verified") or []:
            if here_by(check, own, own_id) and counter_agreement(check):
                if best is None or best.get("how") != TO_THE_BIT:
                    best = {"how": TO_THE_BIT, "here": True, "at": check.get("at"), "law": law,
                            "agree": int(check["agree"]), "differ": 0, "sizes": list(check.get("sizes") or [])}
    if best is None:
        return {"here": False, "how": None, "otherwise": otherwise}
    return {"here": True, "how": best["how"], "law": best["law"], "at": best.get("at"),
            "agree": best.get("agree"), "otherwise": otherwise}


def ran_here(row: dict, own: str | None, own_id: str | None) -> bool:
    if not own or row.get("source") != own:
        return False
    if own_id and row.get("folder"):
        return str(row["folder"]) == str(own_id)
    return not row.get("via")


def reading_rows(dex: dict, zone_of_law: dict[str, int], own: str | None, own_id: str | None = None) -> list[dict]:
    groups: dict[tuple, dict] = {}

    def group(law, n, source, campaign, folder, study, science, via) -> dict:
        return groups.setdefault((str(law), n, source, campaign, folder),
                                 {"seeds": set(), "starts": set(), "hosts": set(), "chains": 0, "via": via,
                                  "study": study, "science": science})

    for row in dex.get("chains") or []:
        if not row.get("ran", True):
            continue
        runs = [(row.get("source"), row.get("campaign_id"), row.get("folder"), row.get("host"), row.get("via"))]
        runs += [(once.get("source"), once.get("campaign_id"), once.get("folder"), once.get("host"), None)
                 for once in row.get("again") or []]
        for source, campaign, folder, host, via in runs:
            found = group(row.get("law"), row.get("n"), source, campaign, folder, row.get("study"),
                          row.get("science"), via)
            found["chains"] += 1
            if row.get("seed") is not None:
                found["seeds"].add(int(row["seed"]))
            if row.get("chain") is not None:
                found["starts"].add(str(row["chain"]))
            if host:
                found["hosts"].add(str(host))
    out, seen = [], set()

    def made(key: tuple, base: dict, summary: bool) -> dict:
        found = groups.get(key) or {}
        law, n, source, campaign, folder = key
        row = dict(base, law=law, n=n, source=source, campaign_id=campaign, zone=zone_of_law.get(law),
                   via=base.get("via") or found.get("via"), hosts=sorted(found.get("hosts") or ()),
                   seed_list=sorted(found.get("seeds") or ()), starts=sorted(found.get("starts") or ()),
                   chains=int(found.get("chains") or 0), **({"folder": folder} if folder else {}))
        row["here"] = ran_here(row, own, own_id)
        if not summary:
            row["summary"] = False
        return row

    for row in dex.get("rungs") or []:
        key = (str(row.get("law")), row.get("n"), row.get("source"), row.get("campaign_id"), row.get("folder"))
        seen.add(key)
        out.append(made(key, row, True))
    for key in sorted(set(groups) - seen, key=lambda k: tuple(str(part) for part in k)):
        found = groups[key]
        out.append(made(key, {"study": found["study"], "science": found["science"], "seeds": len(found["seeds"])},
                        False))
    shared(out)
    out.sort(key=lambda row: (int(row.get("zone") or 0), str(row.get("law")), int(row.get("n") or 0),
                              str(row.get("source")), str(row.get("campaign_id"))))
    return out


READING_APART = ("cut_short", "campaign_id", "folder", "here", "hosts", "science", "source", "study", "via", "zone", "per_start",
                 "chains", "over_run")


def _alike(a, b) -> bool:
    import math
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-12)
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(_alike(a[key], b[key]) for key in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_alike(x, y) for x, y in zip(a, b, strict=True))
    return a == b


def same_reading(row: dict, other: dict) -> bool:
    if not row.get("seed_list") or row.get("seed_list") != other.get("seed_list"):
        return False
    return all(_alike(row.get(key), other.get(key)) for key in set(row) | set(other) if key not in READING_APART)


def shared(rows: list[dict]) -> int:
    mine: dict[tuple, list[dict]] = {}
    for row in rows:
        if row.get("here") and row.get("per_start"):
            mine.setdefault((str(row.get("law")), row.get("n")), []).append(row)
    taken = 0
    for row in rows:
        twins = [] if row.get("here") else mine.get((str(row.get("law")), row.get("n"))) or []
        twin = next((other for other in twins if lacks(row, other) and same_reading(row, other)), None)
        if twin is not None:
            own = row.get("per_start") or {}
            row["per_start"] = {start: {**cells, **(own.get(start) or {})}
                                for start, cells in {**own, **twin["per_start"]}.items()}
            if twin.get("over_run") and not row.get("over_run"):
                row["over_run"] = twin["over_run"]
            taken += 1
    return taken


def lacks(row: dict, other: dict) -> bool:
    own = row.get("per_start") or {}
    return bool(other.get("over_run") and not row.get("over_run")) or any(
        set(cells) - set(own.get(start) or {}) for start, cells in (other.get("per_start") or {}).items())


def sizes_of(rows: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for row in rows:
        entry = out.setdefault(str(int(row.get("n") or 0)), {"readings": 0, "here": 0, "imported": 0, "seeds": 0,
                                                             "laws": set(), "from": set()})
        entry["readings"] += 1
        entry["here" if row.get("here") else "imported"] += 1
        entry["seeds"] = max(entry["seeds"], len(row.get("seed_list") or []) or int(row.get("seeds") or 0))
        entry["laws"].add(str(row.get("law")))
        if not row.get("here"):
            entry["from"].add(str(row.get("source")))
    return {n: dict(entry, laws=len(entry["laws"]), **{"from": sorted(entry["from"])})
            for n, entry in sorted(out.items(), key=lambda item: int(item[0]))}


def key_of(plan: dict) -> str:
    named = (plan.get("class") or {}).get("name")
    if named:
        return N.zone_key(name=named, terms=plan.get("terms"), dynamics=plan.get("dynamics"))
    if plan.get("origin") == REGION and plan.get("laws"):
        return N.zone_key(centre=sorted(plan["laws"])[0])
    return N.zone_key(law=(plan.get("laws") or [plan.get("lucky_only")])[0])


def numbers_of(found_plans: list[dict], registry: dict | None) -> list[int]:
    if registry is None:
        return list(range(1, len(found_plans) + 1))
    out, seen = [], set()
    for plan in found_plans:
        if plan.get("number"):
            out.append(int(plan["number"]))
            continue
        key = key_of(plan)
        if key in seen:
            key = f"{key}#{min(plan.get('laws') or [str(plan.get('lucky_only'))])}"
        seen.add(key)
        out.append(N.zone_number(registry, key))
    taken: set[int] = set()
    for index, number in enumerate(out):
        if number in taken:
            out[index] = N.zone_number(registry, f"{key_of(found_plans[index])}@{index}")
        taken.add(out[index])
    return out


def reached_of(rows: list[dict], *preferred) -> dict:
    out = {}
    for kind in ("imported", "here"):
        ours = [row for row in rows if bool(row.get("here")) == (kind == "here") and int(row.get("n") or 0)]
        if not ours:
            continue
        n = max(int(row["n"]) for row in ours)
        laws = sorted({str(row.get("law")) for row in ours if int(row["n"]) == n})
        law = next((str(first) for first in preferred if first and str(first) in laws), laws[0])
        out[kind] = {"n": n, "law": law}
    return out


def of(dex: dict, state: dict | None = None, carried: list[dict] | None = None) -> dict:
    own = (dex.get("made_by") or {}).get("folder")
    own_id = (dex.get("made_by") or {}).get("folder_id")
    laws = {str(entry["law"]): entry for entry in dex.get("laws") or []}
    searches = _searches(dex.get("regions") or [])
    regions_left = list(dex.get("regions") or [])
    lucky = {str(hit.get("law")): hit for hit in dex.get("lucky") or []}
    found_plans = plans(dex, state, carried)
    for hit_law, hit in sorted(lucky.items()):
        if hit_law not in laws and hit.get("spec"):
            from graph_scale_dynamics.operations import zone_choice as Z
            found_plans.append({"laws": [], "class": {"name": None, "role": None, "parked": None, "scheme": None},
                                "terms": Z.term_set(hit["spec"]), "dynamics": Z.dynamics_of(hit["spec"]),
                                "origin": ALONE, "found": None, "lucky_only": hit_law})
    numbers = numbers_of(found_plans, dex.get(N.KEY) if isinstance(dex.get(N.KEY), dict) else None)
    zone_of_law = {law: numbers[index] for index, plan in enumerate(found_plans) for law in plan["laws"]}
    rows, under = at_least_seeds(reading_rows(dex, zone_of_law, own, own_id), seeds_at_least(dex, state))
    rows, cut = on_the_floor(rows, dex.get("chains"), floor_from(dex, state))
    by_zone: dict[int, list[dict]] = {}
    for row in rows:
        if row.get("zone"):
            by_zone.setdefault(int(row["zone"]), []).append(row)
    zones = []
    for index, plan in enumerate(found_plans):
        number = numbers[index]
        ours = plan["laws"]
        search, region = next((searches[law] for law in ours if law in searches), (None, None))
        if region is None:
            region = next((r for r in regions_left
                           if set(str(law) for law in r.get("holders") or r.get("laws") or []) & set(ours)), None)
        if region is not None and region in regions_left:
            regions_left.remove(region)
        elif region is not None:
            region = None
        centre = str(search["centre"]) if search else None
        central = (search or {}).get("central")
        mapped = bool(search) and search.get("stage") == MAPPED or (search is None and plan["origin"] == REGION)
        status = (MAPPED if mapped else PARKED if plan["class"].get("parked") else
                  ONE_READING if len(ours) <= 1 else NOT_MAPPED)
        mine = by_zone.get(number, [])
        sizes = sizes_of(mine)
        hits = [lucky[law] for law in ours if law in lucky]
        if plan.get("lucky_only"):
            hits.append(lucky[plan["lucky_only"]])
        verified = verified_of(plan, laws, state, own, own_id)
        if not verified["here"] and plan.get("verified") and plan["origin"] == CARRIED_ZONE:
            verified = dict(verified, elsewhere=plan["verified"])
        zones.append({
            "zone": number, "key": (centre or (ours[0] if ours else plan.get("lucky_only") or ""))[:12],
            "status": status, "status_words": STATUS_WORDS[status], "origin": plan["origin"],
            "class": plan["class"], "found": plan.get("found"), "terms": plan["terms"], "dynamics": plan["dynamics"],
            "centre": centre, "central": central, "held_to": (search or {}).get("held_to"),
            "box": (search or {}).get("box") or {}, "edges": edges_by_size(search),
            "stage": (search or {}).get("stage"),
            "mapped_in": (region or {}).get("study") if mapped else None, "verified": verified, "sizes": sizes,
            "deepest": max((int(n) for n in sizes), default=None),
            "reached": reached_of(mine, (central or {}).get("law"), centre),
            "readings": {"all": len(mine), "here": sum(1 for row in mine if row.get("here")),
                         "imported": sum(1 for row in mine if not row.get("here"))},
            "laws": {law: dict({key: laws[law][key] for key in LAW_KEPT if key in laws[law]},
                               role=(CENTRE if law == centre else
                                     CENTRAL if central and str(central.get("law")) == law else MEMBER))
                     for law in ours},
            **({"region": region} if region is not None else {}),
            **({"lucky": hits} if hits else {})})
    orphaned = [{"region": region} for region in regions_left]
    counts = {"zones": len(zones), **{status.replace(" ", "_"): sum(1 for z in zones if z["status"] == status)
                                     for status in STATUSES},
              "laws": len(laws), "readings": len(rows), "here": sum(1 for row in rows if row.get("here")),
              "imported": sum(1 for row in rows if not row.get("here")),
              "verified_zones": sum(1 for z in zones if z["verified"]["here"]),
              "regions_alone": len(orphaned)}
    return {"contract": CONTRACT, "zones": zones, "regions_alone": [entry["region"] for entry in orphaned],
            "readings": rows, "zone_of_law": zone_of_law, "counts": counts,
            "check": check_of(state), **({"under_seeds": under} if under else {}), **({"cut_short": cut} if cut else {})}


def _study_of(dex: dict, state: dict | None) -> str | None:
    study = str((state or {}).get("study") or (dex.get("made_by") or {}).get("study") or "")
    return study if study.isdigit() else None


def seeds_at_least(dex: dict, state: dict | None) -> int:
    from graph_scale_dynamics.operations import study_design
    study = _study_of(dex, state)
    return study_design.dex_seeds_at_least(study) if study else 0


def floor_from(dex: dict, state: dict | None) -> int:
    from graph_scale_dynamics.operations import study_design
    study = _study_of(dex, state)
    return study_design.dex_floor_from(study) if study else 0


ENDS_BY_ITS_RULE = ("budget", "frozen")


def _runs_of(row: dict):
    for run in [row] + list(row.get("again") or []):
        yield str(row.get("law")), int(row["n"]), run.get("source"), run.get("campaign_id"), run.get("folder")


def cut_short(chains: list[dict] | None, start: int) -> tuple[set[tuple], dict[tuple, float]]:
    ran = [(row, float(row["moves"]) / int(row["n"])) for row in chains or []
           if row.get("ran", True) and row.get("moves") and int(row.get("n") or 0) >= int(start)
           and not row.get("ended_at_cap") and row.get("termination") != "mean_degree_cap"]
    needed: dict[tuple, dict[int, float]] = {}
    longest: dict[tuple, float] = {}
    for row, moves in ran:
        if row.get("certified") and str(row.get("seed_ended")) not in ENDS_BY_ITS_RULE:
            sizes = needed.setdefault((str(row.get("law")), str(row.get("chain"))), {})
            sizes[int(row["n"])] = min(sizes.get(int(row["n"]), moves), moves)
        for run in _runs_of(row):
            longest[run] = max(longest.get(run, 0.0), moves)
    short: set[tuple] = set()
    for row, moves in ran:
        below = max((found for size, found in (needed.get((str(row.get("law")), str(row.get("chain")))) or {}).items()
                     if size < int(row["n"])), default=0.0)
        if str(row.get("seed_ended")) not in ENDS_BY_ITS_RULE and moves < below * (1 - 1e-9):
            short.update(_runs_of(row))
    return short, longest


def on_the_floor(rows: list[dict], chains: list[dict] | None, start: int) -> tuple[list[dict], dict | None]:
    if not start:
        return rows, None
    short, longest = cut_short(chains, start)
    key = lambda row: (str(row.get("law")), int(row.get("n") or 0), row.get("source"), row.get("campaign_id"), row.get("folder"))
    here: dict[tuple, float] = {}
    for row in rows:
        if row.get("here") and row.get("per_start"):
            here[key(row)[:2]] = max(here.get(key(row)[:2], 0.0), longest.get(key(row), 0.0))
    kept, left, marked = [], 0, 0
    for row in rows:
        if row.get("here") or key(row) not in short:
            kept.append(row)
        elif here.get(key(row)[:2], 0.0) >= longest[key(row)] * (1 - 1e-9):
            left += 1
        else:
            marked += 1
            kept.append(dict(row, cut_short=True))
    return kept, {"from_n": int(start), "replaced": left, "marked": marked, "words": CUT_SHORT_WORDS}


CUT_SHORT_WORDS = ("a reading read in whose run was shorter, in moves a node, than the shortest run certified for the same start "
                   "at a smaller size (dex_readings.floor_from): where this folder read the law at that size itself on a run at least as long, its "
                   "own reading stands and the one read in stays in the dex it came from; where it did not, the reading is kept "
                   "and marked cut_short. No chain is left out and nothing measured is rewritten")


def seeds_of_row(row: dict) -> int:
    return int(row.get("seeds") or len(row.get("seed_list") or ()))


def at_least_seeds(rows: list[dict], least: int) -> tuple[list[dict], dict | None]:
    if not least:
        return rows, None
    kept = [row for row in rows if seeds_of_row(row) >= least]
    left = [row for row in rows if seeds_of_row(row) < least]
    by_source: dict[str, int] = {}
    by_seeds: dict[str, int] = {}
    for row in left:
        source = str(row.get("source") or row.get("folder") or "")
        by_source[source] = by_source.get(source, 0) + 1
        by_seeds[str(seeds_of_row(row))] = by_seeds.get(str(seeds_of_row(row)), 0) + 1
    return kept, {"seeds_at_least": least, "readings": len(left), "here": sum(1 for row in left if row.get("here")),
                  "imported": sum(1 for row in left if not row.get("here")), "by_source": by_source,
                  "by_seeds": dict(sorted(by_seeds.items())), "words": UNDER_SEEDS_WORDS}


UNDER_SEEDS_WORDS = ("a reading on fewer seeds than the study's design asks of its dex (dex_readings.seeds_at_least) "
                     "is not written into it: its chains stay in the dex's chain runs, and the reading stays in the "
                     "dex or bundle it came from, nothing measured rewritten")


def check_of(state: dict | None) -> dict:
    found = reads(state)
    one = {read.get("mode") for read in found}
    last = found[-1] if found else {}
    out = {key: last.get(key) for key in ("why", "host", "bundle", "since_utc") if last.get(key) is not None}
    if len(one) == 1 and last.get("mode"):
        out["mode"] = last["mode"]
    if held(state).get("asked_utc"):
        out["asked_utc"] = held(state)["asked_utc"]
    if len(found) > 1:
        out["reads"] = [{key: read.get(key) for key in ("bundle", "mode", "why", "host", "since_utc", "held")
                         if read.get(key) is not None} for read in found]
    return out


def part_of(document: dict) -> dict:
    laws: dict[str, dict] = {}
    regions: list[dict] = []
    lucky: list[dict] = []
    for zone in document.get("zones") or []:
        for law, entry in (zone.get("laws") or {}).items():
            laws[str(law)] = dict({key: value for key, value in entry.items() if key != "role"}, law=str(law))
        if zone.get("region"):
            regions.append(zone["region"])
        lucky += list(zone.get("lucky") or [])
    regions += list(document.get("regions_alone") or [])
    return {"laws": laws, "regions": regions, "lucky": lucky}


def rung_of(row: dict) -> dict:
    return {key: value for key, value in row.items() if key not in READING_ADDED}


TOP_CONTRACT, TOP_FLAG, TOP_ZONES = "gsd-register-top-3", "dex_register_top", 40


def _reach(sizes: dict, key: str) -> int | None:
    return max((int(n) for n, entry in (sizes or {}).items() if int((entry or {}).get(key) or 0)), default=None)


def whole_code(code) -> bool:
    from graph_scale_dynamics.operations import law_code as LC
    parsed = LC.parse(code) if code else None
    return parsed is not None and parsed["graph"] is not None


def hashed(code) -> bool:
    from graph_scale_dynamics.operations import law_code as LC
    return bool(code) and not whole_code(code) and LC.parse(code) is not None


def hashed_only(codes) -> bool:
    return all(hashed(code) for code in codes or [] if code)


def first_named(codes, otherwise=None):
    return next((code for code in codes or [] if code and not hashed(code)), next(iter(codes or []), otherwise))


def shown_name(law, label, codes, names_here: dict | None = None):
    if label and whole_code(label):
        return label
    given = (names_here or {}).get(str(law or ""))
    if given:
        return given
    return next((code for code in codes or [] if whole_code(code)), None) or label or next(iter(codes or []), None)


TOP_READ_TOO = ("gsd-register-top-2",)
MEMBER_LENGTH = 16


def run_again(state: dict | None) -> dict[str, dict]:
    from graph_scale_dynamics.operations import dex_check, focus
    check = (state or {}).get(dex_check.STATE) or {}
    if not focus.by_hand(state) or not check:
        return {}
    out = {str(law)[:MEMBER_LENGTH]: {"n": None, "to": None, "differ": 0} for record in dex_check.records(state)
           for law in [*(record.get("laws") or {}), *(record.get("laws_only") or {})]}
    for law, entry in (check.get(dex_check.SO_FAR) or {}).items():
        out[str(law)[:MEMBER_LENGTH]] = dict(entry)
    for law, entry in (check.get("laws") or {}).items():
        to = max((int(n) for n in entry.get("sizes") or []), default=None)
        out[str(law)[:MEMBER_LENGTH]] = {"n": to, "to": to, "differ": int(entry.get("differ") or 0), "ended": True}
    return out


def progress_among(members, again: dict[str, dict]) -> dict | None:
    ours = [again[law] for law in members if law in again]
    if not ours:
        return None
    deepest = max((int(one["n"]) for one in ours if one.get("n")), default=None)
    matched = max((int(one["to"]) for one in ours if one.get("to") and not one.get("differ")), default=None)
    return {"laws": len(ours), "n": deepest, "at": sum(1 for one in ours if deepest and int(one.get("n") or 0) == deepest),
            "ended": sum(1 for one in ours if one.get("ended")), "matched_to": matched,
            "differ": sum(1 for one in ours if one.get("differ"))}


def with_progress(found: dict | None, state: dict | None) -> dict | None:
    if not found:
        return found
    again = run_again(state)

    def members(rows) -> list[str]:
        return [law for row in rows for law in row.get("members") or []]

    for entry in found.get("classes") or []:
        entry["run_again"] = progress_among(members(entry.get("zones") or []), again)
    found["unclassed_run_again"] = progress_among(members(found.get("unclassed") or []), again)
    rows = (found.get("zones") or []) + (found.get("unclassed") or [])
    for row in rows + [row for entry in found.get("classes") or [] for row in entry.get("zones") or []]:
        row.pop("members", None)
    return found


def top(document: dict, state: dict | None = None, home: str | None = None, limit: int = TOP_ZONES) -> dict:
    from graph_scale_dynamics.operations import law_place
    noted = held(state).get("verified") or {}
    names_here = (state or {}).get("names") or {}
    rows = []
    for zone in document.get("zones") or []:
        laws = zone.get("laws") or {}
        central = zone.get("central") or {}
        shown = next((law for law in (central.get("law"), zone.get("centre")) if law and law in laws), None) \
            or next(iter(laws), None)
        entry = laws.get(shown) or {}
        verified = zone.get("verified") or {}
        edges = zone.get("edges") or {}
        deep = max(edges, key=int) if edges else None
        rows.append({
            "zone": zone.get("zone"), "key": zone.get("key"), "status": zone.get("status"),
            "class": (zone.get("class") or {}).get("name"), "found": (zone.get("found") or {}).get("class"),
            "dynamics": zone.get("dynamics"), "terms": law_place.terms_of(entry.get("spec")),
            "law": shown, "label": shown_name(shown, central.get("label") if shown == central.get("law") else None,
                                              entry.get("codes"), names_here),
            "codes": list(entry.get("codes") or []),
            "central": bool(central.get("law")) and shown == central.get("law"), "laws": len(laws),
            "members": sorted(str(law)[:MEMBER_LENGTH] for law in laws),
            "deepest": zone.get("deepest"), "recorded_to": _reach(zone.get("sizes"), "imported"),
            "here_to": _reach(zone.get("sizes"), "here"), "readings": zone.get("readings"),
            "recorded_by": ((zone.get("reached") or {}).get("imported") or {}).get("law"),
            "here_by": ((zone.get("reached") or {}).get("here") or {}).get("law"),
            "verified": {"here": bool(verified.get("here")), "how": verified.get("how")},
            "otherwise": [{"law": law, "code": shown_name(law, None, (laws.get(law) or {}).get("codes"), names_here),
                           "where": list((noted[law].get("where") or [])[:4])}
                          for law in laws if (noted.get(law) or {}).get("how") == OTHERWISE][:3],
            "box": {param: {"from": side.get("from"), "down": side.get("down"), "up": side.get("up")}
                    for param, side in (zone.get("box") or {}).items()},
            "edges": ({"n": int(deep), "read": (edges[deep] or {}).get("read"), "held": (edges[deep] or {}).get("held"),
                       "found": (edges[deep] or {}).get("found")} if deep else None)})
    rows.sort(key=lambda row: (-(int(row["deepest"] or 0)), -(int(row["here_to"] or 0)), int(row["zone"] or 0)))
    classes, unclassed = by_class(rows, ((document.get("classes") or {}).get("found") or {}).get("classes") or [])
    science = document.get("science") or {}
    return {"contract": TOP_CONTRACT, "made_utc": document.get("made_utc"), "home": None if home is None else str(home),
            "science": {"sha256": science.get("sha256"), "analysis": science.get("analysis_version"),
                        "calibration_table": science.get("calibration_table_sha256")},
            "counts": {key: (document.get("counts") or {}).get(key) for key in (
                "zones", "mapped", "not_mapped", "parked", "one_reading", "laws", "readings", "here", "imported",
                "verified_zones")},
            "check": document.get("check"), "of": len(rows), "zones": rows[:int(limit)],
            "classes": classes, "unclassed": unclassed}


def named_now(found: dict | None, state: dict | None) -> dict | None:
    if not found:
        return found
    names = (state or {}).get("names") or {}

    def named(row: dict | None) -> None:
        if row and row.get("law"):
            row["label"] = shown_name(row["law"], row.get("label"), row.get("codes"), names)

    for row in (found.get("zones") or []) + (found.get("unclassed") or []):
        named(row)
    for entry in found.get("classes") or []:
        for row in entry.get("zones") or []:
            named(row)
        named(entry.get("central"))
    return found


def _reach_of(rows: list[dict], key: str) -> int | None:
    return max((int(row[key]) for row in rows if row.get(key)), default=None)


def central_of(rows: list[dict]) -> dict | None:
    central = [row for row in rows if row.get("central") and row.get("law")]
    if not central:
        return None
    best = max(central, key=lambda row: (bool((row.get("verified") or {}).get("here")), int(row.get("here_to") or 0),
                                         int(row.get("deepest") or 0), -int(row.get("zone") or 0)))
    return {key: best.get(key) for key in ("zone", "law", "label", "codes", "recorded_to", "here_to", "recorded_by",
                                           "here_by", "verified")}


def by_class(rows: list[dict], found: list[dict]) -> tuple[list[dict], list[dict]]:
    said = {str(entry.get("name")): entry for entry in found}
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        if row.get("found"):
            grouped.setdefault(str(row["found"]), []).append(row)
    classes = []
    for name, mine in grouped.items():
        entry = said.get(name) or {}
        classes.append({"name": name, "said": entry.get("said"), "reaches": entry.get("reaches") or [],
                        "zones": mine, "laws": sum(int(row.get("laws") or 0) for row in mine),
                        "scheme": sorted({str(row["class"]) for row in mine if row.get("class")}),
                        "parked": all(row.get("status") == PARKED for row in mine),
                        "deepest": _reach_of(mine, "deepest"), "recorded_to": _reach_of(mine, "recorded_to"),
                        "here_to": _reach_of(mine, "here_to"),
                        "verified": sum(1 for row in mine if (row.get("verified") or {}).get("here")),
                        "mapped": sum(1 for row in mine if row.get("status") == MAPPED),
                        "central": central_of(mine)})
    classes.sort(key=lambda entry: (entry["parked"], -int(entry["deepest"] or 0), -int(entry["here_to"] or 0),
                                    -entry["laws"], entry["name"]))
    return classes, [row for row in rows if not row.get("found")]


def note_top(repo, document: dict, state: dict | None, home: str | None) -> dict:
    import json
    found = top(document, state, home)
    repo.set_flag(TOP_FLAG, json.dumps(found, sort_keys=True, separators=(",", ":"), default=str))
    return found


def top_of(repo) -> dict | None:
    import json
    try:
        found = json.loads(repo.get_flag(TOP_FLAG, "") or "null")
    except (TypeError, ValueError):
        return None
    return found if isinstance(found, dict) and found.get("contract") in (TOP_CONTRACT, *TOP_READ_TOO) else None


def top_written_before(repo) -> bool:
    return (top_of(repo) or {}).get("contract") in TOP_READ_TOO


def progress_of(state: dict | None, bundle: str) -> dict:
    from graph_scale_dynamics.operations import dex_check, study_seed
    record = next((r for r in study_seed.records(state) if str(r.get("bundle")) == str(bundle)), None) or {}
    laws = {str(law) for law in [*(record.get("laws") or {}), *(record.get("laws_only") or {})]}
    judged = (((state or {}).get(dex_check.STATE) or {}).get("laws") or {})
    verdicts: dict[str, int] = {}
    stamps = []
    for law in laws:
        verdict = (judged.get(law) or {}).get("verdict")
        if verdict:
            verdicts[str(verdict)] = verdicts.get(str(verdict), 0) + 1
            stamps.append(str((judged.get(law) or {}).get("at") or ""))
    done = sum(verdicts.values())
    ended = max(stamps) if laws and done >= len(laws) and any(stamps) else None
    return {"laws": len(laws), "judged": done, "verdicts": verdicts, "ended_utc": ended}


def reading(state: dict | None) -> dict | None:
    kept = held(state)
    found = [read for read in reads(state) if read.get("mode") in MODES]
    if not found:
        return None
    verified = kept.get("verified") or {}
    shown = [{"bundle": read.get("bundle"), "mode": read["mode"], "words": MODE_WORDS[read["mode"]],
              "why": read.get("why"), "host": read.get("host"), "since_utc": read.get("since_utc"),
              "held": int(read.get("held") or 0), "one_seed": len(read.get("one_seed") or []),
              "progress": progress_of(state, str(read.get("bundle")))} for read in found]
    one = {read["mode"] for read in found}
    last = shown[-1]
    return {"contract": CONTRACT, "reads": shown, "mode": last["mode"] if len(one) == 1 else None,
            "modes": sorted(one), "words": last["words"] if len(one) == 1 else None,
            "why": "; ".join(f"{read['bundle']}: {read['why']}" for read in shown) if len(shown) > 1 else last["why"],
            "host": last["host"], "bundle": last["bundle"], "since_utc": last["since_utc"],
            "held": len(kept.get("held_laws") or []), "one_seed": len(kept.get("one_seed") or []),
            "asked_utc": kept.get("asked_utc"),
            "verifying": len(kept.get("verifying") or {}),
            "verified": {how: sum(1 for entry in verified.values() if entry.get("how") == how)
                         for how in (TO_THE_BIT, WITHIN_TOLERANCE, OTHERWISE, INSUFFICIENT)},
            "otherwise": [{"law": law, "where": entry.get("where") or []}
                          for law, entry in sorted(verified.items()) if entry.get("how") in (OTHERWISE, INSUFFICIENT)][:20]}


__all__ = ["ALONE", "AS_RECORDED", "CARRIED_ZONE", "CONTRACT", "EVERY_LAW", "GROUPED", "HELD_STATE", "KEY", "MAPPED",
           "MODES", "MODE_WORDS", "DRAWN_WHY", "PRIOR", "READS", "READ_FIELDS", "RUNS_EVERY_LAW", "SAMPLED",
           "check_of", "latest", "modes", "progress_of", "read_of_law", "reads", "sampled", "runs_every_law", "by_class", "central_of", "key_of", "numbers_of", "sample_owed", "sample_why", "to_read_again", "NOTHING_BESIDE", "NOT_MAPPED", "ONE_A_ZONE", "ONE_READING", "OTHERWISE", "PARKED",
           "REGION", "STATUSES", "STATUS_WORDS", "TO_THE_BIT", "WITHIN_TOLERANCE", "begin", "carried_verdict",
           "central_laws", "with_their_central_laws",
           "bought_again", "edges_by_size", "has_reading", "held", "here_by", "hold", "host_here", "is_held", "mode_for",
           "note", "note_top", "of", "one_seed", "top", "top_of", "top_written_before", "TOP_READ_TOO", "TOP_CONTRACT", "TOP_FLAG",
           "one_of_each", "part_of", "plans", "ran_here", "reading", "reading_rows", "reads_as", "rung_of",
           "sizes_of", "named_now", "shown_name", "whole_code", "hashed", "hashed_only", "first_named", "same_reading",
           "shared", "progress_among", "run_again", "with_progress", "READING_APART", "CUT_SHORT_WORDS", "cut_short", "floor_from", "on_the_floor",
           "verdict_of", "verified_of", "verify_again", "verifying"]
