from __future__ import annotations

import json
import statistics
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED_TABLE = ROOT / "calibration" / "seed_table.json"


@lru_cache(maxsize=1)
def _reach() -> dict[str, list]:
    cells = json.loads(SEED_TABLE.read_text(encoding="utf-8"))["cells"]
    by: dict[str, dict[int, list]] = defaultdict(lambda: defaultdict(list))
    for cell in cells.values():
        if cell.get("half_volume_radius") is not None:
            by[cell["family"]][int(cell["n"])].append(float(cell["half_volume_radius"]))
    return {family: [(n, statistics.fmean(values), len(values)) for n, values in sorted(sizes.items())]
            for family, sizes in by.items()}


def test_each_geometry_s_reach_takes_the_form_its_geometry_predicts():
    from graph_scale_dynamics.observability import phenotype as P
    rule, wrong = P.rule(), []
    for family, (form, exponent) in rule["known_answers"].items():
        found = P.fit(_reach()[family])
        if found["form"] != form or (exponent is not None and abs(found["b"] - exponent) > rule["exponent_within"]):
            wrong.append((family, form, exponent, found["form"], round(found.get("b") or 0.0, 3)))
    assert len(rule["known_answers"]) >= 20
    assert wrong == [], wrong
