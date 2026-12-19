from __future__ import annotations

from graph_scale_dynamics.domain.numeric import finite_number as _number


from graph_scale_dynamics.observability import two_chains

CONTRACT = "rung-starts-1"
KEPT_CELL = ("mean", "se", "seeds")
PER_START = ("d_s", "d_V", "d_B", "d_w", "mean_degree", "giant_fraction", "reach", "kappa", "energy_per_node",
             "triangles_per_node", "squares_per_node")
ENDS, AT_CAP, MOVED, REFUSED = "ends", "at_cap", "moved", "refused"


def _short(value: float | None, digits: int = 6) -> float | None:
    return None if value is None else float(f"{value:.{digits}g}")


def ends_of(side: dict) -> dict:
    out = {}
    cap = side.get("ended_at_cap")
    if isinstance(cap, dict) and int(cap.get("of") or 0) > 0:
        out[AT_CAP] = [int(cap.get("seeds") or 0), int(cap["of"])]
    moved = side.get("moved")
    if isinstance(moved, dict) and _number(moved.get("mean")) is not None:
        out[MOVED] = [_short(_number(moved.get("mean"))), _short(_number(moved.get("se")), 4)]
    refused = side.get("refused_rung")
    if isinstance(refused, dict) and refused.get("refused"):
        out[REFUSED] = str(refused["refused"])
    return out


def _kept(side: dict) -> dict:
    ends = ends_of(side)
    refused = side.get("refused_rung")
    if isinstance(refused, dict) and refused.get("refused"):
        out = {"refused": {key: refused.get(key) for key in ("refused", "seeds", "why")}}
        counted = {key: value for key, value in ends.items() if key != MOVED}
        return dict(out, **({ENDS: counted} if counted else {}))
    out = {}
    for key in two_chains.QUANTITIES:
        cell = side.get(key) if isinstance(side.get(key), dict) else {}
        if cell.get("mean") is not None:
            out[key] = {part: cell[part] for part in KEPT_CELL if cell.get(part) is not None}
    if ends:
        out[ENDS] = ends
    return out


def block(rung: dict) -> dict:
    out: dict = {"starts_contract": CONTRACT}
    for chain in two_chains.CHAINS:
        if isinstance(rung.get(chain), dict):
            out[chain] = _kept(rung[chain])
    more = {name: _kept(side) for name, side in sorted((rung.get("more_given") or {}).items())
            if isinstance(side, dict)}
    if more:
        out["more_given"] = more
    return out


def blocks(chains: dict | None) -> dict[int, tuple[int, dict]]:
    return {int(rung["n"]): (int(rung["seeds"]), block(rung)) for rung in (chains or {}).get("rungs") or []}


def of_measurements(measurements: list[dict], starts: list | None = None,
                    alone: bool = False) -> dict[int, tuple[int, dict]]:
    return blocks(two_chains.chains_per_rung(measurements, starts, alone))


def per_start_of(summary: dict | None) -> dict | None:
    if not isinstance(summary, dict) or summary.get("starts_contract") != CONTRACT:
        return None
    sides = {chain: summary[chain] for chain in two_chains.CHAINS if isinstance(summary.get(chain), dict)}
    sides.update({name: side for name, side in sorted((summary.get("more_given") or {}).items())
                  if isinstance(side, dict)})
    out = {}
    for start, side in sides.items():
        cells = {key: [_short(_number(side[key].get("mean"))), _short(_number(side[key].get("se")), 4)]
                 for key in PER_START if isinstance(side.get(key), dict) and _number(side[key].get("mean")) is not None}
        if cells:
            out[start] = cells
    return out


def refused_of(summary: dict | None) -> dict | None:
    if not isinstance(summary, dict) or summary.get("starts_contract") != CONTRACT:
        return None
    sides = {chain: summary[chain] for chain in two_chains.CHAINS if isinstance(summary.get(chain), dict)}
    sides.update({name: side for name, side in sorted((summary.get("more_given") or {}).items())
                  if isinstance(side, dict)})
    return {start: dict(side["refused"]) for start, side in sides.items()
            if isinstance(side.get("refused"), dict)} or None


def start_ends_of(summary: dict | None) -> dict | None:
    if not isinstance(summary, dict) or summary.get("starts_contract") != CONTRACT:
        return None
    sides = {chain: summary[chain] for chain in two_chains.CHAINS if isinstance(summary.get(chain), dict)}
    sides.update({name: side for name, side in sorted((summary.get("more_given") or {}).items())
                  if isinstance(side, dict)})
    return {start: dict(side[ENDS]) for start, side in sides.items() if isinstance(side.get(ENDS), dict) and side[ENDS]} or None


def sides_of_per_start(per_start: dict | None) -> dict:
    out: dict = {}
    more: dict = {}
    for start, cells in sorted((per_start or {}).items()):
        if not isinstance(cells, dict):
            continue
        side = {key: {"mean": value[0], "se": value[1]} for key, value in sorted(cells.items())
                if isinstance(value, list) and len(value) == 2 and _number(value[0]) is not None}
        if start in two_chains.CHAINS:
            out[start] = side
        else:
            more[start] = side
    if more:
        out["more_given"] = more
    return out


__all__ = ["AT_CAP", "CONTRACT", "ENDS", "KEPT_CELL", "MOVED", "PER_START", "REFUSED", "block", "blocks", "ends_of",
           "of_measurements", "per_start_of", "sides_of_per_start", "start_ends_of"]
