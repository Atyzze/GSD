from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import hand_crafted

ROOT = Path(__file__).resolve().parents[2]
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"
node = shutil.which("node")


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_every_part_of_a_law_is_set_on_the_card_of_the_custom_page(tmp_path):
    operators = tmp_path / "operators.json"
    operators.write_text(json.dumps(hand_crafted.operators()))
    result = subprocess.run([node, str(ROOT / "tests" / "ui" / "custom_card_check.js"), str(UI_DIR), str(operators), json.dumps(dsl.BETA_SCALES)], capture_output=True, text=True, timeout=300)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip() == "OK", result.stdout[-4000:] + result.stderr[-2000:]


def test_the_ends_of_its_sliders_are_laws():
    from graph_scale_dynamics.research import film
    base = {"dsl_version": 1, "init": "empty", "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}}, {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}}]}
    laws = set()
    for mix in ({"add": 0.999, "delete": 0.001, "swap": 0}, {"add": 0.001, "delete": 0.999, "swap": 0}, {"add": 0.001, "delete": 0.001, "swap": 0.998}, {"add": 0.3, "delete": 0.2, "swap": 0.5}):
        spec = hand_crafted.spec_of({**base, "dynamics": {"kind": "equilibrium", "beta": 4, "sweeps": 250, "locality": 0.99, "move_mix": mix}})
        laws.add(dsl.fingerprint(spec))
        run = film.Chain(spec, 16, 3, "empty", None).to(50)
        assert run["accepted"] >= 0 and len(run["edges"]) <= 120
    assert len(laws) == 4
