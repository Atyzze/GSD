from __future__ import annotations

import json
import random
from pathlib import Path

LAWS = 12


def drawn(count: int = LAWS, seed: int = 1) -> list[dict]:
    from graph_scale_dynamics.dsl.dsl import fingerprint, normalize
    from graph_scale_dynamics.services.proposer import blind
    rng = random.Random(seed)
    specs = [normalize(blind.blind_law(rng, ["edge_count", "degree_anchor", "triangle_count"], complexity_budget=7)) for _ in range(count)]
    return [{"label": f"L{index:02d}", "part": "draw", "candidate_id": fingerprint(spec), "spec": spec}
            for index, spec in enumerate(specs, 1)]


def listed_design(design: dict, folder: Path) -> dict:
    from graph_scale_dynamics.operations import study_design
    path = Path(folder) / "a_list_drawn_for_this_test.json"
    path.write_text(json.dumps({"laws": drawn(), "dex": {"not_read_at_65536": []}}), encoding="utf-8")
    listed = {"source": str(path), "laws": LAWS}
    laws = study_design.listed_laws(dict(design, listed=listed), None)
    return dict(design, law_budget=LAWS, listed=dict(listed, laws_sha256=study_design.laws_sha256(laws)))


def held_design(design: dict, folder: Path, count: int = 3) -> dict:
    path = Path(folder) / "holders_drawn_for_this_test.json"
    path.write_text(json.dumps({"holders": drawn(count, seed=2)}), encoding="utf-8")
    plan = design["perturb"]
    laws = count * (1 + len(plan["radii"]) * int(plan["per_radius"]))
    return dict(design, law_budget=laws, perturb=dict(plan, source=str(path), laws=laws))
