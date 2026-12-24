from __future__ import annotations

from graph_scale_dynamics.scheduling.job_labels import LONGER_STAGE

NOT_LONGER_SQL = f"j.stage NOT LIKE '{LONGER_STAGE}%'"
SAID = ("a chain run longer than its size's first run may take hours: no more of them run at a time than the share of the workers that carries chains on, "
        "while anything else can be taken")


def going(repo) -> int:
    row = repo.conn.execute(f"SELECT COUNT(*) AS k FROM jobs j WHERE j.kind='simulate' AND j.status='leased' AND NOT ({NOT_LONGER_SQL})").fetchone()
    return int(row["k"] or 0) if row is not None else 0


def most(repo) -> int:
    from graph_scale_dynamics.operations import to_the_end
    return max(1, to_the_end.at_once(repo))


def full(repo) -> bool:
    return (found := going(repo)) > 0 and found >= most(repo)


def held_back(repo) -> bool:
    if not full(repo):
        return False
    from graph_scale_dynamics.db.repo_jobs import SMALLER_SIZES_ENDED
    from graph_scale_dynamics.db.repo_shared import TERMINAL_STATES, runnable_candidate_sql
    from graph_scale_dynamics.domain.model import utc_now
    return repo.conn.execute(
        "SELECT 1 FROM jobs j JOIN campaigns c ON c.campaign_id=j.campaign_id JOIN campaign_candidates cc ON cc.campaign_id=j.campaign_id AND cc.candidate_id=j.candidate_id "
        f"WHERE j.kind='simulate' AND j.status='queued' AND c.status='active' AND c.workers_target IS DISTINCT FROM 0 AND {runnable_candidate_sql('cc.state')} "
        f"AND (j.next_attempt_utc IS NULL OR j.next_attempt_utc<=?) AND {NOT_LONGER_SQL} AND {SMALLER_SIZES_ENDED} LIMIT 1", (*TERMINAL_STATES, utc_now())).fetchone() is not None


__all__ = ["NOT_LONGER_SQL", "SAID", "full", "going", "held_back", "most"]
