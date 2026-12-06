from __future__ import annotations

CONTRACT = "gsd-dex-claims-2"
PROBES = ("d_s", "d_V", "d_B", "d_w")
_PROBES_FROM: dict[tuple, tuple[int, dict]] = {}
FILLED = [0]


def claim_of(entry: dict, science: str | None, carried: list[dict] | None = None) -> dict | None:
    sightings = [(int(s["top_n"]), int(s["score"])) for s in entry.get("seen") or []
                 if s.get("science") == science and s.get("score") is not None and int(s["score"]) > 0
                 and s.get("top_n")]
    out: dict = {}
    if sightings:
        first = min(n for n, _score in sightings)
        deepest = max(n for n, _score in sightings)
        out = {"n": first, "scores": sorted({score for n, score in sightings if n == first}),
               "deepest": {"n": deepest, "scores": sorted({score for n, score in sightings if n == deepest})}}
    probes = merged_probes([c.get("probes_from") for c in carried or [] if isinstance(c, dict)])
    if probes:
        out["probes_from"] = probes
    return out or None


def merged_probes(found: list[dict | None]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for block in found:
        for probe, at in (block or {}).items():
            if not isinstance(at, dict) or at.get("n") is None:
                continue
            if probe not in out or int(at["n"]) < int(out[probe]["n"]):
                out[probe] = {"n": int(at["n"]), **({"start": at["start"]} if at.get("start") else {})}
    return {probe: out[probe] for probe in PROBES if probe in out}


def probes_from(chains: dict) -> dict[str, dict]:
    from graph_scale_dynamics.observability import law_score as L
    out: dict[str, dict] = {}
    for rung in sorted((chains or {}).get("rungs") or [], key=lambda r: int(r.get("n") or 0)):
        n = int(rung.get("n") or 0)
        sides = {key: value for key, value in rung.items() if isinstance(value, dict) and key != "more_given"}
        sides.update({name: value for name, value in (rung.get("more_given") or {}).items() if isinstance(value, dict)})
        for start, side in sorted(sides.items()):
            for probe in PROBES:
                if probe not in out and L.reading(side.get(probe)) is not None:
                    out[probe] = {"n": n, "start": start}
    return {probe: out[probe] for probe in PROBES if probe in out}


def probes_of_law(repo, campaign_id: str, law: str) -> dict[str, dict]:
    from graph_scale_dynamics.observability import two_chains
    from graph_scale_dynamics.operations import dex_groups
    basis = dex_groups.bases(repo, str(campaign_id), [str(law)])
    if basis is None:
        count = repo.conn.execute("SELECT COUNT(*) AS c FROM measurements WHERE campaign_id=? AND candidate_id=?",
                                  (str(campaign_id), str(law))).fetchone()
        held = int((count or {})["c"] or 0) if count else 0
    else:
        held = int(basis.get(str(law)) or 0)
    key = (str(getattr(repo, "db_target", "") or id(repo)), str(campaign_id), str(law))
    kept = _PROBES_FROM.get(key)
    if kept is not None and kept[0] == held:
        return kept[1]
    spec = (repo.campaign(str(campaign_id)) or {}).get("spec") or {}
    starts = (spec.get("sampling_contract") or {}).get("given_starts")
    rows = dex_groups.rows_of(repo, str(campaign_id), str(law)) if held else []
    chains = two_chains.chains_per_rung(rows, starts) if rows else {}
    found = probes_from(chains)
    own = [row for row in rows if str(row.get("campaign_id", campaign_id)) == str(campaign_id)]
    if not filled_starts(repo, campaign_id, law, chains if len(own) == len(rows) else
                         (two_chains.chains_per_rung(own, starts) if own else {})):
        return found
    _PROBES_FROM[key] = (held, found)
    return found


def filled_starts(repo, campaign_id: str, law: str, chains: dict) -> bool:
    from graph_scale_dynamics.db.connection import DatabaseOperationalError
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    from graph_scale_dynamics.observability import rung_starts
    fill = getattr(repo, "fill_rung_starts", None)
    blocks = rung_starts.blocks(chains)
    if not callable(fill) or not blocks:
        return True
    try:
        FILLED[0] += int(fill(str(campaign_id), str(law), ANALYSIS_VERSION, blocks) or 0)
    except DatabaseOperationalError:
        return False
    return True


__all__ = ["CONTRACT", "FILLED", "claim_of", "filled_starts", "merged_probes", "probes_from", "probes_of_law"]
