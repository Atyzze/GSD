from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.support.starts import EVERY

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
LAW = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.19, "kind": "equilibrium", "locality": 0.36, "move_mix": {"add": 0.12, "delete": 0.12, "swap": 0.76},
                    "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}


class Log:
    def write(self, *_args, **_fields):
        pass


def test_196_starts_as_campaign_0_drawing_blind_with_no_limit_and_the_campaigns_after_it_are_counted_on(isolated_postgres_schema):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.decisions.decider import decide_pass
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import auto_extend, campaign_control, focus, study, study_map
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.services.worker.main import offers
    init_db(isolated_postgres_schema.dsn)
    said = []
    with Repo(isolated_postgres_schema.dsn) as repo:
        first = SD.start(repo, SD.design_for(ROOT, "196"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=said.append)
        made = {str(c["campaign_id"]): c["spec"]["study_design"] for c in repo.all_campaigns()}
        assert first == "0" and made["0"]["kind"] == SD.BLIND and all(one["kind"] == "focus" for cid, one in made.items() if cid != "0")
        assert sorted(made, key=int) == [str(number) for number in range(len(made))]
        assert [line for line in said if line.startswith("created Campaign 0 (campaign 0,") and "drawn blind, with no limit of laws" in line], said
        assert campaign_control.derived_state(repo.campaign("0")) != campaign_control.PAUSED
        assert study.law_budget(repo, "0") is None and not auto_extend.holds(repo, "0")
        assert focus.by_hand(focus.load(repo))
        law = dsl.fingerprint(LAW)
        repo.insert_candidate(law, "0", LAW, "equilibrium", 1, "BASE_BLOCK_RUNNING")
        store = DecisionStore(repo, Log(), {"campaign_id": "0", "spec": repo.campaign("0")["spec"]})
        assert decide_pass(store, "0", store.policy)[("run_next", "start")] == 1
        jobs = repo.jobs("0", candidate_id=law)
        assert sorted((job["n"], job["start"], job["seed"]) for job in jobs) == sorted(
            (64, start, seed) for start in EVERY for seed in (21, 22, 23)), "a job a start and a seed"
        assert focus.label(repo, "0", law) == "S196-C0-G1"

        zone = str(focus.load(repo)["campaigns"][focus.NEIGHBOURS])
        beside = study_map._insert(repo, zone, dict(LAW, dynamics=dict(LAW["dynamics"], beta=0.3)))
        repo.insert_job(job_id="asked-for", campaign_id=zone, candidate_id=beside, kind="simulate", stage="base", n=64, seed=0,
                        start="empty", spec={}, priority=64)
        in_order = [campaigns for campaigns, _under, _bounds in offers(repo.worker_allocation(claimable=True))]
        assert in_order[0] == (zone,) and in_order[1] == ("0",), "anything asked for is offered before the blind draw"
