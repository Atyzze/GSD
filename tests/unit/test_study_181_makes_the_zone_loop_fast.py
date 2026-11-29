from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.operations import zone_choice as Z

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}


def test_study_181_is_180_s_draw_on_new_seeds_with_the_search_buying_its_own_points():
    design, before = SD.design_for(ROOT, "181"), SD.design_for(ROOT, "180")
    assert len(set(design["search_seeds"])) == 4
    for other in SD.designed_studies(ROOT):
        if other != "181":
            assert not set(design["search_seeds"]) & set(SD.design_for(ROOT, other).get("search_seeds") or []), other
    for same in ("ladder", "campaigns", "engine", "starts", "groups", "law_budget", "dex", "axes", "limits"):
        assert design[same] == before[same], same
    assert "buys each point whole" in design["name"] and "gsd-fingerprint-2" in design["decided"]["dex"]
    assert "bought by the search, not by the decision engine" in design["decided"]["zone"]
    criterion = json.loads((READINGS / "study_181_criterion.json").read_text(encoding="utf-8"))
    raw = (READINGS / "study_181_design.json").read_bytes()
    assert criterion["design_sha256"] == hashlib.sha256(raw).hexdigest()
    assert set(criterion["predictions"]) == {"P1", "P2", "P3", "P4", "P5", "P6"}
    studies = {s["id"]: s for s in json.loads((READINGS / "studies.json").read_text(encoding="utf-8"))["studies"]}
    assert studies["181"]["criterion"].endswith("study_181_criterion.json")


def _law(beta: float) -> tuple[str, dict]:
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize(dict(H12, dynamics=dict(H12["dynamics"], beta=beta)))
    return dsl.fingerprint(spec), spec


def test_the_candidate_zones_choose_what_is_searched_next_the_largest_first():
    laws = {}
    for beta in (0.188203, 0.19, 0.192, 0.3, 0.302):
        law, spec = _law(beta)
        laws[law] = {"spec": spec, "verdict": Z.CONFIRMED, "code": f"G{len(laws) + 1}", "score": 1}
    ids = list(laws)
    as_one = Z.groups(laws, 0.1)
    assert len(as_one) == 1 and as_one[0]["laws"] == 5, "with no grouping a term set is one group"
    zone_of = {ids[0]: 2, ids[1]: 2, ids[2]: 1, ids[3]: 1, ids[4]: 1}
    found = Z.groups(laws, 0.1, zone_of)
    assert [(g["candidate"], g["laws"]) for g in found] == [(1, 3), (2, 2)], "a candidate zone a group, the largest first"
    assert set(found[0]["members"]) == set(ids[2:]) and found[0]["centre"] in ids[2:]
    chosen = Z.first(laws, radius=0.1, zone_of=zone_of)
    assert chosen["chosen"]["candidate"] == 1 and "the largest candidate zone not yet searched: candidate zone 1, 3 laws " \
        "that read alike" in chosen["why"]
    partly = Z.groups(laws, 0.1, {ids[0]: 1, ids[1]: 1})
    assert sorted(g["laws"] for g in partly) == [2, 3], "laws not yet grouped stay together by their term set"
