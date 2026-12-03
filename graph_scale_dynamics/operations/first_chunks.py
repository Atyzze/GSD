from __future__ import annotations

import json
from types import SimpleNamespace

from graph_scale_dynamics.domain.model import utc_now

CONTRACT = "gsd-first-chunks-1"
FLAG = "first_chunks_refused"
KEPT = 200
RULE = "first chunk over its budget"
SAID = ("every first chunk is priced before its seed starts, from how the law's own first chunks grew over up to three "
        "sizes below, as the decision engine prices a rung it buys: one priced over the size's budget is not started "
        "and is listed here; one that passes is cut at its budget all the same, and a seed so cut before a whole chunk "
        "ends with nothing read and its law over budget at that size")


def priced(repo, campaign_id: str, law: str, n: int) -> dict | None:
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.decisions.engine import Policy, first_chunk_prediction
    spec = repo.campaign(str(campaign_id)) or {"campaign_id": str(campaign_id)}
    store = DecisionStore(repo, _Quiet(), spec)
    rows = store.seed_rows(str(campaign_id), str(law)) or {}
    rungs = [SimpleNamespace(n=int(size), seeds=[SimpleNamespace(**{key: row.get(key) for key in (
                 "first_chunk_units", "first_chunk_moves", "first_multiplier")}) for row in seeds])
             for size, seeds in sorted(rows.items())]
    policy = Policy.from_spec(store.spec)
    if not policy.work_budgets:
        return None
    try:
        return first_chunk_prediction(rungs, policy, int(n))
    except ValueError:
        return None


class _Quiet:
    def write(self, *_a, **_k) -> None:
        return None


def refused_all(repo) -> list[dict]:
    try:
        found = json.loads(repo.get_flag(FLAG, "") or "[]")
    except (TypeError, ValueError):
        return []
    return [entry for entry in found if isinstance(entry, dict)] if isinstance(found, list) else []


def past_sizes(repo, campaign_id: str, law: str) -> dict[int, int]:
    from graph_scale_dynamics.observability.child_diagnostics import PAST_BUDGET_TEXT
    out: dict[int, int] = {}
    for row in repo.conn.execute(
            "SELECT n,error FROM jobs WHERE campaign_id=? AND candidate_id=? AND kind='simulate' AND status='failed'",
            (str(campaign_id), str(law))).fetchall():
        if PAST_BUDGET_TEXT in str(row["error"] or ""):
            out[int(row["n"])] = out.get(int(row["n"]), 0) + 1
    return out


def past_words(n: int, seeds: int) -> str:
    return f"N={int(n):,}: {int(seeds)} seed(s) reached its budget in work before a whole chunk, their first: nothing read"


def refused_sizes(repo, campaign_id: str, law: str) -> set[int]:
    return {int(entry["n"]) for entry in refused_all(repo)
            if str(entry.get("campaign")) == str(campaign_id) and str(entry.get("law")) == str(law)} | set(
        past_sizes(repo, campaign_id, law))


def refuse(repo, campaign_id: str, law: str, n: int, prediction: dict, *, by: str) -> dict:
    held = refused_all(repo)
    entry = next((e for e in held if str(e.get("campaign")) == str(campaign_id) and str(e.get("law")) == str(law)
                  and int(e.get("n") or 0) == int(n)), None)
    if entry is None:
        entry = {"campaign": str(campaign_id), "law": str(law), "n": int(n), "by": by, "at": utc_now(),
                 "predicted": int(prediction["predicted"]), "budget": int(prediction["budget"]),
                 "from_n": int(prediction["from_n"]), "multiplier": int(prediction["multiplier"]),
                 "seeds": int(prediction["seeds"])}
        held.append(entry)
        repo.set_flag(FLAG, json.dumps(held[-KEPT:], sort_keys=True))
    return entry


def words(entry: dict) -> str:
    return (f"N={int(entry['n']):,}: its first chunk priced at {int(entry['predicted']):,} from N={int(entry['from_n']):,}, "
            f"more than the size's budget of {int(entry['budget']):,}: not started")


def checked(repo, campaign_id: str, law: str, n: int, *, by: str) -> dict | None:
    found = priced(repo, campaign_id, law, n)
    if found is None or found["fits"]:
        return None
    return refuse(repo, campaign_id, law, n, found, by=by)


def for_the_bundle(repo) -> dict:
    held = refused_all(repo)
    return {"contract": CONTRACT, "said": SAID, "refused": held, "count": len(held)}


__all__ = ["CONTRACT", "FLAG", "RULE", "SAID", "checked", "for_the_bundle", "past_sizes", "past_words", "priced",
           "refuse", "refused_all", "refused_sizes", "words"]
