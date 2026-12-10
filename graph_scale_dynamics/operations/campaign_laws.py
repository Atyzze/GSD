from __future__ import annotations

CONTRACT = "gsd-campaign-laws-1"
RULE = ("a law is put into a campaign by its normalized spec under its fingerprint, in the state the caller names; a "
        "law already in the campaign keeps its state where the caller asks only for its presence")


def put(repo, campaign_id: str, spec: dict, state: str, *, law: str | None = None,
        only_if_absent: bool = False) -> str:
    from graph_scale_dynamics.dsl import dsl
    normalized = dsl.normalize(spec)
    found = dsl.fingerprint(normalized) if law is None else str(law)
    if only_if_absent and repo.candidate(found, str(campaign_id)) is not None:
        return found
    repo.insert_candidate(found, str(campaign_id), normalized, normalized["dynamics"]["kind"],
                          dsl.complexity(normalized), state)
    return found


__all__ = ["CONTRACT", "RULE", "put"]
