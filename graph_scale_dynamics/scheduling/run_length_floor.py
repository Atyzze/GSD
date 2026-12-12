from __future__ import annotations

CONTRACT = "gsd-run-length-floor-1"
KEY = "run_length_floor_from"
RULE = ("from the size a design names, a seed of a law ends no lower in its chunks' multiplier than the most any of "
        "the law's seeds reached at a smaller size from that size on, read from the law's own measured runs in any "
        "campaign: a run the certificate passes below its floor runs its next doubling; a frozen chain still ends; a "
        "seed whose budget in work ends it below its floor ends at its budget, and says so. A design that names no "
        "size runs as before")


def armed_from(spec: dict | None) -> int | None:
    value = ((spec or {}).get("limits") or {}).get(KEY)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return None
    return int(value)


def floor_of(repo, spec: dict | None, law: str, n: int) -> int | None:
    start = armed_from(spec)
    conn = getattr(repo, "conn", None)
    if start is None or int(n) <= start or conn is None:
        return None
    row = conn.execute(
        "SELECT MAX(CAST(metrics_json::jsonb #>> '{health,rung_terminal,final_multiplier}' AS integer)) AS most "
        "FROM measurements WHERE candidate_id=? AND n>=? AND n<?", (str(law), start, int(n))).fetchone()
    most = row["most"] if row is not None else None
    return int(most) if most and int(most) > 1 else None


def floored(one_shot: dict | None, floor: int | None) -> dict | None:
    if one_shot is None or not floor:
        return one_shot
    return dict(one_shot, min_sweeps_multiplier=int(floor),
                max_sweeps_multiplier=max(int(one_shot.get("max_sweeps_multiplier") or 1), int(floor)))


__all__ = ["CONTRACT", "KEY", "RULE", "armed_from", "floor_of", "floored"]
