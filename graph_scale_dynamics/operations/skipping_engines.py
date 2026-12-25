from __future__ import annotations

import functools
import hashlib
import os
import re
import shutil
from pathlib import Path

from graph_scale_dynamics.operations import run_window

PROGRAMS = "Each of these is a program of its own, not a part of an engine above. The study's engine begins a run and hands its graph over once few of its moves are taken."
PLAIN, WIDE = "C", "C with AVX-512"
THE_FIRST, THE_SAME, ITS_OWN = "what the next two are held to", "Quiet's, to the bit", "its own: the same chances, other random numbers"
INCLUDED = re.compile(r'^#include "([^"]+)"', re.M)
SAID = ("a run begins with the study's engine, which makes every move, the refused ones too. Where a study asks for it, one of these goes on once few moves are taken. Every move keeps its chance, but the random numbers are others, so these runs are not the study's engine's to the bit and "
        "the bench above does not race them. A run's own page says which engine made which sweeps")


def _rows() -> tuple:
    from graph_scale_dynamics.research import babe_draws, babe_moves, heat_bath, quiet_moves, sheet_moves
    of_squares = f"laws that count induced squares at {babe_moves.WEIGHTS['induced_square_count']:+g} and overlaps of squares at {babe_moves.WEIGHTS['square_edge_overlap']:+g}, whatever a node's links cost, at beta 3.75 or colder"
    return ((quiet_moves, PLAIN, THE_FIRST, f"laws at equilibrium made of its {len(heat_bath.TERMS)} terms", ()), (sheet_moves, WIDE, THE_SAME, f"the same, of {len(heat_bath.TERMS) - 1} of them", sheet_moves.NEEDS),
            (babe_moves, WIDE, THE_SAME, of_squares, babe_moves.NEEDS), (babe_draws, WIDE, ITS_OWN, of_squares, babe_draws.NEEDS))


def sources(source: Path) -> list[Path]:
    found = [source]
    for path in found:
        found += [near for name in INCLUDED.findall(path.read_text(encoding="utf-8")) if (near := path.with_name(name)) not in found]
    return found


def fingerprint(engine) -> str:
    return f"{engine.CONTRACT}+{hashlib.sha256(b''.join(path.read_bytes() for path in sources(engine.SOURCE))).hexdigest()[:16]}"


@functools.lru_cache(maxsize=1)
def here() -> tuple[dict, ...]:
    from graph_scale_dynamics.research import sheet_moves
    compiler = shutil.which(os.environ.get("CC") or "cc") or shutil.which("gcc")
    rows = []
    for engine, written_in, runs, laws, needs in _rows():
        said, lacks = run_window.engine_said(engine.CONTRACT), list(sheet_moves.lacking(needs=needs)) if needs else []
        rows.append({"engine": said["engine"], "shown": said["name"].capitalize(), "written_in": written_in, "does": said["does"], "runs": runs, "laws": laws, "largest": int(engine.LARGEST), "lacks": lacks, "available": bool(compiler) and not lacks, "fingerprint": fingerprint(engine)})
    return tuple(rows)


def asked(repo) -> dict | None:
    from graph_scale_dynamics.services.worker import quiet_phase as P
    setting = next((found for row in repo.active_campaigns() if (found := ((row.get("spec") or {}).get("limits") or {}).get(P.KEY))), None)
    return None if setting is None else {"setting": str(setting), "from_sweep": 0 if setting == P.EVERY_SIZE else P.FROM_SWEEPS, "said": P.SAID}


def reading(repo) -> dict:
    return {"said": SAID, "programs": PROGRAMS, "engines": [dict(row) for row in here()], "asked": asked(repo)}


__all__ = ["ITS_OWN", "PROGRAMS", "SAID", "THE_FIRST", "THE_SAME", "asked", "fingerprint", "here", "reading", "sources"]
