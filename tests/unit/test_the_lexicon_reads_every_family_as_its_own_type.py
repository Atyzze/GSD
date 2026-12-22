from __future__ import annotations

import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED_TABLE = ROOT / "calibration" / "seed_table.json"


@lru_cache(maxsize=1)
def _cells() -> dict:
    return json.loads(SEED_TABLE.read_text(encoding="utf-8"))["cells"]


def _filled(cell: dict, everything: dict) -> dict:
    from graph_scale_dynamics.observability import lexicon as L
    features = L.cell_features(cell)
    for feature, field in (("mean_degree", "mean_degree"), ("giant", "giant_fraction")):
        if features[feature] is None:
            known = [(abs(int(other["n"]) - int(cell["n"])), (other.get("structure") or {}).get(field))
                     for other in everything.values()
                     if other.get("family") == cell.get("family") and (other.get("structure") or {}).get(field) is not None]
            features[feature] = min(known)[1] if known else None
    return features


def test_every_family_of_the_table_reads_nearest_its_own_type_on_seeds_it_was_not_made_from():
    from graph_scale_dynamics.observability import lexicon as L
    rule, cells = L.lexicon(), _cells()
    made = L.profiles(cells, below_seed=rule["held_out_from_seed"])
    families = L.type_of_family()
    assert set(families) == {cell["family"] for cell in cells.values()}, "every family of the table has its type"
    read, wrong = Counter(), []
    for key, cell in cells.items():
        if int(cell["seed"]) < rule["held_out_from_seed"] or int(cell["n"]) < rule["known_answers_from_n"]:
            continue
        found = L.reading(_filled(cell, cells), int(cell["n"]), made)
        read[cell["family"]] += 1
        if found["nearest"] != families[cell["family"]]:
            wrong.append((key, found["nearest"], found["spreads"]))
    assert len(read) >= 25 and sum(read.values()) >= 500, read
    assert wrong == [], f"{len(wrong)} held-out readings nearest another type: {wrong[:10]}"
