from __future__ import annotations

def every_law_families(body: dict) -> dict:
    table = (body or {}).get("every_law") or {}
    at = {name: i for i, name in enumerate(table.get("columns") or [])}
    return {str(r[at["candidate_id"]]): {"family": r[at["control_family"]],
                                         "ambiguous_with": r[at["ambiguous_with"]] or []}
            for r in table.get("rows") or []}
