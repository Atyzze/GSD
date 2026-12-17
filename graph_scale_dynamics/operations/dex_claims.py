from __future__ import annotations
from graph_scale_dynamics.domain.names import PROBES

CONTRACT = "gsd-dex-claims-3"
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


def _target(repo) -> str:
    return str(getattr(repo, "db_target", "") or id(repo))


def restore(repo, held: dict | None) -> int:
    target, taken = _target(repo), 0
    for key, value in (held or {}).items():
        campaign, _, law = str(key).partition("|")
        if not law or not isinstance(value, list) or len(value) != 2 or not isinstance(value[1], dict):
            continue
        if (target, campaign, law) not in _PROBES_FROM:
            _PROBES_FROM[(target, campaign, law)] = (int(value[0]), value[1])
            taken += 1
    return taken


def kept_of(repo) -> dict[str, list]:
    target = _target(repo)
    return {f"{campaign}|{law}": [int(held), found] for (at, campaign, law), (held, found) in _PROBES_FROM.items()
            if at == target}


def probes_of_law(repo, campaign_id: str, law: str) -> dict[str, dict]:
    from graph_scale_dynamics.operations.law_reading import LawReading
    from graph_scale_dynamics.operations import dex_groups
    basis = dex_groups.bases(repo, str(campaign_id), [str(law)])
    if basis is None:
        count = repo.conn.execute("SELECT COUNT(*) AS c FROM measurements WHERE campaign_id=? AND candidate_id=?",
                                  (str(campaign_id), str(law))).fetchone()
        held = int((count or {})["c"] or 0) if count else 0
    else:
        held = int(basis.get(str(law)) or 0)
    key = (_target(repo), str(campaign_id), str(law))
    kept = _PROBES_FROM.get(key)
    if kept is not None and kept[0] == held:
        return kept[1]
    reading = LawReading.load(repo, campaign_id, law) if held else LawReading((), None)
    chains = reading.chains() if reading.rows else {}
    found = probes_from(chains)
    own = tuple(row for row in reading.rows if str(row.get("campaign_id", campaign_id)) == str(campaign_id))
    own_chains = chains if len(own) == len(reading.rows) else (LawReading(own, reading.starts).chains() if own else {})
    if not filled_starts(repo, campaign_id, law, own_chains, list(own)):
        return found
    _PROBES_FROM[key] = (held, found)
    return found


def filled_starts(repo, campaign_id: str, law: str, chains: dict, rows: list[dict] | None = None) -> bool:
    from graph_scale_dynamics.db.connection import DatabaseOperationalError
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    from graph_scale_dynamics.observability import rung_run, rung_starts
    fill = getattr(repo, "fill_rung_starts", None)
    blocks = rung_starts.blocks(chains)
    if not callable(fill) or not blocks:
        return True
    try:
        FILLED[0] += int(fill(str(campaign_id), str(law), ANALYSIS_VERSION, blocks) or 0)
        runs = rung_run.of_measurements(rows or [])
        if runs:
            FILLED[0] += int(fill(str(campaign_id), str(law), ANALYSIS_VERSION, runs, "over_run_contract") or 0)
    except DatabaseOperationalError:
        return False
    return True


__all__ = ["CONTRACT", "FILLED", "claim_of", "filled_starts", "kept_of", "merged_probes", "probes_from", "probes_of_law",
           "restore"]
