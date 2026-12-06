from __future__ import annotations

from graph_scale_dynamics.domain.campaign import StudyMembership


def all_of(repo) -> StudyMembership:
    return StudyMembership.from_rows(repo.all_campaigns())


def budgeted_of(repo) -> StudyMembership:
    from graph_scale_dynamics.operations.study import LAW_BUDGET_PREFIX
    budgets = {str(r['key'])[len(LAW_BUDGET_PREFIX):] for r in repo.conn.execute(
        "SELECT key FROM control WHERE key LIKE ? AND value<>''", (LAW_BUDGET_PREFIX + '%',)).fetchall()}
    rows = repo.conn.execute('SELECT campaign_id,status,spec_json FROM campaigns').fetchall()
    return StudyMembership.from_rows(rows, budgets)
