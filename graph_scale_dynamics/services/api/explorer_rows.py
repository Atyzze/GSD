from __future__ import annotations

from datetime import datetime, timedelta, timezone

from graph_scale_dynamics.domain.model import TERMINAL_CANDIDATE_STATES
from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
from graph_scale_dynamics.observability import law_status
from graph_scale_dynamics.research.coupling import coupling_stratum
from graph_scale_dynamics.research.law_identity import campaign_version, node_identity, shared_laws
from graph_scale_dynamics.research.proposal_intelligence import scaling_profile

CONTRACT = "gsd-explorer-changes-1"
PARTS = ["api", "explorer", "changes"]
EVERY, PROPOSED = "study", "PROPOSED"
MOST_LAWS = 500
LATE_EVENTS, LATE_SECONDS = 50, 2


def node(candidate: dict, *, identity: dict, coupling: str, status: dict | None, law: str, code: str | None, number: int | None,
         largest_n: int | None, measured_rungs: int, event_utc: str | None, estimate: float | None = None,
         source: str | None = None) -> dict:
    state, spec = candidate["state"], candidate["spec"]
    terms, proposed = spec.get("terms") or [], state == PROPOSED
    return {
        "candidate_id": candidate["candidate_id"], "ensemble_code": code, "candidate_number": number, **identity,
        "lineage_parent": candidate["lineage_parent"], "law": law, "terms": terms, "state": state,
        "state_reason": candidate.get("state_reason"), **({} if status is None else {"status": status}),
        "coupling_stratum": coupling, "scaling_profile": scaling_profile(spec),
        "coefficient_scales": sorted({str((term.get("coeff") or {}).get("scale") or "one") for term in terms}),
        "term_operators": sorted({str(term.get("op") or "unknown") for term in terms}),
        "created_utc": candidate.get("created_utc"), "event_utc": event_utc, "complexity": candidate["complexity"],
        "largest_n": largest_n, "measured_rungs": measured_rungs, "d_s_estimate": estimate, "d_s_source": source,
        "status_group": "proposed" if proposed else "past" if state in TERMINAL_CANDIDATE_STATES else "active"}


def newest_event(repo) -> int:
    row = repo.conn.execute("SELECT MAX(state_event_id) AS at FROM candidate_state_history").fetchone()
    return int((row or {})["at"] or 0) if row else 0


def _moved(repo, since: int, campaign_id: str | None) -> list[dict]:
    late = (datetime.now(timezone.utc) - timedelta(seconds=LATE_SECONDS)).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    only, named = ("AND campaign_id=? ", (str(campaign_id),)) if campaign_id is not None else ("", ())
    return [dict(row) for row in repo.conn.execute(
        "SELECT campaign_id,candidate_id,MAX(state_event_id) AS at FROM candidate_state_history "
        f"WHERE state_event_id>? AND (state_event_id>? OR created_utc>=?) {only}"
        "GROUP BY campaign_id,candidate_id ORDER BY at LIMIT ?",
        (since - LATE_EVENTS, since, late, *named, MOST_LAWS)).fetchall()]


def _rows_of(repo, campaign_id: str, laws: list[str], shared: dict) -> list[dict]:
    from graph_scale_dynamics.services.api import overview as O
    marks, given = ",".join("?" for _ in laws), (str(campaign_id), *laws)
    version = ((repo.campaign(campaign_id) or {}).get("spec") or {}).get("analysis_version") or ANALYSIS_VERSION
    campaign_version(repo, campaign_id)

    def read(sql: str, *more) -> list:
        return repo.conn.execute(sql.format(marks=marks), (*given, *more)).fetchall()
    ahead = {str(row["candidate_id"]): int(row["n"]) for row in read(
        "SELECT candidate_id,MAX(n) AS n FROM jobs WHERE campaign_id=? AND candidate_id IN ({marks}) "
        "AND status IN ('queued','leased') GROUP BY candidate_id")}
    ordinals: dict[str, dict] = {}
    for row in read("SELECT candidate_id,n,MIN(graph_ordinal) AS ordinal FROM jobs WHERE campaign_id=? AND candidate_id IN ({marks}) "
                    "AND kind='simulate' AND graph_ordinal IS NOT NULL GROUP BY candidate_id,n"):
        ordinals.setdefault(str(row["candidate_id"]), {})[int(row["n"])] = int(row["ordinal"])
    decided = {str(row["candidate_id"]): row["created_utc"] for row in read(
        "SELECT candidate_id,created_utc FROM engine_decisions_latest WHERE campaign_id=? AND candidate_id IN ({marks})")}
    numbers = {str(row["candidate_id"]): row["candidate_number"] for row in read(
        "SELECT candidate_id,candidate_number FROM campaign_candidates WHERE campaign_id=? AND candidate_id IN ({marks})")}
    rungs: dict[str, list[dict]] = {}
    for row in read("SELECT candidate_id,n,summary_json FROM rung_summaries WHERE campaign_id=? AND candidate_id IN ({marks}) "
                    "AND analysis_version=? ORDER BY candidate_id,n", version):
        rungs.setdefault(str(row["candidate_id"]), []).append({"n": row["n"]} | O._published_dims(O.json.loads(row["summary_json"])))
    out = []
    for row in read("SELECT * FROM candidates WHERE campaign_id=? AND candidate_id IN ({marks})"):
        law, spec, proposed = str(row["candidate_id"]), O.json.loads(row["spec_json"]), row["state"] == PROPOSED
        read_here = [] if proposed else rungs.get(law, [])
        point = O._authoritative_dimension_point(law, {"rungs": read_here}) or {}
        largest = max([int(found["n"]) for found in read_here] + ([ahead[law]] if law in ahead and not proposed else []), default=None)
        stamps = [row["updated_utc"], row["created_utc"], None if proposed else decided.get(law)]
        out.append(node(
            dict(row) | {"spec": spec}, identity=node_identity(law, spec, shared, campaign_id), coupling=coupling_stratum(spec),
            status=None if proposed else law_status.of_row({"state": row["state"], "state_reason": row["state_reason"], "largest_n": largest}),
            law=O.law_label(spec), code=O.ensemble_code(ordinals[law]) if law in ordinals else None, number=numbers.get(law),
            largest_n=largest, measured_rungs=len(read_here), event_utc=max((stamp for stamp in stamps if stamp), default=None),
            estimate=point.get("d_s_estimate"), source=point.get("d_s_source")) | {"campaign_id": str(campaign_id)})
    return out


def changes(repo, since: int, campaign_id: str | None = None) -> dict:
    moved, by_campaign = _moved(repo, since, campaign_id), {}
    for row in moved:
        by_campaign.setdefault(str(row["campaign_id"]), []).append(str(row["candidate_id"]))
    shared = shared_laws(repo) if moved else {}
    return {"contract": CONTRACT, "since": max([since, *(int(row["at"]) for row in moved)]), "more": len(moved) >= MOST_LAWS,
            "nodes": [row for cid, laws in by_campaign.items() for row in _rows_of(repo, cid, laws, shared)]}


def asked(query: dict) -> tuple[int, str | None]:
    since, campaign_id = (query.get("since") or [""])[0], (query.get("campaign") or [EVERY])[0]
    if not str(since).isdigit():
        raise ValueError("say since which event: /api/explorer/changes?since=<the number the last answer gave>")
    return int(since), None if campaign_id == EVERY else str(campaign_id)


__all__ = ["CONTRACT", "MOST_LAWS", "PARTS", "asked", "changes", "newest_event", "node"]
