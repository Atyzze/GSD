from __future__ import annotations

from graph_scale_dynamics.observability import two_chains


def _own(rung: dict, name: str) -> dict | None:
    side = rung.get(name) if name in two_chains.CHAINS else (rung.get("more_given") or {}).get(name)
    return side if isinstance(side, dict) else None


def drawn(chains: dict, measurements: list[dict], starts: list | None = None) -> dict:
    held = [(rung, [name for name in (*two_chains.CHAINS, *(rung.get("more_given") or {}))
                    if (_own(rung, name) or {}).get("refused_rung")]) for rung in chains.get("rungs") or []]
    sizes = {int(rung["n"]) for rung, refused in held if refused}
    if not sizes:
        return chains
    alone = {int(rung["n"]): rung for rung in two_chains.chains_per_rung(
        [row for row in measurements if int(row["n"]) in sizes], starts, True)["rungs"]}
    out = []
    for rung, refused in held:
        rung = dict(rung)
        for name in refused:
            side = _own(alone.get(int(rung["n"])) or {}, name)
            if side is None or side.get("refused_rung"):
                continue
            side = dict(side, log_diameter=_own(rung, name).get("log_diameter"))
            if name in two_chains.CHAINS:
                rung[name] = side
            else:
                rung["more_given"] = dict(rung["more_given"], **{name: side})
        out.append(rung)
    return dict(chains, rungs=out)


def as_if_ended(metrics: dict) -> dict:
    health = dict((metrics or {}).get("health") or {})
    ended = {"reason": "completed", "failures": []}
    health["rung_terminal"] = dict(health.get("rung_terminal") or {}, **ended)
    if isinstance(health.get("starts"), dict):
        health["starts"] = {name: dict(own, rung_terminal=dict((own or {}).get("rung_terminal") or {}, **ended)) for name, own in health["starts"].items()}
    return {**{key: value for key, value in metrics.items() if key != "ended_at_its_room"}, "health": health}


def with_the_unsettled(chains: dict, measurements: list[dict], starts: list | None = None) -> dict:
    held = [(rung, [name for name in (*two_chains.CHAINS, *(rung.get("more_given") or {})) if (_own(rung, name) or {}).get("refused_rung")]) for rung in chains.get("rungs") or []]
    sizes = {int(rung["n"]) for rung, refused in held if refused}
    if not sizes:
        return chains
    measured = {int(rung["n"]): rung for rung in two_chains.chains_per_rung(
        [dict(row, metrics=as_if_ended(row["metrics"])) for row in measurements if int(row["n"]) in sizes and isinstance(row.get("metrics"), dict)], starts)["rungs"]}
    out = []
    for rung, refused in held:
        rung = dict(rung)
        for name in refused:
            found, side = _own(measured.get(int(rung["n"])) or {}, name) or {}, dict(_own(rung, name))
            words = str((side.get("refused_rung") or {}).get("words") or "not settled")
            for key in two_chains.QUANTITIES:
                cell = found.get(key) or {}
                if cell.get("mean") is not None:
                    side[key] = dict(side[key], withheld={"mean": cell["mean"], "se": cell.get("se"), "seeds": cell.get("seeds"), "unsettled": words, "reasons": {words: cell.get("seeds")}})
            if name in two_chains.CHAINS:
                rung[name] = side
            else:
                rung["more_given"] = dict(rung["more_given"], **{name: side})
        out.append(rung)
    return dict(chains, rungs=out)
