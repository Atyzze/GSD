from __future__ import annotations

from graph_scale_dynamics.operations import failures

from graph_scale_dynamics.db.control_documents import study_mutation

from graph_scale_dynamics.db.control_documents import ControlDocument

import hashlib
import json
import time
from copy import deepcopy
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.operations import focus_regions as R
from graph_scale_dynamics.operations import law_code as LC
from graph_scale_dynamics.scheduling.work_groups import BEHIND

CONTRACT = "gsd-focus-1"
FLAG = "study_focus"
IN_ROWS = "in_rows"
ROWS = ("class_pushes", "depths", "dex_check", "dex_groups", "done", "events", "hits", "lists", "names", "own_kinds",
        "passed_over", "pushed", "pushed_done", "region_of", "regions", "regions_let_go", "register", "scouts", "seeded",
        "universality", "zones", "zones_chosen")
PLAN = "graph_scale_dynamics/resources/readings/focus_plan_1.json"
KIND = "focus"
NEIGHBOURS, DEPTH, SEEDS = "N", "D", "S"
GROUP_OF = {NEIGHBOURS: NEIGHBOURS, SEEDS: NEIGHBOURS, DEPTH: DEPTH}
NEIGHBOURHOOD, BOUNDARIES, MAPPED, UNCONFIRMED, INVALIDATED, PARKED = (
    "neighbourhood", "boundaries", "mapped", "unconfirmed", "invalidated", "parked")
ENDED = (MAPPED, UNCONFIRMED, INVALIDATED, PARKED)
ROBUST, ITS_SEEDS, ITS_DIGITS = "robust", "its seeds", "its exact parameters"
DOS = ("start", "law", "skip", "back", "stop", "settings", "split", "run_on", "seed", "lean", "order", "push", "unpush",
       "push_move", "push_past", "push_to", "more_seeds", "let_press_pause")
QUEUE_LENGTH = 100
FOCUS_LIST = "focus"
LIST_SHOWN = 10
DEFAULT_WORKERS = 16
FIRST_LEAN = 0.5
TYPE_WORDS = "law-type-2"
KNOCKOUT = "term off"
MAPPED_PER_TYPE = 3
KNOWN_FROM_THE_TABLE = 1
INTERVAL_SECONDS = 60.0
SEARCHING_INTERVAL_SECONDS = 5.0
FAILED_FLAG = "study_focus_failed"
PARTS_FLAG = "study_focus_parts_failing"
FAILED_BEFORE_FLAG = "study_focus_failed_before"
TYPICAL_EVERY_SECONDS = 300.0
BY_SCORE, BY_BUNDLE, BY_OUTLIER, BY_OPERATOR, BY_ZONE = "score", "bundle", "outlier", "operator", "zone"
OWN_CAMPAIGN, SEEDS_CAMPAIGN = "its own campaign", "its seeds' campaign"
SET_ASIDE_WHY = "an outlier set aside: a scoring law waits, and outliers come only once every scoring law is mapped"
_LAST: dict[str, float] = {}
_TOOK: dict[str, float] = {}
STEP_SHARE = 0.2


def plan(tree=None) -> dict:
    from graph_scale_dynamics.resources import committed
    return json.loads(committed.resolve(PLAN, tree).read_text(encoding="utf-8"))


def stored(repo) -> tuple[str, dict[str, str]]:
    read = getattr(repo, "study_state", None)
    if callable(read):
        return read(FLAG)
    return repo.get_flag(FLAG, "") or "", {}


def load(repo) -> dict | None:
    flag, rows = stored(repo)
    try:
        state = json.loads(flag or "null")
    except (TypeError, ValueError):
        return None
    if isinstance(state, dict) and IN_ROWS in state:
        named = list(state.pop(IN_ROWS) or [])
        missing = sorted(set(named) - set(rows))
        if missing:
            raise RuntimeError(f"the study's state names rows its database does not hold: {', '.join(missing)}")
        for key in named:
            state[key] = json.loads(rows[key])
    return coded(state) if isinstance(state, dict) and state.get("contract") == CONTRACT else None


def coded(state: dict) -> dict:
    study = state.get("study")

    def put(entry) -> None:
        if isinstance(entry, dict) and entry.get("label") is not None:
            entry["label"] = LC.upgraded(entry["label"], study)

    put(state.get("current"))
    put(state.get("depth_now"))
    for entry in state.get("aside") or []:
        put(entry)
    for name in ("contenders", "depths", "inside", "skipped", "depth_done", "set_aside"):
        for entry in (state.get(name) or {}).values():
            put(entry)
    for entry in list(state.get("done") or []) + list(state.get("queue") or []):
        put(entry)
    for rows in (state.get("lists") or {}).values():
        for entry in rows or []:
            put(entry)
    for region in list(state.get("regions") or []) + list(state.get("regions_let_go") or []):
        if not region.get("seeded_from") and "labels" in region:
            region["labels"] = [LC.upgraded(label, study) for label in region["labels"] or []]
        if not region.get("seeded_from") and "cores" in region:
            region["cores"] = {LC.upgraded(k, study): v for k, v in (region["cores"] or {}).items()}
    return state


def save(repo, state: dict) -> None:
    from graph_scale_dynamics.observability import schemes
    schemes.keep(repo, state)
    keep = getattr(repo, "save_study_state", None)
    if not callable(keep):
        repo.set_flag(FLAG, json.dumps(state, sort_keys=True, separators=(",", ":")))
        return
    rows = {key: json.dumps(state[key], sort_keys=True, separators=(",", ":")) for key in ROWS if key in state}
    steering = {key: value for key, value in state.items() if key not in rows}
    steering[IN_ROWS] = sorted(rows)
    keep(FLAG, json.dumps(steering, sort_keys=True, separators=(",", ":")), rows, ROWS)


def plan_for(tree, study) -> dict:
    from graph_scale_dynamics.operations import study_design as SD
    found = plan(tree)
    design = SD.design_for(tree, str(study)) or {}
    for section, values in (design.get("focus_plan") or {}).items():
        found[section] = dict(found.get(section) or {}, **values)
    return found


def graph_number(repo, campaign_id: str, law: str) -> int | None:
    row = repo.conn.execute(
        "SELECT MIN(graph_ordinal) AS g FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' "
        "AND graph_ordinal IS NOT NULL", (str(campaign_id), str(law))).fetchone()
    return None if row is None or row["g"] is None else int(row["g"])


def _of_chosen_starts(repo, body: dict) -> bool:
    from graph_scale_dynamics.operations import chosen_starts, push_ladder
    state = load(repo) or {}
    camp = ((state.get("campaigns") or {}).get(push_ladder.PUSH) or body.get("campaign")
            or next(iter(own_campaigns(repo, str(state.get("study")))), None))
    full = chosen_starts.names_of(((repo.campaign(str(camp)) if camp else None) or {}).get("spec"))
    return chosen_starts.chosen_of(full, body.get("starts")) is not None


def label(repo, campaign_id: str, law: str, known: dict | None = None) -> str:
    return LC.code(LC.study_of(repo, campaign_id, known), campaign_id, graph_number(repo, campaign_id, law), law)


def recoded(repo, state: dict) -> int:
    known: dict = {}
    changed = 0

    names = state.get("names") or {}

    def fresh(law, entry) -> None:
        nonlocal changed
        if not law or not isinstance(entry, dict) or not entry.get("label"):
            return
        if str(law) in names:
            if entry["label"] != names[str(law)]:
                entry["label"] = names[str(law)]
                changed += 1
            return
        parsed = LC.parse(entry["label"])
        if parsed is None or parsed["graph"] is not None:
            return
        graph = graph_number(repo, str(parsed["campaign"]), str(law))
        if graph is not None:
            entry["label"] = LC.code(LC.study_of(repo, parsed["campaign"], known), parsed["campaign"], graph, str(law))
            changed += 1

    for name in ("pushed", "pushed_done", "aside"):
        for entry in state.get(name) or []:
            fresh(entry.get("law"), entry)
    for name in ("contenders", "depths"):
        for law, entry in (state.get(name) or {}).items():
            fresh(law, entry)
    fresh((state.get("depth_now") or {}).get("law"), state.get("depth_now"))
    searches = [state.get("current")] + list(state.get("aside") or []) + list(state.get("done") or [])
    centrals = [(entry.get("search") or {}).get("central") for entry in searches if entry]
    centrals += [zone.get("central") for zone in state.get("zones") or []]
    centrals += [zone.get("central") for region in state.get("regions") or [] for zone in region.get("zones") or []]
    for central in centrals:
        fresh((central or {}).get("law"), central)
    return changed


BY_HAND = "by_hand"
BY_HAND_WORDS = ("this study runs the laws its design lists: it takes no zone, pushes no law and reads no central law by "
                 "itself; a press on a law's page runs first")
HOME_ORDER = {"blind": 0, "listed": 0, "seed": 1, "map": 2, "perturb": 2, NEIGHBOURS: 3, SEEDS: 4, DEPTH: 5}


def home_campaign(repo, campaigns) -> str | None:
    def rank(campaign_id: str):
        spec = (repo.campaign(str(campaign_id)) or {}).get("spec") or {}
        design = spec.get("study_design") or {}
        part = (design.get("focus") or {}).get("part") if design.get("kind") == KIND else design.get("kind")
        controls = str(spec.get("name") or "") == "campaign-standing-controls"
        return (9 if controls else HOME_ORDER.get(part, 6), _number(campaign_id), str(campaign_id))
    found = sorted((str(c) for c in campaigns or []), key=rank)
    return found[0] if found else None


def own_campaigns(repo, study: str) -> list[str]:
    out = []
    for campaign in repo.all_campaigns():
        design = (campaign.get("spec") or {}).get("study_design") or {}
        if str(design.get("study")) == str(study) and design.get("kind") != KIND:
            out.append(str(campaign["campaign_id"]))
    return out


def _number(text) -> float:
    return float(text) if str(text).isdigit() else float("inf")


def read_here(repo, campaign_id: str, read_n: int) -> set[str]:
    return {str(row["candidate_id"]) for row in repo.conn.execute(
        "SELECT candidate_id FROM engine_decisions_latest WHERE campaign_id=? AND at_n>=?",
        (str(campaign_id), int(read_n))).fetchall()}


def best(repo, study: str, state: dict | None = None) -> list[dict]:
    from graph_scale_dynamics.observability import score_board
    from graph_scale_dynamics.operations import study_seed
    if state is None and callable(getattr(repo, "get_flag", None)):
        state = load(repo)
    standing, gone = study_seed.standing(state), study_seed.let_go(state)
    seeded_in = study_seed.campaign_of(state)
    found = []
    for campaign_id in own_campaigns(repo, study):
        for law, score in (score_board.board(repo, campaign_id).get("scores") or {}).items():
            if int(score.get("score") or 0) <= 0 or (campaign_id == seeded_in and str(law) in gone):
                continue
            entry = {"candidate_id": str(law), "campaign": campaign_id, "score": int(score["score"])}
            if campaign_id == seeded_in and str(law) in standing:
                entry["origin"] = standing[str(law)]
            found.append(entry)
    if standing and seeded_in is not None:
        here = {e["candidate_id"] for e in found if e["campaign"] == seeded_in}
        read_n = int(((state or {}).get("plan") or plan())["neighbourhood"]["read_n"])
        read = read_here(repo, seeded_in, read_n)
        for law, origin in standing.items():
            if law not in here and law not in read and law not in gone:
                found.append({"candidate_id": law, "campaign": seeded_in, "score": int(origin.get("score") or 0),
                              "origin": origin, "standing": "bundle"})
    known: dict = {}
    for entry in found:
        entry["graph"] = graph_number(repo, entry["campaign"], entry["candidate_id"])
        entry["label"] = LC.code(LC.study_of(repo, entry["campaign"], known), entry["campaign"], entry["graph"],
                                 entry["candidate_id"])
    return sorted(found, key=lambda e: (-e["score"], _number(e["campaign"]),
                                        e["graph"] if e["graph"] is not None else float("inf"), e["candidate_id"]))


def _rows(repo, campaign_id: str, law: str) -> tuple[list[dict], list | None]:
    from graph_scale_dynamics.operations.law_reading import LawReading
    read = LawReading.load(repo, campaign_id, law)
    return list(read.rows), read.starts


def _kinds_of(rows: list[dict], starts) -> dict[int, str]:
    from graph_scale_dynamics.operations.law_reading import LawReading
    return LawReading(tuple(rows), starts).kinds()


def kinds(repo, campaign_id: str, law: str, *, whole: int | None = None) -> dict[int, str]:
    from graph_scale_dynamics.operations.law_reading import LawReading
    rows, starts = _rows(repo, campaign_id, law)
    return _kinds_of(list(LawReading(tuple(rows), starts).at_least(whole).rows), starts)


def kinds_so_far(repo, campaign_id: str, law: str, seeds: int) -> dict[str, str]:
    return {str(n): k for n, k in sorted(kinds(repo, campaign_id, law, whole=int(seeds)).items())}


def seed_kinds(repo, campaign_id: str, law: str) -> dict[int, dict[int, str]]:
    from graph_scale_dynamics.operations.law_reading import LawReading
    return LawReading.load(repo, campaign_id, law).seed_kinds()


def decided_past(repo, campaign_id: str, law: str, read_n: int) -> bool:
    row = repo.conn.execute("SELECT at_n FROM engine_decisions_latest WHERE campaign_id=? AND candidate_id=?",
                            (str(campaign_id), str(law))).fetchone()
    return row is not None and row["at_n"] is not None and int(row["at_n"]) >= int(read_n)


def verdict(repo, campaign_id: str, law: str, read_n: int) -> str | None:
    from graph_scale_dynamics.operations import study_map
    finished = study_map.decided(repo, campaign_id, law)
    if not finished and not decided_past(repo, campaign_id, law, read_n):
        return None
    found = kinds(repo, campaign_id, law)
    if int(read_n) in found:
        return found[int(read_n)]
    if not finished:
        return None
    row = repo.conn.execute("SELECT rule,at_n FROM engine_decisions_latest WHERE campaign_id=? AND candidate_id=?",
                            (str(campaign_id), str(law))).fetchone()
    return stopped_words(None if row is None else dict(row))


def stopped_words(row: dict | None) -> str:
    if row is None or not row.get("rule"):
        return "stopped"
    return f"stopped: {row['rule']}" if row.get("at_n") is None else f"stopped: {row['rule']} at {int(row['at_n']):,}"


def by_hand(state: dict | None) -> bool:
    from graph_scale_dynamics.operations import zone_search
    return bool(zone_search.planned(state, BY_HAND, False))


def draws_none(tree, study: str) -> bool:
    from graph_scale_dynamics.operations import study_design as SD
    design = SD.design_for(tree, str(study))
    return design is not None and not design.get("campaigns") and SD.dex_entry(design) is not None


def _design_for(repo, study: str, holder_campaign: str | None, tree: Path) -> tuple[dict, int]:
    from graph_scale_dynamics.operations import study_design as SD
    designed = (((repo.campaign(str(holder_campaign)) or {}).get("spec") or {}).get("study_design") or {}
                if holder_campaign is not None else {})
    design = SD.design_for(tree, str(study))
    if design is None:
        raise ValueError(f"this tree holds no design for study {study}")
    if designed.get("design_sha256") and design["sha256"] != designed["design_sha256"]:
        raise ValueError(f"study {study}'s design in this tree ({design['sha256'][:12]}) is not the one campaign "
                         f"{holder_campaign} was made with ({str(designed['design_sha256'])[:12]})")
    return design, int(designed.get("campaign") or 0)


def _laddered(spec: dict, design: dict, deep: list[int], seeds: int) -> dict:
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.scheduling.ladder_spec import engine_ladder
    base_sizes = [int(n) for n in design["ladder"]["base"]]
    policy = Policy.from_spec(spec)
    budgets = {int(n): int(units) for n, units in design["ladder"].get("budgets") or []}
    return engine_ladder(spec, base_sizes=base_sizes, deep_sizes=deep, seeds=int(seeds),
                         budgets={n: budgets.get(n, policy.work_budget(n)) for n in base_sizes + deep},
                         audit_fraction=float(policy.audit_fraction))


def campaign_specs(repo, study: str, holder_campaign: str | None, found_plan: dict, tree: Path) -> dict[str, dict]:
    from graph_scale_dynamics.operations import study_design as SD
    design, index = _design_for(repo, study, holder_campaign, tree)
    base = json.loads((Path(tree) / "graph_scale_dynamics" / "resources" / "configs" / "campaign_engine_survey.json")
                      .read_text(encoding="utf-8"))
    base = SD.without_terms(design, base, log=lambda *_: None)
    around = SD.campaign_spec(design, base, SD.around_the_draw(SD.entry_of(design, index)), index)
    read_n = int(found_plan["neighbourhood"]["read_n"])
    seeds = int(design["ladder"]["seeds"])
    upto = [int(n) for n in design["ladder"]["deep"] if int(n) <= read_n]
    wanted = depth_wanted(found_plan)
    shapes = {NEIGHBOURS: (upto, seeds, "its best laws' neighbourhoods"),
              SEEDS: (upto, seeds * int(found_plan["seeds"]["times"]), "its best laws on more seeds"),
              DEPTH: ([int(n) for n in design["ladder"]["deep"]] + [int(n) for n in found_plan["depth"]["beyond"]],
                      wanted["seeds"] or seeds, "its best laws' depth")}
    out = {}
    for name, (deep, count, words) in shapes.items():
        spec = deepcopy(around)
        spec["proposer"] = {"pool_min": 1}
        spec["search_policy"] = {"contract": "gsd-hand-1", "kind": "hand"}
        part = {"contract": CONTRACT, "plan": PLAN, "part": name}
        if name == DEPTH and wanted["memory_share"]:
            part["memory_share"] = wanted["memory_share"]
        spec["study_design"] = dict(spec["study_design"], kind=KIND, group=GROUP_OF[name], campaign=None,
                                    focus=part)
        spec["name"] = f"study {study}: {words} (group {GROUP_OF[name]})"
        spec["description"] = f"{spec['name']}; {found_plan['asked']}"
        out[name] = _laddered(spec, design, deep, count)
    out[DEPTH]["engine"]["policy"]["let_through_from"] = 2 * max(out[DEPTH]["ladder"])
    return out


def _seed(*parts) -> int:
    return int(hashlib.sha256(":".join(str(p) for p in parts).encode("utf-8")).hexdigest(), 16) % (2 ** 63)


def _insert(repo, campaign_id: str, spec: dict) -> str:
    from graph_scale_dynamics.operations import study_map
    if str((repo.campaign(str(campaign_id)) or {}).get("status") or "") not in ("active", "paused"):
        repo.set_campaign_status(str(campaign_id), "active")
    return study_map._insert(repo, str(campaign_id), spec)


def _spec_of(repo, campaign_id: str, law: str) -> dict:
    return (repo.candidate(str(law), str(campaign_id)) or {}).get("spec") or {}


def limits_of(state: dict, centre: dict | None) -> tuple[int, list[str] | None]:
    from graph_scale_dynamics.scheduling.campaign import around
    return around(int(state["complexity_budget"]), state.get("whitelist"), centre)


def neighbours(state: dict, law: str, spec: dict, radii: list) -> tuple[list[dict], list[dict]]:
    from graph_scale_dynamics.research import perturb as P
    out, refused = [], []
    budget, whitelist = limits_of(state, spec)
    for radius, count in radii:
        try:
            found = P.variants(spec, law, salt=f"focus {state['study']}", radii=(float(radius),),
                               per_radius=int(count), complexity_budget=budget, whitelist=whitelist)
        except ValueError as exc:
            refused.append({"radius": float(radius), "why": str(exc)})
            continue
        out += [{"how": "neighbour", "radius": f["radius"], "index": f["index"], "spec": f["spec"]} for f in found]
    return out, refused


def knockouts(state: dict, spec: dict) -> tuple[list[dict], list[dict]]:
    from graph_scale_dynamics.dsl import dsl
    terms = list((spec or {}).get("terms") or [])
    out, refused = [], []
    budget, whitelist = limits_of(state, spec) if terms else (0, None)
    for place, term in enumerate(terms):
        name = R.term_name(term)
        child = dict(spec, terms=[t for i, t in enumerate(terms) if i != place])
        problems = dsl.validate(child, complexity_budget=budget,
                                operator_whitelist=whitelist) if child["terms"] else ["no term left"]
        if problems:
            refused.append({"term": name, "why": "; ".join(str(p) for p in problems)[:200]})
            continue
        out.append({"how": KNOCKOUT, "term": name, "spec": dsl.normalize(child)})
    return out, refused


def early_call(repo, state: dict, current: dict, verdicts: dict) -> dict | None:
    from graph_scale_dynamics.observability import law_kind
    at_n = current.get("identified_from")
    read_n = int(state["plan"]["neighbourhood"]["read_n"])
    if at_n is None or int(at_n) >= read_n:
        return None
    early = current.setdefault("early", {})
    for law, point in current["points"].items():
        if law in early or point.get("how") != "neighbour" or verdicts.get(law) is None:
            continue
        early[law] = law_kind.at(kinds(repo, state["campaigns"][NEIGHBOURS], law), int(at_n))
    read = [law for law in early if verdicts.get(law) is not None]
    return {"at_n": int(at_n), "of": len(read), "agreed": sum(1 for law in read if early[law] == verdicts[law])}


def terms_read(current: dict, verdicts: dict) -> dict[str, dict]:
    out = {}
    for law, point in current["points"].items():
        if point.get("how") != KNOCKOUT:
            continue
        seen = verdicts.get(law)
        out[point["term"]] = {"law": law, "kind": seen,
                              "load_bearing": None if seen is None or current.get("kind") is None
                              else seen != current["kind"]}
    return out


def core_of(found: dict[str, dict]) -> list[str] | None:
    if not found or any(row["load_bearing"] is None for row in found.values()):
        return None
    return sorted(term for term, row in found.items() if row["load_bearing"])


def _add(repo, state: dict, current: dict, points: list[dict]) -> int:
    for point in points:
        law = _insert(repo, state["campaigns"][NEIGHBOURS], point["spec"])
        current["points"].setdefault(law, {k: v for k, v in point.items() if k != "spec"})
    return len(points)


def contenders(repo, state: dict, ranked: list | None = None) -> list[str]:
    from graph_scale_dynamics.operations import study_seed
    ranked = best(repo, state["study"]) if ranked is None else ranked
    gone, seeded_in = study_seed.let_go(state), study_seed.campaign_of(state)
    for law in [law for law, e in state["contenders"].items() if law in gone and str(e.get("of")) == str(seeded_in)]:
        state["contenders"].pop(law)
    from graph_scale_dynamics.operations import push
    current = state.get("current") or {}
    scoring = {e["candidate_id"] for e in ranked} | set(push.laws(state)) | set(push.central(state))
    for entry in push.entries(state):
        state["contenders"].setdefault(entry["law"], {"of": entry["of"], "label": entry.get("label"),
                                                      "joined_utc": entry.get("since") or utc_now(), "pushed": True})
    for law in [law for law in state["contenders"] if law not in scoring and law != current.get("law")]:
        state["contenders"].pop(law)
        state["events"].append({"at": utc_now(), "depth_dropped": law[:12], "why": "it no longer scores and is not in focus"})
    wanted = list(ranked)[:int(state["plan"]["depth"]["contenders"])]
    if current.get("law") and all(e["candidate_id"] != current["law"] for e in wanted):
        wanted.append({"candidate_id": current["law"], "campaign": current["of"], "score": current.get("score")})
    added = []
    for entry in wanted:
        if entry["candidate_id"] in state["contenders"]:
            continue
        state["contenders"][entry["candidate_id"]] = {"of": entry["campaign"], "score": entry.get("score"),
                                                      "label": label(repo, entry["campaign"], entry["candidate_id"]),
                                                      "joined_utc": utc_now(),
                                                      **({"origin": entry["origin"]} if entry.get("origin") else {})}
        added.append(entry["candidate_id"])
    return added


def confirmed_at(found_plan: dict, rows: dict | None):
    p = found_plan["neighbourhood"]
    least, most = float(p["lines_from_radius"]), float(p["confirm_radius"])
    for radius, row in sorted((rows or {}).items(), key=lambda kv: -float(kv[0])):
        if not least - 1e-15 <= float(radius) < most - 1e-15:
            continue
        if row["waiting"]:
            return None
        if row["alike"] / max(1, row["laws"]) >= float(p["confirm_share"]):
            return float(radius)
    return False


def alike_to(found_plan: dict, rows: dict | None) -> float | None:
    least = float(found_plan["neighbourhood"]["lines_from_radius"])
    out = None
    for radius, row in sorted((rows or {}).items(), key=lambda kv: float(kv[0])):
        if float(radius) < least - 1e-15:
            continue
        if row["other"] or row["waiting"]:
            break
        out = float(radius)
    return out


def inside(repo, state: dict, entry: dict) -> dict | None:
    from graph_scale_dynamics.research import neighbourhood as N
    read_n = int(state["plan"]["neighbourhood"]["read_n"])
    share = float(state["plan"]["next"]["inside_share"])
    from graph_scale_dynamics.operations import study_seed
    kind, spec, off = None, None, study_seed.bundles_let_go(state)
    for done in state["done"]:
        reach = done.get("alike_to") or done.get("confirmed_at")
        if done.get("stage") != MAPPED or not reach or done.get("seeded") in off:
            continue
        if spec is None:
            spec = _spec_of(repo, entry["campaign"], entry["candidate_id"])
            kind = verdict(repo, entry["campaign"], entry["candidate_id"], read_n)
        if kind != done.get("kind"):
            continue
        far = N.distance(_spec_of(repo, done["of"], done["law"]), spec)
        if far is not None and far <= share * float(reach):
            return {"region_of": done.get("label"), "region": R.name_of(state, done["law"]),
                    "distance": round(far, 6), "alike_to": reach}
    return None


def type_of(repo, state: dict, campaign_id: str, law: str) -> str | None:
    from graph_scale_dynamics.observability import law_status
    from graph_scale_dynamics.operations.law_reading import LawReading
    from graph_scale_dynamics.operations import study_map
    if state.get("types_by") != TYPE_WORDS:
        state["types"], state["types_by"] = {}, TYPE_WORDS
    kept = state.setdefault("types", {})
    if law in kept:
        return kept[law]
    if not callable(getattr(repo, "measurements", None)):
        return None
    read_n = int(state["plan"]["neighbourhood"]["read_n"])
    reading = LawReading.load(repo, campaign_id, law)
    chains = reading.chains()
    found = law_status.phenotype(chains, at_n=read_n)
    if study_map.decided(repo, campaign_id, law) and found.get("at_n") is not None:
        kept[law] = found.get("type")
        state.setdefault("identified", {})[law] = identified_from(reading.kinds())
    return found.get("type")


def identified_from(found: dict[int, str]) -> int | None:
    if not found:
        return None
    sizes = sorted(int(n) for n in found)
    last = found[sizes[-1]]
    earliest = sizes[-1]
    for n in reversed(sizes):
        if found[n] != last:
            break
        earliest = n
    return earliest


def known_types(state: dict, also=()) -> dict[str, int]:
    from graph_scale_dynamics.observability import law_status
    known: dict[str, int] = {}
    for entry in state.get("done") or []:
        if entry.get("stage") == MAPPED and entry.get("type"):
            known[entry["type"]] = known.get(entry["type"], 0) + 1
    for found in {t for t in also if t} | set((state.get("types") or {}).values()) | set(known):
        if law_status.known_from_the_table(found):
            known[found] = known.get(found, 0) + KNOWN_FROM_THE_TABLE
    return known


def suggested(repo, state: dict, free: list[dict]) -> list[dict]:
    if not free:
        return []
    few = int(state["plan"]["next"].get("mapped_per_type", MAPPED_PER_TYPE))
    types = [type_of(repo, state, e["campaign"], e["candidate_id"]) for e in free]
    known = known_types(state, types)
    hand = {law: place for place, law in enumerate((state.get("order") or {}).get(FOCUS_LIST) or [])}
    keyed = sorted(range(len(free)), key=lambda i: (hand.get(free[i]["candidate_id"], len(hand)),
                                                    min(few, known.get(types[i] or "", 0)), i))
    return [free[i] for i in keyed]


def free_laws(repo, state: dict, ranked: list[dict]) -> list[dict]:
    from graph_scale_dynamics.operations import dex_groups
    from graph_scale_dynamics.operations import dex_check
    if dex_check.zones_only(state):
        return []
    seen = ({entry["law"] for entry in state["done"]} | set(state.get("inside") or {})
            | set(state.get("skipped") or {}) | {(state.get("current") or {}).get("law")}
            | set(dex_groups.zone_of(state)) | set(dex_check.cannot(state)))
    return [entry for entry in ranked if entry["candidate_id"] not in seen]


def lists_of(repo, state: dict, ranked: list[dict]) -> dict[str, list[dict]]:
    def row(entry: dict) -> dict:
        law = entry["candidate_id"]
        return {"law": law, "campaign": entry["campaign"], "label": entry.get("label"), "score": entry.get("score"),
                "type": (state.get("types") or {}).get(law),
                "identified_from": (state.get("identified") or {}).get(law),
                "placed": law in ((state.get("order") or {}).get(FOCUS_LIST) or []),
                "in_depth": law in state.get("contenders", {}),
                **({"origin": entry["origin"]} if entry.get("origin") else {}),
                **({"standing": entry["standing"]} if entry.get("standing") else {})}
    return {FOCUS_LIST: [row(e) for e in suggested(repo, state, free_laws(repo, state, ranked))[:LIST_SHOWN]]}


@study_mutation
def reorder(repo, which: str, given: str, move: str) -> dict:
    state = _loaded(repo)
    if which != FOCUS_LIST:
        raise ValueError(f"the list the operator orders is {FOCUS_LIST}")
    orders = state.setdefault("order", {})
    if move == "reset":
        orders.pop(which, None)
        state["events"].append({"at": utc_now(), "order": which, "reset": True})
        save(repo, state)
        return state
    shown = [entry["law"] for entry in (state.get("lists") or {}).get(which) or []]
    law = next((x for x in shown if x.startswith(str(given or "").strip()) and given), None)
    if law is None:
        raise ValueError(f"{given!r} is not on the {which} list as the page last read it")
    order = list(orders.get(which) or [])
    order += [x for x in shown if x not in order]
    place = order.index(law)
    if move not in ("up", "down", "top"):
        raise ValueError("move is up, down, top or reset")
    order.pop(place)
    order.insert(0 if move == "top" else max(0, place - 1) if move == "up" else min(len(order), place + 1), law)
    orders[which] = order
    state["events"].append({"at": utc_now(), "order": which, "law": law, "move": move})
    save(repo, state)
    return state


def _lean(repo, state: dict, share) -> None:
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.scheduling import work_groups, worker_count
    focus_share = _bounded(share, 0.0, 1.0, "the focus's share")
    state["lean"] = {"focus": focus_share, "at": utc_now()}
    state["events"].append({"at": utc_now(), "lean": focus_share})
    if focus_share <= 0.0:
        for campaign_id in every_campaign(state):
            control.pause(repo, campaign_id, reason="the focus slid to the blind draw")
        state["stopped"] = True
        work_groups.set_shares(repo, {work_groups.BLIND: 1.0})
        return
    if state.get("stopped"):
        for campaign_id in every_campaign(state):
            control.resume(repo, campaign_id, reason="the focus given a share again")
        state["stopped"] = False
    workers = worker_count.wanted(repo.get_flag(worker_count.FLAG, ""), DEFAULT_WORKERS) or DEFAULT_WORKERS
    one = 1.0 / max(2, workers)
    work_groups.set_shares(repo, {work_groups.BLIND: (1.0 - focus_share) * (1.0 - one),
                                  NEIGHBOURS: focus_share * (1.0 - one), DEPTH: one})


@study_mutation
def lean(repo, share) -> dict:
    state = _loaded(repo)
    _lean(repo, state, share)
    save(repo, state)
    return state


def zone_entry(repo, state: dict, zone: dict) -> dict:
    law, campaign_id = str(zone["centre"]), str(zone["campaign"])
    here = next((e for e in best(repo, state["study"], state) if e["candidate_id"] == law), None)
    return {"candidate_id": law, "campaign": campaign_id,
            "score": (here or {}).get("score", (zone.get("chosen") or {}).get("best")),
            "chosen_by": BY_ZONE, "zone": {k: zone.get(k) for k in ("code", "why", "radius", "at")}}


def _chosen(repo, state: dict, law: str | None, ranked: list | None = None) -> dict | None:
    from graph_scale_dynamics.operations import dex_check
    if not law and (by_hand(state) or dex_check.waiting(state)):
        return None
    zone = dex_check.taken(state) if not law else None
    if zone is not None:
        return zone_entry(repo, state, zone)
    if not law and state.get("aside"):
        return None
    if not law and dex_check.zones_only(state):
        return None
    ranked = best(repo, state["study"]) if ranked is None else ranked
    if not law:
        from graph_scale_dynamics.operations import dex_groups
        seen = ({entry["law"] for entry in state["done"]} | set(state.setdefault("inside", {}))
                | set(state.get("skipped") or {}) | set(dex_groups.zone_of(state)) | set(dex_check.cannot(state)))
        free = []
        for entry in ranked:
            if entry["candidate_id"] in seen:
                continue
            found = inside(repo, state, entry)
            if found is None:
                free.append(entry)
                continue
            state["inside"][entry["candidate_id"]] = dict(found, label=label(repo, entry["campaign"],
                                                                                entry["candidate_id"]))
        if not free:
            if not ranked:
                return None
            from graph_scale_dynamics.operations import outliers as OUT
            found = OUT.next_outlier(repo, state, rows_of=_rows, inside=inside, label=label)
            return None if found is None else dict(found, chosen_by=BY_OUTLIER)
        picked = suggested(repo, state, free)[0]
        return dict(picked, chosen_by=BY_BUNDLE if picked.get("standing") == "bundle" else BY_SCORE)
    found = next((e for e in ranked if e["candidate_id"].startswith(str(law)) or e.get("label") == str(law)
                  or LC.same(e.get("label"), law)), None)
    if found is not None:
        return dict(found, chosen_by=BY_OPERATOR)
    for campaign_id in own_campaigns(repo, state["study"]):
        row = repo.conn.execute("SELECT candidate_id FROM campaign_candidates WHERE campaign_id=? AND candidate_id LIKE ?",
                                (campaign_id, f"{law}%")).fetchone()
        if row is not None:
            return {"candidate_id": str(row["candidate_id"]), "campaign": campaign_id, "score": 0,
                    "chosen_by": BY_OPERATOR}
    raise ValueError(f"study {state['study']} has no law {law!r}")


CLASS_PARTS = (NEIGHBOURS, SEEDS)
SEARCH_PARTS = ("E", "V")
SHARED = "shared"
UNCLASSED = "the class of "
IN_FOCUS = "class_in_focus"


def class_key(repo, law: str, origin: str) -> str:
    from graph_scale_dynamics.operations import names
    number = names.law_numbers(repo).get(str(law))
    if number is None:
        return f"{UNCLASSED}{label(repo, origin, law)}"
    words = [key for key, held in (names.load(repo).get(names.NUMBERED) or {}).items() if int(held) == int(number)]
    return words[0] if words else f"C{int(number)}"


def class_label(repo, key: str) -> str:
    from graph_scale_dynamics.operations import names
    number = (names.load(repo).get(names.NUMBERED) or {}).get(str(key))
    return f"C{int(number)}" if number is not None else str(key)


def _held_under_its_words(held: dict, key: str, label_now: str) -> None:
    if key not in held and label_now != key and label_now in held:
        held[key] = held.pop(label_now)


def owned_by_the_class(state: dict, part: str, campaign_id: str) -> None:
    key = state.get(IN_FOCUS)
    held = (state.get("class_campaigns") or {}).get(key) if key else None
    if held is not None:
        held.setdefault("campaigns", {})[part] = str(campaign_id)


def class_campaigns(repo, state: dict, law: str, origin: str) -> dict:
    if not callable(getattr(repo, "campaign", None)) or not callable(getattr(repo, "get_flag", None)):
        return dict(state.get("class_campaigns") or {})
    from graph_scale_dynamics.operations import campaign_control as control
    held = state.setdefault("class_campaigns", {})
    if SHARED not in held:
        held[SHARED] = {"campaigns": {part: str(state["campaigns"][part]) for part in CLASS_PARTS}}
    key = class_key(repo, law, origin)
    _held_under_its_words(held, key, class_label(repo, key))
    if key.startswith(UNCLASSED):
        key = SHARED
    elif key not in held:
        first = label(repo, origin, law)
        made = {}
        for part in CLASS_PARTS:
            spec = deepcopy((repo.campaign(held[SHARED]["campaigns"][part]) or {}).get("spec") or {})
            group = spec.get("name", "").rsplit("(group ", 1)[-1].rstrip(")") if "(group " in spec.get("name", "") else part
            spec["name"] = f"study {state['study']}: {class_label(repo, key)}, its first law {first} (group {group})"
            spec["description"] = (f"{spec['name']}; the class's own campaign, its first law found in campaign "
                                   f"{origin}, where it stays")
            camp = control.create_campaign(repo, spec, search_seed=_seed(state["study"], part, key),
                                           reason=f"study {state['study']}'s focus: {part} of {key}")
            made[part] = str(camp["campaign_id"])
        held[key] = {"campaigns": made, "law": str(law), "origin": str(origin), "began_utc": utc_now()}
        state["events"].append({"at": utc_now(), "class_campaigns": key, "law": str(law), "origin": str(origin)})
    owned = {str(c) for name, kept in held.items() if name != SHARED for c in (kept.get("campaigns") or {}).values()}
    for part in SEARCH_PARTS:
        now = state["campaigns"].get(part)
        if now is not None and str(now) not in owned and part not in held[SHARED]["campaigns"]:
            held[SHARED]["campaigns"][part] = str(now)
        state["campaigns"].pop(part, None)
    for part, campaign_id in held[key]["campaigns"].items():
        state["campaigns"][part] = campaign_id
    state[IN_FOCUS] = None if key == SHARED else key
    return held


def every_campaign(state: dict) -> list[str]:
    out = [str(c) for c in (state.get("campaigns") or {}).values()]
    for held in (state.get("class_campaigns") or {}).values():
        out += [str(c) for c in (held.get("campaigns") or {}).values() if str(c) not in out]
    return out


def earlier_classes(state: dict) -> list[str]:
    now = {str(c) for c in (state.get("campaigns") or {}).values()}
    return [c for c in every_campaign(state) if c not in now]


def start_next(repo, state: dict, law: str | None = None, chosen: dict | None = None,
               ranked: list | None = None) -> dict | None:
    chosen = chosen or _chosen(repo, state, law, ranked)
    if chosen is None:
        return None
    if state.get("next_plan"):
        state["plan"] = state.pop("next_plan")
        state["events"].append({"at": utc_now(), "settings": settings_of(state["plan"])})
    if chosen.get("chosen_by") == BY_ZONE and (state.get("zone_chosen") or {}).get("centre") == chosen["candidate_id"]:
        state["zone_chosen"]["taken_utc"] = utc_now()
    holder, campaign_id = chosen["candidate_id"], chosen["campaign"]
    spec = _spec_of(repo, campaign_id, holder)
    read_n = int(state["plan"]["neighbourhood"]["read_n"])
    radii = [[float(r), int(c)] for r, c in state["plan"]["neighbourhood"]["radii"]]
    known, known_from = kind_here(repo, state, {"law": holder, "of": campaign_id}, read_n)
    current = {"law": holder, "of": campaign_id, "label": label(repo, campaign_id, holder),
               "score": chosen.get("score"), "kind": known, "kind_from": known_from,
               "stage": NEIGHBOURHOOD, "began_utc": utc_now(), "points": {}, "lines": {}, "radii": radii,
               **({"origin": chosen["origin"]} if chosen.get("origin") else {}),
               **({"standing": chosen["standing"]} if chosen.get("standing") else {}),
               **({"chosen_by": chosen["chosen_by"]} if chosen.get("chosen_by") else {}),
               **({"outlier": chosen["outlier"]} if chosen.get("outlier") else {}),
               **({"zone": chosen["zone"]} if chosen.get("zone") else {})}
    state["current"] = current
    type_of(repo, state, campaign_id, holder)
    current["identified_from"] = (state.get("identified") or {}).get(holder)
    was = str(state["campaigns"][SEEDS])
    class_campaigns(repo, state, holder, campaign_id)
    if chosen.get("chosen_by") != BY_ZONE or str(campaign_id) in (was, str(state["campaigns"][SEEDS])):
        _insert(repo, state["campaigns"][SEEDS], spec)
    if state.get("lean") is None and not state.get("stopped") and callable(getattr(repo, "set_flag", None)):
        _lean(repo, state, FIRST_LEAN)
    if chosen.get("chosen_by") == BY_ZONE:
        from graph_scale_dynamics.operations import zone_search
        zone_search.begin(repo, state, current, spec)
        contenders(repo, state, ranked)
        state["events"].append({"at": utc_now(), "began": current["label"], "search": True})
        return current
    parked = class_parked(repo, campaign_id, holder) if chosen.get("chosen_by") != BY_OPERATOR else None
    if parked is not None:
        current["class"] = parked
        _end(state, current, PARKED, f"{parked['name']}: {parked['parked']} (its class read from its own runs at "
                                     f"N={parked['at_n']:,} before any law around it was run)")
        contenders(repo, state, ranked)
        state["events"].append({"at": utc_now(), "began": current["label"], "parked": parked["name"]})
        return current
    off, kept = knockouts(state, spec)
    current["terms_kept"] = kept
    _add(repo, state, current, off)
    if off:
        current["rings_owed"] = True
    else:
        found, refused = neighbours(state, holder, spec, radii)
        current["refused"] = refused
        _add(repo, state, current, found)
    contenders(repo, state, ranked)
    state["events"].append({"at": utc_now(), "began": current["label"], "points": len(current["points"])})
    return current


def class_parked(repo, campaign_id: str, law: str) -> dict | None:
    from graph_scale_dynamics.observability import conditions as C
    from graph_scale_dynamics.operations import dex_groups, zone_search
    if getattr(repo, "conn", None) is None:
        return None
    found = dex_groups.conditions_of(repo, str(campaign_id), str(law), zone_search.JUDGE_N)
    if not found or len(found.get("starts") or {}) != len(C.ORDER):
        return None
    held = zone_search.class_of_centre({"conditions": found})
    return dict(held, at_n=zone_search.JUDGE_N) if held and held.get("parked") else None


def rings_after_knockouts(repo, state: dict, current: dict) -> int:
    from graph_scale_dynamics.operations import zone_search
    terms = current.get("terms") or {}
    if not terms or any(row.get("load_bearing") is None for row in terms.values()):
        return 0
    found = {"terms": len(terms) + len(current.get("terms_kept") or []), "read": len(terms),
             "at_n": int(state["plan"]["neighbourhood"]["read_n"]),
             "load_bearing": sorted(term for term, row in terms.items() if row["load_bearing"]),
             "null": sorted(term for term, row in terms.items() if row["load_bearing"] is False),
             "refused": sorted(str(row.get("term")) for row in current.get("terms_kept") or []), "unread": []}
    current["knockouts"] = found
    current.pop("rings_owed", None)
    state["events"].append({"at": utc_now(), "law": current["label"], "terms switched off": found["load_bearing"],
                            "null": found["null"]})
    if zone_search.trivial(found) or current.get("kind") in zone_search.trivial_kinds(state):
        _end(state, current, PARKED, zone_search.trivial_words(found, current.get("kind")))
        return 0
    rings, refused = neighbours(state, current["law"], _spec_of(repo, current["of"], current["law"]), current["radii"])
    current["refused"] = refused
    return _add(repo, state, current, rings)


@study_mutation
def begin(repo, study: str, *, law: str | None = None, tree=None) -> dict:
    from graph_scale_dynamics import PROJECT_ROOT
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.scheduling import work_groups
    tree = Path(tree) if tree is not None else Path(PROJECT_ROOT)
    state = load(repo)
    if state is not None and state.get("study") != str(study):
        raise ValueError(f"this folder's focus is on study {state['study']}")
    if state is None and law:
        _chosen(repo, {"study": str(study), "done": []}, law)
    if state is None:
        found_plan = plan_for(tree, study)
        anchor = next(iter(own_campaigns(repo, study)), None)
        if anchor is None and not draws_none(tree, study):
            raise ValueError(f"this folder holds no campaign of study {study}")
        specs = campaign_specs(repo, study, anchor, found_plan, tree)
        from graph_scale_dynamics.operations import study_design as SD
        dex_entry = SD.dex_entry(SD.design_for(tree, str(study)))
        state = {"contract": CONTRACT, "study": str(study), "plan": found_plan, "campaigns": {}, "contenders": {},
                 "dex_first": bool((dex_entry or {}).get("verified_first")),
                 "complexity_budget": int(specs[NEIGHBOURS].get("complexity_budget") or 6),
                 "whitelist": specs[NEIGHBOURS].get("operator_whitelist"), "current": None, "done": [],
                 "seeds": int(specs[DEPTH]["default_seeds"]),
                 "events": [], "began_utc": utc_now()}
        for name in (NEIGHBOURS, SEEDS):
            made = control.create_campaign(repo, specs[name], search_seed=_seed(study, name),
                                           reason=f"study {study}'s focus: {name}")
            state["campaigns"][name] = str(made["campaign_id"])
        if not work_groups.shares(repo):
            work_groups.set_shares(repo, found_plan["groups"])
        save(repo, state)
    if state.get("stopped"):
        for campaign_id in every_campaign(state):
            control.resume(repo, campaign_id, reason="the focus started again")
        state["stopped"] = False
        state["events"].append({"at": utc_now(), "stopped": False})
    current = state.get("current")
    if law or current is None or current["stage"] in ENDED:
        chosen = _chosen(repo, state, law)
        if current is not None and current["stage"] not in ENDED:
            _end(state, current, UNCONFIRMED, "set aside for another law on the operator's word")
        if current is not None:
            _finish(repo, state, current)
        if chosen is not None:
            (state.get("skipped") or {}).pop(chosen["candidate_id"], None)
            start_next(repo, state, chosen=chosen)
    if state.get("current") and not state.get("depth_now"):
        push_step(repo, state, best(repo, state["study"], state))
    save(repo, state)
    return state


def expected(own: dict[int, str], n: int) -> str | None:
    from graph_scale_dynamics.observability import law_kind
    if not own:
        return None
    return own[max(own)] if int(n) > max(own) else law_kind.at(own, int(n))


def own_kinds(repo, state: dict, law: str, campaign_id: str) -> dict[int, str]:
    from graph_scale_dynamics.operations import study_map
    kept = state.setdefault("own_kinds", {})
    if law not in kept:
        found = kinds(repo, campaign_id, law)
        if not study_map.decided(repo, campaign_id, law):
            return found
        kept[law] = {str(n): k for n, k in sorted(found.items())}
    return {int(n): k for n, k in kept[law].items()}


def depth_of(repo, state: dict, law: str, campaign_id: str) -> dict:
    read_n = int(state["plan"]["neighbourhood"]["read_n"])
    found = kinds(repo, state["campaigns"][SEEDS], law, whole=int(state["seeds"]))
    own = own_kinds(repo, state, law, campaign_id)
    read = {n: k for n, k in sorted(found.items()) if n >= read_n}
    from graph_scale_dynamics.operations import study_map
    whole = study_map.decided(repo, campaign_id, law) if own else False
    against = [n for n, k in read.items() if (whole or (own and n <= max(own))) and k != expected(own, n)]
    return {"kinds": {str(n): k for n, k in sorted(found.items())}, "deepest": max(found) if found else None,
            "own": {str(n): k for n, k in sorted(own.items())},
            "holds_to": max((n for n in read if n not in against), default=None),
            "invalidated_at": min(against) if against else None}


def seeds_of(repo, state: dict, current: dict) -> dict | None:
    from graph_scale_dynamics.observability import law_kind
    from graph_scale_dynamics.operations import study_map
    read_n = int(state["plan"]["neighbourhood"]["read_n"])
    campaign = state["campaigns"][SEEDS]
    if current.get("kind") is None or not study_map.decided(repo, campaign, current["law"]):
        return None
    own_all = seed_kinds(repo, current["of"], current["law"])
    more_all = seed_kinds(repo, campaign, current["law"])
    own = {s: law_kind.at(k, read_n) for s, k in own_all.items()}
    more = {s: law_kind.at(k, read_n) for s, k in more_all.items()}
    compared, agreed = {}, {}
    for seed, kinds_here in own_all.items():
        both = [n for n in kinds_here if n in (more_all.get(seed) or {}) and n <= read_n]
        if both:
            at = max(both)
            compared[seed] = at
            agreed[seed] = kinds_here[at] == more_all[seed][at]
    every = {**own, **more}
    return {"own": {str(s): k for s, k in sorted(own.items())}, "more": {str(s): k for s, k in sorted(more.items())},
            "compared_at": {str(s): n for s, n in sorted(compared.items())},
            "reproduced": bool(agreed) and all(agreed.values()),
            "other": sorted(s for s, k in every.items() if k != current["kind"]), "of": len(every)}


def tally(current: dict, verdicts: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}
    known = current.get("kind")
    for law, point in current["points"].items():
        if point["how"] != "neighbour":
            continue
        row = out.setdefault(f"{float(point['radius']):g}",
                             {"laws": 0, "alike": 0, "other": 0, "waiting": 0, "read": 0})
        row["laws"] += 1
        seen = verdicts.get(law)
        row["read"] += 0 if seen is None else 1
        row["waiting" if seen is None or known is None else "alike" if seen == known else "other"] += 1
    return out


def sensitivity(found_plan: dict, rows: dict, seeds: dict | None) -> dict | None:
    tiny = float(found_plan["neighbourhood"]["tiny_to"])
    small = [row for radius, row in rows.items() if float(radius) <= tiny + 1e-15]
    if seeds is None or not small or any(row["waiting"] for row in small):
        return None
    moves, other = sum(row["laws"] for row in small), sum(row["other"] for row in small)
    if seeds["other"]:
        return {"on": ITS_SEEDS, "words": f"{len(seeds['other'])} of its {seeds['of']} seeds, each read alone, read "
                f"another kind; {other} of {moves} moves of {tiny:g} or less did too"}
    if other:
        return {"on": ITS_DIGITS, "words": f"its {seeds['of']} seeds, each read alone, agree, and {other} of {moves} "
                f"moves of {tiny:g} or less read another kind"}
    return {"on": ROBUST, "words": f"its {seeds['of']} seeds, each read alone, and all {moves} moves of {tiny:g} or "
            "less read its kind"}


def _lines_for(state: dict, current: dict, verdicts: dict) -> int:
    added = 0
    least = float(state["plan"]["neighbourhood"]["lines_from_radius"])
    for law, point in current["points"].items():
        if point["how"] != "neighbour" or float(point["radius"]) < least - 1e-15 or law in current["lines"]:
            continue
        seen = verdicts.get(law)
        if seen is not None and seen != current["kind"]:
            current["lines"][law] = {"lo": 0.0, "hi": 1.0, "lo_kind": current["kind"], "hi_kind": seen,
                                     "halvings": 0, "most": int(state["plan"]["boundaries"]["halvings"]), "points": {}}
            added += 1
    return added


def _advance_lines(repo, state: dict, current: dict, verdicts: dict) -> int:
    from graph_scale_dynamics.research import neighbourhood as N
    holder_spec = _spec_of(repo, current["of"], current["law"])
    added = 0
    for partner, line in current["lines"].items():
        while not line.get("done"):
            at = N.next_point(line)
            if at is None:
                line["done"] = True
                break
            law = line["points"].get(f"{at:g}")
            if law is None:
                child = N.between(holder_spec, _spec_of(repo, state["campaigns"][NEIGHBOURS], partner), at)
                budget, whitelist = limits_of(state, holder_spec)
                problem = "no point between them" if child is None else N.valid(
                    child, complexity_budget=budget, whitelist=whitelist)
                if problem is not None:
                    line.update(done=True, why=problem)
                    break
                law = _insert(repo, state["campaigns"][NEIGHBOURS], child)
                line["points"][f"{at:g}"] = law
                current["points"].setdefault(law, {"how": "line", "partner": partner, "at": at})
                added += 1
                break
            seen = verdicts.get(law)
            if seen is None:
                break
            line.update(N.narrowed(line, at, seen))
    return added


def _summary(current: dict) -> dict:
    return {"law": current["law"], "of": current["of"], "label": current.get("label"), "score": current.get("score"),
            "stage": current["stage"], "kind": current.get("kind"), "why": current.get("why"),
            "radii": current.get("tally"), "seeds": current.get("seeds"), "sensitivity": current.get("sensitivity"),
            "alike_to": current.get("alike_to"), "confirmed_at": current.get("confirmed_at"),
            "depth": current.get("depth"), "refused": current.get("refused"),
            "boundaries": {p: {"between": [line["lo"], line["hi"]], "kinds": [line["lo_kind"], line["hi_kind"]],
                               "why": line.get("why")} for p, line in (current.get("lines") or {}).items()},
            "began_utc": current.get("began_utc"), "ended_utc": current.get("ended_utc"),
            **({"stepped_aside_utc": current["stepped_aside_utc"]} if current.get("stepped_aside_utc") else {}),
            "terms": current.get("terms"), "core": current.get("core"), "terms_kept": current.get("terms_kept"),
            "needs": current.get("needs"), "kind_from": current.get("kind_from"),
            "chosen_by": current.get("chosen_by"),
            "identified_from": current.get("identified_from"), "early_call": current.get("early_call"),
            "origin": current.get("origin"), "standing": current.get("standing"),
            **({"zone": current["zone"]} if current.get("zone") else {}),
            **({"class": current["class"]} if current.get("class") else {}),
            **({"knockouts": current["knockouts"]} if current.get("knockouts") else {}),
            **({"search": current.get("search_summary") or current["search"],
                "search_words": _search_words(current["search"])} if current.get("search") else {})}


def _search_words(search: dict) -> str:
    from graph_scale_dynamics.operations import zone_search
    return zone_search.stage_words(search)


def _end(state: dict, current: dict, stage: str, why: str) -> None:
    current.update(stage=stage, ended_utc=utc_now(), why=why)
    state["events"].append({"at": utc_now(), "law": current["label"], "stage": stage, "why": why})


def _outward(repo, state: dict, current: dict) -> int:
    largest = max(float(r) for r, _c in current["radii"])
    outward = largest * float(state["plan"]["outward"]["factor"])
    if outward > float(state["plan"]["outward"]["most"]) + 1e-12:
        _end(state, current, MAPPED, f"every neighbour to radius {largest:g} reads its kind")
        return 0
    ring = [[outward, int(state["plan"]["outward"]["per_radius"])]]
    current["radii"] += ring
    found, refused = neighbours(state, current["law"], _spec_of(repo, current["of"], current["law"]), ring)
    current["refused"] = list(current.get("refused") or []) + refused
    if not found:
        _end(state, current, MAPPED, f"every neighbour to radius {largest:g} reads its kind; no valid law at {outward:g}")
    return _add(repo, state, current, found)


def kind_here(repo, state: dict, current: dict, read_n: int) -> tuple[str | None, str | None]:
    own = verdict(repo, current["of"], current["law"], read_n)
    if own is not None:
        return own, OWN_CAMPAIGN
    more = verdict(repo, state["campaigns"][SEEDS], current["law"], read_n)
    if more is not None and not str(more).startswith("stopped"):
        return more, SEEDS_CAMPAIGN
    return None, None


def _need(what: str, done: bool, said: str) -> dict:
    return {"what": what, "done": bool(done), "said": said}


def needs(state: dict, current: dict) -> list[dict]:
    if current.get("search") is not None:
        from graph_scale_dynamics.operations import zone_search
        return zone_search.needs(state, current)
    p = state["plan"]["neighbourhood"]
    read_n, radius = int(p["read_n"]), f"{float(p['confirm_radius']):g}"
    kind, rows = current.get("kind"), current.get("tally") or {}
    out = [_need("its kind", kind is not None,
                 f"{kind} at N={read_n:,}, read in {current.get('kind_from') or 'its own campaign'}" if kind is not None
                 else f"not read at N={read_n:,} yet in its own campaign or its seeds' campaign")]
    first = rows.get(radius) or {}
    share = float(p["confirm_share"])
    if kind is None:
        out.append(_need(f"ring {radius}", False, f"{first.get('read', 0)} of {first.get('laws', 0)} neighbours read; "
                                                  "judged once its own kind is read"))
    else:
        holds = bool(first) and not first.get("waiting") and first["alike"] / max(1, first["laws"]) >= share
        smaller = current.get("confirmed_at")
        said = (f"{first.get('alike', 0)} of {first.get('laws', 0)} alike, {first.get('waiting', 0)} waiting; "
                f"{share:.0%} must be alike")
        if not holds and smaller is not None and float(smaller) < float(radius):
            said += f"; its zone stands at ring {float(smaller):g} instead"
        elif not holds and first and not first.get("waiting"):
            said += f"; else a ring from {float(p['lines_from_radius']):g} up"
        out.append(_need(f"ring {radius}", holds or (smaller is not None and float(smaller) < float(radius)), said))
    depth = current.get("depth") or {}
    out.append(_need("its depth", depth.get("holds_to") is not None,
                     f"holds its kind to N={int(depth['holds_to']):,}" if depth.get("holds_to") is not None
                     else f"its seeds have read it to N={int(depth['deepest']):,}; it must reach N={read_n:,}"
                     if depth.get("deepest") else f"its seeds must read it to N={read_n:,}"))
    seeds = current.get("seeds")
    out.append(_need("its seeds", seeds is not None,
                     ("reproduced" if seeds.get("reproduced") else "not reproduced at the sizes both read")
                     + f"; {len(seeds.get('other') or [])} of {seeds.get('of')} seeds read another kind" if seeds
                     else "its seeds' campaign and its own kind first"))
    waiting = sum(int(row.get("waiting") or 0) for row in rows.values())
    total = sum(int(row.get("laws") or 0) for row in rows.values())
    out.append(_need("every ring", total > 0 and waiting == 0, f"{total - waiting} of {total} neighbours judged"))
    terms = current.get("terms") or {}
    open_terms = [t for t, row in terms.items() if row.get("load_bearing") is None]
    knocked = sum(1 for point in (current.get("points") or {}).values() if point.get("how") == KNOCKOUT)
    out.append(_need("each term switched off", not open_terms and len(terms) >= knocked,
                     f"{len(terms) - len(open_terms)} of {max(len(terms), knocked)} judged"))
    return out


def advance(repo, state: dict) -> int:
    current = state["current"]
    if current.get("search") is not None:
        from graph_scale_dynamics.operations import zone_search
        return zone_search.advance(repo, state, current)
    p = state["plan"]["neighbourhood"]
    read_n = int(p["read_n"])
    if current.get("kind") is None:
        current["kind"], current["kind_from"] = kind_here(repo, state, current, read_n)
    verdicts = current.setdefault("read", {})
    stamps, so_far = current.setdefault("read_at", {}), current.setdefault("so_far", {})
    for law in current["points"]:
        if law not in verdicts:
            seen = verdict(repo, state["campaigns"][NEIGHBOURS], law, read_n)
            if seen is not None:
                verdicts[law] = seen
                stamps.setdefault(law, utc_now())
                so_far.pop(law, None)
                continue
            found = kinds_so_far(repo, state["campaigns"][NEIGHBOURS], law, int(state.get("seeds") or 3))
            if found:
                so_far[law] = found
    current["tally"] = tally(current, verdicts)
    current["early_call"] = early_call(repo, state, current, verdicts)
    current["terms"] = terms_read(current, verdicts)
    current["core"] = core_of(current["terms"])
    current["depth"] = depth_of(repo, state, current["law"], current["of"])
    current["seeds"] = seeds_of(repo, state, current)
    more = int(state.get("seeds") or 3) * int(state["plan"]["seeds"]["times"])
    current["law_kinds"] = dict((current["depth"] or {}).get("own") or {},
                                **kinds_so_far(repo, state["campaigns"][SEEDS], current["law"], more))
    current["sensitivity"] = sensitivity(state["plan"], current["tally"], current["seeds"])
    current["alike_to"] = alike_to(state["plan"], current["tally"]) if current.get("kind") is not None else None
    current["needs"] = needs(state, current)
    if current["kind"] is None:
        return 0
    if current["depth"]["invalidated_at"] is not None:
        at = int(current["depth"]["invalidated_at"])
        _end(state, current, INVALIDATED, f"at N={at:,} its run on more seeds read "
             f"{current['depth']['kinds'][str(at)]!r} where its own campaign reads "
             f"{expected({int(n): k for n, k in current['depth']['own'].items()}, at)!r}")
        return 0
    if current.get("rings_owed"):
        return rings_after_knockouts(repo, state, current)
    if current["stage"] == NEIGHBOURHOOD:
        first = current["tally"].get(f"{float(p['confirm_radius']):g}") or {}
        if not first or first["waiting"]:
            return 0
        if first["alike"] / max(1, first["laws"]) < float(p["confirm_share"]):
            found = confirmed_at(state["plan"], current["tally"])
            if found is None:
                return 0
            if found is False:
                _end(state, current, UNCONFIRMED, f"{first['alike']} of {first['laws']} neighbours at radius "
                     f"{float(p['confirm_radius']):g} read its kind at {read_n:,}, and no smaller ring from "
                     f"{float(p['lines_from_radius']):g} does by {float(p['confirm_share']):.0%}")
                return 0
            if current.get("confirmed_at") != found:
                current["confirmed_at"] = found
                state["events"].append({"at": utc_now(), "law": current["label"], "confirmed_at": found,
                                        "why": f"{first['alike']} of {first['laws']} alike at "
                                               f"{float(p['confirm_radius']):g}: its zone is smaller"})
        else:
            current["confirmed_at"] = float(p["confirm_radius"])
        if current["depth"]["holds_to"] is None or current["seeds"] is None \
                or any(row["waiting"] for row in current["tally"].values()) \
                or any(row["load_bearing"] is None for row in current["terms"].values()):
            return 0
        if not _lines_for(state, current, verdicts):
            return _outward(repo, state, current)
        current["stage"] = BOUNDARIES
        state["events"].append({"at": utc_now(), "law": current["label"], "stage": BOUNDARIES,
                                "lines": len(current["lines"])})
    added = _advance_lines(repo, state, current, verdicts)
    if all(line.get("done") for line in current["lines"].values()):
        _end(state, current, MAPPED, f"{len(current['lines'])} boundaries, each halved where the kind flips")
    return added


def members(repo, state: dict, current: dict) -> list[dict]:
    if current.get("search") is not None:
        from graph_scale_dynamics.operations import zone_search
        return zone_search.members_specs(repo, state, current)
    seen = current.get("read") or {}
    specs = [_spec_of(repo, current["of"], current["law"])]
    for law, point in current["points"].items():
        if seen.get(law) == current["kind"] and point["how"] in ("neighbour", "line", KNOCKOUT):
            specs.append(_spec_of(repo, state["campaigns"][NEIGHBOURS], law))
    return [spec for spec in specs if spec]


def _finish(repo, state: dict, current: dict) -> None:
    if current.get("search") is not None:
        from graph_scale_dynamics.operations import zone_search
        current["search_summary"] = zone_search.summary(current)
    summary = _summary(current)
    summary["type"] = type_of(repo, state, current["of"], current["law"])
    region = None
    if current["stage"] == MAPPED:
        region = R.place(state, summary, members(repo, state, current))
        summary["region"] = region["name"]
        if summary.get("core") is not None:
            region.setdefault("cores", {})[str(summary.get("label") or summary["law"])] = summary["core"]
        state["events"].append({"at": utc_now(), "law": current["label"], "region": region["name"]})
    state["done"].append(summary)
    if state.get("current") is current:
        state["current"] = None
    if current.get("search") is not None:
        from graph_scale_dynamics.operations import zone_search
        zone_search.ended(repo, state, current, region)


def place_of(state: dict | None, law: str) -> dict | None:
    if not state:
        return None
    if (state.get("current") or {}).get("law") == law:
        return {"region": None, "how": "in focus now"}
    if any(held.get("law") == law for held in state.get("aside") or []):
        return {"region": None, "how": "its edges being read, beside the zone in focus"}
    region = R.name_of(state, law)
    if region:
        return {"region": region, "how": "mapped"}
    inside_of = (state.get("inside") or {}).get(law)
    if inside_of:
        return {"region": inside_of.get("region") or inside_of.get("region_of"), "how": "inside, passed over"}
    ended = next((entry for entry in state.get("done") or [] if entry.get("law") == law), None)
    if ended:
        return {"region": None, "how": str(ended.get("stage"))}
    return None


def queue_of(state: dict, ranked: list[dict]) -> list[dict]:
    current = (state.get("current") or {}).get("law")
    ended = {entry["law"]: entry for entry in state["done"]}
    inside_of, skipped = state.get("inside") or {}, state.get("skipped") or {}
    out = []
    for entry in ranked[:QUEUE_LENGTH]:
        law = entry["candidate_id"]
        if law == current:
            status = "in focus"
        elif law in skipped:
            status = "skipped"
        elif law in ended:
            status = ended[law]["stage"]
        elif law in inside_of:
            status = "inside " + str(inside_of[law].get("region") or inside_of[law].get("region_of"))
        else:
            status = "waiting"
        out.append({"law": law, "campaign": entry["campaign"], "label": entry.get("label"), "score": entry["score"],
                    "status": status, "region": R.name_of(state, law), "type": (state.get("types") or {}).get(law),
                    **({"origin": entry["origin"]} if entry.get("origin") else {}),
                    **({"standing": entry["standing"]} if entry.get("standing") else {})})
    return out


def _loaded(repo) -> dict:
    state = load(repo)
    if state is None:
        raise ValueError("this folder has no focus yet: start one first")
    return state


def resolve(state: dict, given: str) -> str:
    given = str(given or "").strip()
    if not given:
        raise ValueError("name a law by its id, the start of its id, or its label (C1-G6940)")
    known: dict[str, str | None] = {}
    for entry in state.get("queue") or []:
        known[entry["law"]] = entry.get("label")
    for entry in state["done"]:
        known.setdefault(entry["law"], entry.get("label"))
    for law, entry in list((state.get("skipped") or {}).items()) + list((state.get("inside") or {}).items()):
        known.setdefault(law, entry.get("label"))
    if state.get("current"):
        known[state["current"]["law"]] = state["current"].get("label")
    found = sorted(law for law, name in known.items() if law.startswith(given) or name == given or LC.same(name, given))
    if len(found) != 1:
        raise ValueError(f"{given!r} names {len(found)} of the focus's laws; give more of its id")
    return found[0]


@study_mutation
def skip(repo, given: str) -> dict:
    state = _loaded(repo)
    law = resolve(state, given)
    current = state.get("current")
    state.setdefault("skipped", {})[law] = {"at": utc_now(), "label": next(
        (e.get("label") for e in (state.get("queue") or []) if e["law"] == law), (current or {}).get("label"))}
    if current is not None and current["law"] == law and current["stage"] not in ENDED:
        _end(state, current, UNCONFIRMED, "skipped on the operator's word")
        _finish(repo, state, current)
    state["events"].append({"at": utc_now(), "skipped": state["skipped"][law].get("label") or law})
    save(repo, state)
    return state


@study_mutation
def back(repo, given: str) -> dict:
    state = _loaded(repo)
    law = resolve(state, given)
    (state.get("skipped") or {}).pop(law, None)
    (state.get("inside") or {}).pop(law, None)
    state["done"] = [entry for entry in state["done"] if entry["law"] != law]
    state["events"].append({"at": utc_now(), "back": law})
    save(repo, state)
    return state


@study_mutation
def stop(repo) -> dict:
    from graph_scale_dynamics.operations import campaign_control as control
    state = _loaded(repo)
    for campaign_id in every_campaign(state):
        control.pause(repo, campaign_id, reason="the focus stopped")
    state["stopped"] = True
    state["events"].append({"at": utc_now(), "stopped": True})
    save(repo, state)
    from graph_scale_dynamics.operations import modes
    modes.keep(repo, state)
    return state


def settings_of(found_plan: dict) -> dict:
    return {"radii": [[float(r), int(c)] for r, c in found_plan["neighbourhood"]["radii"]],
            "confirm_radius": float(found_plan["neighbourhood"]["confirm_radius"]),
            "confirm_share": float(found_plan["neighbourhood"]["confirm_share"]),
            "contenders": int(found_plan["depth"]["contenders"]),
            "outward_most": float(found_plan["outward"]["most"]),
            "inside_share": float(found_plan["next"]["inside_share"]),
            "mapped_per_type": int(found_plan["next"].get("mapped_per_type", MAPPED_PER_TYPE))}


def _bounded(value, low: float, high: float, what: str) -> float:
    try:
        found = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{what} must be a number") from None
    if not low <= found <= high:
        raise ValueError(f"{what} must lie between {low:g} and {high:g}")
    return found


def settled(found_plan: dict, given: dict) -> dict:
    out = deepcopy(found_plan)
    if "radii" in given:
        rings = given["radii"]
        if not isinstance(rings, list) or not 1 <= len(rings) <= 12:
            raise ValueError("give 1 to 12 rings, each [radius, laws]")
        radii = []
        for ring in rings:
            if not isinstance(ring, (list, tuple)) or len(ring) != 2:
                raise ValueError("each ring is [radius, laws]")
            radius = _bounded(ring[0], 1e-12, 0.8, "a ring's radius")
            count = int(_bounded(ring[1], 1, 32, "a ring's laws"))
            radii.append([radius, count])
        if sum(count for _r, count in radii) > 200:
            raise ValueError("at most 200 neighbours a law")
        confirm = float(out["neighbourhood"]["confirm_radius"])
        if not any(abs(radius - confirm) < 1e-12 for radius, _c in radii):
            raise ValueError(f"keep the ring at {confirm:g}: it confirms a law's neighbourhood")
        out["neighbourhood"]["radii"] = sorted(radii)
    if "confirm_share" in given:
        out["neighbourhood"]["confirm_share"] = _bounded(given["confirm_share"], 0.5, 1.0, "the share to confirm")
    if "contenders" in given:
        out["depth"]["contenders"] = int(_bounded(given["contenders"], 0, 20, "the contenders"))
    if "outward_most" in given:
        out["outward"]["most"] = _bounded(given["outward_most"], 0.1, 0.95, "the widest ring")
    if "inside_share" in given:
        out["next"]["inside_share"] = _bounded(given["inside_share"], 0.0, 1.0, "the share of a zone's reach")
    if "mapped_per_type" in given:
        out["next"]["mapped_per_type"] = int(_bounded(given["mapped_per_type"], 1, 50, "the laws a type is mapped by"))
    unknown = sorted(set(given) - {"radii", "confirm_share", "contenders", "outward_most", "inside_share",
                                   "mapped_per_type"})
    if unknown:
        raise ValueError(f"no such setting: {', '.join(unknown)}")
    return out


@study_mutation
def set_next(repo, given: dict) -> dict:
    state = _loaded(repo)
    if not isinstance(given, dict) or not given:
        raise ValueError("send the settings to change")
    state["next_plan"] = settled(state.get("next_plan") or state["plan"], given)
    state["events"].append({"at": utc_now(), "next_settings": settings_of(state["next_plan"])})
    save(repo, state)
    return state


def studies(repo) -> list[dict]:
    found: dict[str, int] = {}
    for campaign in repo.all_campaigns():
        design = (campaign.get("spec") or {}).get("study_design") or {}
        if design.get("study") is not None and design.get("kind") != KIND:
            found[str(design["study"])] = found.get(str(design["study"]), 0) + 1
    return [{"study": study, "campaigns": count} for study, count in sorted(found.items())]


def act(repo, body: dict, *, tree=None) -> dict:
    from graph_scale_dynamics.scheduling import work_groups
    do = str((body or {}).get("do") or "")
    if do not in DOS:
        raise ValueError(f"do must be one of {', '.join(DOS)}")
    if do == "start":
        study = str(body.get("study") or "")
        if not study:
            found = studies(repo)
            if len(found) != 1:
                raise ValueError(f"this folder holds {len(found)} studies: name one")
            study = found[0]["study"]
        begin(repo, study, tree=tree)
    elif do == "law":
        state = _loaded(repo)
        begin(repo, state["study"], law=resolve_any(state, str(body.get("law") or "")), tree=tree)
    elif do == "skip":
        skip(repo, str(body.get("law") or ""))
    elif do == "back":
        back(repo, str(body.get("law") or ""))
    elif do == "stop":
        stop(repo)
    elif do == "settings":
        set_next(repo, body.get("settings"))
    elif do == "lean":
        lean(repo, body.get("focus"))
    elif do == "order":
        reorder(repo, str(body.get("list") or ""), str(body.get("law") or ""), str(body.get("move") or ""))
    elif do == "push_move":
        from graph_scale_dynamics.operations import push
        return {"ok": True, "did": do, **push.move(repo, str(body.get("law") or ""), int(body.get("to") or 0))}
    elif do == "push_past":
        from graph_scale_dynamics.operations import push
        return {"ok": True, "did": do, **push.past(repo, str(body.get("law") or ""), campaign=body.get("campaign") or None)}
    elif do in ("more_seeds", "push_to") and body.get("starts") is not None and _of_chosen_starts(repo, body):
        from graph_scale_dynamics.operations import chosen_starts
        asked = body.get("count")
        return {"ok": True, "did": "chosen_starts", **chosen_starts.press(
            repo, str(body.get("law") or ""), int(body.get("n") or 0), body.get("starts"),
            campaign=body.get("campaign") or None, count=asked)}
    elif do == "push_to":
        from graph_scale_dynamics.operations import push
        return {"ok": True, "did": do, **push.to(repo, str(body.get("law") or ""), int(body.get("n") or 0),
                                                 campaign=body.get("campaign") or None, room=body.get("room") or None,
                                                 warned=body.get("warned") is True,
                                                 confirmed=body.get("confirmed") is True)}
    elif do == "more_seeds":
        from graph_scale_dynamics.operations import push
        asked = body.get("count")
        if asked is not None and (isinstance(asked, bool) or not isinstance(asked, int)):
            raise ValueError("count is a whole number of seeds")
        return {"ok": True, "did": do, **push.more_seeds(repo, str(body.get("law") or ""), int(body.get("n") or 0),
                                                         campaign=body.get("campaign") or None, count=asked,
                                                         may_pause=body.get("may_pause") is True)}
    elif do == "let_press_pause":
        from graph_scale_dynamics.operations import push
        return {"ok": True, "did": do, **push.let_pause(repo, str(body.get("law") or ""), int(body.get("n") or 0))}
    elif do in ("push", "unpush"):
        from graph_scale_dynamics.operations import push
        return {"ok": True, "did": do, **push.toggle(repo, str(body.get("law") or ""),
                                                     campaign=body.get("campaign") or None, on=do == "push")}
    elif do == "seed":
        from graph_scale_dynamics.operations import study_seed
        return {"ok": True, "did": do, "seeded": study_seed.seed(repo, str(body.get("bundle") or ""))}
    elif do == "run_on":
        from graph_scale_dynamics.operations import run_on
        if body.get("clear"):
            return {"ok": True, "did": do, "run_on": run_on.clear(repo)}
        study = str(body.get("study") or ((load(repo) or {}).get("study")) or "")
        if not study:
            found = studies(repo)
            if len(found) != 1:
                raise ValueError(f"this folder holds {len(found)} studies: name one")
            study = found[0]["study"]
        return {"ok": True, "did": do, "run_on": run_on.name(repo, study, tree=tree)}
    else:
        work_groups.set_shares(repo, work_groups.split_of(str(body.get("split") or "")))
    return {"ok": True, "did": do}


def resolve_any(state: dict, given: str) -> str:
    try:
        return resolve(state, given)
    except ValueError:
        if not given.strip():
            raise
        return given.strip()


@study_mutation
def step(repo, *, now: float | None = None, force: bool = False) -> dict | None:
    state = load(repo)
    if state is None or state.get("stopped"):
        return None
    clock = time.monotonic() if now is None else float(now)
    if not force and clock - _LAST.get(state["study"], -1e18) < rest_of(state):
        return None
    _LAST[state["study"]] = clock
    began = time.monotonic()
    try:
        done = _step(repo, state)
    except Exception as exc:
        failed(repo, exc)
        raise
    finally:
        _TOOK[state["study"]] = time.monotonic() - began
    passed(repo)
    return done


def rest_of(state: dict | None) -> float:
    took = float(_TOOK.get(str((state or {}).get("study")), 0.0))
    return max(interval_of(state), took / STEP_SHARE)


def searching(state: dict | None) -> bool:
    from graph_scale_dynamics.operations import dex_check
    state = state or {}
    current = state.get("current") or {}
    if current.get("search") is not None and current.get("stage") not in ENDED:
        return True
    return bool(state.get("aside")) or dex_check.taken(state) is not None


def interval_of(state: dict | None) -> float:
    return SEARCHING_INTERVAL_SECONDS if searching(state) else INTERVAL_SECONDS


def waits_of(repo, state: dict) -> dict:
    from graph_scale_dynamics.operations import dex_check, push, zone_search
    rows = []
    for held, where in [(state.get("current"), "in focus")] + [(e, "beside it") for e in zone_search.aside(state)]:
        if not held or held.get("stage") in ENDED or not held.get("search"):
            continue
        rows.append({"label": held.get("label"), "where": where, "stage": held["search"].get("stage"),
                     "on": zone_search.waits_on(repo, state, held)})
    first = push.ahead(state, {})
    pushed = None
    if first is not None:
        entry = (state.get("contenders") or {}).get(first) or {}
        pushed = {"label": entry.get("label") or first[:12], "to": push.ceiling_of(state, first),
                  "at": (state.get("depths") or {}).get(first, {}).get("deepest")}
    return {"at": utc_now(), "zones": rows, "pushed": pushed, "checking": dex_check.waiting(state),
            "chosen": (dex_check.taken(state) or {}).get("code"), "words": waits_words(state, rows, pushed)}


def waits_words(state: dict, rows: list[dict], pushed: dict | None) -> str:
    from graph_scale_dynamics.operations import dex_check
    said = [f"{row['label']} ({row['where']}): {row['on']['words']}" for row in rows]
    if pushed:
        said.append(f"{pushed['label']} is pushed to N={int(pushed['to']):,}")
    if said:
        return "; ".join(said)
    if dex_check.waiting(state):
        return "the dex read in is being checked: every law runs again before a zone is chosen"
    if dex_check.taken(state) is not None:
        return "a zone is chosen and begins at the focus's next step, within seconds"
    from graph_scale_dynamics.operations import modes
    why = modes.zone_work(state)
    if why is None:
        return BY_HAND_WORDS if by_hand(state) else "no zone has work: the blind draw has every worker"
    current = state.get("current") or {}
    open_needs = ([f"{need['what']} ({need['said']})" for need in needs(state, current) if not need["done"]]
                  if current and current.get("stage") not in ENDED and state.get("plan") else [])
    return (why + (f", waiting on {'; '.join(open_needs)}" if open_needs else "")
            + "; the blind draw runs on every worker the zone leaves free")


def taken_as_outlier(current: dict | None) -> bool:
    if not current or current.get("stage") in ENDED:
        return False
    if current.get("chosen_by"):
        return current["chosen_by"] == BY_OUTLIER
    return not current.get("score") and not current.get("origin")


def set_aside(repo, state: dict, ranked: list[dict]) -> str | None:
    current = state.get("current")
    if not taken_as_outlier(current) or not free_laws(repo, state, ranked):
        return None
    law = current["law"]
    state.setdefault("set_aside", {})[law] = {"at": utc_now(), "label": current.get("label"), "why": SET_ASIDE_WHY,
                                              "outlier": current.get("outlier")}
    state["contenders"].pop(law, None)
    state["current"] = None
    state["events"].append({"at": utc_now(), "set_aside": current.get("label"), "why": SET_ASIDE_WHY})
    return law


def _step(repo, state: dict) -> dict:
    from graph_scale_dynamics.operations import focus_step
    return focus_step.run(repo, state)


def _behind(repo, campaign_id: str, keep: list[str]) -> dict:
    keep = sorted(set(keep))
    marks = ",".join("?" for _ in keep)
    clause = f" AND candidate_id NOT IN ({marks})" if keep else ""
    back = repo.conn.execute(
        "UPDATE jobs SET priority=priority+? WHERE campaign_id=? AND kind='simulate' AND status='queued' "
        f"AND priority<?{clause}", (BEHIND, str(campaign_id), BEHIND, *keep)).rowcount
    forward = repo.conn.execute(
        "UPDATE jobs SET priority=priority-? WHERE campaign_id=? AND kind='simulate' AND status='queued' "
        f"AND priority>=? AND candidate_id IN ({marks})", (BEHIND, str(campaign_id), BEHIND, *keep)).rowcount if keep else 0
    waiting = repo.conn.execute(
        "SELECT COUNT(*) AS c FROM jobs WHERE campaign_id=? AND kind='simulate' AND status='queued' AND priority>=?",
        (str(campaign_id), BEHIND)).fetchone()["c"]
    return {"back": int(back or 0), "forward": int(forward or 0), "waiting": int(waiting or 0)}


def _released(repo, campaign_id: str) -> dict:
    forward = repo.conn.execute(
        "UPDATE jobs SET priority=priority-? WHERE campaign_id=? AND kind='simulate' AND status='queued' "
        "AND priority>=?", (BEHIND, str(campaign_id), BEHIND)).rowcount
    return {"back": 0, "forward": int(forward or 0), "waiting": 0}


def zone_first(repo, state: dict) -> dict:
    current = state.get("current")
    live = current is not None and current.get("stage") not in ENDED
    campaigns = state.get("campaigns") or {}
    out = {"at": utc_now(), "law": current.get("law") if live else None}
    for name, keep in ((NEIGHBOURS, list(current.get("points") or {}) if live else None),
                       (SEEDS, [current["law"]] if live else None)):
        if campaigns.get(name):
            out[name] = _released(repo, campaigns[name]) if keep is None else _behind(repo, campaigns[name], keep)
    for campaign_id in earlier_classes(state):
        out[campaign_id] = _behind(repo, campaign_id, []) if live else _released(repo, campaign_id)
    return out


def typical_of(repo, state: dict) -> dict:
    from graph_scale_dynamics.operations import zone_live
    found = state.get("typical") or {}
    age = zone_live.seconds_since(found.get("at"), zone_live.when(utc_now()))
    if found.get("at") and age is not None and age < TYPICAL_EVERY_SECONDS:
        return found
    return zone_live.typical(repo, every_campaign(state))


def failing(repo) -> dict | None:
    return ControlDocument(repo, FAILED_FLAG, default=None, validator=lambda value: bool(value.get("error"))).read()


def parts_failing(repo) -> dict:
    return ControlDocument(repo, PARTS_FLAG, default={}).read()


def note_parts(repo, state: dict) -> None:
    from graph_scale_dynamics.operations import step_parts
    now = step_parts.failing(state)
    if now != parts_failing(repo):
        repo.set_flag(PARTS_FLAG, json.dumps(now, sort_keys=True) if now else "")


def failed(repo, exc: BaseException) -> dict:
    seen = failing(repo) or {}
    found = failures.occurrence(seen, exc, exclude=("step_parts.py",))
    failures.settled(repo)
    ControlDocument(repo, FAILED_FLAG).write(found, sort_keys=True)
    return found


def failed_before(repo) -> dict | None:
    return ControlDocument(repo, FAILED_BEFORE_FLAG, validator=lambda value: bool(value.get("error"))).read()


def passed(repo) -> None:
    found = failing(repo)
    if found is not None:
        earlier = failed_before(repo) or {}
        ControlDocument(repo, FAILED_BEFORE_FLAG).write(failures.recovered(earlier, found), sort_keys=True)
        repo.set_flag(FAILED_FLAG, "")


def depth_wanted(found_plan: dict) -> dict:
    depth = found_plan["depth"]
    return {"top": max(int(n) for n in depth["beyond"]),
            "seeds": int(depth["seeds"]) if depth.get("seeds") else None,
            "memory_share": float(depth["memory_share"]) if depth.get("memory_share") else None}


def push_step(repo, state: dict, ranked: list[dict]) -> str | None:
    from graph_scale_dynamics.operations import modes, push, push_ladder
    push.adopt_central(state)
    if not state.get(push.ADOPTED):
        push.adopt_now(state)
        state[push.ADOPTED] = utc_now()
    done = push_ladder.step(repo, state)
    modes.keep(repo, state)
    return (done or {}).get("law") if (done or {}).get("queued") else None


def work_of(repo, state: dict | None) -> dict[str, dict]:
    if not state or not state.get("campaigns"):
        return {}
    ids = {str(cid): name for name, cid in state["campaigns"].items()}
    rows = repo.conn.execute(
        "SELECT campaign_id, SUM(CASE WHEN status='leased' THEN 1 ELSE 0 END) AS running, "
        "SUM(CASE WHEN status='queued' THEN 1 ELSE 0 END) AS queued, "
        "SUM(CASE WHEN status='done' THEN 1 ELSE 0 END) AS done, "
        "MAX(CASE WHEN status='done' THEN n END) AS deepest FROM jobs WHERE kind='simulate' "
        f"AND campaign_id IN ({','.join('?' for _ in ids)}) GROUP BY campaign_id", tuple(ids)).fetchall()
    out = {name: {"campaign": cid, "running": 0, "queued": 0, "done": 0, "deepest": None} for cid, name in ids.items()}
    for row in rows:
        out[ids[str(row["campaign_id"])]].update(running=int(row["running"] or 0), queued=int(row["queued"] or 0),
                                                 done=int(row["done"] or 0),
                                                 deepest=None if row["deepest"] is None else int(row["deepest"]))
    return out


def reading(repo) -> dict | None:
    state = load(repo)
    if state is None:
        return None
    found = failing(repo)
    if found:
        state["failing"] = found
    return reading_of(state)


STAGE_WORDS = {NEIGHBOURHOOD: "reading its neighbourhood", BOUNDARIES: "halving its boundaries"}


def origin_words(origin: dict | None) -> str | None:
    if not origin:
        return None
    return f"{origin.get('score')} in study {origin.get('study')}'s bundle"


def push_words(state: dict) -> str:
    now = state.get("depth_now")
    done = state.get("pushed_done") or []
    many = f"{len(done)} law{'' if len(done) == 1 else 's'} pushed to their limit"
    if now:
        return f"; the N-push on {now.get('label') or str(now.get('law'))[:12]}" + (f", {many} before it" if done else "")
    return f"; {many}" if done else ""


def failing_words(found: dict | None) -> str | None:
    if not found:
        return None
    where = f" at {found['where']}" if found.get("where") else ""
    return (f"the focus's step has failed {int(found.get('times') or 1):,} time{'' if found.get('times') == 1 else 's'} "
            f"since {found.get('since')} ({found.get('error')}{where}); nothing it reads is saved until it passes")


def chosen_words(current: dict) -> str:
    by = current.get("chosen_by")
    if by == BY_OUTLIER:
        found = current.get("outlier") or {}
        reading = (f", {found.get('probe')} {found.get('value')} at N={int(found['n']):,} on {len(found.get('seeds_over') or [])} "
                   f"of {found.get('seeds')} seeds" if found.get("probe") and found.get("n") else "")
        return f" (an outlier, every scoring law mapped{reading})"
    if by == BY_BUNDLE:
        return f" (score {current.get('score')} in {(current.get('origin') or {}).get('bundle') or 'its bundle'})"
    if by == BY_OPERATOR:
        return " (the operator's choice)"
    if by == BY_SCORE:
        return f" (the best free scoring law, score {current.get('score')})"
    if by == BY_ZONE:
        zone = current.get("zone") or {}
        known = (", the lattice law of known answer" if str(zone.get("why") or "").startswith(f"{zone.get('code')}, the lattice")
                 else "")
        return f" (the centre of zone {zone.get('code') or '?'}{known})"
    return ""


def doing_of(state: dict) -> str:
    from graph_scale_dynamics.operations import step_parts
    said = _doing(state)
    failed_now = "; ".join(found for found in (failing_words(state.get("failing")), step_parts.words(state)) if found)
    return f"{failed_now}. {said}" if failed_now else said


def _doing(state: dict) -> str:
    current, read_n = state.get("current"), int(state["plan"]["neighbourhood"]["read_n"])
    depth = push_words(state)
    if state.get("stopped"):
        return "off: the focus's campaigns are paused and the blind draw has every worker"
    if current and current.get("stage") not in ENDED:
        from graph_scale_dynamics.operations import zone_search
        stage = (zone_search.stage_words(current["search"]) if current.get("search")
                 else STAGE_WORDS.get(current.get("stage"), current.get("stage")))
        said = f"in focus: {current.get('label')}{chosen_words(current)}, {stage}{aside_words(state)}"
        if current.get("standing") == "bundle":
            said += (f", on its bundle's score ({origin_words(current.get('origin'))}) until this folder reads it at "
                     f"N={read_n:,}")
        if current.get("kind") is None:
            said += f"; its neighbours wait for its own kind at N={read_n:,}"
        return said + depth
    from graph_scale_dynamics.operations import dex_check
    if by_hand(state):
        return BY_HAND_WORDS + depth
    if state.get("aside"):
        return "no zone left to begin" + aside_words(state) + depth
    verifying = dex_check.words(state)
    if verifying:
        return verifying + depth
    queue = state.get("queue") or []
    if not queue:
        return (f"idle: no law scores in this folder yet and no seeded law stands on a bundle's score; a law joins the "
                f"focus once it scores here at N={read_n:,} or a bundle is seeded" + depth)
    if not any(entry.get("status") == "waiting" for entry in queue):
        return "idle: every scoring law is mapped, inside a mapped zone or skipped" + depth
    return "waiting for the focus's next step (once a minute, every few seconds while a zone is searched)" + depth


def placed(state: dict, summary: dict | None) -> dict | None:
    if not summary:
        return summary
    from graph_scale_dynamics.operations import dex_groups
    found = dex_groups.class_of(state, str(summary.get("law"))) or {}
    search = summary.get("search") or {}
    imported = search.get("imported") or {}
    name = found.get("name") or (search.get("class") or {}).get("name")
    said = []
    if found.get("zone") is not None:
        said.append(f"zone {found['zone']} of the Dex and Top pages")
    if found.get("found"):
        said.append(f"class {found['found']}" + (f" ({name})" if name else ""))
    elif name:
        said.append(f"class {found['class']} ({name})" if found.get("class") is not None else f"class: {name}")
    if imported.get("region"):
        said.append(f"study {imported.get('study') or '?'}'s {imported['region']}, searched again")
    summary["place"] = {"zone": found.get("zone"), "class": found.get("class"), "class_name": name,
                        "role": found.get("role"), "region": imported.get("region"),
                        "region_study": imported.get("study"), "words": ", ".join(said) or None}
    return summary


def aside_words(state: dict) -> str:
    held = [entry for entry in state.get("aside") or [] if entry.get("search")]
    if not held:
        return ""
    names = ", ".join(str(entry.get("label")) for entry in held)
    n = int(held[0]["search"].get("confirm_n") or 0)
    return f"; beside it {names} {'has its' if len(held) == 1 else 'have their'} edges read at N={n:,}"


def reading_of(state: dict) -> dict:
    from graph_scale_dynamics.operations import dex_check, study_seed
    current = state.get("current")
    return {"contract": CONTRACT, "study": state["study"], "campaigns": state["campaigns"], "doing": doing_of(state),
            "current": placed(state, _summary(current)) if current else None,
            "points": len((current or {}).get("points") or {}), "lines": len((current or {}).get("lines") or {}),
            "contenders": state.get("depths") or {law: dict(e) for law, e in state["contenders"].items()},
            "done": state["done"], "inside": state.get("inside") or {}, "stopped": bool(state.get("stopped")),
            "skipped": state.get("skipped") or {}, "queue": state.get("queue") or [],
            "regions": state.get("regions") or [], "touching": R.touching(state.get("regions") or []),
            "seeded": [{k: v for k, v in r.items() if k != "laws"} | {"laws_standing": len(r.get("laws") or {}),
                                                                      "selected": study_seed.selected(r),
                                                                      "laws_recorded": r.get("laws") is not None}
                       for r in study_seed.records(state)],
            "lists": state.get("lists") or {}, "lean": state.get("lean"),
            "order": state.get("order") or {}, "identified": state.get("identified") or {},
            "failing": state.get("failing"), "depth_now": state.get("depth_now"),
            "depth_done": state.get("depth_done") or {},
            "settings": settings_of(state["plan"]),
            "next_settings": settings_of(state["next_plan"]) if state.get("next_plan") else None,
            "dex_check": dex_check.reading(state),
            "pushed": [dict(e) for e in state.get("pushed") or []],
            "aside": [placed(state, _summary(held)) for held in state.get("aside") or []],
            "waits": state.get("waits"), "zoning": state.get("zoning"), "paper": state.get("paper"),
            "scouts": {"said": (state.get("scouts") or {}).get("said")} if state.get("scouts") else None,
            "hits": [dict(hit) for hit in state.get("hits") or []],
            "universality": ({k: (state["universality"] or {}).get(k) for k in ("said", "classes", "laws", "at")}
                             if state.get("universality") else None),
            "push_side": [(state["contenders"].get(law) or {}).get("label") or str(law)[:12]
                          for law in state.get("push_side") or []],
            "events": (state.get("events") or [])[-30:]}


def words(found: dict | None) -> str:
    if not found:
        return "no focus in this folder"
    current = found.get("current")
    c = found["campaigns"]
    lines = [f"study {found['study']}'s focus: neighbours in campaign {c[NEIGHBOURS]} and more seeds in {c[SEEDS]} "
             f"(group N)" + (f", the push in {c['P']}" if c.get("P") else "")] + (
                 [f"  {found['doing']}"] if found.get("doing") else [])
    if current:
        lines.append(f"  {current['label']} (score {current['score']}"
                     + (f", {origin_words(current.get('origin'))}" if current.get("origin") else "")
                     + f"), its kind at the read: {current['kind']}: "
                     f"{current['stage']}" + (f" ({current['why']})" if current.get("why") else "")
                     + f"; {found['points']} laws, {found['lines']} boundary lines")
        for radius, row in sorted((current.get("radii") or {}).items(), key=lambda kv: float(kv[0])):
            lines.append(f"    radius {radius}: {row['alike']} alike, {row['other']} other, {row['waiting']} waiting "
                         f"of {row['laws']}")
        sensitive = current.get("sensitivity")
        lines.append(f"    sensitive to: {sensitive['on']} ({sensitive['words']})" if sensitive
                     else "    sensitive to: not read yet (its seeds and the moves of 1e-3 or less)")
    else:
        lines.append("  no law is in focus now")
    for entry in (found.get("contenders") or {}).values():
        lines.append(f"  depth of {entry.get('label')}: deepest {entry.get('deepest')}, holds to "
                     f"{entry.get('holds_to')}, invalidated at {entry.get('invalidated_at')}")
    for law, entry in (found.get("inside") or {}).items():
        lines.append(f"  passed over: {entry.get('label')}, inside the region of {entry.get('region_of')} "
                     f"(distance {entry.get('distance')}, its neighbours alike to {entry.get('alike_to')})")
    if found.get("stopped"):
        lines.insert(1, "  stopped: its three campaigns are paused; the blind draw goes on")
    for region in found.get("regions") or []:
        spans = "; ".join(f"{axis} {lo:.4g} to {hi:.4g}" for axis, (lo, hi) in region["ranges"].items() if lo != hi)
        lines.append(f"  {region['name']} ({region['kind']}): from {', '.join(map(str, region['labels']))}, "
                     f"{region['members']} laws read its kind" + (f"; {spans}" if spans else ""))
    for entry in found.get("done") or []:
        sensitive = entry.get("sensitivity") or {}
        lines.append(f"  done: {entry.get('label')}: {entry.get('stage')} ({entry.get('why')})"
                     + (f"; sensitive to {sensitive['on']}" if sensitive else ""))
    return "\n".join(lines)


def command(repo, study: str, law: str | None, show: bool) -> tuple[int, str]:
    try:
        if not show:
            begin(repo, str(study), law=law)
    except ValueError as exc:
        return 2, f"refused: {exc}"
    return 0, words(reading(repo))
