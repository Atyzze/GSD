from __future__ import annotations

import argparse
from graph_scale_dynamics.infrastructure.files import atomic_json
from pathlib import Path

from graph_scale_dynamics.db.repo import Repo
from graph_scale_dynamics.services.api.overview import build_exploration_map


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    from graph_scale_dynamics.operations.subprocesses import yield_to_the_fleet
    yield_to_the_fleet()
    with Repo(args.db) as repo:
        repo.publish_runtime_imports("overview-worker")
        found = build_exploration_map(repo, args.campaign)
    payload = {"campaign_id": str(args.campaign), "exploration_map": found,
               "dashboard_response": {"heavy_pending": False, "contract": "gsd-dashboard-heavy-file-1"}}
    target = Path(args.output)
    atomic_json(target, payload, separators=(",", ":"), allow_nan=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
