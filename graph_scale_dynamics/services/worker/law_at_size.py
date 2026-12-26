from __future__ import annotations

from collections.abc import Callable

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine as E

SAID = ("a law may say that its beta follows the size of the graph (dynamics.beta_scale); dynamics.beta is then its beta at N=256. No engine reads that: before a run the law is told its size, and what runs has the one beta it has there. "
        "The run keeps the law's own name, in its records, its checkpoints and its random numbers")
WORDS = {"log_N": "x ln N / ln 256", "inv_log_N": "x ln 256 / ln N", "inv_N": "x 256 / N", "inv_sqrt_N": "x the root of 256 / N"}


def simulation(candidate_spec: dict, n: int, seed: int, **given) -> dict:
    told = dsl.at_size(candidate_spec, int(n))
    if told is not candidate_spec:
        given.setdefault("identity_fingerprint", dsl.fingerprint(candidate_spec))
    return E.run_simulation(told, n, seed, **given)


def at(spec: dict, n: int, law: str) -> tuple[dict, Callable]:
    told = dsl.at_size(spec, int(n))
    if told is spec:
        return spec, lambda simulate: simulate

    def as_the_law(simulate: Callable) -> Callable:
        def run_simulation(candidate_spec: dict, n: int, seed: int, **given) -> dict:
            return simulate(candidate_spec, n, seed, **{"identity_fingerprint": law, **given})
        return run_simulation
    return told, as_the_law


def words(spec: dict, n: int | None = None) -> str:
    beta, follows = float(spec["dynamics"].get("beta") or 0.0), dsl.beta_scale(spec)
    if follows is None:
        return f"beta {beta:g}"
    name = follows["scale"]
    how = f"{follows['r']:+g} x ln(N/256)" if name == dsl.BETA_PLUS else f"x (N/256)^{follows['p']:g}" if name == "power" else WORDS[name]
    return (f"beta {beta:g} {how}" if n is None else f"beta {dsl.beta_at(spec, n):.4g} at N={int(n):,}, from {beta:g} {how}")


__all__ = ["SAID", "at", "simulation", "words"]
