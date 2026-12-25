from __future__ import annotations

import functools
import hashlib
import os
import shutil

from graph_scale_dynamics.operations import run_window

SAID = ("a run begins with the study's engine, which makes every move, the refused ones too. Where a study asks for it, one of these goes on once few moves are taken. Every move keeps its chance, but the random numbers are others, so these runs are not the study's engine's to the bit and "
        "the bench above does not race them. A run's own page says which engine made which sweeps")


def _rows() -> tuple:
    from graph_scale_dynamics.research import babe_draws, babe_late, babe_moves, heat_bath, quiet_moves, sheet_moves
    from graph_scale_dynamics.services.worker import quiet_phase as P
    of_squares = f"laws that count induced squares at {babe_moves.WEIGHTS['induced_square_count']:+g} and overlaps of squares at {babe_moves.WEIGHTS['square_edge_overlap']:+g}, whatever a node's links cost, at beta 3.75 or colder"
    return ((quiet_moves, f"laws at equilibrium made of its {len(heat_bath.TERMS)} terms", ()), (sheet_moves, f"the same, of {len(heat_bath.TERMS) - 1} of them", sheet_moves.NEEDS), (babe_moves, of_squares, babe_moves.NEEDS), (babe_draws, of_squares, babe_draws.NEEDS), (babe_late, f"{of_squares}; only in a study that asks for {P.SETTLED}", babe_late.NEEDS))


def fingerprint(engine) -> str:
    read = b"".join(path.read_bytes() for path in (engine.SOURCE, getattr(engine, "CORE", None)) if path is not None)
    return f"{engine.CONTRACT}+{hashlib.sha256(read).hexdigest()[:16]}"


@functools.lru_cache(maxsize=1)
def here() -> tuple[dict, ...]:
    from graph_scale_dynamics.research import sheet_moves
    compiler = shutil.which(os.environ.get("CC") or "cc") or shutil.which("gcc")
    rows = []
    for engine, laws, needs in _rows():
        said, lacks = run_window.engine_said(engine.CONTRACT), list(sheet_moves.lacking(needs=needs)) if needs else []
        rows.append({"engine": said["engine"], "shown": said["name"].capitalize(), "does": said["does"], "laws": laws, "largest": int(engine.LARGEST), "lacks": lacks, "available": bool(compiler) and not lacks, "fingerprint": fingerprint(engine)})
    return tuple(rows)


def asked(repo) -> dict | None:
    from graph_scale_dynamics.services.worker import quiet_phase as P
    setting = next((found for row in repo.active_campaigns() if (found := ((row.get("spec") or {}).get("limits") or {}).get(P.KEY))), None)
    return None if setting is None else {"setting": str(setting), "from_sweep": 0 if setting in (P.EVERY_SIZE, P.SETTLED) else P.FROM_SWEEPS, "said": P.SAID}


def reading(repo) -> dict:
    return {"said": SAID, "engines": [dict(row) for row in here()], "asked": asked(repo)}


__all__ = ["SAID", "asked", "fingerprint", "here", "reading"]
