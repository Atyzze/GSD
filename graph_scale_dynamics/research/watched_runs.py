from __future__ import annotations

import ctypes
import functools
import math

from graph_scale_dynamics.research import class_limits as CL
from graph_scale_dynamics.research import frozen_paper as FP

CONTRACT = "gsd-watched-runs-1"
TERMS = 16
SAME_WEIGHT = 1e-12
UNCOUNTED = ("ollivier_curvature",)
SAID = ("at zero temperature a run takes or refuses each move by whether it raises the energy, and nothing else of the law enters: so a run says of each weight by itself between which values "
        "not one of its moves would have gone otherwise, and there the run is the same to the bit")


def form() -> str:
    from graph_scale_dynamics.services.worker import engine_registry
    return "vector" if engine_registry.requested_engine(None) == "vector" and engine_registry.cpu_runs("vector") else "c"


@functools.lru_cache(maxsize=2)
def _library(name: str):
    from graph_scale_dynamics.engine import boundary
    from graph_scale_dynamics.services.worker import engine_registry, engine_rs
    built = engine_registry.library_of(engine_registry.WATCHES[name])
    if built is None:
        return None
    library = ctypes.CDLL(str(built))
    held = ctypes.POINTER(ctypes.c_double)
    library.gsd_watch_begin.restype, library.gsd_watch_begin.argtypes = None, ()
    library.gsd_watch_end.restype, library.gsd_watch_end.argtypes = ctypes.c_int, (held, held, held)
    return library, engine_rs.simulation_through(boundary.through_the_c_abi(built))


def available() -> bool:
    try:
        return _library(form()) is not None
    except (OSError, RuntimeError):
        return False


def can_watch(spec: dict) -> bool:
    from graph_scale_dynamics.dsl.dsl import dynamics_settings
    return (FP.zero_temperature(spec) and len(spec["terms"]) <= TERMS and not any(term["op"] in UNCOUNTED for term in spec["terms"])
            and str(dynamics_settings(spec).get("local_move") or "") != "walk" and available())


class Watched:
    def __init__(self, spec: dict, n: int):
        self.spec, self.n = spec, int(n)
        self.library, self.simulate = _library(form())

    def __enter__(self):
        self.library.gsd_watch_begin()
        self.between = None
        return self

    def __exit__(self, kind, _value, _trace):
        at, low, high = ((ctypes.c_double * TERMS)() for _ in range(3))
        count, held = self.library.gsd_watch_end(at, low, high), CL.weights(self.spec, self.n)
        if kind is None and count == 0:
            self.between = [(-math.inf, math.inf)] * len(held)
        elif kind is None and count == len(held) and all(abs(at[i] - weight) <= SAME_WEIGHT * max(1.0, abs(weight)) for i, weight in enumerate(held)):
            self.between = [(low[i], high[i]) for i in range(count)]
        return False


__all__ = ["CONTRACT", "SAID", "TERMS", "Watched", "available", "can_watch", "form"]
