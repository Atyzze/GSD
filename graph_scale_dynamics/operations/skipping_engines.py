from __future__ import annotations

import functools
import hashlib
import os
import re
import shutil
from pathlib import Path

from graph_scale_dynamics.operations import run_window

LEAD = ("These pass over the refused moves instead of making them one by one, so they pay once nearly every try is refused: late in a run, or in a cold one. Each is a program of its own, not a part of an engine above: the engine above begins a run and hands its graph over, "
        "and which one goes on is told by the law, the graph's size and how rarely it still changes.")
PLAIN, WIDE, ON_QUIET = "plain C, no assembly", "C that calls AVX-512 instructions itself, no assembly", "C that calls AVX-512 instructions itself, on top of Quiet's C, no assembly"
ANY, OF_SQUARES = "almost any", "one family: laws that reward squares, rings of four links"
INCLUDED = re.compile(r'^#include "([^"]+)"', re.M)
SAID = ("a run begins with the study's engine, which makes every move, the refused ones too. Where a study asks for it, one of these goes on once few moves are taken. Every move keeps its chance, but the random numbers are others, so these runs are not the study's engine's to the bit and "
        "the bench above does not race them. A run's own page says which engine made which sweeps")
BEST = {"gsd-sheet-moves": ("small graphs, to about 128 nodes, and the more so the less they still change", "larger graphs: it looks at the whole graph again after every change, so it stops at 256 nodes"),
        "gsd-babe-moves": ("graphs of a few hundred nodes that hardly change any more: it never tries in vain, so a rare change costs it no more than a common one", "graphs that still change: there the sampler is faster, by more the larger the graph"),
        "gsd-babe-draws": ("graphs from about 256 nodes up, however large", "small graphs that hardly change any more: it may try tens of thousands of moves for each one it takes"),
        "gsd-quiet-moves": ("laws and processors none of the others can run; and as the yardstick: the first changes of every run of Sheet and Tally are compared with its own", "being fast: it is the slowest of the four, and more so the larger the graph")}
BEST["gsd-babe-late"] = BEST["gsd-babe-draws"]


def _rows() -> tuple:
    from graph_scale_dynamics.research import babe_draws, babe_late, babe_moves, heat_bath, quiet_moves, sheet_moves
    of_squares = f"laws that count induced squares at {babe_moves.WEIGHTS['induced_square_count']:+g} and overlaps of squares at {babe_moves.WEIGHTS['square_edge_overlap']:+g}, whatever a node's links cost, at beta 3.75 or colder"
    return ((sheet_moves, ON_QUIET, ANY, f"laws at equilibrium made of {len(heat_bath.TERMS) - 1} of the {len(heat_bath.TERMS)} terms Quiet can price", sheet_moves.NEEDS), (babe_moves, ON_QUIET, OF_SQUARES, of_squares, babe_moves.NEEDS),
            (babe_draws, WIDE, OF_SQUARES, of_squares, babe_draws.NEEDS), (babe_late, WIDE, OF_SQUARES, of_squares, babe_late.NEEDS), (quiet_moves, PLAIN, ANY, f"laws at equilibrium made of its {len(heat_bath.TERMS)} terms", ()))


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
    for engine, written_in, laws, exactly, needs in _rows():
        said, lacks = run_window.engine_said(engine.CONTRACT), list(sheet_moves.lacking(needs=needs)) if needs else []
        best, weak = BEST[said["engine"]]
        rows.append({"engine": said["engine"], "shown": said["name"].capitalize(), "written_in": written_in, "best": best, "weak": weak, "does": said["does"], "laws": laws, "exactly": exactly, "largest": int(engine.LARGEST), "lacks": lacks,
                     "available": bool(compiler) and not lacks, "fingerprint": fingerprint(engine)})
    return tuple(rows)


def asked(repo) -> dict | None:
    from graph_scale_dynamics.services.worker import quiet_phase as P
    setting = next((found for row in repo.active_campaigns() if (found := ((row.get("spec") or {}).get("limits") or {}).get(P.KEY))), None)
    return None if setting is None else {"setting": str(setting), "from_sweep": 0 if setting in (P.EVERY_SIZE, P.SETTLED) else P.FROM_SWEEPS, "said": P.SAID}


def reading(repo) -> dict:
    from graph_scale_dynamics.services.worker import quiet_phase as P
    found, rows = asked(repo), {row["engine"]: row for row in here()}
    late, drawn = rows["gsd-babe-late"], rows["gsd-babe-draws"]
    other = drawn if found is not None and found["setting"] == P.SETTLED and late["available"] else late
    return {"said": SAID, "lead": LEAD, "engines": [dict(row) for name, row in rows.items() if name != other["engine"]], "asked": found}


__all__ = ["ANY", "BEST", "LEAD", "OF_SQUARES", "SAID", "asked", "fingerprint", "here", "reading", "sources"]
