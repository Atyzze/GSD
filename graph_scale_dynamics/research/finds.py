from __future__ import annotations




FREE_OF_N = ("one", None)


def _scale(term):
    if isinstance(term, (list, tuple)):
        return term[3] if len(term) > 3 else None
    if isinstance(term, dict):
        coeff = term.get("coeff")
        return (coeff.get("scale") if isinstance(coeff, dict) else None) or term.get("scale")
    return None


def scales_with_n(spec) -> list[str] | None:
    terms = (spec or {}).get("terms") if isinstance(spec, dict) else None
    if not terms:
        return None
    return sorted({str(_scale(t)) for t in terms if _scale(t) not in FREE_OF_N})


def n_text(scales) -> str:
    if scales is None:
        return ""
    return "free of N" if not scales else ", ".join(scales)


__all__ = ["FREE_OF_N", "n_text", "scales_with_n"]
