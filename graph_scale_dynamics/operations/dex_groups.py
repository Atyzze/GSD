from __future__ import annotations

from graph_scale_dynamics.db.control_documents import study_mutation

from graph_scale_dynamics.db.control_documents import ControlDocument

import json
import time
from pathlib import Path

from graph_scale_dynamics.domain.model import utc_now
from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.observability import fingerprint as F

CONTRACT = "gsd-dex-groups-4"
WHOLE, TAKEN = "whole", "taken"
SHOWN_CONTRACT = "gsd-dex-shown-1"
STATE = "dex_groups"
FLAG = "dex_prints"
CONDITIONS_FLAG = "dex_conditions"
EVERY_SECONDS = 60.0
SECOND, LONGER = "second", "longer"
BASIS = "basis"
ALIKE_SECONDS = 60.0
ONE_READING = ("a law's reading at a size is, for each seed a campaign reads there, that seed's longest run in the "
               "study: its own campaign's or another's of the same study and the same starts, the longer kept, its "
               "own on a tie; a campaign reads its own seeds only, so seed sets kept apart stay apart")
SECOND_N, SECOND_SEEDS, SECOND_WAIT_HOURS, SECOND_AT_ONCE = 16384, 3, 6.0, 16
ORDER = C.ORDER
SEARCHED, SEARCHING, WAITING, PARKED = "searched", "searching", "waiting", "parked"
_LAST: dict[str, float] = {}
_RECORDED: dict[str, tuple[list, dict]] = {}
_RECORDED_CONDITIONS: dict[str, tuple[list, dict]] = {}


def prints(repo) -> dict[str, dict]:
    return ControlDocument(repo, FLAG, default={}).read()


def conditions(repo) -> dict[str, dict]:
    return ControlDocument(repo, CONDITIONS_FLAG, default={}).read()


def condition_of(repo, law: str) -> dict | None:
    row = repo.conn.execute("SELECT (value::jsonb -> ?)::text AS held FROM control WHERE key=? AND left(value,1)='{'",
                            (str(law), CONDITIONS_FLAG)).fetchone()
    return json.loads(row["held"]) if row is not None and row["held"] else None


def starts_of(spec: dict | None) -> tuple:
    from graph_scale_dynamics.domain.campaign import given_start_names
    return given_start_names(spec)


def alike(repo, campaign_id: str) -> list[str]:
    lister, reader = getattr(repo, "all_campaigns", None), getattr(repo, "campaign", None)
    if not callable(lister) or not callable(reader):
        return [str(campaign_id)]
    here = reader(str(campaign_id)) or {}
    from graph_scale_dynamics.domain.campaign import CampaignDescriptor, StudyMembership
    descriptor = CampaignDescriptor.from_row(here)
    study = descriptor.study
    if study is None:
        return [str(campaign_id)]
    held = getattr(repo, "_alike", None)
    if held is None:
        held = {}
        try:
            repo._alike = held
        except AttributeError:
            pass
    found = held.get(str(campaign_id))
    if found is not None and time.monotonic() - found[0] < ALIKE_SECONDS:
        return found[1]
    out = [c.campaign_id for c in StudyMembership.from_rows(lister()).campaigns
           if c.study == study and c.starts == descriptor.starts]
    out = out if str(campaign_id) in out else [str(campaign_id), *out]
    held[str(campaign_id)] = (time.monotonic(), out)
    return out


def runs_of(repo, campaign_id: str, law: str) -> list[dict]:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    own = repo.runs(str(law), ANALYSIS_VERSION, str(campaign_id))
    pairs = {(int(row["n"]), int(row["seed"])) for row in own}
    elsewhere = [row for other in alike(repo, campaign_id) if other != str(campaign_id)
                 for row in repo.runs(str(law), ANALYSIS_VERSION, other)
                 if (int(row["n"]), int(row["seed"])) in pairs]
    return elsewhere + list(own)


def rows_of(repo, campaign_id: str, law: str) -> list[dict]:
    from graph_scale_dynamics.observability.seed_of_starts import joined
    return joined(runs_of(repo, campaign_id, law))


def at_own_pairs(rows, campaign_id: str) -> list[dict]:
    rows, here = list(rows), str(campaign_id)
    pairs = {(str(row["candidate_id"]), int(row["n"]), int(row["seed"])) for row in rows
             if str(row.get("campaign_id", here)) == here and row.get("seed") is not None}
    return [row for row in rows if str(row.get("campaign_id", here)) == here
            or (row.get("seed") is not None and (str(row["candidate_id"]), int(row["n"]), int(row["seed"])) in pairs)]


def bases(repo, campaign_id: str, laws) -> dict[str, int] | None:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    keys = getattr(repo, "measurement_keys", None)
    wanted = sorted({str(law) for law in laws})
    if not callable(keys) or not wanted:
        return None
    rows = keys(ANALYSIS_VERSION, alike(repo, campaign_id), wanted)
    own: dict[str, set] = {}
    for row in rows:
        if str(row["campaign_id"]) == str(campaign_id):
            own.setdefault(str(row["candidate_id"]), set()).add((int(row["n"]), int(row["seed"])))
    out = {law: 0 for law in own}
    for row in rows:
        if (int(row["n"]), int(row["seed"])) in own.get(str(row["candidate_id"]), ()):
            out[str(row["candidate_id"])] += 1
    return out


def stale(entry: dict | None, basis: dict[str, int] | None, law: str) -> bool:
    return basis is not None and str(law) in basis and (entry or {}).get(BASIS) != basis[str(law)]


def chains_of(repo, campaign_id: str, law: str) -> dict | None:
    from graph_scale_dynamics.operations.law_reading import LawReading
    reading = LawReading.load(repo, campaign_id, law)
    return reading.chains() if reading.rows else None


def print_of(repo, campaign_id: str, law: str, at_n: int = F.AT_N) -> dict | None:
    chains = chains_of(repo, campaign_id, law)
    return F.of_chains(chains, int(at_n)) if chains else None


def wanted_of(repo, campaign_id: str, law: str) -> int | None:
    return C.wanted_degree((repo.candidate(str(law), str(campaign_id)) or {}).get("spec"))


def conditions_of(repo, campaign_id: str, law: str, at_n: int = C.AT_N, chains: dict | None = None) -> dict | None:
    from graph_scale_dynamics.observability import schemes as S
    chains = chains if chains is not None else chains_of(repo, campaign_id, law)
    return S.enriched(S.here(repo), chains, int(at_n), wanted=wanted_of(repo, campaign_id, law)) if chains else None


FROM_READINGS = "its recorded readings"


def _seeds_of(row: dict) -> int:
    seeds = row.get("seeds")
    if isinstance(seeds, list):
        return len(seeds)
    return int(seeds) if isinstance(seeds, int) and not isinstance(seeds, bool) else 0


def readings_by_law(rows) -> dict[str, dict[int, dict]]:
    out: dict[str, dict[int, dict]] = {}
    ranked = sorted((row for row in rows or [] if isinstance(row.get("per_start"), dict) and row.get("per_start")),
                    key=lambda row: (not row.get("here"), -_seeds_of(row), str(row.get("source") or ""),
                                     str(row.get("campaign_id") or "")))
    for row in ranked:
        out.setdefault(str(row["law"]), {}).setdefault(int(row["n"]), row)
    return out


def conditions_of_readings(by_n: dict[int, dict], spec: dict | None, scheme: str | None = None, *,
                           at_n: int = C.AT_N, above_n: int = SECOND_N) -> dict | None:
    from graph_scale_dynamics.observability import rung_starts
    from graph_scale_dynamics.observability import schemes as S
    if at_n not in by_n or above_n not in by_n:
        return None
    chains = {"rungs": [dict(rung_starts.sides_of_per_start(by_n[n]["per_start"]), n=int(n)) for n in sorted(by_n)]}
    wanted = C.wanted_degree(spec)
    found = S.enriched(scheme, chains, at_n, wanted=wanted)
    top = S.conditions(scheme, chains, above_n, wanted=wanted)
    if not found or not top:
        return None
    starts = top.get("starts") or {}
    found["above"] = {"n": int(above_n), "read": True, "from": FROM_READINGS,
                      "states": {name: cell["state"] for name, cell in starts.items()},
                      "d": {name: cell.get("d") for name, cell in starts.items() if cell.get("d") is not None},
                      "degree": {name: cell.get("degree") for name, cell in starts.items()
                                 if cell.get("degree") is not None}}
    found["from"] = FROM_READINGS
    return found


def read_from_readings(rows, specs: dict[str, dict], scheme: str | None = None) -> dict[str, dict]:
    out = {}
    for law, by_n in sorted(readings_by_law(rows).items()):
        found = conditions_of_readings(by_n, specs.get(law), scheme)
        if found:
            out[law] = found
    return out


def _recorded_parts(folder: Path | None, records: list[dict]) -> list[tuple]:
    from graph_scale_dynamics.operations import dex, dex_check
    from graph_scale_dynamics.operations import names as N
    out = []
    for record in records:
        path = dex_check.path_of(folder, str(record.get("bundle")))
        if path is None:
            continue
        stamp = dex_check._stamp(path)
        kept = _RECORDED_CONDITIONS.get(str(path))
        if kept is None or kept[0] != stamp:
            try:
                part = dex.read_in(path)
            except (OSError, ValueError, KeyError):
                continue
            laws = part.get("laws") or {}
            kept = (stamp, {law: entry["conditions"] for law, entry in laws.items()
                            if isinstance(entry.get("conditions"), dict) and entry["conditions"].get("numbers")},
                    {law: found for law, entry in laws.items() if (found := N.first_known(entry)) is not None})
            _RECORDED_CONDITIONS[str(path)] = kept
        out.append(kept)
    return out


def recorded_conditions(folder: Path | None, records: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for kept in _recorded_parts(folder, records):
        for law, found in kept[1].items():
            out.setdefault(law, found)
    return out


def numbers_of(registry: dict, recorded: dict[str, dict], read_here: dict[str, dict], first: dict) -> dict[str, int]:
    from graph_scale_dynamics.operations import names as N
    N.numbered_laws(registry, recorded, first)
    return N.numbered_laws(registry, read_here, first)


def recorded_first_known(folder: Path | None, records: list[dict]) -> dict[str, tuple]:
    out: dict[str, tuple] = {}
    for kept in _recorded_parts(folder, records):
        for law, found in kept[2].items():
            out[law] = min(out.get(law, found), found)
    return out


def busy(repo, campaign_id: str | None, laws=None) -> set[str]:
    if campaign_id is None:
        return set()
    out: set[str] = set()
    for table in ("analysis_queue", "candidate_evidence_rebuilds"):
        out |= {str(row["candidate_id"]) for row in repo.conn.execute(
            f"SELECT DISTINCT candidate_id FROM {table} WHERE campaign_id=? AND status IN ('queued','leased')",
            (str(campaign_id),)).fetchall()}
    return out if laws is None else out & {str(law) for law in laws}


def read_here(repo, campaign_id: str, law: str) -> tuple[dict | None, dict | None]:
    try:
        found = print_of(repo, campaign_id, law)
        return found, conditions_of(repo, campaign_id, law) if found is not None else None
    except (ArithmeticError, KeyError, TypeError, ValueError):
        return None, None


def zone_of(state: dict | None) -> dict[str, int]:
    return {str(law): int(zone["number"]) for zone in ((state or {}).get(STATE) or {}).get("zones") or []
            for law in zone.get("laws") or []}


def parked(state: dict | None) -> dict[str, str]:
    return {str(law): str(zone["parked"]) for zone in ((state or {}).get(STATE) or {}).get("zones") or []
            if zone.get("parked") for law in zone.get("laws") or []}


def order_of(state: dict | None) -> dict[str, int]:
    return {str(law): int(zone.get("rank") or zone["number"]) for zone in ((state or {}).get(STATE) or {}).get("zones") or []
            if not zone.get("parked") for law in zone.get("laws") or []}


def registry_of(repo, state: dict | None, root) -> dict:
    from graph_scale_dynamics.operations import dex, dex_check, imports
    from graph_scale_dynamics.operations import names as N
    held = N.load(repo)
    if held[N.ZONE] or root is None:
        return held
    folder = Path(root) / imports.FOLDER
    for record in dex_check.records(state):
        path = dex_check.path_of(folder, str(record.get("bundle")))
        if path is None:
            continue
        try:
            document = json.loads(dex.files(path, (dex.NAME,)).get(dex.NAME) or b"{}")
        except (OSError, ValueError):
            continue
        N.seeded(held, document)
    return held


def numbered(registry: dict, zones: list[dict], specs: dict) -> dict[int, int]:
    from graph_scale_dynamics.operations import names as N
    from graph_scale_dynamics.operations import zone_choice as Z
    out, seen = {}, set()
    for zone in sorted(zones, key=lambda z: int(z["number"])):
        first = zone["laws"][0]
        key = N.zone_key(name=zone["name"], terms=Z.term_set(specs[first]), dynamics=Z.dynamics_of(specs[first]))
        if key in seen:
            key = f"{key}#{min(zone['laws'])}"
        seen.add(key)
        out[int(zone["number"])] = N.zone_number(registry, key)
    return out


def class_of(state: dict | None, law: str) -> dict | None:
    held = (state or {}).get(STATE) or {}
    zone = next((z for z in held.get("zones") or [] if str(law) in (z.get("laws") or [])), None)
    if zone is None:
        return None
    return {"zone": zone["number"], "class": zone.get("class"), "name": zone.get("name"), "role": zone.get("role"),
            "parked": zone.get("parked"),
            "found": ((held.get("found") or {}).get("zone_class") or {}).get(str(zone["number"]))}


def family_of(spec: dict) -> str:
    from graph_scale_dynamics.research import neighbourhood as N
    return json.dumps(N.signature(spec), sort_keys=True, default=str)


def bar(found: dict | None) -> list[list]:
    starts = (found or {}).get("starts") or {}
    names = [name for name in ORDER if name in starts] + sorted(name for name in starts if name not in ORDER)
    out = []
    for name in names:
        read = starts[name].get("readout") or {}
        out.append([name, starts[name]["state"], list(starts[name].get("lit") or []), read.get("d"), read.get("step"),
                    read.get("apart")])
    return out


def strip(found: dict | None) -> list[list]:
    starts = (found or {}).get("starts") or {}
    names = [name for name in ORDER if name in starts] + sorted(name for name in starts if name not in ORDER)
    return [[name, starts[name]["state"],
             *[[starts[name]["probes"][probe]["trend"], starts[name]["probes"][probe]["at"]] for probe in F.PROBES]]
            for name in names]


def recorded(folder: Path | None, records: list[dict]) -> dict[str, dict]:
    from graph_scale_dynamics.operations import dex, dex_check
    out: dict[str, dict] = {}
    for record in records:
        path = dex_check.path_of(folder, str(record.get("bundle")))
        if path is None:
            continue
        stamp = dex_check._stamp(path)
        kept = _RECORDED.get(str(path))
        if kept is None or kept[0] != stamp:
            try:
                part = dex.read_in(path)
            except (OSError, ValueError, KeyError):
                continue
            kept = (stamp, {law: entry["fingerprint"] for law, entry in (part.get("laws") or {}).items()
                            if isinstance(entry.get("fingerprint"), dict)
                            and entry["fingerprint"].get("contract") == F.CONTRACT})
            _RECORDED[str(path)] = kept
        for law, found in kept[1].items():
            out.setdefault(law, found)
    return out


@study_mutation
def keep(repo, root: Path | None = None, *, now: float | None = None, force: bool = False) -> dict | None:
    from graph_scale_dynamics.operations import dex_check, focus
    state = focus.load(repo)
    if not dex_check.first(state) or not dex_check.records(state):
        return None
    clock = time.monotonic() if now is None else float(now)
    if not force and clock - _LAST.get(str(state["study"]), -1e18) < EVERY_SECONDS:
        return None
    _LAST[str(state["study"])] = clock
    found = group(repo, state, root)
    later = second_size(repo, state, keepers=True, root=root) if state.get(dex_check.ZONE) and not focus.by_hand(state) else None
    if later and later["changed"]:
        found = group(repo, state, root) or found
        if not state.get("current") and (state.get(dex_check.ZONE) or {}).get("chosen") is None and any(
                (standing(state).get(int(zone["number"])) or {}).get("status") == WAITING
                for zone in (state.get(STATE) or {}).get("zones") or []):
            dex_check.next_zone(repo, state)
    if found is not None or later:
        focus.save(repo, state)
    return found


def second_plan(state: dict | None) -> dict | None:
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import zone_search
    if S.scheme(S.in_force(state))["classer"] != "settled":
        return None
    return {"n": int(zone_search.planned(state, "second_n", SECOND_N)),
            "seeds": int(zone_search.planned(state, "second_seeds", SECOND_SEEDS)),
            "wait_hours": float(zone_search.planned(state, "second_wait_hours", SECOND_WAIT_HOURS)),
            "keepers": bool(zone_search.planned(state, "second_keepers", True)),
            "at_once": int(zone_search.planned(state, "second_at_once", SECOND_AT_ONCE))}


def hours_since(utc: str | None) -> float:
    from datetime import datetime, timezone
    if not utc:
        return 0.0
    then = datetime.strptime(str(utc), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - then).total_seconds() / 3600.0


def above_of(repo, campaign_id: str, law: str, plan: dict) -> dict | None:
    from graph_scale_dynamics.operations import zone_search
    if zone_search.run_whole(repo, campaign_id, law, plan["n"]) is None:
        return None
    chains = chains_of(repo, campaign_id, law)
    found = conditions_of(repo, campaign_id, law, plan["n"], chains) if chains else None
    read = bool(found) and int(found.get("n") or 0) == int(plan["n"])
    starts = (found or {}).get("starts") or {} if read else {}
    return {"n": plan["n"], "seeds": plan["seeds"], "campaign": str(campaign_id), "at": utc_now(), "read": read,
            "states": {name: cell["state"] for name, cell in starts.items()},
            "d": {name: cell.get("d") for name, cell in starts.items() if cell.get("d") is not None},
            "degree": {name: cell.get("degree") for name, cell in starts.items() if cell.get("degree") is not None}}


def recorded_chains(state: dict, root: Path | None, law: str) -> list[dict]:
    from graph_scale_dynamics.operations import dex_check, imports, prior
    folder = None if root is None else Path(root) / imports.FOLDER
    rows: list[dict] = []
    for record in dex_check.records(state):
        path = dex_check.path_of(folder, str(record["bundle"]))
        if path is not None:
            rows += [row for row in dex_check.recorded(path).get(str(law)) or [] if not prior.prior_chain(row)]
    return rows


def longer_first(repo, state: dict, held: dict, campaign: str, law: str, n: int, root: Path | None) -> bool:
    from graph_scale_dynamics.operations import dex_check, rows, zone_search
    taken = held.setdefault(LONGER, {})
    if str(law) in taken or zone_search.run_whole(repo, campaign, law, n) is None:
        return False
    own = [dict(row, law=row["candidate_id"], chain=row["start"]) for row in at_own_pairs(
        [row for other in alike(repo, str(campaign)) for row in rows.chain_runs(repo, law=str(law), campaign=other,
                                                                                n=int(n))], str(campaign))]
    owed = dex_check.longer_owed(recorded_chains(state, root, law), own, [str(law)], int(n)).get(str(law), {})
    wanted = owed.get(int(n))
    if not wanted:
        return False
    made = dex_check.buy_longer(repo, str(campaign), str(law), int(n), wanted, by="the second size")
    taken[str(law)] = {"starts": wanted, "n": int(n), "jobs": made, "at": utc_now()}
    if made:
        held["bought"][str(law)] = utc_now()
    return bool(made)


def second_size(repo, state: dict, *, keepers: bool = False, root: Path | None = None) -> dict | None:
    from graph_scale_dynamics.observability import schemes as S
    from graph_scale_dynamics.operations import focus, retired, study_seed, zone_search
    plan = second_plan(state)
    if plan is None or not state.get(STATE):
        return None
    name, conds = S.in_force(state), conditions(repo)
    if not conds:
        return None
    held = state[STATE].get(SECOND) or {"n": plan["n"], "seeds": plan["seeds"], "since_utc": utc_now(), "bought": {},
                                        "gave_up": {}}
    state[STATE][SECOND] = held
    home = study_seed.campaign_of(state)
    campaign = zone_search.edges_campaign(repo, state)
    plain = {law: S.class_of(name, dict(conds[law], above=None))[0] in C.PARKED_WHOLE for law in conds}
    first = sorted(law for law in conds if not plain[law] and law not in retired.here(state))
    owed = [law for law in first if not conds[law].get("above")]
    wave = owed
    if keepers and not owed and plan["keepers"]:
        rest = sorted(law for law in conds if plain[law] and not conds[law].get("above"))
        under_way = [law for law in rest if law in held["bought"]]
        wave = under_way + [law for law in rest if law not in held["bought"]][:max(0, plan["at_once"] - len(under_way))]
    changed = 0
    for law in wave:
        if law not in held["bought"]:
            spec = focus._spec_of(repo, home, law)
            if spec is None:
                conds[law]["above"] = {"n": plan["n"], "read": False, "states": {}, "why": "its law is not held here"}
                changed += 1
                continue
            zone_search.bought(repo, campaign, spec, plan["n"], seeds=plan["seeds"])
            held["bought"][law] = utc_now()
            continue
        if longer_first(repo, state, held, campaign, law, plan["n"], root):
            continue
        found = above_of(repo, campaign, law, plan)
        if found is None and hours_since(held["bought"][law]) > plan["wait_hours"]:
            why = zone_search.why_not_whole(repo, campaign, law, plan["n"]) or "its reading did not come"
            found = {"n": plan["n"], "read": False, "states": {}, "at": utc_now(),
                     "why": f"not read within {plan['wait_hours']:g} h: {why}"}
            held["gave_up"][law] = found["why"]
        if found is not None:
            conds[law]["above"] = found
            changed += 1
    if changed:
        repo.set_flag(CONDITIONS_FLAG, json.dumps(conds, sort_keys=True, separators=(",", ":")))
    read = sum(1 for law in first if (conds[law].get("above") or {}).get("read"))
    waiting = sum(1 for law in first if not conds[law].get("above"))
    both = [(cell["state"], (conds[law]["above"].get("states") or {}).get(start))
            for law in conds if (conds[law].get("above") or {}).get("read")
            for start, cell in (conds[law].get("starts") or {}).items()]
    held.update(starts_read=sum(1 for _was, then in both if then is not None),
                starts_unsettled=sum(1 for was, then in both if then is not None and then != was))
    held.update(wanted=len(first), read=read, waiting=waiting, laws=len(conds),
                above=sum(1 for law in conds if conds[law].get("above")),
                unsettled=sum(1 for law in conds if S.unsettled(conds[law])),
                said=second_words(plan, len(first), read, waiting, len(held["gave_up"])))
    if not waiting and not held.get("done_utc"):
        held["done_utc"] = utc_now()
    return {"n": plan["n"], "wanted": len(first), "read": read, "waiting": waiting, "changed": changed}


def second_words(plan: dict, wanted: int, read: int, waiting: int, gave_up: int) -> str:
    seeds = f"{plan['seeds']} seed{'' if plan['seeds'] == 1 else 's'}"
    if waiting:
        return (f"every law that is not parked is read at N={plan['n']:,} on {seeds} before a zone is chosen: "
                f"{read:,} of {wanted:,} read, {waiting:,} to come")
    lost = f"; {gave_up:,} not read in time keep their words of the size below" if gave_up else ""
    return (f"{read:,} of {wanted:,} laws not parked read at N={plan['n']:,} on {seeds}: a class is the words "
            f"that hold at both sizes{lost}")


def group(repo, state: dict, root: Path | None = None) -> dict | None:
    from graph_scale_dynamics.operations import dex_check, focus, imports, register, study_seed
    from graph_scale_dynamics.operations import zone_choice as Z
    campaign = study_seed.campaign_of(state)
    judged = ((state.get(dex_check.STATE) or {}).get("laws") or {})
    gone = study_seed.let_go(state)
    central = register.central_laws(state)
    wanted = sorted(law for law, entry in judged.items() if law not in gone and law not in central
                    and entry.get("verdict") in (Z.CONFIRMED, Z.UNMATCHED, Z.CARRIED, Z.READ))
    from graph_scale_dynamics.observability import schemes as S
    name = S.keep(repo, state)
    kept, conds = prints(repo), conditions(repo)
    before = set(kept) & set(conds)
    folder = None if root is None else Path(root) / imports.FOLDER
    theirs = recorded(folder, dex_check.records(state))
    held_as_recorded = {law for law in wanted if judged[law].get("verdict") == Z.CARRIED}
    places: dict[str, list[str]] = {}
    for law in wanted:
        places.setdefault(str(judged[law].get("read_in") or campaign), []).append(law)
    basis: dict[str, int] = {}
    for where, laws in places.items():
        found = bases(repo, where, laws) if campaign is not None else None
        if found is None:
            basis = None
            break
        basis.update(found)
    owed = [law for law in wanted if law not in held_as_recorded and campaign is not None
            and (law not in kept or law not in conds or not conds[law].get(WHOLE) or conds[law].get(TAKEN)
                 or stale(conds.get(law), basis, law))]
    earlier = (recorded_conditions(folder, dex_check.records(state)) if owed or held_as_recorded - set(conds)
               else {})
    for law in sorted(held_as_recorded):
        if (law not in kept or law not in conds) and law in theirs and law in earlier:
            kept[law], conds[law] = theirs[law], dict(earlier[law], **{TAKEN: register.AS_RECORDED})
    waiting = busy(repo, campaign, owed) if owed else set()
    read_again = 0
    for law in owed:
        where = str(judged[law].get("read_in") or campaign)
        if law in waiting and where == str(campaign):
            continue
        found, mine = read_here(repo, where, law)
        if found is None or mine is None:
            continue
        fresh = dict(S.steadied(name, mine, earlier.get(law)), **{WHOLE: True})
        if basis is not None and law in basis:
            fresh[BASIS] = basis[law]
        was = conds.get(law) or {}
        if was.get("above"):
            fresh["above"] = was["above"]
        read_again += 1
        kept[law], conds[law] = found, fresh
    kept = {law: kept[law] for law in wanted if law in kept and law in conds}
    conds = {law: conds[law] for law in kept}
    unread = [law for law in wanted if law not in kept]
    shown = [law for law in unread if law not in waiting]
    held = state.get(STATE) or {}
    above = sum(1 for law in kept if conds[law].get("above"))
    if (set(kept) == before and held.get("laws") == len(kept) and held.get("contract") == CONTRACT and not read_again
            and len(held.get("unread") or []) == len(shown) and int(held.get("awaiting_probes") or 0) == len(waiting)
            and int(held.get("above") or 0) == above):
        return None
    specs = {law: focus._spec_of(repo, campaign, law) for law in kept}
    families = {law: family_of(spec) for law, spec in specs.items() if spec}
    found = S.zoned(name, conds, families, {law: int((judged.get(law) or {}).get("score") or 0) for law in kept})
    made = {law: S.of("scorer", "makes")({"conditions": conds[law]}) for law in kept}
    apart = [{"law": law, "code": (judged.get(law) or {}).get("code"), "where": where,
              "beyond": len(register.reads_as(theirs[law], kept[law]))}
             for law in sorted(kept) if law in theirs and (where := F.differs(theirs[law], kept[law]))]
    from graph_scale_dynamics.operations import names as N
    from graph_scale_dynamics.operations import universality
    registry = registry_of(repo, state, root)
    stable = numbered(registry, found["zones"], specs)
    zones = []
    for zone in found["zones"]:
        first = zone["laws"][0]
        zones.append({"number": stable[int(zone["number"])], "rank": zone["number"], "class": zone["class"],
                      "name": zone["name"], "role": zone["role"],
                      "parked": zone["parked"], "worn": zone["worn"], "laws": zone["laws"],
                      "codes": {law: (judged.get(law) or {}).get("code") for law in zone["laws"]},
                      "terms": Z.term_set(specs[first]), "dynamics": Z.dynamics_of(specs[first]),
                      "best": zone["best"], "made": max((made[law]["score"] or 0.0) for law in zone["laws"]),
                      "strip": strip(kept[first]), "bar": bar(kept[first]),
                      "words": F.words(kept[first]), "starts": C.strip(conds[first]), "said": C.words(conds[first])})
    classes = [dict({k: v for k, v in entry.items() if k != "key"}, code=(judged.get(entry["of"]) or {}).get("code"),
                    zones=[stable.get(int(n), n) for n in entry.get("zones") or []],
                    offered=[stable.get(int(n), n) for n in entry.get("offered") or []],
                    role_words=C.ROLE_WORDS[entry["role"]], starts=C.strip(conds[entry["of"]]),
                    strip=strip(kept[entry["of"]]), bar=bar(kept[entry["of"]]),
                    term_sets=sorted({", ".join(Z.term_set(specs[law])) for law in kept
                                      if S.named(name, conds[law]) == entry["name"]}))
               for entry in found["classes"]]
    sizes = next((found["sizes"] for found in kept.values()), [])
    ladder = next((found.get("ladder") or [] for found in kept.values()), [])
    state[STATE] = {"contract": CONTRACT, "fingerprint": F.CONTRACT, "conditions": C.CONTRACT, "n": F.AT_N,
                    "scheme": S.described(name), "steadied": sum(1 for law in kept if conds[law].get("steadied")),
                    "above": above, SECOND: held.get(SECOND),
                    "offered_first": held.get("offered_first", found["offered"] if not above else None),
                    "unsettled": {law: S.unsettled(conds[law]) for law in kept if S.unsettled(conds[law])},
                    "made": {law: made[law]["score"] for law in kept if made[law]["score"]},
                    "sizes": sizes, "ladder": ladder, "at": utc_now(),
                    "campaign": campaign, "laws": len(kept), "families": found["families"], "zones": zones,
                    "classes": classes, "alone": found["alone"], "offered": found["offered"],
                    "parked": found["parked"], "differs": apart,
                    "differs_beyond": sum(1 for entry in apart if entry["beyond"]),
                    "found": universality.found(zones, conds, registry),
                    "as_recorded": len([law for law in kept if conds[law].get(TAKEN)]),
                    "central": len([law for law in judged if law in central and law not in gone]),
                    "awaiting_probes": len(waiting),
                    "unread": [{"law": law, "code": (judged.get(law) or {}).get("code")} for law in shown],
                    "compared": len([law for law in kept if law in theirs and not conds[law].get(TAKEN)]),
                    "tolerance": {probe: F.tolerance(probe) for probe in F.PROBES}}
    state.setdefault("events", []).append({"at": utc_now(), "dex_grouped": len(kept), "zones": len(zones),
                                           "classes": len(classes), "offered": found["offered"],
                                           "parked": found["parked"]["laws"]})
    repo.set_flag(FLAG, json.dumps(kept, sort_keys=True, separators=(",", ":")))
    repo.set_flag(CONDITIONS_FLAG, json.dumps(conds, sort_keys=True, separators=(",", ":")))
    records = dex_check.records(state)
    first = recorded_first_known(folder, records) if folder is not None else {}
    N.note_law_numbers(repo, numbers_of(registry, recorded_conditions(folder, records) if first else {}, conds, first))
    N.save(repo, registry)
    return {"laws": len(kept), "zones": len(zones), "classes": len(classes), "alone": found["alone"],
            "offered": found["offered"], "parked": found["parked"]["laws"], "differs": len(apart),
            "unread": len(unread)}


def standing(state: dict | None) -> dict[int, dict]:
    from graph_scale_dynamics.operations import zone_search
    held = (state or {}).get(STATE) or {}
    centres = {str(z.get("centre")): z for z in zone_search.zones(state) if z.get("centre")}
    now = {str(((state or {}).get("current") or {}).get("law") or "")} | {str(e["law"]) for e in zone_search.aside(state)}
    out = {}
    for zone in held.get("zones") or []:
        mapped = next((centres[law] for law in zone["laws"] if law in centres), None)
        out[int(zone["number"])] = ({"status": SEARCHED, "region": mapped.get("region"), "stage": mapped.get("stage"),
                                     "central": mapped.get("central"),
                                     "alike": sum(1 for law in zone["laws"] if law in set(mapped.get("members") or [])
                                                  or law == mapped.get("centre"))}
                                    if mapped is not None and mapped.get("stage") != PARKED else
                                    {"status": PARKED} if zone.get("parked") else
                                    {"status": SEARCHING} if now & set(zone["laws"]) else {"status": WAITING})
    return out


def depths_known(state: dict | None) -> dict[str, int]:
    from graph_scale_dynamics.operations import dex_check
    out: dict[str, int] = {}
    for law, entry in (((state or {}).get(dex_check.STATE) or {}).get("laws") or {}).items():
        sizes = [int(n) for n in entry.get("sizes") or []]
        if sizes:
            out[str(law)] = max(sizes)
    for law, entry in ((state or {}).get("depths") or {}).items():
        if (entry or {}).get("deepest"):
            out[str(law)] = max(out.get(str(law), 0), int(entry["deepest"]))
    return out


def centres_of(state: dict | None) -> dict[str, str]:
    from graph_scale_dynamics.operations import zone_search
    out = {str(z["centre"]): "the centre its zone was searched around" for z in zone_search.zones(state)
           if z.get("centre") and z.get("stage") != PARKED}
    for held in zone_search.aside(state):
        out[str(held["law"])] = "the centre whose edges are being read"
    current = (state or {}).get("current") or {}
    if current.get("search") and current.get("law"):
        out.setdefault(str(current["law"]), "the centre being searched now")
    return out


def shown(laws: list[str], codes: dict, centres: dict[str, str], depths: dict[str, int], scores: dict[str, int]
          ) -> dict | None:
    if not laws:
        return None
    order = sorted(laws, key=lambda law: (0 if law in centres else 1, -int(depths.get(law, 0)),
                                          -int(scores.get(law, 0)), str(codes.get(law) or law)))
    first = order[0]
    deeper = int(depths.get(first, 0)) > min(int(depths.get(law, 0)) for law in laws)
    why = centres.get(first) or (f"read to N={int(depths[first]):,}, the deepest of its laws" if deeper else
                                 "its best score" if scores.get(first) and len(laws) > 1 else
                                 "the first of its laws by code" if len(laws) > 1 else "its one law")
    return {"contract": SHOWN_CONTRACT, "law": first, "code": codes.get(first), "why": why, "order": order,
            "read_to": depths.get(first)}


def reading(state: dict | None) -> dict | None:
    held = (state or {}).get(STATE)
    if not held:
        return None
    from graph_scale_dynamics.operations import dex_check
    where = standing(state)
    centres, depths = centres_of(state), depths_known(state)
    scores = {str(law): int(entry.get("score") or 0)
              for law, entry in (((state or {}).get(dex_check.STATE) or {}).get("laws") or {}).items()}
    zones = [dict(zone, **where.get(int(zone["number"]), {"status": WAITING}),
                  show=shown(list(zone.get("laws") or []), zone.get("codes") or {}, centres, depths, scores))
             for zone in held.get("zones") or []]
    classes = []
    for entry in held.get("classes") or []:
        mine = [zone for zone in zones if zone.get("class") == entry.get("number")]
        codes = {law: code for zone in mine for law, code in (zone.get("codes") or {}).items()}
        classes.append(dict(entry, show=shown([law for zone in mine for law in zone.get("laws") or []], codes, centres,
                                              depths, scores)))
    held = dict(held, classes=classes)
    return dict(held, zones=zones, searched=sum(1 for z in zones if z["status"] == SEARCHED),
                offered=sum(1 for z in zones if z["status"] != PARKED),
                searching=next((z["number"] for z in zones if z["status"] == SEARCHING), None))


def _spent_and_typical(repo, campaign: str | None) -> tuple[dict[int, float], dict[int, float]]:
    if campaign is None:
        return {}, {}
    spent, typical = {}, {}
    for row in repo.conn.execute(
            "SELECT j.n AS n, COALESCE(SUM(a.wall_seconds),0) AS spent, "
            "SUM(a.wall_seconds) FILTER (WHERE j.status='done') / NULLIF(COUNT(DISTINCT j.job_id) FILTER (WHERE j.status='done'),0) AS typical "
            "FROM attempts a JOIN jobs j ON j.job_id=a.job_id WHERE j.campaign_id=? "
            "AND j.kind='simulate' AND a.wall_seconds IS NOT NULL GROUP BY j.n", (str(campaign),)).fetchall():
        spent[int(row["n"])] = float(row["spent"] or 0.0)
        if row["typical"] is not None:
            typical[int(row["n"])] = float(row["typical"])
    return spent, typical


def _cells(repo, campaign: str | None) -> dict[tuple[str, int], dict[str, int]]:
    if campaign is None:
        return {}
    out: dict[tuple[str, int], dict[str, int]] = {}
    for row in repo.conn.execute(
            "SELECT candidate_id, n, status, COUNT(*) AS c FROM jobs WHERE campaign_id=? AND kind='simulate' "
            "GROUP BY candidate_id, n, status", (str(campaign),)).fetchall():
        out.setdefault((str(row["candidate_id"]), int(row["n"])), {})[str(row["status"])] = int(row["c"])
    return out


def _cells_where_each_ran(repo, home: str | None, judged: dict, again: dict) -> dict:
    cells = _cells(repo, home)
    elsewhere: dict[str, set[str]] = {}
    for law, asked in again.items():
        if asked.get("campaign"):
            elsewhere.setdefault(str(asked["campaign"]), set()).add(str(law))
    for law, entry in judged.items():
        if entry.get("read_in"):
            elsewhere.setdefault(str(entry["read_in"]), set()).add(str(law))
    for campaign, laws in sorted(elsewhere.items()):
        if campaign == str(home):
            continue
        for key, cell in _cells(repo, campaign).items():
            if key[0] in laws:
                cells[key] = cell
    return cells


RATIO_FROM = 5


def _walls(repo, campaign: str | None) -> dict[tuple[str, int], float]:
    if campaign is None:
        return {}
    return {(str(row["candidate_id"]), int(row["n"])): float(row["each"]) for row in repo.conn.execute(
        "SELECT j.candidate_id AS candidate_id, j.n AS n, AVG(a.wall_seconds) AS each FROM attempts a "
        "JOIN jobs j ON j.job_id=a.job_id WHERE j.campaign_id=? AND j.kind='simulate' AND j.status='done' "
        "AND a.wall_seconds IS NOT NULL GROUP BY j.candidate_id, j.n", (str(campaign),)).fetchall()
        if row["each"] is not None}


def wall_ratio(n: int, walls: dict, recorded: dict) -> float:
    ratios = sorted(wall / float(recorded[law][str(n)]) for (law, size), wall in walls.items()
                    if size == int(n) and float((recorded.get(law) or {}).get(str(n)) or 0.0) > 0.0)
    return ratios[len(ratios) // 2] if len(ratios) >= RATIO_FROM else 1.0


def wall_ratios(repo, campaign: str | None) -> dict[int, float]:
    from graph_scale_dynamics.operations import dex_check
    walls, recorded = _walls(repo, campaign), dex_check.seconds_recorded(repo)
    out = {}
    for n in sorted({size for _law, size in walls}):
        ratios = sorted(wall / float(recorded[law][str(n)]) for (law, size), wall in walls.items()
                        if size == n and float((recorded.get(law) or {}).get(str(n)) or 0.0) > 0.0)
        if len(ratios) >= RATIO_FROM:
            out[int(n)] = ratios[len(ratios) // 2]
    return out


def _by_size(laws: list[str], sizes: list[int], cells: dict, typical: dict[int, float], seeds: int,
             recorded: dict | None = None, walls: dict | None = None) -> list[dict]:
    out = []
    recorded, walls = recorded or {}, walls or {}
    for n in sizes:
        row = {"n": int(n), "seeds": 0, "done": 0, "running": 0, "queued": 0, "left_seconds": 0.0, "rough": False,
               "by_record": 0}
        each = typical.get(int(n))
        rough = each is None
        if each is None:
            below = [m for m in typical if m < int(n)]
            each = typical[max(below)] * (int(n) / max(below)) ** 1.25 if below else None
        ratio = wall_ratio(int(n), walls, recorded)
        guessed = 0
        for law in laws:
            cell = cells.get((str(law), int(n))) or {}
            done = min(int(seeds), cell.get("done", 0))
            left = max(0, int(seeds) - done)
            row["seeds"] += int(seeds)
            row["done"] += done
            row["running"] += cell.get("leased", 0)
            row["queued"] += cell.get("queued", 0)
            told = float((recorded.get(str(law)) or {}).get(str(int(n))) or 0.0)
            if told > 0.0:
                row["left_seconds"] += left * told * ratio
                row["by_record"] += left
            elif each is not None:
                row["left_seconds"] += left * each
                guessed += left if rough else 0
        row["rough"] = bool(guessed)
        out.append(row)
    return out


def _between(began: str | None, ended: str | None) -> float | None:
    from graph_scale_dynamics.operations import zone_live
    a, b = zone_live.when(began), zone_live.when(ended)
    return None if a is None or b is None else max(0.0, (b - a).total_seconds())


PHASES = (("read", "import"), ("verify", "re-run"), ("class", "classify"), ("zone", "bounds"), ("push", "push"))
UNITS = {"read": "laws", "verify": "laws", "class": "laws read at N=16,384", "zone": "zones", "push": "central laws"}
WHAT = {"read": "the dex's laws and zones taken into this folder, and how each is taken",
        "verify": "laws run here again and compared with the dex, chain by chain",
        "class": ("each law's eight starts read at N=4,096, then again at N=16,384 on the seeds the design asks: a "
                  "class is what holds at both"),
        "zone": "each candidate zone searched, its couplings stepped and halved until its edges hold, or passed over",
        "push": "the central law of each mapped zone pushed to its N limit"}
NOT_BEGUN, UNDER_WAY, PHASE_DONE = "not begun", "under way", "done"
BY_HAND_PHASES = ("read", "verify")


def _timed(key: str, name: str, done: int, of: int, began: str | None, finished: str | None, left: float | None,
           now: str, *, share: float | None = None, **more) -> dict:
    elapsed = _between(began, finished or now)
    left = 0.0 if finished else left
    found = (1.0 if finished else 0.0) if not of else min(1.0, max(0.0, float(done) / float(of)))
    share = found if share is None else min(1.0, max(0.0, float(share)))
    state = PHASE_DONE if finished else UNDER_WAY if began else NOT_BEGUN
    share = 1.0 if finished else 0.0 if state == NOT_BEGUN else min(share, 0.999)
    return dict(more, key=key, name=name, done=int(done), of=int(of), began=began, finished=finished,
                share=round(share, 4), state=state, unit=UNITS.get(key), what=WHAT.get(key),
                elapsed_seconds=None if elapsed is None else round(elapsed, 1),
                left_seconds=None if left is None else round(max(0.0, float(left)), 1))


def _latest(stamps) -> str | None:
    found = sorted(str(stamp) for stamp in stamps if stamp)
    return found[-1] if found else None


def zone_pushes(state: dict | None) -> tuple[list[dict], list[dict]]:
    def by_a_zone(entry: dict) -> bool:
        return str(entry.get("by") or "").startswith("zone")
    listed = [dict(e) for e in (state or {}).get("pushed") or [] if e.get("law") and by_a_zone(e)]
    listed += [dict(e, by=f"zone {e.get('zone') or ''}".strip()) for e in (state or {}).get("central") or []
               if e.get("law")]
    ended = [dict(e) for e in (state or {}).get("pushed_done") or [] if e.get("law") and by_a_zone(e)]
    return listed, ended


def timeline(state: dict | None, check_phase: dict, now: str | None = None) -> list[dict]:
    from graph_scale_dynamics.operations import dex_check, register, zoning
    from graph_scale_dynamics.operations import zone_choice as Z
    now = now or utc_now()
    check = (state or {}).get(dex_check.STATE) or {}
    groups = (state or {}).get(STATE) or {}
    second = groups.get(SECOND) or {}
    zoned = (state or {}).get(zoning.KEY) or {}
    judged = check.get("laws") or {}
    again = register.to_read_again(state)
    began = check.get("began_utc")
    held = int(check_phase.get("of") or 0)
    names = dict(PHASES)
    dexes = dexes_of(state)
    out = []
    out.append(_timed("read", names["read"], held if began else 0, held, began, began if began else None, None, now,
                      mode=mode_label(register.modes(state)),
                      carried=int(check_phase.get("carried") or 0), run_here=int(check_phase.get("run_here") or 0),
                      cannot=int(check_phase.get("cannot") or 0), dexes=dexes))
    here = [str(law) for law in check_phase.get("run_here_laws") or []]
    rows = check_phase.get("by_n") or []
    verified = [law for law in here if law not in again and (judged.get(law) or {}).get("verdict") is not None]
    every = len(verified) >= len(here)
    verify_ended = (_latest((judged.get(law) or {}).get("at") for law in here) or began) if began and every else None
    running = sum(int(row.get("running") or 0) for row in rows)
    owed = sum(float(row.get("left_seconds") or 0.0) for row in rows)
    tally = {word: sum(1 for law in verified if (judged.get(law) or {}).get("verdict") == word)
             for word in (Z.CONFIRMED, Z.DENIED, Z.UNMATCHED, Z.READ)}
    out.append(_timed("verify", names["verify"], len(verified), len(here), began if began else None, verify_ended,
                      owed / max(1, running), now, workers_seconds_left=round(owed, 1), running=running,
                      rough=any(row.get("rough") for row in rows),
                      by_record=sum(int(row.get("by_record") or 0) for row in rows),
                      trusted=int(check_phase.get("carried") or 0), again=len(again), dexes=dexes, **tally))
    classed_done, classed_of = int(check_phase.get("classed") or 0), int(check_phase.get("to_class") or 0)
    wanted = int(second.get("wanted") or 0)
    second_read = int(second.get("read") or 0) + len(second.get("gave_up") or {})
    if second.get("since_utc") and wanted:
        second_share = second_read / wanted
    else:
        second_share = 1.0 if second.get("done_utc") else 0.0
    spent = _between(second.get("since_utc"), now) or 0.0
    waiting = int(second.get("waiting") or 0)
    second_left = (waiting * spent / second_read) if second_read and waiting else None
    class_ended = (_latest((check.get("done_utc"), verify_ended))
                   if verify_ended and check.get("done_utc") and not waiting else None)
    class_began = verify_ended or second.get("since_utc") or check.get("done_utc")
    out.append(_timed("class", names["class"], second_read, wanted, class_began,
                      class_ended, second_left, now, share=second_share,
                      steps=[{"n": 4096, "done": classed_done, "of": classed_of},
                             {"n": int(second.get("n") or SECOND_N), "done": second_read, "of": wanted,
                              "seeds": int(second.get("seeds") or SECOND_SEEDS), "began": second.get("since_utc"),
                              "chosen": bool(second.get("since_utc"))}]))
    zones = zoned.get("zones") or {}
    hours = zoned.get("hours_left")
    zone_began = zoned.get("since_utc") if class_ended or check.get("done_utc") else None
    zone_ended = (zoned.get("done_utc") or now) if zoned.get("done") and zone_began else None
    out.append(_timed("zone", names["zone"], int(zones.get("searched") or 0) + int(zones.get("passed_over") or 0),
                      int(zones.get("offered") or 0), zone_began, zone_ended,
                      None if hours is None else float(hours) * 3600.0, now,
                      zones_an_hour=zoned.get("zones_an_hour"), mapped=int(zones.get("mapped") or 0),
                      searched=int(zones.get("searched") or 0), passed_over=int(zones.get("passed_over") or 0),
                      zones_left=int(zones.get("left") or 0), searching=list(zoned.get("now") or []),
                      said=zoned.get("said"), in_no_zone=zoned.get("in_no_zone")))
    listed, ended = zone_pushes(state)
    push_began = next(iter(sorted(str(e["since"]) for e in listed + ended if e.get("since"))), None)
    push_ended = (_latest(e.get("ended_utc") for e in ended) or now) if zone_ended and not listed else None
    out.append(_timed("push", names["push"], len(ended), len(ended) + len(listed), push_began, push_ended,
                      push_left(len(ended), len(listed), _between(push_began, now)), now,
                      to=sorted({int(e["until"]) for e in listed + ended if e.get("until")}),
                      on_the_list=len(listed)))
    return out


def push_left(ended: int, listed: int, spent: float | None) -> float | None:
    if not ended or not listed or not spent:
        return None
    return listed * float(spent) / ended


def dexes_of(state: dict | None) -> list[dict]:
    from graph_scale_dynamics.operations import register
    out = []
    for read in register.reads(state):
        bundle = str(read.get("bundle") or "")
        done = register.progress_of(state, bundle)
        state_now = (PHASE_DONE if done["ended_utc"] else UNDER_WAY if done["laws"] else NOT_BEGUN)
        out.append({"bundle": bundle, "mode": read.get("mode"), "since_utc": read.get("since_utc"),
                    "laws": int(done["laws"]), "judged": int(done["judged"]), "ended_utc": done["ended_utc"],
                    "state": state_now})
    return out


def phase_now(phases: list[dict]) -> dict | None:
    return next((phase for phase in phases if phase.get("state") != PHASE_DONE), None)


def mode_label(taken: dict[str, str]) -> str | None:
    kinds = set(taken.values())
    if len(kinds) <= 1:
        return next(iter(kinds), None)
    return "; ".join(f"{bundle} {mode}" for bundle, mode in taken.items())


def check_title_of(taken: dict[str, str], level: int, again: int) -> str:
    kinds = set(taken.values())
    if len(kinds) <= 1:
        return check_title(next(iter(kinds), None), level, again)
    return "; ".join(f"{bundle}: {check_title(mode, level, again)}" for bundle, mode in taken.items())


def check_title(mode: str | None, level: int, again: int) -> str:
    from graph_scale_dynamics.operations import register
    if mode == register.AS_RECORDED:
        return (f"read in as recorded: the same science on this host model, one reading a zone run here again to "
                f"N={int(level):,} and compared chain by chain before the zoning"
                + (f"; {again:,} zone{'' if again == 1 else 's'} being read" if again else ""))
    if mode == register.ONE_A_ZONE:
        return f"read in as recorded, one reading a zone run here to N={int(level):,} and compared with the dex"
    if mode == register.PRIOR:
        return (f"read in as unverified prior: every law run again to N={int(level):,} and read on its own certified "
                f"seeds, its record kept beside and compared, never taken")
    return f"every law run again to N={int(level):,} and compared, chain by chain"


def sync(repo, state: dict | None) -> dict | None:
    from graph_scale_dynamics.operations import (behaviour_list, bottom_up, dex_check, dex_level, dex_progress, eta, focus, register,
                                                  study_seed)
    from graph_scale_dynamics.operations import zone_choice as Z
    if not dex_check.first(state) or not (dex_check.records(state) or (state or {}).get(dex_check.ZONE)):
        return None
    check = (state or {}).get(dex_check.STATE) or {}
    groups = (state or {}).get(STATE) or {}
    home = study_seed.campaign_of(state)
    sizes, level, seeds = dex_check.counted_of(dex_level.spec_of(repo, home)) if home else ([], 0, 3)
    gone = study_seed.let_go(state)
    held = [law for law in dex_check.laws_held(repo, home) if law not in gone]
    judged, again = check.get("laws") or {}, register.to_read_again(state)
    cannot = dex_check.cannot(state)
    run_here = [law for law in held if law not in cannot
                and ((judged.get(law) or {}).get("verdict") != Z.CARRIED or law in again)]
    carried = [law for law in held if (judged.get(law) or {}).get("verdict") == Z.CARRIED and law not in again]
    spent, typical = _spent_and_typical(repo, home)
    cells, recorded_seconds = _cells_where_each_ran(repo, home, judged, again), dex_check.seconds_recorded(repo)
    by_n = _by_size(run_here, list(sizes), cells, typical, seeds, recorded_seconds, _walls(repo, home))
    ends = (eta.read(repo, home=home, laws=run_here, sizes=sizes, seeds=seeds, cells=cells, recorded=recorded_seconds,
                     listed=list(behaviour_list.campaigns(repo)),
                     larger=[n for n in dex_level.sizes_of(dex_level.spec_of(repo, home)) if n > level])
            if focus.by_hand(state) else None)
    for row in by_n if ends else []:
        n = str(row["n"])
        row.update(left_seconds=ends["left"][n] * ends["each"][n], rough=int(n) in ends["guessed"], by_record=0)
    tally = check.get("counts") or {}
    read = sum(1 for law in held if law in judged and law not in again)
    denied = sum(1 for law in held if (judged.get(law) or {}).get("verdict") == "denied")
    taken = register.reading(state)
    found = {"contract": CONTRACT, "level": int(level), "seeds": int(seeds),
            "running": sum(row["running"] for row in by_n), "register": taken,
            "phases": [
                {"key": "check", "title": check_title_of(register.modes(state), int(level), len(again)),
                 "done": read, "of": len(held), "run_here": len(run_here), "run_here_laws": sorted(run_here),
                 "carried": len(carried),
                 "cannot": sum(1 for law in held if law in cannot),
                 "cannot_laws": [{"law": law, "code": (judged.get(law) or {}).get("code"), "why": str(cannot[law])[:200]}
                                 for law in held if law in cannot],
                 "classed": int(groups.get("laws") or 0) + len(groups.get("unread") or []),
                 "to_class": max(0, len(held) - denied - int(groups.get("central") or 0)),
                 "counts": {k: int(tally.get(k) or 0) for k in ("confirmed", "denied", "unmatched", "carried",
                                                                 "read")},
                 "matched_to": dict(check.get("matched_to") or {}),
                 "spent_seconds": sum(spent.get(n, 0.0) for n in sizes), "began": check.get("began_utc"),
                 "finished": check.get("done_utc"), "by_n": by_n, "rough": any(row["rough"] for row in by_n)},
                {"key": "grouped", "title": (f"every law classed by the condition of its eight starts at "
                                             f"N={F.AT_N:,}, the keepers parked"),
                 "done": int(groups.get("laws") or 0) + len(groups.get("unread") or []),
                 "of": max(0, len(held) - denied - int(groups.get("central") or 0)),
                 "central": int(groups.get("central") or 0), "unread": len(groups.get("unread") or []),
                 "zones": len(groups.get("zones") or []), "offered": int(groups.get("offered") or 0),
                 "parked": dict(groups.get("parked") or {}),
                 "classes": len(groups.get("classes") or []), "alone": int(groups.get("alone") or 0),
                 "differs": len(groups.get("differs") or []), "compared": int(groups.get("compared") or 0),
                 "differs_beyond": int(groups.get("differs_beyond") or 0),
                 "as_recorded": int(groups.get("as_recorded") or 0),
                 "awaiting_probes": int(groups.get("awaiting_probes") or 0),
                 "finished": groups.get("at") if check.get("done_utc") and groups.get("laws") else None}]}
    found["timeline"] = timeline(state, found["phases"][0])
    if focus.by_hand(state):
        found["phases"] = found["phases"][:1]
        found["eta"] = ends
        found["so_far"] = dex_check.run_so_far(check)
        found["in_turn"] = bottom_up.shown(repo, ends, len(run_here))
        found["deeper"] = dex_progress.larger(level, [int(n) for n in ends["ahead"]["each"]], ends["ahead"], len(run_here))
        found["timeline"] = [phase if phase["key"] != "verify" or phase["state"] == PHASE_DONE else
                             dict(phase, left_seconds=round(ends["dex_seconds"] / ends["workers"], 1), so_far=found["so_far"],
                                  share=min(0.999, ends["dex_share"]))
                             for phase in found["timeline"] if phase["key"] in BY_HAND_PHASES]
    found["now"] = (phase_now(found["timeline"]) or {}).get("key")
    found["phases"][0].pop("run_here_laws", None)
    return found


__all__ = ["ALIKE_SECONDS", "BASIS", "BY_HAND_PHASES", "FROM_READINGS", "ONE_READING", "conditions_of_readings", "read_from_readings",
           "readings_by_law", "alike", "at_own_pairs", "bases", "dexes_of", "rows_of", "stale", "starts_of", "CONDITIONS_FLAG", "CONTRACT", "LONGER", "longer_first", "recorded_chains", "NOT_BEGUN", "PHASES", "PHASE_DONE", "UNITS", "WHAT", "UNDER_WAY", "bar", "busy", "check_title", "FLAG", "ORDER", "PARKED", "SEARCHED", "SEARCHING", "SHOWN_CONTRACT", "STATE",
           "TAKEN", "WAITING", "WHOLE", "centres_of", "check_title_of", "mode_label", "chains_of", "class_of", "conditions", "conditions_of", "depths_known", "recorded_conditions", "family_of", "group",
           "keep", "order_of", "parked", "print_of", "prints", "read_here", "reading", "recorded", "shown", "standing", "strip",
           "phase_now", "sync", "timeline", "wall_ratio", "wall_ratios", "wanted_of", "zone_of", "zone_pushes"]
