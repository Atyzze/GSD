from __future__ import annotations

import json

from graph_scale_dynamics.domain.campaign import starts_of
from graph_scale_dynamics.observability import seed_of_starts
from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
from graph_scale_dynamics.scheduling.job_creation import of_one_start

EVERY = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def run(law: dict, n: int, seed: int, policy: dict, start: str, *, record_points: int = 40, **how) -> dict:
    return run_one_shot(law, n, seed, one_shot=of_one_start(policy, start), record_points=record_points, **how)


def rows(law: dict, spec: dict, n: int, seeds, policy: dict, *, starts=None, **how) -> list[dict]:
    out = []
    for seed in seeds:
        for start in starts or starts_of(spec):
            metrics, _curves = seed_of_starts.metrics_of_run(run(law, n, seed, policy, start, **how), seed=seed)
            out.append({"campaign_id": "1", "candidate_id": "law", "n": n, "seed": seed, "start": start,
                        "input_artifact": f"run-{start}-{n}-{seed}", "metrics": json.loads(json.dumps(metrics, default=str))})
    return out


def seeds(law: dict, spec: dict, n: int, seeds, policy: dict, **how) -> list[dict]:
    return seed_of_starts.joined(rows(law, spec, n, seeds, policy, **how))


def asked(repo, campaign: str) -> list[str]:
    return starts_of(repo.campaign(str(campaign))["spec"])
