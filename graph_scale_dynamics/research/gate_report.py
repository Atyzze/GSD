from __future__ import annotations



GATE_SECTION_CONTRACT = "gsd-structure-gate-report-1"

def folder_status(repo, campaign_id: str | None = None) -> dict:
    from graph_scale_dynamics.db.decision_store import (
        EARLY_STAGE_FLAG, early_stage_counts)
    from graph_scale_dynamics.decisions.engine import GATE_RULES, Policy

    policy = Policy()
    conn = repo.conn
    counts = early_stage_counts(conn, policy.gate_at_n)
    out = {"contract": GATE_SECTION_CONTRACT,
           "early_stage": {"switch": repo.get_flag(EARLY_STAGE_FLAG, "") == "on",
                           "agreements_needed": int(policy.early_gate_agreements), **counts},
           "rule": {"gap_exponent_at_most": policy.gap_exponent_at_most,
                    "diameter_exponent_at_least": policy.diameter_exponent_at_least,
                    "gap_window": list(policy.gap_window), "diameter_window": list(policy.diameter_window),
                    "early_gate_at_n": policy.early_gate_at_n, "gate_at_n": policy.gate_at_n,
                    "audit_in_flight_at_most": policy.gate_audit_in_flight}}
    if campaign_id:
        marks = ",".join("?" for _ in GATE_RULES)
        by_rule = {str(r["rule"]): int(r["c"]) for r in conn.execute(
            "SELECT rule, COUNT(*) AS c FROM engine_decisions_latest WHERE campaign_id=? "
            f"AND rule IN ({marks}) GROUP BY rule", (str(campaign_id), *sorted(GATE_RULES))).fetchall()}
        out["campaign"] = {"campaign_id": str(campaign_id), "laws_by_latest_rule": by_rule,
                           "audits_in_flight": by_rule.get("gate_audit", 0)}
    return out
