from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.observability import likeness as L
from graph_scale_dynamics.domain.names import SHARES as KINETIC

CONTRACT = "gsd-zone-search-9"
ZONE_CONTRACT = "gsd-zone-1"
EDGES = "E"
VERIFY = "V"
JUDGE_N = 4096
FIRST_STEP = 0.1
STEPS_OUT = 5
HALVINGS = 3
FARTHEST_DOWN = 0.95
AHEAD_RUNS = 3
AHEAD_DEPTH = 3
CONFIRM_TO = 65536
SURPRISE_TO = 262144
OUTWARD, INWARD = "outward", "inward"
SIDE_BY_SIDE = 2
ASIDE = "aside"
KINETIC_STEP = 0.5
KINETIC_PARAMETERS = ("beta", "locality", "swap")
SPREAD_PEAK = 2.0
KNOCKOUTS, MEMBERS, STEPPING, CONFIRMING, DONE = "knockouts", "members", "edges", "confirming", "done"
ALIKE, OTHER = "alike", "other"


OWNED = (EDGES, VERIFY)


def owned(spec: dict | None) -> bool:
    return (((spec or {}).get("study_design") or {}).get("focus") or {}).get("part") in OWNED


def sizes_to(repo, campaign_id: str, n: int) -> list[int]:
    spec = (repo.campaign(str(campaign_id)) or {}).get("spec") or {}
    return [int(size) for size in spec.get("ladder") or [] if int(size) <= int(n)]


def seeds_of(repo, campaign_id: str) -> int:
    from graph_scale_dynamics.operations import dex_check
    return int(dex_check.level_of((repo.campaign(str(campaign_id)) or {}).get("spec"))[2])


def bought(repo, campaign_id: str, spec: dict, n: int, seeds: int | None = None) -> str:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import push_ladder
    if str((repo.campaign(str(campaign_id)) or {}).get("status") or "") not in ("active", "paused"):
        repo.set_campaign_status(str(campaign_id), "active")
    normalized = dsl.normalize(spec)
    law = dsl.fingerprint(normalized)
    push_ladder._held(repo, str(campaign_id), law, normalized)
    seeds = seeds_of(repo, campaign_id) if seeds is None else int(seeds)
    from graph_scale_dynamics.operations import first_chunks
    refused = first_chunks.refused_sizes(repo, str(campaign_id), law)
    for size in sizes_to(repo, campaign_id, n):
        if size in refused or first_chunks.checked(repo, str(campaign_id), law, size, by="the zone search") is not None:
            continue
        push_ladder._queue(repo, str(campaign_id), law, size, seeds)
    return law


def run_whole(repo, campaign_id: str, law: str, n: int) -> dict[int, dict[str, int]] | None:
    cells: dict[int, dict[str, int]] = {}
    for row in repo.conn.execute(
            "SELECT n, status, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' "
            "AND n<=? GROUP BY n, status", (str(campaign_id), str(law), int(n))).fetchall():
        cells.setdefault(int(row["n"]), {})[str(row["status"])] = int(row["c"])
    from graph_scale_dynamics.operations import first_chunks
    refused = first_chunks.refused_sizes(repo, str(campaign_id), str(law))
    for size in sizes_to(repo, campaign_id, n):
        cell = cells.get(size)
        if size in refused and not cell:
            continue
        if not cell or cell.get("queued") or cell.get("leased"):
            return None
    probing = repo.conn.execute(
        "SELECT COUNT(*) AS c FROM analysis_queue WHERE campaign_id=? AND candidate_id=? AND n<=? "
        "AND status IN ('queued','leased')", (str(campaign_id), str(law), int(n))).fetchone()
    summing = repo.conn.execute(
        "SELECT COUNT(*) AS c FROM candidate_evidence_rebuilds WHERE campaign_id=? AND candidate_id=? "
        "AND status IN ('queued','leased')", (str(campaign_id), str(law))).fetchone()
    return None if int((probing or {})["c"] or 0) or int((summing or {})["c"] or 0) else cells


def why_not_whole(repo, campaign_id: str, law: str, n: int) -> str | None:
    cells: dict[int, dict[str, int]] = {}
    for row in repo.conn.execute(
            "SELECT n, status, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' "
            "AND n<=? GROUP BY n, status", (str(campaign_id), str(law), int(n))).fetchall():
        cells.setdefault(int(row["n"]), {})[str(row["status"])] = int(row["c"])
    from graph_scale_dynamics.operations import first_chunks
    refused = first_chunks.refused_sizes(repo, str(campaign_id), str(law))
    for size in sizes_to(repo, campaign_id, n):
        cell = cells.get(size)
        if not cell and size in refused:
            continue
        if not cell:
            return f"no run of N={size:,} was queued for it"
        if cell.get("queued") or cell.get("leased"):
            return (f"N={size:,}: {int(cell.get('leased') or 0)} seed(s) running, "
                    f"{int(cell.get('queued') or 0)} queued")
    probing = {str(row["status"]): int(row["c"]) for row in repo.conn.execute(
        "SELECT status, COUNT(*) AS c FROM analysis_queue WHERE campaign_id=? AND candidate_id=? AND n<=? "
        "AND status IN ('queued','leased') GROUP BY status", (str(campaign_id), str(law), int(n))).fetchall()}
    if probing:
        return (f"its probes: {probing.get('leased', 0)} being read, {probing.get('queued', 0)} queued "
                f"and not taken")
    summing = repo.conn.execute(
        "SELECT status, attempts, error, updated_utc FROM candidate_evidence_rebuilds WHERE campaign_id=? "
        "AND candidate_id=? AND status IN ('queued','leased') LIMIT 1", (str(campaign_id), str(law))).fetchone()
    if summing is not None:
        failed = f", its last error: {str(summing['error'])[:120]}" if summing["error"] else ""
        return (f"its readings are being put together ({summing['status']} since {summing['updated_utc']}, "
                f"attempt {int(summing['attempts'] or 0)}{failed})")
    return None


def why_of(repo, awaited_one: tuple) -> str | None:
    campaign, law, n = awaited_one[0], awaited_one[1], awaited_one[2]
    if not campaign or not callable(getattr(repo, "campaign", None)):
        return None
    return why_not_whole(repo, campaign, law, n)


def own_reading(repo, campaign_id: str, law: str, n: int) -> dict | None:
    from graph_scale_dynamics.operations import focus
    cells = run_whole(repo, campaign_id, law, n)
    if cells is None:
        return None
    done = int((cells.get(int(n)) or {}).get("done") or 0)
    kind = focus.kinds(repo, str(campaign_id), str(law)).get(int(n)) if done else None
    if kind is None:
        return {"kind": f"stopped: no run of N={int(n):,} was read", "curves": {}}
    from graph_scale_dynamics.observability import fingerprint as F
    from graph_scale_dynamics.operations import dex_groups
    chains = dex_groups.chains_of(repo, campaign_id, law)
    return with_numbers(repo, {"kind": str(kind), "curves": L.curves(L.rows_of(repo, campaign_id, law), int(n)),
                               "print": F.of_chains(chains, int(n)) if chains else None,
                               "conditions": dex_groups.conditions_of(repo, campaign_id, law, int(n), chains)
                               if chains else None})


def with_numbers(repo, found: dict) -> dict:
    from graph_scale_dynamics.observability import schemes as S
    held = found.get("conditions") or {}
    found["scheme"] = S.here(repo)
    if held.get("numbers") is not None:
        found["numbers"] = {"n": held.get("n"), "starts": held["numbers"]}
    return found


RECORDED_KIND = "as recorded"


def as_recorded(repo, state: dict, current: dict) -> dict | None:
    from graph_scale_dynamics.operations import dex_check, dex_groups
    from graph_scale_dynamics.operations import zone_choice as Z
    law = str(current["law"])
    judged = ((state.get(dex_check.STATE) or {}).get("laws") or {}).get(law) or {}
    if judged.get("verdict") != Z.CARRIED:
        return None
    held = dex_groups.conditions(repo).get(law)
    if not held:
        return None
    return with_numbers(repo, {"kind": RECORDED_KIND, "curves": {}, "print": dex_groups.prints(repo).get(law),
                               "conditions": held, "recorded": True})


def read_again_in(repo, state: dict, current: dict) -> dict | None:
    from graph_scale_dynamics.operations import dex_check
    law = str(current["law"])
    judged = ((state.get(dex_check.STATE) or {}).get("laws") or {}).get(law) or {}
    elsewhere = judged.get("read_in")
    if not elsewhere or str(elsewhere) == str(current.get("of")):
        return None
    return reading(repo, str(elsewhere), law, JUDGE_N)


def by_conditions(centre: dict | None, other: dict | None) -> dict | None:
    from graph_scale_dynamics.observability import conditions as C
    if not (centre or {}).get("conditions") or not (other or {}).get("conditions"):
        return None
    alike, why = C.alike(centre["conditions"], other["conditions"])
    return None if alike is None else {"alike": bool(alike), "why": why}


def by_light(centre: dict | None, other: dict | None) -> dict | None:
    from graph_scale_dynamics.observability import fingerprint as F
    if not (centre or {}).get("print") or not (other or {}).get("print"):
        return None
    alike, why = F.alike(centre["print"], other["print"])
    return None if alike is None else {"alike": bool(alike), "why": why}


def reading(repo, campaign_id: str, law: str, n: int) -> dict | None:
    from graph_scale_dynamics.operations import focus
    if owned((repo.campaign(str(campaign_id)) or {}).get("spec")):
        return own_reading(repo, campaign_id, law, n)
    found = focus.verdict(repo, str(campaign_id), str(law), int(n))
    if found is None:
        return None
    if str(found).startswith("stopped"):
        return {"kind": str(found), "curves": {}}
    from graph_scale_dynamics.operations import dex_groups
    return with_numbers(repo, {"kind": str(found), "curves": L.curves(L.rows_of(repo, campaign_id, law), int(n)),
                               "conditions": dex_groups.conditions_of(repo, campaign_id, law, int(n))})


def by_curves(centre: dict | None, other: dict | None) -> tuple[str | None, str]:
    found = L.alike(centre, other)
    return (None if found["alike"] is None else ALIKE if found["alike"] else OTHER), found["why"]


def judged(centre: dict | None, other: dict | None) -> tuple[str | None, str]:
    from graph_scale_dynamics.observability import schemes as S
    return S.judged((centre or {}).get("scheme"), centre, other)


def beside(centre: dict | None, other: dict | None) -> dict:
    verdict, why = by_curves(centre, other)
    from graph_scale_dynamics.observability import schemes as S
    name = S.scheme((centre or {}).get("scheme"))
    return {"alike": None if verdict is None else verdict == ALIKE, "why": why, "scheme": name["name"],
            "judged_by": ("curves" if by_conditions(centre, other) is None or name["judge"] == "curves"
                          else name["judge"])}


def edges_read(state: dict | None) -> bool:
    return bool(planned(state, "edges", True))


def kinetic_lines(state: dict | None) -> bool:
    return bool((((state or {}).get("plan") or {}).get("search") or {}).get("kinetic_lines", True))


def planned(state: dict | None, key: str, default):
    found = (((state or {}).get("plan") or {}).get("search") or {}).get(key)
    return default if found is None else found


def confirm_to(state: dict | None) -> int:
    return int(planned(state, "confirm_to", CONFIRM_TO))


def surprise_to(state: dict | None) -> int:
    return int(planned(state, "surprise_to", SURPRISE_TO))


def side_by_side(state: dict | None) -> int:
    return max(0, int(planned(state, "side_by_side", SIDE_BY_SIDE)))


def ahead_depth(state: dict | None) -> int:
    return max(1, int(planned(state, "ahead_depth", AHEAD_DEPTH)))


def aside(state: dict | None) -> list[dict]:
    return [held for held in (state or {}).get(ASIDE) or [] if held.get("search")]


def class_of_centre(found: dict | None) -> dict | None:
    from graph_scale_dynamics.observability import conditions as C
    held = (found or {}).get("conditions")
    if not held:
        return None
    key = C.class_of(held)
    return {"name": C.class_name(key), "role": key[0], "parked": C.PARKED_WHOLE.get(key[0]), "said": C.words(held)}


def verify_campaign(repo, state: dict, *, tree=None) -> str:
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import focus
    edges = edges_campaign(repo, state, tree=tree)
    if on_the_record_s_seeds(repo, edges):
        return edges
    if state["campaigns"].get(VERIFY):
        return str(state["campaigns"][VERIFY])
    spec = deepcopy((repo.campaign(edges) or {}).get("spec") or {})
    held = dict(spec.get("study_design") or {})
    held.pop("first_seed", None)
    spec["study_design"] = dict(held, focus=dict(held.get("focus") or {}, part=VERIFY))
    study = str(state["study"])
    spec["name"] = (f"study {study}: the dex's zones read again on the record's own seeds and compared chain by chain, "
                    "beside the edges' campaign, which runs on other seeds (group N)")
    spec["description"] = spec["name"]
    made = control.create_campaign(repo, spec, search_seed=focus._seed(study, VERIFY, *_class_salt(state)),
                                   reason=f"study {study}'s focus: the dex verified on the record's own seeds")
    state["campaigns"][VERIFY] = str(made["campaign_id"])
    focus.owned_by_the_class(state, VERIFY, made["campaign_id"])
    return str(made["campaign_id"])


def _class_salt(state: dict) -> tuple:
    from graph_scale_dynamics.operations import focus
    return (str(state[focus.IN_FOCUS]),) if state.get(focus.IN_FOCUS) else ()


def edges_campaign(repo, state: dict, *, tree=None) -> str:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import focus
    if state["campaigns"].get(EDGES):
        return str(state["campaigns"][EDGES])
    tree = Path(tree) if tree is not None else Path(PROJECT_ROOT)
    study = str(state["study"])
    anchor = next(iter(focus.own_campaigns(repo, study)), None)
    design, _index = focus._design_for(repo, study, anchor, tree)
    spec = focus.campaign_specs(repo, study, anchor, state["plan"], tree)[focus.NEIGHBOURS]
    confirm_n = int(state["plan"]["neighbourhood"]["read_n"])
    deep = [int(n) for n in design["ladder"]["deep"] if int(n) <= confirm_n]
    spec = focus._laddered(deepcopy(spec), design, deep, int(design["ladder"]["seeds"]))
    spec["study_design"] = dict(spec["study_design"], focus=dict(spec["study_design"]["focus"], part=EDGES))
    spec["name"] = (f"study {study}: its zones' edges, each step bought whole and read at N={JUDGE_N:,}, each edge "
                    f"again at N={confirm_n:,} (group N)")
    spec["description"] = spec["name"]
    made = control.create_campaign(repo, spec, search_seed=focus._seed(study, EDGES, *_class_salt(state)),
                                   reason=f"study {study}'s focus: the zone's search, its steps judged at {JUDGE_N:,}")
    state["campaigns"][EDGES] = str(made["campaign_id"])
    focus.owned_by_the_class(state, EDGES, made["campaign_id"])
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
    lines = lines_for(spec, kinetic=kinetic_lines(state)) if edges_read(state) else {}
    for key, prior in (zone.get("prior") or {}).items():
        if key in lines and not lines[key].get("kinetic"):
            lines[key]["prior"] = {"lo": float(prior.get("lo") or 0.0),
                                   "hi": None if prior.get("hi") is None else float(prior["hi"])}
    from graph_scale_dynamics.observability import schemes as S
    search = {"contract": CONTRACT, "scheme": S.keep(repo, state), "judge_n": JUDGE_N,
              "confirm_n": int(state["plan"]["neighbourhood"]["read_n"]),
              "radius": float(state["plan"]["neighbourhood"]["confirm_radius"]),
              "share": float(state["plan"]["neighbourhood"]["confirm_share"]), "stage": KNOCKOUTS,
              "members": members, "lines": lines, "off": {}, "edges": {}, "central": None, "centre": None,
              "began_utc": utc_now()}
    if zone.get("imported"):
        search["imported"] = zone["imported"]
    current["search"] = search
    state["events"].append({"at": utc_now(), "law": current.get("label"), "search": "begun",
                            "members": len(members), "lines": len(lines)})
    return search


def equilibrium(spec: dict) -> bool:
    from graph_scale_dynamics.dsl import dsl
    return dsl.dynamics_regime(spec) == "equilibrium"


def lines_for(spec: dict, *, kinetic: bool = True) -> dict:
    from graph_scale_dynamics.research import perturb as P
    at_rest = equilibrium(spec)
    lines = {}
    for path in P.parameters(spec):
        if not kinetic and path[0] == "dynamics":
            continue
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
    prior = line.get("prior")
    if prior and not line.get("prior_read"):
        if float(prior["lo"]) > 0 and line.get("prior_lo") is None:
            return round(float(prior["lo"]), 6)
        if prior.get("hi") is not None:
            return round(float(prior["hi"]), 6)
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
    if _take_prior(line, at, verdict):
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


def _take_prior(line: dict, at: float, verdict: str) -> bool:
    prior = line.get("prior")
    if not prior or line.get("prior_read"):
        return False
    lo, hi = float(prior["lo"]), prior.get("hi")
    if lo > 0 and line.get("prior_lo") is None and abs(at - lo) < 1e-9:
        line["prior_lo"] = verdict
        if verdict == OTHER:
            line.update(lo=0.0, hi=at, halvings=0, prior_read=True)
            return True
        line["lo"] = at
        if hi is None:
            line.update(done=True, prior_read=True,
                        why=f"alike to {at:g} of its value, as recorded: no edge this side")
        return True
    if hi is not None and abs(at - float(hi)) < 1e-9:
        line["prior_read"] = True
        if verdict == OTHER:
            line.update(hi=at, halvings=HALVINGS, done=True,
                        why=f"its edge between {float(line['lo']):g} and {at:g} of its value, as recorded")
        else:
            line.update(lo=at, hi=None)
        return True
    return False


def ahead(line: dict, depth: int = 1) -> list[float]:
    if line.get("done"):
        return []
    at = next_at(line)
    held = line["steps"].get(_key(at))
    if held is None or held.get("verdict") is not None:
        return []
    out: list[float] = []
    _ahead_of(line, int(depth), out)
    return out


def _ahead_of(trial: dict, left: int, out: list[float]) -> None:
    if trial.get("done"):
        return
    at = next_at(trial)
    if at is None:
        return
    held = trial["steps"].get(_key(at))
    if held is None:
        if at not in out:
            out.append(at)
        return
    if held.get("verdict") is not None or left <= 0:
        return
    for verdict in (ALIKE, OTHER):
        following = deepcopy(trial)
        following["steps"][_key(at)]["verdict"] = verdict
        _take(following, at, verdict)
        _ahead_of(following, left - 1, out)


def first_steps(search: dict) -> list[dict]:
    return [line for line in search["lines"].values() if not line.get("done") and not line.get("steps")]


def _put(repo, state: dict, current: dict, line: dict, at: float, campaign: str, **extra) -> str | None:
    from graph_scale_dynamics.operations import focus
    spec = focus._spec_of(repo, current["of"], current["law"])
    child = stepped(spec, tuple(line["path"]), int(line["sign"]), at)
    problem = "a share cannot leave 0 to 1" if child is None else step_problem(state, spec, child)
    if problem is not None:
        return problem
    line["steps"][_key(at)] = {"at": at, "law": bought(repo, campaign, child, JUDGE_N), "verdict": None, "why": None,
                               "put_utc": utc_now(), **extra}
    return None


def step_problem(state: dict, centre: dict, child: dict) -> str | None:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.services.proposer.blind import SAMPLER_631, validity_problem
    from graph_scale_dynamics.operations import focus
    budget, allowed = focus.limits_of(state, centre)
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
            held.update(verdict=verdict, why=why, spread=L.spread(centre, found), read_utc=utc_now(),
                        curves=beside(centre, found))
            light = by_light(centre, found)
            if light is not None:
                held["light"] = light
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
    ahead = ([modes.push_campaign(mode)] if modes.push_campaign(mode) else []) + list(modes.first_campaigns(mode))
    camps = [str(c) for c in ahead or mode.get("campaigns") or []]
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
    for depth in range(1, ahead_depth(state) + 1):
        for line in lines:
            for at in ahead(line, depth):
                if added >= room:
                    return added
                if _put(repo, state, current, line, at, campaign, ahead=True) is None:
                    added += 1
    return added


def _first_ahead(repo, state: dict, current: dict, search: dict, campaign: str) -> int:
    room = free_runs(repo) // AHEAD_RUNS
    added = 0
    for line in sorted(first_steps(search), key=lambda line: (str(line["param"]), -int(line["sign"]))):
        if added >= room:
            break
        if _put(repo, state, current, line, next_at(line), campaign, ahead=True) is None:
            added += 1
    return added


def _members(repo, search: dict, centre: dict) -> None:
    pending = [law for law, member in search["members"].items() if member.get("verdict") is None]
    if not pending:
        return
    from graph_scale_dynamics.operations import dex_groups
    kept = dex_groups.conditions(repo) if centre.get("conditions") else {}
    from graph_scale_dynamics.observability import schemes as S
    for law in pending:
        member = search["members"][law]
        verdict, why = judged(centre, dict(S.reading_of(kept[law]), scheme=centre.get("scheme"))) if kept.get(law) \
            else (None, "")
        if verdict is not None:
            member.update(verdict=verdict, why=why)
            continue
        verdict, why = judged(centre, reading(repo, member["campaign"], law, JUDGE_N))
        if verdict is not None:
            member.update(verdict=verdict, why=why)


def _dynamics_off(state: dict, spec: dict) -> list[dict]:
    from copy import deepcopy as copied
    if not spec or equilibrium(spec):
        return []
    dynamics = spec.get("dynamics") or {}
    out = []
    if float(dynamics.get("locality") or 0.0) > 0.0:
        child = copied(spec)
        child["dynamics"]["locality"] = 0.0
        out.append({"term": "locality", "spec": child})
    if float((dynamics.get("move_mix") or {}).get("swap") or 0.0) > 0.0:
        child = copied(spec)
        child["dynamics"]["move_mix"] = {"add": 0.5, "delete": 0.5, "swap": 0.0}
        out.append({"term": "swap", "spec": child})
    return [point for point in out if step_problem(state, spec, point["spec"]) is None]


def off_key(spec: dict, path) -> str | None:
    from graph_scale_dynamics.operations import focus_regions as R
    path = tuple(path)
    if path[0] == "terms":
        terms = (spec or {}).get("terms") or []
        return R.term_name(terms[path[1]]) if path[1] < len(terms) else None
    return path[-1] if path[-1] in KINETIC else None


def essential(search: dict, spec: dict) -> None:
    for line in search["lines"].values():
        if line.get("done") or line.get("kinetic") or any(
                step.get("verdict") is not None or not step.get("ahead") for step in line["steps"].values()):
            continue
        entry = search["off"].get(off_key(spec, line["path"]) or "") or {}
        if entry.get("verdict") == ALIKE:
            line.update(done=True, inessential=True,
                        why="switched off it reads alike: no part of the core, not stepped")


def _off_put(repo, state: dict, current: dict, search: dict, campaign: str) -> int:
    from graph_scale_dynamics.operations import focus
    added = 0
    if not search["off"]:
        spec = focus._spec_of(repo, current["of"], current["law"])
        found, refused = focus.knockouts(state, spec)
        found = found + (_dynamics_off(state, spec) if kinetic_lines(state) else [])
        for point in found:
            search["off"][point["term"]] = {"law": bought(repo, campaign, point["spec"], JUDGE_N), "verdict": None,
                                            "why": None, "put_utc": utc_now()}
            added += 1
        for point in refused:
            search["off"][point["term"]] = {"law": None, "verdict": "refused", "why": point["why"]}
    return added


def _off(repo, state: dict, current: dict, search: dict, centre: dict, campaign: str) -> int:
    added = _off_put(repo, state, current, search, campaign)
    for entry in search["off"].values():
        if entry.get("verdict") is None and entry.get("law"):
            verdict, why = judged(centre, reading(repo, campaign, entry["law"], JUDGE_N))
            if verdict is not None:
                entry.update(verdict=verdict, why=why, read_utc=utc_now())
    return added


def _confirm(repo, state: dict, current: dict, search: dict) -> int:
    from graph_scale_dynamics.operations import focus
    added = 0
    campaign = edges_campaign(repo, state)
    n = int(search["confirm_n"])
    spec = focus._spec_of(repo, current["of"], current["law"])
    if search.get("centre_at_confirm_in") != campaign:
        bought(repo, campaign, spec, n)
        search["centre_at_confirm_in"] = campaign
        added += 1
    for key, line in search["lines"].items():
        if line.get("hi") is None or key in search["edges"] or line.get("kinetic"):
            continue
        sides = {}
        for side in ("lo", "hi"):
            child = stepped(spec, tuple(line["path"]), int(line["sign"]), float(line[side])) if line[side] else spec
            sides[side] = bought(repo, campaign, child, n) if child is not None else None
            added += 1
        search["edges"][key] = {"param": line["param"], "sign": line["sign"], "lo": line["lo"], "hi": line["hi"],
                                "lo_law": sides["lo"], "hi_law": sides["hi"], "held": None, "why": None,
                                "put_utc": utc_now(),
                                "forecast": {side: told_before(reading(repo, campaign, law, JUDGE_N))
                                             for side, law in sides.items() if law}}
    centre = reading(repo, campaign, current["law"], n)
    if centre is None:
        return added
    search["centre_at_confirm"] = {"kind": centre["kind"], "curves": sorted(L.locked(centre["curves"])),
                                   "read_in": campaign}
    for edge in search["edges"].values():
        if edge.get("held") is not None:
            continue
        lo = reading(repo, campaign, edge["lo_law"], n) if edge["lo_law"] else None
        hi = reading(repo, campaign, edge["hi_law"], n) if edge["hi_law"] else None
        inside, outside = judged(centre, lo), judged(centre, hi)
        if inside[0] is None or outside[0] is None:
            continue
        edge["held"] = inside[0] == ALIKE and outside[0] == OTHER
        edge["why"] = f"inside: {inside[1]}; outside: {outside[1]}"
        across = by_conditions(lo, hi)
        edge["changed"] = None if across is None else not across["alike"]
        edge["curves"] = by_curves(centre, lo)[0] == ALIKE and by_curves(centre, hi)[0] == OTHER
        edge["read_utc"] = utc_now()
        edge["told"] = told_after(edge.get("forecast"), {"lo": lo, "hi": hi}, n)
        if not edge["held"]:
            added += _follow(repo, current, search, edge, inside[0], outside[0], campaign, n)
    for edge in search["edges"].values():
        follow = edge.get("follow") or {}
        if follow.get("law") and follow.get("verdict") is None:
            verdict, why = judged(centre, reading(repo, campaign, follow["law"], n))
            if verdict is not None:
                follow.update(verdict=verdict, why=why, read_utc=utc_now())
                edge["at_confirm"] = moved_to(edge, follow, n)
    return added


def told_before(found: dict | None) -> dict | None:
    held = (found or {}).get("conditions") or {}
    if not held.get("starts"):
        return None
    return {"n": held.get("n"), "states": {name: cell["state"] for name, cell in held["starts"].items()},
            "numbers": held.get("numbers") or {}}


def told_after(forecast: dict | None, readings: dict, n: int) -> dict | None:
    from graph_scale_dynamics.observability import schemes as S
    if not forecast:
        return None
    starts = right = 0
    late, in_word_only = [], []
    for side, before in forecast.items():
        after = ((readings.get(side) or {}).get("conditions") or {})
        if not before or not after.get("starts"):
            continue
        for name, state in before["states"].items():
            now = (after["starts"].get(name) or {}).get("state")
            if now is None:
                continue
            starts += 1
            right += now == state
            if now != state:
                far = S.apart((before.get("numbers") or {}).get(name) or {}, (after.get("numbers") or {}).get(name) or {},
                              int(n))
                (late if far else in_word_only).append([side, name, state, now])
    return {"from_n": next((b.get("n") for b in forecast.values() if b), None), "at_n": int(n), "starts": starts,
            "right": right, "late": late, "in_word_only": in_word_only}


def steps_run(line: dict) -> list[dict]:
    return sorted((step for step in (line.get("steps") or {}).values() if step.get("law")), key=lambda step: float(step["at"]))


def _follow(repo, current: dict, search: dict, edge: dict, inside: str | None, outside: str | None, campaign: str,
            n: int) -> int:
    from graph_scale_dynamics.operations import focus
    if edge.get("follow") is not None or inside is None or outside is None:
        return 0
    key = f"{edge['param']} {'+' if int(edge['sign']) > 0 else '-'}"
    line = search["lines"].get(key) or {}
    steps = steps_run(line)
    if inside == ALIKE and outside == ALIKE:
        way = OUTWARD
        chosen = next((step for step in steps if float(step["at"]) > float(edge["hi"]) + 1e-9), None)
    elif inside == OTHER:
        way = INWARD
        within = [step for step in steps if float(step["at"]) < float(edge["lo"]) - 1e-9 and step.get("verdict") == ALIKE]
        chosen = within[-1] if within else None
    else:
        return 0
    if chosen is None:
        edge["follow"] = {"way": way, "at": None, "law": None, "verdict": "no step", "why": "no step the line ran lies there"}
        edge["at_confirm"] = moved_to(edge, edge["follow"], n)
        return 0
    spec = focus._spec_of(repo, current["of"], current["law"])
    child = stepped(spec, tuple(line["path"]), int(line["sign"]), float(chosen["at"]))
    edge["follow"] = {"way": way, "at": float(chosen["at"]), "law": bought(repo, campaign, child, n), "verdict": None,
                      "why": None, "put_utc": utc_now()}
    return 1


def moved_to(edge: dict, follow: dict, n: int) -> dict:
    at, way, verdict = follow.get("at"), follow["way"], follow.get("verdict")
    if way == OUTWARD:
        if at is None:
            return {"n": int(n), "lo": edge["hi"], "hi": None,
                    "why": f"alike to {float(edge['hi']):g} at N={int(n):,}, the farthest step the line ran: no edge found"}
        if verdict == OTHER:
            return {"n": int(n), "lo": edge["hi"], "hi": at,
                    "why": f"it moved outward with N: between {float(edge['hi']):g} and {float(at):g} at N={int(n):,}"}
        return {"n": int(n), "lo": at, "hi": None, "why": f"alike to {float(at):g} at N={int(n):,}: no edge found to there"}
    if at is None:
        return {"n": int(n), "lo": 0.0, "hi": edge["lo"],
                "why": f"it moved inward with N: inside {float(edge['lo']):g}, its first step, at N={int(n):,}"}
    if verdict == ALIKE:
        return {"n": int(n), "lo": at, "hi": edge["lo"],
                "why": f"it moved inward with N: between {float(at):g} and {float(edge['lo']):g} at N={int(n):,}"}
    return {"n": int(n), "lo": 0.0, "hi": at, "why": f"it moved inward with N: inside {float(at):g} at N={int(n):,}"}


def followed(search: dict | None) -> bool:
    return all((edge.get("follow") or {}).get("verdict") is not None for edge in ((search or {}).get("edges") or {}).values()
               if edge.get("follow"))


def forecasts(search: dict | None) -> dict:
    told = [edge["told"] for edge in ((search or {}).get("edges") or {}).values() if edge.get("told")]
    return {"edges": len(told), "starts": sum(t["starts"] for t in told), "right": sum(t["right"] for t in told),
            "late": sum(len(t["late"]) for t in told), "in_word_only": sum(len(t["in_word_only"]) for t in told)}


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
    number = zone_number(state, current)
    name = focus.label(repo, of, law)
    if number is not None and law != current["law"]:
        name = zone_name(state, number, 0)
        state.setdefault(NAMES, {})[str(law)] = name
    search["central"] = {"law": law, "of": of, "label": name, "at": utc_now()}
    from graph_scale_dynamics.operations import push
    until = confirm_to(state)
    push.add(state, law, of, name, by=f"zone {current.get('label')}", until=until)
    search["central"]["pushed_to"] = until
    state["contenders"][law]["central"] = True


def _centre_with_steps(repo, current: dict, search: dict, campaign: str) -> int:
    from graph_scale_dynamics.operations import focus
    if search.get("centre_in") == campaign:
        return 0
    bought(repo, campaign, focus._spec_of(repo, current["of"], current["law"]), JUDGE_N)
    search["centre_in"] = campaign
    return 1


WAIT_HOURS = 2.0
RECORDED_FROM, EDGES_FROM = "the register it was read in from", "the campaign its steps run in"
NOT_READ = "not read"
NAMES = "names"


def on_the_record_s_seeds(repo, campaign_id: str) -> bool:
    from graph_scale_dynamics.scheduling.job_creation import first_seed
    return first_seed((repo.campaign(str(campaign_id)) or {}).get("spec")) == 0


def zone_number(state: dict, current: dict) -> int | None:
    from graph_scale_dynamics.operations import dex_groups
    if current.get("zone_number") is None:
        current["zone_number"] = dex_groups.zone_of(state).get(str(current.get("law")))
    return current["zone_number"]


def zone_name(state: dict, number: int, graph: int) -> str:
    return f"S{state['study']}-Z{int(number)}-G{int(graph)}"


def named(state: dict, current: dict) -> int:
    search = current.get("search") or {}
    number = zone_number(state, current)
    if number is None:
        return 0
    names = state.setdefault(NAMES, {})
    given = 0

    def give(law) -> None:
        nonlocal given
        if not law or str(law) == str(current.get("law")) or str(law) in names:
            return
        current["named"] = int(current.get("named") or 0) + 1
        names[str(law)] = zone_name(state, number, current["named"])
        given += 1

    central = (search.get("central") or {}).get("law")
    if central and str(central) != str(current.get("law")) and names.get(str(central)) != zone_name(state, number, 0):
        names[str(central)] = zone_name(state, number, 0)
        given += 1
    for term in sorted(search.get("off") or {}):
        give(search["off"][term].get("law"))
    for key in sorted(search.get("lines") or {}):
        for step in sorted((search["lines"][key].get("steps") or {}).values(), key=lambda s: float(s.get("at") or 0.0)):
            give(step.get("law"))
    for key in sorted(search.get("edges") or {}):
        edge = search["edges"][key]
        for law in (edge.get("lo_law"), edge.get("hi_law"), (edge.get("follow") or {}).get("law")):
            give(law)
    return given


def wait_hours(state: dict | None) -> float:
    return float(planned(state, "wait_hours", WAIT_HOURS))


def stalled(repo, state: dict, current: dict) -> dict | None:
    from graph_scale_dynamics.operations import dex_groups
    search = current.get("search") or {}
    if getattr(repo, "conn", None) is None:
        return None
    found = awaited(state, current)
    waits = waits_on(repo, state, current) if found else None
    if not found or waits["running"] or waits["queued"]:
        search.pop("stalled_utc", None)
        return None
    since = search.setdefault("stalled_utc", utc_now())
    hours = wait_hours(state)
    first = found[0]
    why = why_of(repo, first)
    return {"since": since, "hours": hours, "over": dex_groups.hours_since(since) > hours, "awaited": found,
            "why": why or "every run and probe of it has ended, and its reading has not come"}


def give_up(repo, state: dict, current: dict) -> int:
    from graph_scale_dynamics.operations import focus
    found = stalled(repo, state, current)
    if found is None or not found["over"]:
        return 0
    search = current["search"]
    said = f"not read within {found['hours']:g} h of its last run's end: {found['why']}"
    given = 0
    if search.get("centre") is None or search.get("stage") == MEMBERS or (
            search.get("stage") == KNOCKOUTS and (search.get("centre") or {}).get("read_in") is None):
        focus._end(state, current, focus.UNCONFIRMED, f"its search is given up: {said}")
        search["gave_up"] = {"at": utc_now(), "why": said, "of": len(found["awaited"])}
        return len(found["awaited"])
    if search.get("stage") == KNOCKOUTS:
        for entry in search["off"].values():
            if entry.get("law") and entry.get("verdict") is None:
                entry.update(verdict=OTHER, why=said, unread=True)
                given += 1
    if search.get("stage") == STEPPING:
        if (search.get("centre") or {}).get("read_in") is None:
            focus._end(state, current, focus.UNCONFIRMED, f"its centre beside its steps: {said}")
            search["gave_up"] = {"at": utc_now(), "why": said, "of": len(found["awaited"])}
            return len(found["awaited"])
        for entry in search["off"].values():
            if entry.get("law") and entry.get("verdict") is None:
                entry.update(verdict=OTHER, why=said, unread=True)
                given += 1
        for line in search["lines"].values():
            unread = [step for step in line["steps"].values() if step.get("verdict") is None]
            if not line.get("done") and unread:
                for step in unread:
                    step.update(verdict=NOT_READ, why=said, unread=True)
                line.update(done=True, gave_up=said)
                given += len(unread)
    if search.get("stage") == CONFIRMING:
        campaign = str((state.get("campaigns") or {}).get(EDGES) or "")
        if not search.get("centre_at_confirm"):
            search["centre_at_confirm"] = {"kind": None, "curves": [], "read_in": campaign, "unread": said}
            given += 1
        for edge in search["edges"].values():
            if edge.get("held") is None:
                edge.update(held=False, why=said, unread=True, read_utc=utc_now())
                given += 1
            follow = edge.get("follow") or {}
            if follow.get("law") and follow.get("verdict") is None:
                follow.update(verdict=NOT_READ, why=said, read_utc=utc_now())
                edge["at_confirm"] = {"n": int(search["confirm_n"]), "lo": edge.get("lo"), "hi": edge.get("hi"),
                                      "why": f"the step followed was {said}"}
                given += 1
    if given:
        search["gave_up"] = {"at": utc_now(), "why": said, "of": given}
        search.pop("stalled_utc", None)
        state["events"].append({"at": utc_now(), "law": current.get("label"), "search": "a wait given up",
                                "of": given, "why": said[:300]})
    return given


def knocked(search: dict) -> dict:
    off = search.get("off") or {}
    read = {term: entry for term, entry in off.items() if entry.get("verdict") in (ALIKE, OTHER)}
    return {"terms": len(off), "read": len(read), "at_n": int(search.get("judge_n") or JUDGE_N),
            "load_bearing": sorted(term for term, entry in read.items() if entry["verdict"] == OTHER),
            "null": sorted(term for term, entry in read.items() if entry["verdict"] == ALIKE),
            "refused": sorted(term for term, entry in off.items() if entry.get("verdict") == "refused"),
            "unread": sorted(term for term, entry in read.items() if entry.get("unread"))}


TRIVIAL_KINDS = ("frozen",)


def trivial_kinds(state: dict | None) -> tuple[str, ...]:
    return tuple(str(kind) for kind in planned(state, "trivial_kinds", list(TRIVIAL_KINDS)) or ())


def trivial(found: dict) -> bool:
    return bool(found["read"]) and found["read"] == found["terms"] and not found["load_bearing"]


def trivial_words(found: dict, kind: str | None = None) -> str:
    if trivial(found):
        return (f"every term switched off reads alike at N={int(found['at_n']):,} ({', '.join(found['null'])}): its "
                "class does not rest on its terms, so it is not mapped ring by ring")
    core = ", ".join(found["load_bearing"]) or "none read"
    return (f"{kind} at N={int(found['at_n']):,}: nothing moves from the lattices it is given, a start remembered; its "
            f"terms switched off name what holds it ({core}), and it is not mapped ring by ring")


def advance(repo, state: dict, current: dict) -> int:
    from graph_scale_dynamics.operations import focus
    search = current["search"]
    if give_up(repo, state, current) and current.get("stage") in focus.ENDED:
        return 0
    own = reading(repo, current["of"], current["law"], JUDGE_N)
    if own is None:
        own = as_recorded(repo, state, current)
    if own is None:
        own = read_again_in(repo, state, current)
    if own is None:
        return 0
    if not own.get("recorded") or current.get("kind") is None:
        current["kind"], current["kind_from"] = own["kind"], (RECORDED_FROM if own.get("recorded")
                                                              else focus.OWN_CAMPAIGN)
    if (search.get("centre") or {}).get("read_in") is None:
        search["centre"] = {"kind": own["kind"], "curves": sorted(L.locked(own["curves"])), "read_in": None}
    if search.get("class") is None:
        search["class"] = class_of_centre(own)
        from graph_scale_dynamics.observability import schemes as S
        from graph_scale_dynamics.operations import dex_groups
        settled = dex_groups.class_of(state, str(current["law"]))
        if search["class"] and settled and S.scheme(S.in_force(state))["classer"] == "settled":
            search["class"].update(name=settled["name"], role=settled["role"], parked=settled["parked"])
    if (search.get("class") or {}).get("parked") and search["stage"] in (KNOCKOUTS, MEMBERS):
        focus._end(state, current, focus.PARKED,
                   f"{search['class']['name']} at N={JUDGE_N:,}: {search['class']['parked']}")
        return 0
    if search["stage"] != KNOCKOUTS:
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
    if search["stage"] in (KNOCKOUTS, STEPPING):
        added += _off_put(repo, state, current, search, campaign)
    if search["stage"] == STEPPING:
        early = _first_ahead(repo, state, current, search, campaign)
        if early:
            search["ahead"] = int(search.get("ahead") or 0) + early
            added += early
    centre = reading(repo, campaign, current["law"], JUDGE_N)
    if centre is None:
        return added
    search["centre"] = {"kind": centre["kind"], "curves": sorted(L.locked(centre["curves"])), "read_in": campaign}
    if own.get("recorded"):
        current["kind"], current["kind_from"] = centre["kind"], EDGES_FROM
        if search.get("verified") is None and own.get("print") and centre.get("print") and on_the_record_s_seeds(
                repo, campaign):
            from graph_scale_dynamics.operations import register
            search["verified"] = register.note(state, str(current["law"]), check=None, recorded=own["print"],
                                               ours=centre["print"], campaign=str(campaign), n=JUDGE_N)
            state["events"].append({"at": utc_now(), "law": current.get("label"), "zone_verified":
                                    (search["verified"] or {}).get("how")})
    if search["stage"] == KNOCKOUTS:
        added += _off(repo, state, current, search, centre, campaign)
        if any(e.get("law") and e.get("verdict") is None for e in search["off"].values()):
            return added
        found = knocked(search)
        search["knockouts"] = found
        state["events"].append({"at": utc_now(), "law": current.get("label"), "search": "its terms switched off",
                                "load_bearing": found["load_bearing"], "null": found["null"],
                                "refused": found["refused"]})
        kind = (search.get("centre") or {}).get("kind")
        if trivial(found) or kind in trivial_kinds(state):
            search["trivial"] = True
            focus._end(state, current, focus.PARKED, trivial_words(found, kind))
            return added
        search["stage"] = MEMBERS
        return added
    if search["stage"] == STEPPING:
        added += _off(repo, state, current, search, centre, campaign)
        if any(e.get("law") and e.get("verdict") is None for e in search["off"].values()):
            return added
        essential(search, focus._spec_of(repo, current["of"], current["law"]))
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
        if all(e.get("held") is not None for e in search["edges"].values()) and followed(search) and (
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


def _waits(items) -> dict:
    from graph_scale_dynamics.operations import zone_live
    waits = sorted(w for w in (zone_live.seconds_since(x.get("put_utc"), zone_live.when(x.get("read_utc")))
                               for x in items if x.get("put_utc") and x.get("read_utc")) if w is not None)
    if not waits:
        return {"read": 0, "median_seconds": None, "longest_seconds": None}
    middle = waits[len(waits) // 2] if len(waits) % 2 else (waits[len(waits) // 2 - 1] + waits[len(waits) // 2]) / 2.0
    return {"read": len(waits), "median_seconds": round(float(middle), 1), "longest_seconds": round(float(waits[-1]), 1)}


def pace(search: dict | None) -> dict:
    search = search or {}
    steps = [s for line in (search.get("lines") or {}).values() for s in (line.get("steps") or {}).values()]
    return {"steps": _waits(steps), "off": _waits((search.get("off") or {}).values()),
            "edges": _waits((search.get("edges") or {}).values())}


def benchmark(repo, state: dict, current: dict) -> dict:
    search = current["search"]
    edges_at = str((state.get("campaigns") or {}).get(EDGES) or "")
    rows, every = [], []
    for key, line in search["lines"].items():
        pairs = sorted({(edges_at, s["law"]) for s in line["steps"].values()}
                       | {(edges_at, law) for law in ((search["edges"].get(key) or {}).get("lo_law"),
                                                      (search["edges"].get(key) or {}).get("hi_law")) if law})
        edge = search["edges"].get(key) or {}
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
            "pace": pace(search), "judges": judges(search), "forecast": forecasts(search),
            "members": {"laws": len(members), "alike": sum(1 for m in members.values() if m["verdict"] == ALIKE)},
            "ring_method": {"neighbours": ring, "runs": ring * seeds * rungs,
                            "words": f"the ring method's rings alone are {ring} neighbours on {seeds} seeds at {rungs} "
                                     f"sizes to N={int(search['confirm_n']):,}: about {ring * seeds * rungs:,} runs, "
                                     f"before its outward rings and boundary lines"},
            "calls": {"edges": len(search["edges"]),
                      "held": sum(1 for e in search["edges"].values() if e.get("held"))}}


def judges(search: dict | None) -> dict:
    steps = [s for line in ((search or {}).get("lines") or {}).values() for s in (line.get("steps") or {}).values()
             if s.get("verdict") in (ALIKE, OTHER)]
    both = [(s["verdict"] == ALIKE, bool(s["curves"]["alike"])) for s in steps
            if (s.get("curves") or {}).get("alike") is not None and s["curves"].get("judged_by") not in (None, "curves")]
    return {"steps": len(steps), "both": len(both), "agree": sum(1 for a, b in both if a == b),
            "curves_alike_conditions_other": sum(1 for a, b in both if b and not a),
            "curves_other_conditions_alike": sum(1 for a, b in both if a and not b)}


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
        if line.get("inessential"):
            entry["inessential"] = True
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
    if edge.get("inessential"):
        return True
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
            "curves": (search.get("centre") or {}).get("curves"), "class": search.get("class"),
            "signature": signature_of(spec),
            **({"beta": float(spec["dynamics"]["beta"])} if spec and equilibrium(spec) else {}),
            **({"kinetic": kinetic, "at_rest": not any((line.get("hi") is not None) for line in
                                                       (search.get("lines") or {}).values() if line.get("kinetic"))}
               if kinetic else {}),
            "core": sorted(term for term, e in (search.get("off") or {}).items() if e.get("verdict") == OTHER),
            "inessential": sorted(term for term, e in (search.get("off") or {}).items() if e.get("verdict") == ALIKE),
            **({"knockouts": search["knockouts"]} if search.get("knockouts") else {}),
            **({"trivial": True} if search.get("trivial") else {}),
            "members": sorted(law for law, m in members.items() if m.get("verdict") == ALIKE),
            "near": sorted(law for law, m in members.items() if m.get("near")), "box": box(search),
            "edges": {key: {k: e.get(k) for k in ("param", "sign", "lo", "hi", "held", "changed", "curves", "lo_law",
                                                   "hi_law", "told", "at_confirm")} for key, e in edges.items()},
            "forecast": forecasts(search),
            "held_to": int(search["confirm_n"]) if edges and all(e.get("held") for e in edges.values()) else None,
            "judge_n": int(search.get("judge_n") or JUDGE_N), "confirm_n": int(search["confirm_n"]),
            **({"imported": search["imported"]} if search.get("imported") else {}),
            **({"verified": search["verified"]} if search.get("verified") else {}),
            "central": search.get("central"), "cost": (search.get("benchmark") or {}).get("total"),
            "pace": pace(search), "judges": (search.get("benchmark") or {}).get("judges") or judges(search),
            "steps": sum(len(line.get("steps") or {}) for line in (search.get("lines") or {}).values()),
            "ended_utc": utc_now()}


def imported(state: dict | None) -> list[dict]:
    out, seen = [], set()
    for region in (state or {}).get("regions") or []:
        if not region.get("seeded_from"):
            continue
        for zone in region.get("zones") or []:
            key = (zone.get("centre"), zone.get("ended_utc"))
            if zone.get("stage") == "mapped" and zone.get("centre") and key not in seen:
                seen.add(key)
                out.append(dict(zone, imported_from=region.get("seeded_from")))
    return out


def prior_of(zone: dict | None) -> dict[str, dict]:
    out: dict[str, dict] = {}
    edges = (zone or {}).get("edges") or {}
    for param, extent in ((zone or {}).get("box") or {}).items():
        for sign, side in ((1, "up"), (-1, "down")):
            key = f"{param} {'+' if sign > 0 else '-'}"
            edge = edges.get(key) or {}
            out[key] = {"lo": float(edge.get("lo", extent.get(side) or 0.0) or 0.0),
                        "hi": None if edge.get("hi") is None else float(edge["hi"])}
    return out


def zones(state: dict | None) -> list[dict]:
    out = list((state or {}).get("zones") or [])
    seen = {(z.get("centre"), z.get("ended_utc")) for z in out}
    for region in (state or {}).get("regions") or []:
        if region.get("seeded_from"):
            continue
        for zone in region.get("zones") or []:
            if (zone.get("centre"), zone.get("ended_utc")) not in seen:
                out.append(zone)
                seen.add((zone.get("centre"), zone.get("ended_utc")))
    return out


def passed_over(found: list[dict], specs: dict[str, dict]) -> dict[str, str]:
    out: dict[str, str] = {}
    for zone in found:
        out[str(zone["centre"])] = f"the centre of {zone.get('region') or zone.get('label')}"
        if zone.get("stage") == "parked":
            if zone.get("trivial"):
                out.update({str(law): f"near {zone.get('label')}, whose class does not rest on its terms"
                            for law in zone.get("near") or [] if str(law) not in out})
            continue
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
    for zone in mapped:
        out.update({str(law): f"read alike to the centre of {zone.get('region') or zone.get('label')}"
                    for law in zone.get("members") or [] if str(law) not in out})
    return out


def awaited(state: dict, current: dict) -> list[tuple[str, str, int, str]]:
    search = current["search"]
    campaign = str((state.get("campaigns") or {}).get(EDGES) or "")
    stage, out = search.get("stage"), []
    if search.get("centre") is None:
        out.append((str(current["of"]), str(current["law"]), JUDGE_N, "its own reading"))
    if stage == KNOCKOUTS:
        if (search.get("centre") or {}).get("read_in") is None:
            out.append((campaign, str(current["law"]), JUDGE_N, "its centre beside its terms switched off"))
        out += [(campaign, str(e["law"]), JUDGE_N, "a term switched off") for e in search["off"].values()
                if e.get("law") and e.get("verdict") is None]
        return out
    out += [(str(m["campaign"]), str(law), JUDGE_N, "a law of its zone") for law, m in search["members"].items()
            if m.get("verdict") is None and m.get("near")]
    if stage == STEPPING:
        if (search.get("centre") or {}).get("read_in") is None:
            out.append((campaign, str(current["law"]), JUDGE_N, "its centre beside its steps"))
        out += [(campaign, str(e["law"]), JUDGE_N, "a term switched off") for e in search["off"].values()
                if e.get("law") and e.get("verdict") is None]
        out += [(campaign, str(step["law"]), JUDGE_N, "a step") for line in search["lines"].values()
                if not line.get("done") for step in line["steps"].values() if step.get("verdict") is None]
    if stage == CONFIRMING:
        n = int(search["confirm_n"])
        if not search.get("centre_at_confirm"):
            out.append((campaign, str(current["law"]), n, "its centre at the confirm size"))
        out += [(campaign, str(law), n, "an edge") for e in search["edges"].values() if e.get("held") is None
                for law in (e.get("lo_law"), e.get("hi_law")) if law]
        out += [(campaign, str(e["follow"]["law"]), n, "an edge followed") for e in search["edges"].values()
                if (e.get("follow") or {}).get("law") and e["follow"].get("verdict") is None]
    return out


def waits_on(repo, state: dict, current: dict) -> dict:
    found = awaited(state, current)
    laws = sorted({(campaign, law) for campaign, law, _n, _what in found})
    running = queued = 0
    for campaign, law in laws:
        for row in repo.conn.execute(
                "SELECT status, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' "
                "AND status IN ('queued','leased') GROUP BY status", (campaign, law)).fetchall():
            if str(row["status"]) == "leased":
                running += int(row["c"] or 0)
            else:
                queued += int(row["c"] or 0)
    parts: dict[str, int] = {}
    for _campaign, _law, _n, what in found:
        parts[what] = parts.get(what, 0) + 1
    to_n = max((n for _c, _l, n, _w in found), default=None)
    if not found:
        words = "nothing: its next stage begins at the focus's next step, within seconds"
    else:
        listed = ", ".join(f"{count} {what}{'s' if count > 1 and not what.startswith('its') else ''}"
                           for what, count in parts.items())
        runs = (f"{running} seed{'' if running == 1 else 's'} running, {queued} queued" if running or queued
                else "every seed has run and its probes are being read")
        if not running and not queued:
            first = found[0]
            cause = why_of(repo, first)
            since = (current.get("search") or {}).get("stalled_utc")
            runs = ((cause or "every seed has run and its probes are being read")
                    + (f"; waiting since {since}, given up after {wait_hours(state):g} h" if since else ""))
        words = f"{listed}, to N={int(to_n):,}: {runs}"
    return {"laws": len(laws), "parts": parts, "to_n": to_n, "running": running, "queued": queued, "words": words}


def may_step_aside(state: dict, current: dict | None) -> bool:
    search = (current or {}).get("search") or {}
    if search.get("stage") != CONFIRMING or current.get("stepped_aside_utc"):
        return False
    if len(aside(state)) >= side_by_side(state):
        return False
    edged = [key for key, line in search["lines"].items() if line.get("hi") is not None and not line.get("kinetic")]
    return bool(search.get("centre_at_confirm_in")) and all(key in search["edges"] for key in edged)


def step_aside(repo, state: dict, current: dict) -> bool:
    from graph_scale_dynamics.operations import dex_check
    if not may_step_aside(state, current):
        return False
    current["stepped_aside_utc"] = utc_now()
    state.setdefault(ASIDE, []).append(current)
    state["current"] = None
    state["events"].append({"at": utc_now(), "law": current.get("label"), "search": "stepped aside",
                            "why": f"its {len(current['search']['edges'])} edges are being read at "
                                   f"N={int(current['search']['confirm_n']):,}; the next zone begins beside it"})
    dex_check.next_zone(repo, state)
    return True


def ended(repo, state: dict, current: dict, region: dict | None) -> dict:
    from graph_scale_dynamics.operations import dex_check
    zone = zone_of(repo, current)
    if region is not None:
        zone["region"] = region["name"]
        region.setdefault("zones", []).append(zone)
    state.setdefault("zones", []).append(zone)
    state["events"].append({"at": utc_now(), "law": current.get("label"), "zone": zone["stage"],
                            "region": zone.get("region")})
    if not current.get("stepped_aside_utc"):
        dex_check.next_zone(repo, state)
    return zone


def summary(current: dict) -> dict | None:
    search = current.get("search")
    if not search:
        return None
    kept = ("contract", "scheme", "stage", "judge_n", "confirm_n", "radius", "stands", "central", "centre",
            "centre_at_confirm",
            "edges", "benchmark", "off", "ahead", "imported", "class", "verified", "knockouts", "trivial")
    held = {key: search.get(key) for key in kept}
    held["edges"] = {key: {k: v for k, v in edge.items() if k != "forecast"} for key, edge in (search.get("edges") or {}).items()}
    return {**held, "forecast": forecasts(search), "pace": pace(search),
            "members": {law: {"near": m["near"], "verdict": m["verdict"]} for law, m in search["members"].items()},
            "lines": {k: {"param": v["param"], "sign": v["sign"], "lo": v["lo"], "hi": v["hi"], "done": v["done"],
                          "why": v.get("why"), "points": len(v["steps"]),
                          **({"kinetic": True} if v.get("kinetic") else {}),
                          **({"inessential": True} if v.get("inessential") else {}),
                          **({"peak": v["peak"]} if v.get("peak") is not None else {}),
                          "steps": {at: {"at": x["at"], "law": x.get("law"), "verdict": x.get("verdict"),
                                         "why": x.get("why"),
                                         "ahead": bool(x.get("ahead")), **({"was": x["was"]} if x.get("was") else {}),
                                         **({"curves": x["curves"]} if x.get("curves") else {}),
                                         **({"spread": x["spread"]} if x.get("spread") is not None else {}),
                                         **({"light": x["light"]["alike"]} if x.get("light") else {}),
                                         **{k: x[k] for k in ("put_utc", "read_utc") if x.get(k)}}
                                    for at, x in v["steps"].items()}}
                      for k, v in search["lines"].items()}}


__all__ = ["edges_read", "VERIFY", "on_the_record_s_seeds", "verify_campaign", "AHEAD_DEPTH", "AHEAD_RUNS", "ALIKE", "ASIDE", "read_again_in", "CONFIRM_TO", "CONTRACT", "SIDE_BY_SIDE", "ahead_depth", "aside", "awaited",
           "confirm_to", "first_steps", "followed", "forecasts", "may_step_aside", "moved_to", "planned", "side_by_side",
           "step_aside", "steps_run", "surprise_to", "told_after", "told_before", "waits_on", "INWARD", "OUTWARD", "SURPRISE_TO", "EDGES", "JUDGE_N", "KINETIC_PARAMETERS", "OTHER", "ZONE_CONTRACT", "advance",
           "ahead", "begin", "beside", "by_conditions", "by_curves", "class_of_centre", "judges", "kinetic_lines",
           "benchmark", "box", "central_spec", "edges_campaign", "ended", "equilibrium", "essential", "free_runs", "imported", "judged", "lines_for", "prior_of", "members_specs", "needs",
           "next_at", "off_key", "pace", "passed_over", "reading", "signature_of", "stage_words", "step_problem", "stepped", "summary", "within", "zone_of",
           "zones", "KNOCKOUTS", "TRIVIAL_KINDS", "knocked", "trivial", "trivial_kinds", "trivial_words"]
