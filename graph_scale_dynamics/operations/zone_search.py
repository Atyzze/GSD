from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.observability import likeness as L

CONTRACT = "gsd-zone-search-3"
ZONE_CONTRACT = "gsd-zone-1"
EDGES = "E"
JUDGE_N = 4096
FIRST_STEP = 0.1
STEPS_OUT = 5
HALVINGS = 3
FARTHEST_DOWN = 0.95
AHEAD_RUNS = 3
KINETIC_STEP = 0.5
KINETIC = ("locality", "swap")
SPREAD_PEAK = 2.0
MEMBERS, STEPPING, CONFIRMING, DONE = "members", "edges", "confirming", "done"
ALIKE, OTHER = "alike", "other"


def reading(repo, campaign_id: str, law: str, n: int) -> dict | None:
    from graph_scale_dynamics.operations import focus
    found = focus.verdict(repo, str(campaign_id), str(law), int(n))
    if found is None:
        return None
    if str(found).startswith("stopped"):
        return {"kind": str(found), "curves": {}}
    return {"kind": str(found), "curves": L.curves(L.rows_of(repo, campaign_id, law), int(n))}


def judged(centre: dict | None, other: dict | None) -> tuple[str | None, str]:
    found = L.alike(centre, other)
    return (None if found["alike"] is None else ALIKE if found["alike"] else OTHER), found["why"]


def edges_campaign(repo, state: dict, *, tree=None) -> str:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import focus
    if state["campaigns"].get(EDGES):
        return str(state["campaigns"][EDGES])
    tree = Path(tree) if tree is not None else Path(PROJECT_ROOT)
    study = str(state["study"])
    anchor = next(iter(focus.own_campaigns(repo, study)))
    design, _index = focus._design_for(repo, study, anchor, tree)
    spec = focus.campaign_specs(repo, study, anchor, state["plan"], tree)[focus.NEIGHBOURS]
    spec = focus._laddered(deepcopy(spec), design, [], int(design["ladder"]["seeds"]))
    spec["study_design"] = dict(spec["study_design"], focus=dict(spec["study_design"]["focus"], part=EDGES))
    spec["name"] = f"study {study}: its zones' edges, each step read to N={JUDGE_N:,} (group N)"
    spec["description"] = spec["name"]
    made = control.create_campaign(repo, spec, search_seed=focus._seed(study, EDGES),
                                   reason=f"study {study}'s focus: the zone's search, its steps judged at {JUDGE_N:,}")
    state["campaigns"][EDGES] = str(made["campaign_id"])
    return str(made["campaign_id"])


def _key(at: float) -> str:
    return f"{float(at):.6g}"


def stepped(spec: dict, path: tuple, sign: int, at: float) -> dict | None:
    from graph_scale_dynamics.research import perturb as P
    was = P.value_of(spec, path)
    now = float(f"{was * (1.0 + sign * float(at)):.12g}")
    if path[-1] in P.SHARES and not 0.0 < now < 1.0:
        return None
    child = deepcopy(spec)
    P._set(child, path, now)
    return child


def begin(repo, state: dict, current: dict, spec: dict) -> dict:
    from graph_scale_dynamics.operations import focus
    from graph_scale_dynamics.research import neighbourhood as N
    zone = (state.get("zone_chosen") or {}).get("chosen") or {}
    near = set(zone.get("near_laws") or [])
    members = {}
    for law in zone.get("members") or []:
        if law == current["law"]:
            continue
        other = focus._spec_of(repo, current["of"], law)
        found = N.distance(spec, other) if other else None
        members[law] = {"campaign": current["of"], "distance": None if found is None else round(float(found), 6),
                        "near": law in near, "verdict": None, "why": None}
    lines = lines_for(spec)
    search = {"contract": CONTRACT, "judge_n": JUDGE_N, "confirm_n": int(state["plan"]["neighbourhood"]["read_n"]),
              "radius": float(state["plan"]["neighbourhood"]["confirm_radius"]),
              "share": float(state["plan"]["neighbourhood"]["confirm_share"]), "stage": MEMBERS,
              "members": members, "lines": lines, "off": {}, "edges": {}, "central": None, "centre": None,
              "began_utc": utc_now()}
    current["search"] = search
    state["events"].append({"at": utc_now(), "law": current.get("label"), "search": "begun",
                            "members": len(members), "lines": len(lines)})
    return search


def equilibrium(spec: dict) -> bool:
    from graph_scale_dynamics.dsl import dsl
    return dsl.dynamics_regime(spec) == "equilibrium"


def lines_for(spec: dict) -> dict:
    from graph_scale_dynamics.research import perturb as P
    at_rest = equilibrium(spec)
    lines = {}
    for path in P.parameters(spec):
        for sign in (1, -1):
            lines[f"{P.label(path)} {'+' if sign > 0 else '-'}"] = {
                "param": P.label(path), "path": list(path), "sign": sign, "from": P.value_of(spec, path),
                "steps": {}, "lo": 0.0, "hi": None, "halvings": 0, "done": False, "why": None,
                **({"kinetic": True} if at_rest and path[-1] in KINETIC else {})}
    return lines


def next_at(line: dict) -> float | None:
    if line.get("done"):
        return None
    if line.get("kinetic"):
        return KINETIC_STEP
    if line.get("hi") is None:
        taken = [float(s["at"]) for s in line["steps"].values() if s.get("verdict") is not None]
        at = FIRST_STEP if not taken else max(taken) * 2.0
        if line["sign"] < 0:
            at = min(at, FARTHEST_DOWN)
        return round(at, 6)
    return round((float(line["lo"]) + float(line["hi"])) / 2.0, 6)


def _judged_steps(line: dict) -> int:
    return sum(1 for step in line["steps"].values() if step.get("verdict") is not None)


def _take(line: dict, at: float, verdict: str) -> None:
    if line.get("kinetic"):
        if verdict == ALIKE:
            line.update(lo=at, done=True, why=f"alike at {at:g} of its value: at rest, how the chain moves does not "
                                                 f"change what it reaches")
        else:
            line.update(hi=at, done=True, why=f"other at {at:g} of its value: what it reaches depends on how the "
                                               f"chain moves, so it is not at rest at the sizes read")
        return
    if line.get("hi") is None:
        if verdict == ALIKE:
            line["lo"] = at
            last = _judged_steps(line) >= STEPS_OUT or (line["sign"] < 0 and at >= FARTHEST_DOWN)
            if last:
                line.update(done=True, why=f"alike to {at:g} of its value, the farthest step: no edge this side")
        else:
            line["hi"] = at
        return
    if verdict == ALIKE:
        line["lo"] = at
    else:
        line["hi"] = at
    line["halvings"] = int(line["halvings"]) + 1
    if line["halvings"] >= HALVINGS:
        line.update(done=True, why=f"its edge between {line['lo']:g} and {line['hi']:g} of its value")


def ahead(line: dict) -> list[float]:
    if line.get("done"):
        return []
    at = next_at(line)
    held = line["steps"].get(_key(at))
    if held is None or held.get("verdict") is not None:
        return []
    out = []
    for verdict in (ALIKE, OTHER):
        trial = deepcopy(line)
        trial["steps"][_key(at)]["verdict"] = verdict
        _take(trial, at, verdict)
        following = next_at(trial)
        if following is not None and _key(following) not in line["steps"] and following not in out:
            out.append(following)
    return out


def _put(repo, state: dict, current: dict, line: dict, at: float, campaign: str, **extra) -> str | None:
    from graph_scale_dynamics.operations import focus
    spec = focus._spec_of(repo, current["of"], current["law"])
    child = stepped(spec, tuple(line["path"]), int(line["sign"]), at)
    problem = "a share cannot leave 0 to 1" if child is None else step_problem(state, spec, child)
    if problem is not None:
        return problem
    line["steps"][_key(at)] = {"at": at, "law": focus._insert(repo, campaign, child), "verdict": None, "why": None,
                               **extra}
    return None


def step_problem(state: dict, centre: dict, child: dict) -> str | None:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.services.proposer.blind import SAMPLER_631, validity_problem
    budget = max(int(state["complexity_budget"]), int(dsl.complexity(centre)))
    allowed = state.get("whitelist")
    if allowed:
        allowed = sorted(set(allowed) | {str(term["op"]) for term in centre.get("terms") or []})
    problems = dsl.validate(child, complexity_budget=budget, operator_whitelist=allowed)
    if problems:
        return str(problems[0])
    sampler = SAMPLER_631 if validity_problem(centre, complexity_budget=budget, sampler=SAMPLER_631) is None else None
    return validity_problem(child, complexity_budget=budget, sampler=sampler)


def _step_line(repo, state: dict, current: dict, line: dict, centre: dict, campaign: str) -> int:
    while not line.get("done"):
        at = next_at(line)
        held = line["steps"].get(_key(at))
        if held is None:
            problem = _put(repo, state, current, line, at, campaign)
            if problem is not None:
                line.update(done=True, why=f"no law at {at:g}: {problem}")
                return 0
            return 1
        if held.get("verdict") is None:
            found = reading(repo, campaign, held["law"], JUDGE_N)
            verdict, why = judged(centre, found)
            if verdict is None:
                return 0
            held.update(verdict=verdict, why=why, spread=L.spread(centre, found))
        _take(line, at, held["verdict"])
    _peak(line)
    return 0


def _peak(line: dict) -> None:
    if not line.get("done") or line.get("hi") is None or line.get("kinetic") or line.get("peak") is not None:
        return
    steps = {_key(s["at"]): s for s in line["steps"].values() if s.get("verdict") is not None}
    near = [steps.get(_key(line["hi"])), steps.get(_key(line["lo"]))]
    spreads = [float(s["spread"]) for s in near if s and s.get("spread") is not None]
    line["peak"] = max(spreads) if spreads else 0.0
    if spreads and max(spreads) >= SPREAD_PEAK:
        line["why"] = f"{line['why']}; its seeds {max(spreads):.1f} times as spread as the centre's there"


def free_runs(repo) -> int:
    from graph_scale_dynamics.operations import modes, push_ladder
    mode = modes.here(repo) or {}
    if not modes.zone_beside(mode):
        return 0
    camps = [str(c) for c in mode.get("campaigns") or []]
    if not camps:
        return 0
    busy = repo.conn.execute(
        "SELECT COUNT(*) AS c FROM jobs WHERE kind='simulate' AND status IN ('queued','leased') "
        f"AND campaign_id IN ({','.join('?' for _ in camps)})", tuple(camps)).fetchone()
    return max(0, int(push_ladder.workers(repo)) - int(busy["c"] or 0))


def _look_ahead(repo, state: dict, current: dict, search: dict, campaign: str) -> int:
    room = free_runs(repo) // AHEAD_RUNS
    lines = sorted((line for line in search["lines"].values() if not line.get("done")),
                   key=lambda line: (_judged_steps(line), str(line["param"]), -int(line["sign"])))
    added = 0
    for line in lines:
        for at in ahead(line):
            if added >= room:
                return added
            if _put(repo, state, current, line, at, campaign, ahead=True) is None:
                added += 1
    return added


def _members(repo, search: dict, centre: dict) -> None:
    for law, member in search["members"].items():
        if member.get("verdict") is not None:
            continue
        verdict, why = judged(centre, reading(repo, member["campaign"], law, JUDGE_N))
        if verdict is not None:
            member.update(verdict=verdict, why=why)


def _off(repo, state: dict, current: dict, search: dict, centre: dict, campaign: str) -> int:
    from graph_scale_dynamics.operations import focus
    added = 0
    if not search["off"]:
        found, refused = focus.knockouts(state, focus._spec_of(repo, current["of"], current["law"]))
        for point in found:
            search["off"][point["term"]] = {"law": focus._insert(repo, campaign, point["spec"]), "verdict": None,
                                            "why": None}
            added += 1
        for point in refused:
            search["off"][point["term"]] = {"law": None, "verdict": "refused", "why": point["why"]}
    for entry in search["off"].values():
        if entry.get("verdict") is None and entry.get("law"):
            verdict, why = judged(centre, reading(repo, campaign, entry["law"], JUDGE_N))
            if verdict is not None:
                entry.update(verdict=verdict, why=why)
    return added


def _confirm(repo, state: dict, current: dict, search: dict) -> int:
    from graph_scale_dynamics.operations import focus
    added = 0
    zone_campaign = str(state["campaigns"][focus.NEIGHBOURS])
    spec = focus._spec_of(repo, current["of"], current["law"])
    if search.get("centre_at_confirm_in") != zone_campaign:
        focus._insert(repo, zone_campaign, spec)
        search["centre_at_confirm_in"] = zone_campaign
        added += 1
    for key, line in search["lines"].items():
        if line.get("hi") is None or key in search["edges"] or line.get("kinetic"):
            continue
        sides = {}
        for side in ("lo", "hi"):
            child = stepped(spec, tuple(line["path"]), int(line["sign"]), float(line[side])) if line[side] else spec
            sides[side] = focus._insert(repo, zone_campaign, child) if child is not None else None
            added += 1
        search["edges"][key] = {"param": line["param"], "sign": line["sign"], "lo": line["lo"], "hi": line["hi"],
                                "lo_law": sides["lo"], "hi_law": sides["hi"], "held": None, "why": None}
    n = int(search["confirm_n"])
    centre = reading(repo, zone_campaign, current["law"], n)
    if centre is None:
        return added
    search["centre_at_confirm"] = {"kind": centre["kind"], "curves": sorted(L.locked(centre["curves"])),
                                   "read_in": zone_campaign}
    for edge in search["edges"].values():
        if edge.get("held") is not None:
            continue
        inside = judged(centre, reading(repo, zone_campaign, edge["lo_law"], n)) if edge["lo_law"] else (None, "")
        outside = judged(centre, reading(repo, zone_campaign, edge["hi_law"], n)) if edge["hi_law"] else (None, "")
        if inside[0] is None or outside[0] is None:
            continue
        edge["held"] = inside[0] == ALIKE and outside[0] == OTHER
        edge["why"] = f"inside: {inside[1]}; outside: {outside[1]}"
    return added


def central_spec(spec: dict, lines: dict) -> dict:
    from graph_scale_dynamics.research import perturb as P
    child = deepcopy(spec)
    for path in P.parameters(spec):
        label = P.label(path)
        up = lines.get(f"{label} +") or {}
        down = lines.get(f"{label} -") or {}
        if up.get("kinetic") or down.get("kinetic"):
            continue
        was = P.value_of(spec, path)
        high = was * (1.0 + float(up.get("lo") or 0.0))
        low = was * (1.0 - float(down.get("lo") or 0.0))
        P._set(child, path, float(f"{(high + low) / 2.0:.12g}"))
    return child


def _central(repo, state: dict, current: dict, search: dict) -> None:
    from graph_scale_dynamics.operations import focus
    spec = focus._spec_of(repo, current["of"], current["law"])
    child = central_spec(spec, search["lines"])
    zone_campaign = str(state["campaigns"][focus.NEIGHBOURS])
    law = current["law"] if child == spec else focus._insert(repo, zone_campaign, child)
    of = current["of"] if law == current["law"] else zone_campaign
    name = focus.label(repo, of, law)
    search["central"] = {"law": law, "of": of, "label": name, "at": utc_now()}
    from graph_scale_dynamics.operations import push
    push.add(state, law, of, name, by=f"zone {current.get('label')}")
    state["contenders"][law]["central"] = True


def again(state: dict, current: dict, search: dict, spec: dict | None = None) -> None:
    for line in search["lines"].values():
        for step in line["steps"].values():
            if step.get("verdict") is not None:
                step["was"] = step["verdict"]
            step.update(verdict=None, why=None)
        line.update(lo=0.0, hi=None, halvings=0, done=False, why=None)
    if spec:
        fresh = lines_for(spec)
        for key, line in fresh.items():
            if key in search["lines"]:
                line["steps"] = search["lines"][key]["steps"]
        aside = {key: line for key, line in search["lines"].items() if key not in fresh}
        if aside:
            search["set_aside"] = dict(search.get("set_aside") or {}, **aside)
        search["lines"] = fresh
    for entry in search["off"].values():
        if entry.get("law"):
            entry.update(verdict=None, why=None)
    for member in search["members"].values():
        member.update(verdict=None, why=None)
    was = search.get("contract")
    search.update(contract=CONTRACT, stage=MEMBERS, edges={}, central=None, judged_again_utc=utc_now())
    for key in ("centre", "centre_at_confirm", "centre_at_confirm_in", "centre_in", "stands", "benchmark"):
        search.pop(key, None)
    state["events"].append({"at": utc_now(), "law": current.get("label"), "search": "judged again",
                            "why": f"its steps were judged under {was}; each is judged again from its runs, the "
                                   f"centre read as its steps are, a gap its seeds cannot tell apart or that closes "
                                   f"by the largest size no gap; at rest how the chain moves checked once, not "
                                   f"stepped"})


def _centre_with_steps(repo, current: dict, search: dict, campaign: str) -> int:
    from graph_scale_dynamics.operations import focus
    if search.get("centre_in") == campaign:
        return 0
    focus._insert(repo, campaign, focus._spec_of(repo, current["of"], current["law"]))
    search["centre_in"] = campaign
    return 1


def advance(repo, state: dict, current: dict) -> int:
    from graph_scale_dynamics.operations import focus
    search = current["search"]
    if search.get("contract") != CONTRACT:
        again(state, current, search, focus._spec_of(repo, current["of"], current["law"]))
    own = reading(repo, current["of"], current["law"], JUDGE_N)
    if own is None:
        return 0
    current["kind"], current["kind_from"] = own["kind"], focus.OWN_CAMPAIGN
    if (search.get("centre") or {}).get("read_in") is None:
        search["centre"] = {"kind": own["kind"], "curves": sorted(L.locked(own["curves"])), "read_in": None}
    _members(repo, search, own)
    near = [m for m in search["members"].values() if m["near"]]
    added = 0
    if search["stage"] == MEMBERS:
        if any(m.get("verdict") is None for m in near):
            return 0
        alike = sum(1 for m in near if m["verdict"] == ALIKE)
        search["stands"] = {"alike": alike, "of": len(near), "share": search["share"]}
        if near and alike / len(near) < search["share"]:
            focus._end(state, current, focus.UNCONFIRMED,
                       f"{alike} of its {len(near)} laws within {search['radius']:g} read alike at N={JUDGE_N:,}; "
                       f"{search['share']:.0%} must")
            return 0
        search["stage"] = STEPPING
        state["events"].append({"at": utc_now(), "law": current.get("label"), "search": "its laws stand",
                                "alike": alike, "of": len(near)})
    campaign = edges_campaign(repo, state)
    added += _centre_with_steps(repo, current, search, campaign)
    centre = reading(repo, campaign, current["law"], JUDGE_N)
    if centre is None:
        return added
    search["centre"] = {"kind": centre["kind"], "curves": sorted(L.locked(centre["curves"])), "read_in": campaign}
    if search["stage"] == STEPPING:
        added += _off(repo, state, current, search, centre, campaign)
        for line in search["lines"].values():
            added += _step_line(repo, state, current, line, centre, campaign)
        ahead_now = _look_ahead(repo, state, current, search, campaign)
        if ahead_now:
            search["ahead"] = int(search.get("ahead") or 0) + ahead_now
            added += ahead_now
        if all(line.get("done") for line in search["lines"].values()) and all(
                e.get("verdict") is not None for e in search["off"].values()):
            search["stage"] = CONFIRMING
            state["events"].append({"at": utc_now(), "law": current.get("label"), "search": "edges found",
                                    "edges": sum(1 for line in search["lines"].values() if line.get("hi") is not None)})
    if search["stage"] == CONFIRMING:
        added += _confirm(repo, state, current, search)
        if all(e.get("held") is not None for e in search["edges"].values()) and (
                search.get("centre_at_confirm") or not search["edges"]):
            _central(repo, state, current, search)
            search["benchmark"] = benchmark(repo, state, current)
            search["stage"] = DONE
            edges = list(search["edges"].values())
            focus._end(state, current, focus.MAPPED,
                       f"{sum(1 for m in search['members'].values() if m['verdict'] == ALIKE)} of its "
                       f"{len(search['members'])} laws alike; {len(edges)} edges found by stepping and halving, "
                       f"{sum(1 for e in edges if e['held'])} held at N={int(search['confirm_n']):,}; its central "
                       f"law {search['central']['label']} pushed")
    return added


def members_specs(repo, state: dict, current: dict) -> list[dict]:
    from graph_scale_dynamics.operations import focus
    search = current.get("search") or {}
    out = [focus._spec_of(repo, current["of"], current["law"])]
    out += [focus._spec_of(repo, m["campaign"], law) for law, m in (search.get("members") or {}).items()
            if m.get("verdict") == ALIKE]
    campaign = (state.get("campaigns") or {}).get(EDGES)
    for line in (search.get("lines") or {}).values():
        out += [focus._spec_of(repo, campaign, s["law"]) for s in line["steps"].values()
                if s.get("verdict") == ALIKE and campaign]
    return [spec for spec in out if spec]


def _cost(repo, pairs: list[tuple[str, str]]) -> dict:
    out = {"runs": 0, "core_hours": 0.0, "first": None, "last": None}
    for campaign, law in pairs:
        if not campaign or not law:
            continue
        row = repo.conn.execute(
            "SELECT COUNT(*) AS runs, SUM(COALESCE(a.user_cpu_seconds,0)+COALESCE(a.system_cpu_seconds,0)) AS cpu, "
            "MIN(a.started_utc) AS first, MAX(a.finished_utc) AS last FROM jobs j JOIN attempts a ON a.job_id=j.job_id "
            "WHERE j.campaign_id=? AND j.candidate_id=? AND j.kind='simulate' AND a.exit_code=0",
            (str(campaign), str(law))).fetchone()
        out["runs"] += int(row["runs"] or 0)
        out["core_hours"] += float(row["cpu"] or 0.0) / 3600.0
        for key, pick in (("first", min), ("last", max)):
            if row[key]:
                out[key] = row[key] if out[key] is None else pick(out[key], row[key])
    out["core_hours"] = round(out["core_hours"], 3)
    return out


def _hours(first, last) -> float | None:
    from graph_scale_dynamics.operations import zone_live
    a, b = zone_live.when(first), zone_live.when(last)
    return None if a is None or b is None else round((b - a).total_seconds() / 3600.0, 2)


def benchmark(repo, state: dict, current: dict) -> dict:
    from graph_scale_dynamics.operations import focus
    search = current["search"]
    edges_at = str((state.get("campaigns") or {}).get(EDGES) or "")
    zone_campaign = str(state["campaigns"][focus.NEIGHBOURS])
    rows, every = [], []
    for key, line in search["lines"].items():
        pairs = [(edges_at, s["law"]) for s in line["steps"].values()]
        edge = search["edges"].get(key) or {}
        pairs += [(zone_campaign, edge.get("lo_law")), (zone_campaign, edge.get("hi_law"))]
        found = _cost(repo, pairs)
        every += pairs
        rows.append({"line": key, "points": len(line["steps"]), "runs": found["runs"],
                     "core_hours": found["core_hours"], "hours": _hours(found["first"], found["last"]),
                     "edge": [line["lo"], line["hi"]] if line.get("hi") is not None else None,
                     "held": edge.get("held")})
    every += [(edges_at, e.get("law")) for e in search["off"].values()]
    total = _cost(repo, every)
    members = search["members"]
    seeds = int(state.get("seeds") or 3)
    rungs = sum(1 for n in (64, 256, 1024, 4096, 16384) if n <= int(search["confirm_n"]))
    ring = sum(int(count) for _radius, count in state["plan"]["neighbourhood"]["radii"])
    return {"lines": rows, "total": dict(total, hours=_hours(total["first"], total["last"])),
            "members": {"laws": len(members), "alike": sum(1 for m in members.values() if m["verdict"] == ALIKE)},
            "ring_method": {"neighbours": ring, "runs": ring * seeds * rungs,
                            "words": f"the ring method's rings alone are {ring} neighbours on {seeds} seeds at {rungs} "
                                     f"sizes to N={int(search['confirm_n']):,}: about {ring * seeds * rungs:,} runs, "
                                     f"before its outward rings and boundary lines"},
            "calls": {"edges": len(search["edges"]),
                      "held": sum(1 for e in search["edges"].values() if e.get("held"))}}


def stage_words(search: dict) -> str:
    lines = list((search.get("lines") or {}).values())
    edges = list((search.get("edges") or {}).values())
    stage = search.get("stage")
    if stage == MEMBERS:
        return f"its search checks its laws within {float(search.get('radius') or 0.1):g}"
    if stage == STEPPING and (search.get("centre") or {}).get("read_in") is None:
        return f"its search reads its centre where its steps are read, to N={int(search.get('judge_n') or JUDGE_N):,}"
    if stage == STEPPING:
        return (f"its search steps its lines, {sum(1 for line in lines if line.get('done'))} of {len(lines)} done, "
                f"each step read to N={int(search.get('judge_n') or JUDGE_N):,}")
    if stage == CONFIRMING:
        return (f"its search reads its {len(edges)} edges again at N={int(search.get('confirm_n') or 0):,}, "
                f"{sum(1 for e in edges if e.get('held') is not None)} read")
    return "its search is done"


def needs(state: dict, current: dict) -> list[dict]:
    search = current["search"]
    near = [m for m in search["members"].values() if m["near"]]
    judged_near = [m for m in near if m.get("verdict") is not None]
    alike = sum(1 for m in judged_near if m["verdict"] == ALIKE)
    lines = list(search["lines"].values())
    edges = list(search["edges"].values())
    return [
        {"what": "its kind", "done": search.get("centre") is not None,
         "said": (f"{search['centre']['kind']} at N={JUDGE_N:,}, {len(search['centre']['curves'])} curves locked in"
                  if search.get("centre") else f"not read at N={JUDGE_N:,} yet")},
        {"what": "its laws", "done": search["stage"] != MEMBERS,
         "said": f"{len(judged_near)} of its {len(near)} laws within {search['radius']:g} judged, {alike} alike; "
                 f"{search['share']:.0%} must be"},
        {"what": "its centre beside its steps", "done": (search.get("centre") or {}).get("read_in") is not None,
         "said": (f"read at N={JUDGE_N:,} where its steps are read, on their seeds and sizes"
                  if (search.get("centre") or {}).get("read_in") is not None
                  else "its runs where its steps are read, so each step is judged against the same reading")},
        {"what": "every edge", "done": all(line.get("done") for line in lines),
         "said": f"{sum(1 for line in lines if line.get('done'))} of {len(lines)} lines done, "
                 f"{sum(1 for line in lines if line.get('hi') is not None and not line.get('kinetic'))} edges found"
                 + (f"; how the chain moves changes what it reaches on "
                    f"{sum(1 for line in lines if line.get('kinetic') and line.get('hi') is not None)} of "
                    f"{sum(1 for line in lines if line.get('kinetic'))} checks"
                    if any(line.get("kinetic") for line in lines) else "")},
        {"what": f"its edges at {int(search['confirm_n']):,}", "done": search["stage"] == DONE,
         "said": f"{sum(1 for e in edges if e.get('held') is not None)} of {len(edges)} read, "
                 f"{sum(1 for e in edges if e.get('held'))} held"},
        {"what": "its central law", "done": search.get("central") is not None,
         "said": search["central"]["label"] if search.get("central") else "made once every edge is read"}]


def box(search: dict) -> dict:
    out: dict[str, dict] = {}
    for line in (search.get("lines") or {}).values():
        if line.get("kinetic"):
            continue
        entry = out.setdefault(line["param"], {"path": list(line["path"]), "from": line["from"], "down": 0.0, "up": 0.0})
        entry["up" if int(line["sign"]) > 0 else "down"] = float(line.get("lo") or 0.0)
    return out


def signature_of(spec: dict) -> list:
    from graph_scale_dynamics.research import neighbourhood as N
    return json.loads(json.dumps(N.signature(spec)))


def within(zone: dict, spec: dict | None) -> bool:
    from graph_scale_dynamics.research import perturb as P
    if not spec or zone.get("stage") != "mapped" or signature_of(spec) != zone.get("signature"):
        return False
    if zone.get("beta") is not None:
        return equilibrium(spec) and _within_at_rest(zone, spec)
    for edge in (zone.get("box") or {}).values():
        try:
            value, was = float(P.value_of(spec, tuple(edge["path"]))), float(edge["from"])
        except (KeyError, IndexError, TypeError, ValueError):
            return False
        change = (value - was) / was if was else (0.0 if value == 0.0 else float("inf"))
        if not _inside(edge, change):
            return False
    return True


def _inside(edge: dict, change: float) -> bool:
    return -float(edge["down"]) - 1e-9 <= change <= float(edge["up"]) + 1e-9


def _within_at_rest(zone: dict, spec: dict) -> bool:
    import math
    from graph_scale_dynamics.research import perturb as P
    beta = float(spec["dynamics"]["beta"]) / float(zone["beta"])
    logs = []
    for edge in (zone.get("box") or {}).values():
        path = tuple(edge["path"])
        if path == ("dynamics", "beta"):
            continue
        try:
            value, was = float(P.value_of(spec, path)), float(edge["from"])
        except (KeyError, IndexError, TypeError, ValueError):
            return False
        if path[0] == "terms" and path[-1] == "c0":
            ratio = value * beta / was if was else (1.0 if value == 0.0 else -1.0)
            if ratio <= 0:
                return False
            logs.append(math.log(ratio))
            change = ratio - 1.0
        else:
            change = (value - was) / was if was else (0.0 if value == 0.0 else float("inf"))
        if not _inside(edge, change):
            return False
    scale = (zone.get("box") or {}).get("beta")
    return scale is None or not logs or _inside(scale, math.exp(sum(logs) / len(logs)) - 1.0)


def zone_of(repo, current: dict) -> dict:
    from graph_scale_dynamics.operations import focus
    search = current["search"]
    edges = search.get("edges") or {}
    members = search.get("members") or {}
    spec = focus._spec_of(repo, current["of"], current["law"])
    kinetic = {line["param"] + (" up" if int(line["sign"]) > 0 else " down"): line.get("why")
               for line in (search.get("lines") or {}).values() if line.get("kinetic")}
    return {"contract": ZONE_CONTRACT, "centre": current["law"], "of": current["of"], "label": current.get("label"),
            "stage": current.get("stage"), "why": current.get("why"), "kind": (search.get("centre") or {}).get("kind"),
            "curves": (search.get("centre") or {}).get("curves"),
            "signature": signature_of(spec),
            **({"beta": float(spec["dynamics"]["beta"])} if spec and equilibrium(spec) else {}),
            **({"kinetic": kinetic, "at_rest": not any((line.get("hi") is not None) for line in
                                                       (search.get("lines") or {}).values() if line.get("kinetic"))}
               if kinetic else {}),
            "members": sorted(law for law, m in members.items() if m.get("verdict") == ALIKE),
            "near": sorted(law for law, m in members.items() if m.get("near")), "box": box(search),
            "edges": {key: {k: e.get(k) for k in ("param", "sign", "lo", "hi", "held", "lo_law", "hi_law")}
                      for key, e in edges.items()},
            "held_to": int(search["confirm_n"]) if edges and all(e.get("held") for e in edges.values()) else None,
            "central": search.get("central"), "cost": (search.get("benchmark") or {}).get("total"),
            "ended_utc": utc_now()}


def zones(state: dict | None) -> list[dict]:
    out = list((state or {}).get("zones") or [])
    seen = {(z.get("centre"), z.get("ended_utc")) for z in out}
    for region in (state or {}).get("regions") or []:
        for zone in region.get("zones") or []:
            if (zone.get("centre"), zone.get("ended_utc")) not in seen:
                out.append(zone)
                seen.add((zone.get("centre"), zone.get("ended_utc")))
    return out


def passed_over(found: list[dict], specs: dict[str, dict]) -> dict[str, str]:
    out: dict[str, str] = {}
    for zone in found:
        out[str(zone["centre"])] = f"the centre of {zone.get('region') or zone.get('label')}"
        if zone.get("stage") != "mapped":
            out.update({str(law): f"near {zone.get('label')}, not a zone at its radius" for law in zone.get("near") or []
                        if str(law) not in out})
    mapped = [zone for zone in found if zone.get("stage") == "mapped"]
    for law, spec in specs.items():
        if law in out:
            continue
        zone = next((z for z in mapped if within(z, spec)), None)
        if zone is not None:
            out[law] = f"inside {zone.get('region') or zone.get('label')}"
    return out


def ended(repo, state: dict, current: dict, region: dict | None) -> dict:
    from graph_scale_dynamics.operations import dex_check
    zone = zone_of(repo, current)
    if region is not None:
        zone["region"] = region["name"]
        region.setdefault("zones", []).append(zone)
    state.setdefault("zones", []).append(zone)
    state["events"].append({"at": utc_now(), "law": current.get("label"), "zone": zone["stage"],
                            "region": zone.get("region")})
    dex_check.next_zone(repo, state)
    return zone


def _edge_laws(state: dict, zone: dict) -> dict[str, tuple]:
    edges = zone.get("edges") or {}
    if edges and all(e.get("hi_law") for e in edges.values()):
        return {key: (e.get("lo_law"), e["hi_law"]) for key, e in edges.items()}
    done = next((d for d in reversed(state.get("done") or []) if d.get("law") == zone.get("centre")
                 and (d.get("search") or {}).get("edges")), None)
    found = ((done or {}).get("search") or {}).get("edges") or {}
    return {key: (e.get("lo_law"), e.get("hi_law")) for key, e in found.items() if e.get("hi_law")}


def _each_copy(state: dict, zone: dict):
    key = (zone.get("centre"), zone.get("ended_utc"))
    for held in list(state.get("zones") or []) + [z for r in state.get("regions") or [] for z in r.get("zones") or []]:
        if (held.get("centre"), held.get("ended_utc")) == key:
            yield held


def ended_again(repo, state: dict) -> int:
    from graph_scale_dynamics.operations import focus
    if not state.get("campaigns", {}).get(focus.NEIGHBOURS):
        return 0
    campaign = str(state["campaigns"][focus.NEIGHBOURS])
    n = int(state["plan"]["neighbourhood"]["read_n"])
    added = 0
    for zone in zones(state):
        if zone.get("stage") != "mapped" or (zone.get("judged_again") or {}).get("by") == L.CONTRACT:
            continue
        laws = _edge_laws(state, zone)
        spec = focus._spec_of(repo, zone.get("of"), zone.get("centre")) if zone.get("of") else {}
        if not laws or not spec:
            continue
        if zone.get("centre_in") != campaign:
            focus._insert(repo, campaign, spec)
            for held in _each_copy(state, zone):
                held["centre_in"] = campaign
            added += 1
        centre = reading(repo, campaign, zone["centre"], n)
        if centre is None:
            continue
        out = {}
        for key, (inside_law, outside_law) in laws.items():
            inside = judged(centre, reading(repo, campaign, inside_law, n)) if inside_law else (ALIKE, "the centre")
            outside = judged(centre, reading(repo, campaign, outside_law, n))
            if inside[0] is None or outside[0] is None:
                break
            out[key] = {"held": inside[0] == ALIKE and outside[0] == OTHER,
                        "why": f"inside: {inside[1]}; outside: {outside[1]}"}
        else:
            verdict = {"by": L.CONTRACT, "at": utc_now(), "n": n, "edges": out,
                       "held": sum(1 for e in out.values() if e["held"]), "of": len(out)}
            for held in _each_copy(state, zone):
                held["judged_again"] = verdict
            state["events"].append({"at": utc_now(), "law": zone.get("label"), "zone": "edges judged again",
                                    "held": verdict["held"], "of": verdict["of"], "by": L.CONTRACT})
    return added


def summary(current: dict) -> dict | None:
    search = current.get("search")
    if not search:
        return None
    kept = ("contract", "stage", "judge_n", "confirm_n", "radius", "stands", "central", "centre", "centre_at_confirm",
            "edges", "benchmark", "off", "ahead", "judged_again_utc", "set_aside")
    return {**{key: search.get(key) for key in kept},
            "members": {law: {"near": m["near"], "verdict": m["verdict"]} for law, m in search["members"].items()},
            "lines": {k: {"param": v["param"], "sign": v["sign"], "lo": v["lo"], "hi": v["hi"], "done": v["done"],
                          "why": v.get("why"), "points": len(v["steps"]),
                          **({"kinetic": True} if v.get("kinetic") else {}),
                          **({"peak": v["peak"]} if v.get("peak") is not None else {}),
                          "steps": {at: {"at": x["at"], "verdict": x.get("verdict"), "why": x.get("why"),
                                         "ahead": bool(x.get("ahead")), **({"was": x["was"]} if x.get("was") else {}),
                                         **({"spread": x["spread"]} if x.get("spread") is not None else {})}
                                    for at, x in v["steps"].items()}}
                      for k, v in search["lines"].items()}}


__all__ = ["AHEAD_RUNS", "ALIKE", "CONTRACT", "EDGES", "JUDGE_N", "OTHER", "ZONE_CONTRACT", "advance", "again", "ahead", "begin",
           "benchmark", "box", "central_spec", "edges_campaign", "ended", "ended_again", "equilibrium", "free_runs", "judged", "lines_for", "members_specs", "needs",
           "next_at", "passed_over", "reading", "signature_of", "stage_words", "step_problem", "stepped", "summary", "within", "zone_of",
           "zones"]
