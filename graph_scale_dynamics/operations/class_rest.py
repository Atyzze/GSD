from __future__ import annotations

from graph_scale_dynamics.operations import focus

AT_REST = ("a class's own campaign at rest: every law of it decided and nothing queued, its class not in focus; "
           "work put into it wakes it")
WOKEN = "work was put into a class's campaign at rest"


def may_rest(state: dict | None) -> set[str]:
    if not state:
        return set()
    now = {str(c) for c in (state.get("campaigns") or {}).values()}
    return {str(c) for key, held in (state.get("class_campaigns") or {}).items() if key not in (focus.SHARED, state.get(focus.IN_FOCUS))
            for c in (held.get("campaigns") or {}).values() if str(c) not in now}


def _class_owned(state: dict | None) -> list[str]:
    return sorted({str(c) for key, held in ((state or {}).get("class_campaigns") or {}).items() if key != focus.SHARED
                   for c in (held.get("campaigns") or {}).values()})


def resting(repo, state: dict | None) -> list[str]:
    owned = _class_owned(state)
    if not owned:
        return []
    return [str(row["campaign_id"]) for row in repo.conn.execute(
        "SELECT campaign_id FROM campaigns WHERE status='completed' AND campaign_id=ANY(?)", (owned,)).fetchall()]


def wake_owed(repo, state: dict | None) -> list[str]:
    from graph_scale_dynamics.domain.model import TERMINAL_CANDIDATE_STATES
    asleep = resting(repo, state)
    if not asleep:
        return []
    owed = sorted({str(row["campaign_id"]) for row in repo.conn.execute(
        "SELECT campaign_id FROM jobs WHERE campaign_id=ANY(?) AND status IN ('queued','leased') "
        "UNION SELECT campaign_id FROM analysis_queue WHERE campaign_id=ANY(?) AND status IN ('queued','leased') "
        "UNION SELECT campaign_id FROM candidate_evidence_rebuilds WHERE campaign_id=ANY(?) "
        "AND status IN ('queued','leased') "
        "UNION SELECT campaign_id FROM campaign_candidates WHERE campaign_id=ANY(?) AND NOT (state=ANY(?))",
        (asleep, asleep, asleep, asleep, sorted(TERMINAL_CANDIDATE_STATES))).fetchall()})
    for campaign_id in owed:
        repo.set_campaign_status(campaign_id, "active")
        repo.record_campaign_event(campaign_id, "campaign_woken", {"reason": WOKEN})
    return owed
