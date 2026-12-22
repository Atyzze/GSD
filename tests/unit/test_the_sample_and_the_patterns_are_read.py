from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import law_rows as L  # noqa: E402

OPS = ("degree_anchor", "degree_neighbor_gradient", "square_count", "edge_count", "triangle_count")


def _law(rng: random.Random, campaign: int, k: int, *, zero_share: float, plant_everywhere: bool,
         plant_first_half: bool) -> tuple[dict, dict, dict]:
    law = f"{campaign:02d}{k:04d}".ljust(64, "0")
    ops = rng.sample(OPS, rng.randint(1, 3))
    terms = [[op, 8 if op == "degree_anchor" else None, rng.choice((-1.0, 1.0)), rng.choice(("one", "log_N")), None]
             for op in ops]
    zero = rng.random() < zero_share
    gradient = any(t[0] == "degree_neighbor_gradient" and t[2] > 0 for t in terms)
    triangles = any(t[0] == "triangle_count" for t in terms)
    holds = (plant_everywhere and gradient and rng.random() < 0.6) or (
        plant_first_half and campaign <= 2 and triangles and rng.random() < 0.6) or rng.random() < 0.02
    fate = rng.choice((["empty", 256], ["too_dense", 256], ["starts_alike", 4096], ["starts_alike", 4096]))
    read = fate[1] == 4096
    row = {"candidate_id": law, "admitted_utc": f"2026-10-0{1 + k % 9}T{k % 24:02d}:{k % 60:02d}:00Z",
           "fate": fate, "kind": "sees cycles" if "square_count" in ops or "triangle_count" in ops else
           ("degree correlations" if "degree_neighbor_gradient" in ops else "degree sequence only"),
           "mean_degree": {"4096": 3.0}, "spec": {"zero_temperature": zero, "beta": 2.0, "terms": terms,
                                                  "local_move": "toggle", "locality": 0.5, "swap_share": 0.5,
                                                  "sweeps": 30}}
    chain = {"top_n": 4096, "score": {"score": 9 if holds else 0, "by": "lattice" if holds else None},
             "starts_reading": {"class": ("selects" if holds else rng.choice(("forgets", "remembers"))) if read else None,
                             "by_n": {"1024": ["forgets"]} if read else {},
                             "fates": {"cubic": ["holds" if holds else "melted", 0.9],
                                       "honeycomb": ["melted", 0.0], "tesseract": ["melted", 0.0]}}} if read else {}
    return row, chain, {"candidate_id": law, "action": "stop", "rule": fate[0]}


def bundle(root: Path, *, laws: int = 300, zero_share=(0.5, 0.5, 0.5, 0.5), plant_everywhere: bool = True,
           plant_first_half: bool = False, seed: int = 7) -> Path:
    rng = random.Random(seed)
    records = []
    for campaign in (1, 2, 3, 4):
        folder = root / f"campaign_{campaign}"
        folder.mkdir(parents=True)
        made = [_law(rng, campaign, k, zero_share=zero_share[campaign - 1], plant_everywhere=plant_everywhere,
                     plant_first_half=plant_first_half) for k in range(laws)]
        body = {"law_ledger": {"rows": [m[0] for m in made]}, "laws": [m[2] for m in made],
                "every_chain": {"laws": {m[0]["candidate_id"]: m[1] for m in made if m[1]}}}
        (folder / "28-decision-engine.json").write_text(json.dumps({"body": body}))
        records.append({"campaign_id": str(campaign), "bundle": folder.name, "law_budget": 1000,
                        "laws_held": laws})
    control = root / "campaign_5"
    control.mkdir()
    (control / "28-decision-engine.json").write_text(json.dumps({"body": {"law_ledger": {"rows": []}}}))
    records.append({"campaign_id": "5", "bundle": control.name})
    (root / "study.json").write_text(json.dumps({"campaigns": records}))
    return root


def test_the_rows_are_the_study_s_own_laws_and_what_their_starts_read(tmp_path):
    rows = L.rows(bundle(tmp_path))
    assert len(rows) == 1200 and {r["campaign"] for r in rows} == {"1", "2", "3", "4"}, "the control is left out"
    assert L.budget(tmp_path) == 4000
    read = [r for r in rows if L.read_by_the_starts(r)]
    assert read and all(r["fates"].keys() == {"cubic", "honeycomb", "tesseract"} for r in read)
    assert any(L.held(r, "cubic") for r in read) and not any(L.held(r, "tesseract") for r in read)
