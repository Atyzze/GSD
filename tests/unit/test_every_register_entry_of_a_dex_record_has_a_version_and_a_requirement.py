from __future__ import annotations

import copy
import json
from pathlib import Path

from graph_scale_dynamics.observability import measurement_register as R

ROOT = Path(__file__).resolve().parents[2]
COLUMNS = json.loads((ROOT / "tests" / "fixtures" / "register_columns.json").read_text(encoding="utf-8"))


def _dex_columns() -> set[str]:
    return R.columns_of(COLUMNS["dex"], COLUMNS.get("nested"))


def test_the_dex_page_s_steps_are_drawn_from_the_register_and_a_second_requirement_is_a_step_with_no_page_edit():
    register = copy.deepcopy(R.load())
    assert [one["step"] for one in R.steps(register)] == ["import", "re-run", "classify", "bounds", "push", "heal",
                                                          "heal longer"]
    healing = next(e for e in register["entries"] if e["dex"]["scope"] == R.CENTRAL)
    later = copy.deepcopy(healing)
    later.update(name="a second experiment of central laws")
    later["dex"] = dict(later["dex"], step="probe again", version="gsd-probe-again-1")
    register["entries"].append(later)
    steps = R.steps(register)
    assert [one["step"] for one in steps][-3:] == ["heal", "heal longer", "probe again"]
    assert steps[-1]["version"] == "gsd-probe-again-1"


def test_two_requirements_on_one_seed_are_two_jobs(monkeypatch):
    from graph_scale_dynamics.operations import central_work

    class Repo:
        def __init__(self):
            self.jobs = {}
            self.conn = None

        def candidate(self, law, campaign_id):
            return {"law": law}

        def insert_job(self, **job):
            if job["job_id"] in self.jobs:
                return False
            self.jobs[job["job_id"]] = job
            return True
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize(json.loads((ROOT / "graph_scale_dynamics/resources/configs/candidate_sparse_anchor.json")
                                    .read_text()))
    law = dsl.fingerprint(spec)
    run = {"spec_json": json.dumps({"candidate_spec": spec, "execution": {"sweeps_multiplier": 1}}), "law": law,
           "n": 1024, "seed": 12, "start": "empty", "from": "job-1"}
    repo = Repo()
    assert central_work.enqueue(repo, "77", dict(run, requirement="healing of the law's own space", version="v1"))
    assert central_work.enqueue(repo, "77", dict(run, requirement="a second experiment", version="v1"))
    assert not central_work.enqueue(repo, "77", dict(run, requirement="a second experiment", version="v1"))
    assert len(repo.jobs) == 2 and len({job["stage"] for job in repo.jobs.values()}) == 2
