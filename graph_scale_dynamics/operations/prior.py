from __future__ import annotations

CONTRACT = "gsd-prior-1"
VERDICTS_FROM = 994
CERTIFIED, REFUSED = "certified", "refused"
WHY = ("made before every run carried its verdict: unverified prior data, kept as the baseline a heal is read against "
       "and never taken as a reading")
READING_FIELDS = ("conditions", "fingerprint", "scores", "score", "rank", "sizes", "claim", "verified")
KEPT_FIELDS = ("law", "spec", "codes", "seen")


def verdict(row: dict | None) -> str | None:
    row = row or {}
    if isinstance(row.get("certified"), bool) and row.get("certified_under"):
        return CERTIFIED if row["certified"] else REFUSED
    return None


def prior_chain(row: dict | None) -> bool:
    return verdict(row) is None


def build_of(part: dict | None) -> int | None:
    try:
        found = int((part or {}).get("build"))
    except (TypeError, ValueError):
        return None
    return found if found > 0 else None


def early(part: dict | None) -> bool:
    found = build_of(part)
    return found is not None and found < VERDICTS_FROM


def _scored(entry: dict) -> bool:
    return any(seen.get("score") for seen in entry.get("seen") or [] if isinstance(seen, dict))


def has_reading(entry: dict | None) -> bool:
    entry = entry or {}
    return any(entry.get(field) for field in READING_FIELDS) or _scored(entry)


def laws_of(part: dict | None) -> set[str]:
    part = part or {}
    laws = {str(law) for law in part.get("laws") or {}}
    verdicted = {str(row["law"]) for row in part.get("chains") or [] if row.get("law") is not None
                 and not prior_chain(row)}
    out = {str(row["law"]) for row in part.get("rungs") or [] if row.get("law") is not None
           and str(row["law"]) not in verdicted}
    out |= {str(row["law"]) for row in part.get("chains") or [] if row.get("law") is not None
            and str(row["law"]) not in verdicted}
    out |= {str(law) for law, entry in (part.get("laws") or {}).items() if has_reading(entry)
            and str(law) not in verdicted}
    return out & laws


def stripped(entry: dict) -> dict:
    seen = []
    for one in entry.get("seen") or []:
        if not isinstance(one, dict):
            continue
        held = dict(one, score=None)
        if one.get("score") is not None:
            held["prior_score"] = one["score"]
        seen.append(held)
    return dict({key: entry[key] for key in KEPT_FIELDS if key in entry}, seen=seen, verified=[], prior=True)


def kept_apart(part: dict) -> dict:
    from graph_scale_dynamics.operations import dex_export
    prior = laws_of(part)
    rows = part.get("chains") or []
    if not prior and not any(prior_chain(row) for row in rows):
        return dict(part, prior_laws=[])
    trimmed = dict(part, chains=[row for row in rows if not prior_chain(row)])
    kept = dex_export.kept_part(trimmed, {str(law) for law in part.get("laws") or {}} - prior)
    laws = dict(kept["laws"], **{str(law): stripped(entry) for law, entry in (part.get("laws") or {}).items()
                                 if str(law) in prior})
    counted = {"contract": CONTRACT, "why": WHY, "laws": len(prior),
               **{key: len(part.get(key) or []) - len(kept.get(key) or [])
                  for key in ("chains", "rungs", "zones", "regions")}}
    return dict(kept, laws=laws, classes=None if prior else part.get("classes"), prior_laws=sorted(prior),
                prior=counted)


def bundle_seeding(view: dict) -> dict:
    if not early(view):
        return dict(view, prior_laws=[])
    scored = list(view.get("scoring") or [])
    order = [entry["law"] for entry in scored]
    laws_only = order + [law for law in view.get("laws_only") or [] if law not in set(order)]
    return dict(view, scoring=[], laws_only=laws_only, regions=[], prior_laws=sorted(order),
                prior_scores={entry["law"]: entry["score"] for entry in scored},
                prior={"contract": CONTRACT, "why": WHY, "laws": len(order), "regions": len(view.get("regions") or [])})


def best_prior(entry: dict) -> int:
    return max((int(one["prior_score"]) for one in entry.get("seen") or []
                if isinstance(one, dict) and one.get("prior_score") is not None), default=0)


def total(parts: list[dict]) -> dict | None:
    found = [part.get("prior") for part in parts or [] if isinstance(part.get("prior"), dict)]
    if not found:
        return None
    out = {"contract": CONTRACT, "why": WHY, "parts": [part.get("name") for part in parts or [] if part.get("prior")]}
    for key in ("laws", "chains", "rungs", "zones", "regions"):
        out[key] = sum(int(one.get(key) or 0) for one in found)
    return out


def words(found: dict | None) -> list[str]:
    if not found or not found.get("laws"):
        return []
    plural = "" if found["laws"] == 1 else "s"
    return [f"{found['laws']:,} law{plural} read in as unverified prior: {found.get('chains') or 0:,} chains, "
            f"{found.get('rungs') or 0:,} readings and {found.get('zones') or 0:,} zones of the record kept beside, "
            f"never taken as readings; each law is written once read here"]


__all__ = ["CERTIFIED", "CONTRACT", "KEPT_FIELDS", "READING_FIELDS", "REFUSED", "VERDICTS_FROM", "WHY",
           "best_prior", "build_of", "bundle_seeding", "early", "has_reading", "kept_apart", "laws_of", "prior_chain",
           "stripped", "total", "verdict", "words"]
