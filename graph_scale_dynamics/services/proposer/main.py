from __future__ import annotations
import uuid
import argparse, os, random
from collections import Counter
from graph_scale_dynamics.domain.cadence import ticks
from graph_scale_dynamics.db.repo import Repo, retryable_db_error
from graph_scale_dynamics.decisions.engine import Policy, in_audit_sample
from graph_scale_dynamics.db.connection import DatabaseOperationalError
from graph_scale_dynamics.domain.model import CandidateState
from graph_scale_dynamics.domain.randomness import derive_seed
from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.observability.log import Log
from graph_scale_dynamics.research.proposal_memory import (
    FAMILY_MEMORY_VERSION, proposal_assessment,
)
from graph_scale_dynamics.research.search_measure import exposure_record
from graph_scale_dynamics.research.proposal_intelligence import (
    scaling_profile,
)
from graph_scale_dynamics.research.coupling import (
    REFERENCE_N, coupling_stratum,
    coupling_strength,
)
from graph_scale_dynamics.operations import campaign_control
from graph_scale_dynamics.services.proposer.blind import is_continuous as blind_is_continuous
from graph_scale_dynamics.research.hamiltonian_preflight import equilibrium_identity
from graph_scale_dynamics.scheduling.admission import SLOT_BASE_BLOCK, SLOT_PROPOSED, SLOTS, admission_slot
from graph_scale_dynamics.scheduling.admission import waiting_to_learn, without_the_waiting
from graph_scale_dynamics.services.proposer.blind import blind_batch, law_stream
from graph_scale_dynamics.services.proposer.blind import DUPLICATES, PRODUCED, STRATUM_UNFILLED
from graph_scale_dynamics.services.proposer.blind import identity_version as blind_identity_version

def admission(live_laws: list[dict], *, pool_min: int, max_active: int, top_base_n: int) -> dict:
    counts = Counter(admission_slot(str(row.get("state")), row.get("action"), row.get("next_n"), top_base_n)
                     for row in live_laws)
    proposed, base_block = counts[SLOT_PROPOSED], counts[SLOT_BASE_BLOCK]
    window = max_active + pool_min
    if proposed >= pool_min:
        reason = f"{proposed} proposed laws await validation, at the pool of {pool_min}"
    elif base_block >= window:
        reason = f"{base_block} laws are in their base block, at the window of {window}"
    else:
        reason = f"{base_block} of {window} base-block places taken, {proposed} of {pool_min} proposed"
    return {"open": proposed < pool_min and base_block < window, "need": max(0, pool_min - proposed),
            "counts": {slot: counts[slot] for slot in SLOTS},
            "window": window, "reason": reason}


def _proposal_exposure_with_operator_metadata(spec: dict, **kwargs) -> dict:
    row = exposure_record(spec, **kwargs)
    coordinates = dict(row.get("coordinates") or {})
    coordinates["operators"] = sorted({
        str(term.get("op") or "unknown") for term in (spec.get("terms") or [])
    })
    row["coordinates"] = coordinates
    return row


def campaign_rng_seed(search_seed: int | str, candidate_count: int) -> int:
    return derive_seed("proposer-campaign", str(search_seed), int(candidate_count),
                       "proposer-contract-3")


EXTEND_ONLY_FLAG = "extend_only"


def extend_only(campaign: dict, flagged: frozenset[str] = frozenset()) -> bool:
    if str(campaign.get("campaign_id")) in flagged:
        return True
    if str(campaign.get(EXTEND_ONLY_FLAG) or "").strip().lower() in ("1", "true", "yes"):
        return True
    spec = campaign.get("spec")
    if isinstance(spec, str):
        try:
            import json as _json
            spec = _json.loads(spec)
        except ValueError:
            spec = None
    if isinstance(spec, dict):
        return bool((spec.get("search") or {}).get(EXTEND_ONLY_FLAG))
    return False


def proposal_targets(actives: list[dict],
                     flagged: frozenset[str] = frozenset()) -> list[dict]:
    return [campaign for campaign in actives if not extend_only(campaign, flagged)]


def proposal_target_banner(actives: list[dict],
                           flagged: frozenset[str] = frozenset()) -> str:
    targets = [str(c["campaign_id"]) for c in proposal_targets(actives, flagged)]
    line = f"proposer targets: {', '.join(targets) or 'none'} (every active campaign)"
    extending = [str(c["campaign_id"]) for c in actives if extend_only(c, flagged)]
    if extending:
        line += (f"; extend-only, no new candidates: {', '.join(extending)}. "
                 "Existing work, continuations and deeper rungs continue")
    return line


_ADMISSION_LOGGED: dict[str, bool] = {}


def _note_admission(log: Log, campaign_id: str, window: dict) -> None:
    if _ADMISSION_LOGGED.get(str(campaign_id)) != window["open"]:
        _ADMISSION_LOGGED[str(campaign_id)] = window["open"]
        log.write("admission_open" if window["open"] else "admission_closed", campaign=str(campaign_id)[:17],
                  reason=window["reason"], counts=window["counts"])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--var", default="var")
    parser.add_argument("--poll", type=float, default=ticks(1))
    args = parser.parse_args(argv)
    repo = Repo(args.db)
    service = f"proposer-{os.getpid()}"
    log = Log(args.var, service)
    log.write("start", home=str(args.campaign))
    try:
        while True:
            try:
                if repo.get_flag("paused", "0") == "1":
                    repo.heartbeat(service, {"paused": True, "proposal_campaigns": []})
                    repo.wait_for_work(30.0)
                    continue
                actives = repo.active_campaigns()
                if not actives and not repo.fleet_has_work():
                    log.write("exit", reason="no active campaign, analysis backlog or control event remains")
                    return 0
                targets = proposal_targets(actives, repo.extend_only_campaigns())
                windows = serve_campaigns(repo, log, targets)
                repo.heartbeat(service, {"active_campaigns": len(actives),
                                         "proposal_campaigns": [c["campaign_id"] for c in targets],
                                         "admission": windows})
            except DatabaseOperationalError as exc:
                if not retryable_db_error(exc):
                    raise
                log.write("database_busy", error=str(exc)[:200])
                try:
                    repo.conn.rollback_if_open()
                except Exception:
                    pass
            repo.wait_for_work(max(args.poll, 0.5))
    finally:
        repo.close()


def _top_up_blind(repo: Repo, log: Log, campaign: dict, candidates: list[dict], need: int,
                  rng: random.Random, existing: set[str], existing_physical: set[str]) -> None:
    spec = campaign["spec"]
    campaign_id = campaign["campaign_id"]
    grid = (spec.get("search_policy") or {}).get("grid")
    whitelist = list(spec.get("operator_whitelist") or dsl.OPERATORS)
    budget = spec.get("complexity_budget")
    if campaign_control.survey_state(repo, campaign_id) is not None:
        return
    ledger: list[dict] = []
    stops: list[dict] = []
    version = blind_identity_version(grid)
    seed_identity = campaign.get("search_seed")
    if seed_identity is None:
        seed_identity = campaign_id
    laws = blind_batch(rng, need, whitelist, grid, existing, existing_physical,
                       fingerprint=dsl.fingerprint,
                       physical_identity=lambda law: equilibrium_identity(law, version=version)[0],
                       complexity_budget=int(budget) if budget is not None else None, ledger=ledger,
                       streams=lambda index: law_stream(seed_identity, index), first_index=len(candidates),
                       stops=stops)
    for stop in stops:
        if stop["unfilled"]:
            unfilled = {"campaign_id": campaign_id, "stream_index": stop["stream_index"], "stratum": stop["unfilled"],
                        "valid_draws": stop["valid"], "reason": stop["reason"]}
            log.write(STRATUM_UNFILLED, **{k: v for k, v in unfilled.items() if k != "campaign_id"},
                      campaign=campaign_id[:17])
            repo.emit(STRATUM_UNFILLED, unfilled)
    from graph_scale_dynamics.db.draw_ledger import insert_proposal_draws
    if ledger and "stream_index" in ledger[0]:
        for index in sorted({row["stream_index"] for row in ledger}):
            insert_proposal_draws(repo, campaign_id, index, [row for row in ledger if row["stream_index"] == index])
    else:
        insert_proposal_draws(repo, campaign_id, len(candidates), ledger)
    family_cfg = dict(spec.get("proposer", {}).get("family_memory") or {})
    pool_id = f"{campaign_id}:{uuid.uuid4().hex}"
    admitted = []
    for pool_index, law in enumerate(laws):
        fingerprint = dsl.fingerprint(law)
        repo.insert_proposal_exposure(
            campaign_id,
            _proposal_exposure_with_operator_metadata(
                law, source="blind", lineage_parent=None, pool_id=pool_id,
                pool_index=pool_index, selected=True, candidate_id=fingerprint,
            ),
        )
        assessment = dict(proposal_assessment(law, {}, family_cfg))
        assessment["coupling_strength"] = round(coupling_strength(law, REFERENCE_N), 6)
        assessment["coupling_stratum"] = coupling_stratum(law, REFERENCE_N)
        assessment["beta"] = law["dynamics"]["beta"]
        assessment["declared_sweeps"] = law["dynamics"]["sweeps"]
        assessment["search_policy"] = "blind"
        assessment["selection_weight"] = 1.0
        assessment["pool_selection_probability"] = 1.0
        assessment["unfiltered"] = in_audit_sample(fingerprint, Policy.from_spec(spec).audit_fraction)
        repo.insert_candidate(fingerprint, campaign_id, law, law["dynamics"]["kind"],
                              dsl.complexity(law), CandidateState.PROPOSED.value,
                              lineage_parent=None, unfiltered=bool(assessment["unfiltered"]))
        repo.insert_proposal_assessment(campaign_id, fingerprint, FAMILY_MEMORY_VERSION,
                                        "blind", "off", assessment)
        admitted.append(law)
        log.write("proposed", candidate=fingerprint[:12], source="blind",
                  family=assessment["family_id"],
                  coefficient_region=assessment.get("coefficient_region_id"),
                  scaling_profile=assessment.get("scaling_profile"),
                  search_policy="blind")
    if admitted:
        repo.emit("candidates_proposed", {
            "campaign_id": campaign_id, "count": len(admitted),
            "search_policy": "blind", "proposal_intelligence_mode": "off",
            "scaling_profiles": dict(Counter(scaling_profile(law) for law in admitted)),
        })
    stopped = stops[-1] if stops and stops[-1]["reason"] != PRODUCED else None
    if len(admitted) < need:
        log.write("blind_batch_short", campaign=campaign_id[:17], wanted=need, produced=len(admitted),
                  stopped=stopped and stopped["reason"], stream=stopped and stopped["stream_index"],
                  valid_draws=sum(stop["valid"] for stop in stops))
    if admitted:
        campaign_control.clear_survey(repo, campaign_id)
    elif (need > 0 and existing_physical and not blind_is_continuous(grid) and stopped is not None
          and stopped["reason"] == DUPLICATES and not any(
            str(row.get("outcome")).startswith("predicted:") for row in ledger)):
        campaign_control.record_survey_complete(
            repo, campaign_id, held=len(existing_physical),
            wanted=int(spec.get("proposer", {}).get("pool_min", 4)),
            rounds=sum(stop["valid"] for stop in stops))


def serve_campaigns(repo: Repo, log: Log, targets: list[dict]) -> dict:
    windows = {}
    for campaign in targets:
        try:
            window = top_up(repo, log, campaign)
        except DatabaseOperationalError:
            raise
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"[:300]
            log.write("top_up_failed", campaign=str(campaign["campaign_id"]), error=error)
            try:
                repo.conn.rollback_if_open()
            except Exception:
                pass
            windows[str(campaign["campaign_id"])] = {"error": error}
            continue
        if window is not None:
            windows[str(campaign["campaign_id"])] = window
    return windows


def top_up(repo: Repo, log: Log, campaign: dict) -> dict | None:
        spec = campaign["spec"]
        if not spec.get("proposer"):
            return None
        pool_min = int(spec.get("proposer", {}).get("pool_min", 4))
        max_active = int(spec.get("max_active_candidates", 6))
        campaign_id = campaign["campaign_id"]
        window = admission(without_the_waiting(repo.live_laws_latest_decision(campaign_id),
                                               waiting_to_learn(repo, str(campaign_id))), pool_min=pool_min,
                           max_active=max_active, top_base_n=Policy.from_spec(spec).base_sizes[-1])
        _note_admission(log, campaign_id, window)
        if window["open"]:
            from graph_scale_dynamics.operations import study
            if study.budget_reached(repo, campaign_id):
                return window
            proposed_count = window["counts"][SLOT_PROPOSED]
            candidates = repo.candidates(campaign_id)
            room = study.budget_room(repo, campaign_id, len(candidates))
            if room is not None and room <= 0:
                return window
            seed_identity = campaign.get("search_seed")
            if seed_identity is None:
                seed_identity = campaign_id
            rng = random.Random(campaign_rng_seed(seed_identity, len(candidates)))
            existing = {c["candidate_id"] for c in candidates}
            identity = blind_identity_version((spec.get("search_policy") or {}).get("grid"))
            existing_physical = {equilibrium_identity(c["spec"], version=identity)[0] for c in candidates}
            need = pool_min - proposed_count if room is None else min(pool_min - proposed_count, room)
            from graph_scale_dynamics.scheduling.search_policy import kind_of
            declared_kind = kind_of(spec)
            if declared_kind is not None and not declared_kind.proposes:
                return window
            if declared_kind is not None and declared_kind.name == "blind":
                _top_up_blind(repo, log, campaign, candidates, need, rng, existing, existing_physical)
                return window
            raise ValueError(f"campaign {campaign_id} declares no blind draw: nothing else proposes laws")
        return window


if __name__ == "__main__":
    from graph_scale_dynamics.operations.process_ownership import die_with_owner
    die_with_owner()
    raise SystemExit(main())
