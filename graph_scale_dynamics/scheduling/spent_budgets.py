from __future__ import annotations

import json
import math

CONTRACT = "gsd-spent-budgets-1"
KEY = "moving_starts_run_to"
OF = "still_moving_at"
ROOM = 1.5
RULE = ("at a finite temperature a start none of whose seeds came to rest inside its budget at the size below runs, at the next, about as long as named "
        "here in multiples of the law's own sweeps and no longer: its budget there is what that length takes, priced from its own runs at the size below, "
        "half as much again kept in hand, and never more than the size's own. It still gets every size, and its word. A start with one seed at rest below, "
        "a law at zero temperature and a run made longer on purpose have the size's own budget")


def asked(spec: dict | None) -> int:
    return int(((spec or {}).get("limits") or {}).get(KEY) or 0)


def problems(limits: dict) -> list[str]:
    value = limits.get(KEY)
    return [] if value is None or (isinstance(value, int) and not isinstance(value, bool) and value > 0) else [f"limits.{KEY} is a positive integer"]


def _spent(chains_json) -> dict | None:
    found = json.loads(chains_json) if isinstance(chains_json, str) else chains_json
    return next((chain for chain in found or [] if isinstance(chain, dict) and chain.get("run_ended") == "budget" and not chain.get("certified")), None)


def below(repo, law: str, start: str, n: int) -> tuple[int, list[dict]] | None:
    rows = repo.conn.execute("SELECT n, chains_json FROM seed_chains WHERE candidate_id=? AND start=? AND n<? ORDER BY n DESC",
                             (str(law), str(start), int(n))).fetchall()
    here = [_spent(row["chains_json"]) for row in rows if int(row["n"]) == int(rows[0]["n"])]
    return (int(rows[0]["n"]), here) if here and all(here) else None


def kept(repo, spec: dict | None, law: dict, law_id: str, start: str, n: int) -> dict:
    multiples, dynamics = asked(spec), law.get("dynamics") or {}
    if not multiples or dynamics.get("zero_temperature"):
        return {}
    found = below(repo, law_id, start, n)
    if found is None:
        return {}
    from graph_scale_dynamics.scaleflow.one_shot import units_of
    from graph_scale_dynamics.scheduling.limits import work_budget, work_unit
    size, chains = found
    weights = work_unit(spec)["weights"]
    a_move = max(units_of(chain.get("parts"), weights) / max(1, int((chain.get("parts") or {}).get("moves") or 0)) for chain in chains)
    asks = math.ceil(ROOM * a_move * multiples * int(dynamics.get("sweeps") or 1) * int(n))
    return {"work_budget": min(asks, int(work_budget(spec, n))), OF: size} if asks > 0 else {}


__all__ = ["CONTRACT", "KEY", "OF", "ROOM", "RULE", "asked", "below", "kept", "problems"]
