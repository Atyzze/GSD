from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest

from tests.support.starts import EVERY

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema")]

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}


def _chains(repo, campaign_id: str, law: str, spec: dict) -> dict[int, dict[str, dict]]:
    from graph_scale_dynamics.operations import zone_bench as B
    read = {}
    for job in repo.jobs(campaign_id, candidate_id=law, n=64):
        held = B.execution_of(job["spec"])
        key = B.key_of(held)
        found = B.run_job({"laws": {law: spec}, "executions": {key: held}},
                          {"law": law, "n": 64, "seed": int(job["seed"]), "run": key, "recorded": {}}, "c")
        assert list(found["read"]) == [job["start"]], "a run holds its own start's chain and no other"
        read.setdefault(int(job["seed"]), {}).update(found["read"])
    return read


def test_a_design_s_first_seed_moves_every_campaign_but_the_dex_s_and_two_seed_sets_share_no_chain(
        isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import push_ladder
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling.job_creation import first_seed
    first = SD.design_for(ROOT, "185")
    other = dict(deepcopy(first), ladder=dict(first["ladder"], first_seed=3))
    base = SD.without_terms(first, json.loads(json.dumps(SURVEY)), log=lambda *_a: None)
    specs = {"0": SD.campaign_spec(first, base, SD.entry_of(first, 0), 0),
             "3": SD.campaign_spec(other, base, SD.entry_of(other, 0), 0),
             "again": SD.campaign_spec(first, base, SD.entry_of(first, 1), 1)}
    dex = SD.campaign_spec(other, base, SD.dex_entry(other), len(other["campaigns"]))
    assert [first_seed(specs[k]) for k in ("0", "3", "again")] == [0, 3, 0] and first_seed(dex) == 0, (
        "the dex's campaign verifies the record on the record's own seeds")
    spec = dsl.normalize(json.loads(json.dumps(H12)))
    law = dsl.fingerprint(spec)
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        made = {}
        for name, campaign_spec in specs.items():
            made[name] = str(control.create_campaign(repo, campaign_spec, search_seed=11, reason="a test")["campaign_id"])
            push_ladder._held(repo, made[name], law, spec)
            assert push_ladder._queue(repo, made[name], law, 64, 3) == 3 * len(EVERY)
            assert push_ladder._queue(repo, made[name], law, 64, 3) == 0
        seeds = {name: sorted({int(job["seed"]) for job in repo.jobs(cid, candidate_id=law, n=64)})
                 for name, cid in made.items()}
        assert seeds == {"0": [0, 1, 2], "3": [3, 4, 5], "again": [0, 1, 2]}
        read = {name: _chains(repo, cid, law, spec) for name, cid in made.items()}
    assert read["again"] == read["0"], "the seed makes the chain, not the campaign: the same seeds read to the bit"
    ours = {(start, json.dumps(digest, sort_keys=True)) for chains in read["0"].values() for start, digest in chains.items()}
    theirs = {(start, json.dumps(digest, sort_keys=True)) for chains in read["3"].values()
              for start, digest in chains.items()}
    assert len(ours) == 3 * len(read["0"][0]) and len(theirs) == 3 * len(read["3"][3])
    assert not ours & theirs, "two campaigns of one law on seeds 0 to 2 and 3 to 5 share no chain"


def test_study_187_verifies_the_dex_on_the_record_s_seeds_in_a_campaign_of_its_own_and_searches_on_seeds_from_3(
        isolated_postgres_schema, tmp_path, monkeypatch):
    import shutil

    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, register, study, study_seed, zone_search
    from graph_scale_dynamics.scheduling.job_creation import first_seed
    from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T
    from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as RT
    if shutil.which("zstd") is None:
        pytest.skip("zstd is not installed")
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "187" / "main" / "var"
    k1, _c1, _c2, _classed, _dropped = RT._three(tmp_path, var, [register.host_here()])
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="187", log=lambda *_a: None)
        state = focus.load(repo)
        home = str(study_seed.campaign_of(state))
        edges = str(zone_search.edges_campaign(repo, state))
        verify = str(zone_search.verify_campaign(repo, state))
        assert verify != edges and zone_search.verify_campaign(repo, state) == verify
        assert state["campaigns"][zone_search.VERIFY] == verify
        firsts = {name: first_seed((repo.campaign(cid) or {}).get("spec"))
                  for name, cid in (("home", home), ("edges", edges), ("verify", verify))}
        assert firsts == {"home": 0, "edges": 3, "verify": 0}
        assert not zone_search.on_the_record_s_seeds(repo, edges) and zone_search.on_the_record_s_seeds(repo, verify)
        assert register.bought_again(repo, state, k1) == verify
        sampled = sorted({int(job["seed"]) for job in repo.jobs(verify, candidate_id=k1)})
        assert sampled == [0, 1, 2], "the dex's sample runs on the record's own seeds"
        from graph_scale_dynamics.operations import modes
        from graph_scale_dynamics.scheduling import memory as M
        from graph_scale_dynamics.scheduling import work_groups, worker_count
        from graph_scale_dynamics.services.worker import main as W
        spec = (repo.campaign(verify) or {}).get("spec")
        assert zone_search.owned(spec), "the focus buys its runs whole, as the edges campaign's: no engine pass"
        assert modes.kind_of(spec) == modes.ZONE
        assert work_groups.tier_of({"design_kind": "focus", "focus_part": zone_search.VERIFY}) == work_groups.DEX_TIER
        mode = modes.keep(repo, state)
        assert mode["mode"] == modes.ZONE and mode["why"] == "the dex read in is being checked"
        assert verify in mode["campaigns"], "while the dex is checked the fleet runs the campaign that checks it"
        repo.set_flag(worker_count.MOST_FLAG, "32")
        repo.set_flag(worker_count.FLAG, "16")
        monkeypatch.setattr(M, "memory_pressure_snapshot", lambda: {"available": False})
        monkeypatch.setattr(M, "system_memory", lambda: M.MemorySnapshot(total=98746621952, available=60 * 10 ** 9))
        monkeypatch.setattr(W, "predicted_claim_peak_bytes", lambda conn, **kw: 10 ** 8)
        monkeypatch.setattr(W, "hard_process_limit_bytes", lambda spec, **kw: None)
        taken = W.claim_simulation_for_owner(repo, "executor-0-1")
        assert taken is not None and str(taken["campaign_id"]) == verify and str(taken["candidate_id"]) == k1, (
            "a worker takes the verify campaign's run: on 968 none could, and study 187 stood still")
        law = zone_search.bought(repo, edges, json.loads(json.dumps(H12)), 64, seeds=3)
        assert sorted({int(job["seed"]) for job in repo.jobs(edges, candidate_id=law, n=64)}) == [3, 4, 5]


def test_a_study_on_the_record_s_seeds_verifies_in_its_edges_campaign_as_before(isolated_postgres_schema, tmp_path):
    import shutil

    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, register, study, zone_search
    from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T
    from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as RT
    if shutil.which("zstd") is None:
        pytest.skip("zstd is not installed")
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "185" / "main" / "var"
    RT._three(tmp_path, var, [register.host_here()])
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(T.SURVEY)), var=var, tree=ROOT, study="185", log=lambda *_a: None)
        state = focus.load(repo)
        assert zone_search.verify_campaign(repo, state) == zone_search.edges_campaign(repo, state)
        assert zone_search.VERIFY not in state["campaigns"]
