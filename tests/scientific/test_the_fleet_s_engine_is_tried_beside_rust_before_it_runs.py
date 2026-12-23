from __future__ import annotations

import pytest

from graph_scale_dynamics.services.worker import engine_registry as R
from graph_scale_dynamics.services.worker import engine_trial as T

pytestmark = [pytest.mark.scientific]


@pytest.mark.parametrize("name", ["c", "vector"])
def test_every_run_of_the_trial_is_rust_s_to_the_bit(name):
    if not R.cpu_runs(name):
        pytest.skip(f"this CPU lacks {R.ENGINES[name].needs}")
    found = T.tried(name, "rust")
    assert found["same"] and found["apart"] == [] and found["runs"] == 56, found


def test_a_run_that_comes_out_otherwise_is_named(monkeypatch):
    from graph_scale_dynamics.services.worker import engine_race
    one = [{"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 6}, "coeff": {"c0": 0.4, "scale": "one"}}],
            "dynamics": {"kind": "equilibrium", "zero_temperature": True, "beta": 1.0, "locality": 0.0, "move_mix": {"add": 0.3, "delete": 0.3, "swap": 0.4}, "sweeps": 10}}]
    monkeypatch.setattr(T, "laws", lambda: one)
    digests = iter("abaaaaaa")
    monkeypatch.setattr(engine_race, "digest_of", lambda _envelope: next(digests))
    assert T.beside("c", "rust")["apart"] == ["degree_anchor at N=64"]
