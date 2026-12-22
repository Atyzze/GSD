from __future__ import annotations




def render(section: dict, label: str) -> list[str]:
    if not section or section.get("error"):
        return [f"  {label}: the d_s shape not read ({(section or {}).get('error', 'no section')})"] if section else []
    cells = []
    for n, rung in (section.get("by_rung") or {}).items():
        cover = rung.get("coverage") or {}
        if cover.get("seeds"):
            cells.append(f"{int(n):,}: {cover['within_1']:.0%}/{cover['within_2']:.0%} of {cover['seeds']:,}"
                         + (f", drift {rung['median_abs_drift']:.2f}" if rung.get("median_abs_drift") is not None
                            else ""))
    steps = section.get("flat_before_settled") or {}
    flat, drifting = steps.get("flat") or {}, steps.get("drifting") or {}
    tail = ""
    if sum(flat.values()) + sum(drifting.values()):
        tail = (f"; a flat exponent then {flat.get('settled', 0)} settled, {flat.get('moved', 0)} moved, a drifting "
                f"one {drifting.get('settled', 0)} and {drifting.get('moved', 0)}")
    return [f"  {label}: d_s's error covers its seeds (within 1 and 2, of seeds) " + ("; ".join(cells) or "-") + tail]
