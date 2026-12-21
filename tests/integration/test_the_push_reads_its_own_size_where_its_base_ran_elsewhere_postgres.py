from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.support.starts import EVERY

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
RING = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 0.5, "kind": "equilibrium", "locality": 0.45, "zero_temperature": True,
                     "move_mix": {"add": 0.12, "delete": 0.12, "swap": 0.76}, "sweeps": 30},
        "terms": [{"coeff": {"c0": 1.25942, "scale": "one"}, "op": "degree_anchor_abs", "params": {"k": 31}},
                  {"coeff": {"c0": 0.0244747, "scale": "one"}, "op": "degree_fourth_sum", "params": {}}]}
GIB = 1024 ** 3
SEEDS = (12, 13, 14)


@pytest.fixture
def folder(isolated_postgres_schema, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, push_ladder, study_map
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling import memory as M
    from graph_scale_dynamics.scheduling import worker_count
    from graph_scale_dynamics.services.worker import main as W
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "178"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    blind = sorted((str(c["campaign_id"]) for c in repo.all_campaigns()
                    if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
    law = study_map._insert(repo, blind, RING)
    repo.set_flag(worker_count.MOST_FLAG, "32")
    repo.set_flag(worker_count.FLAG, "16")
    monkeypatch.setattr(push_ladder, "reach", lambda repo, kept=None: 10 ** 15)
    monkeypatch.setattr(push_ladder, "asked", lambda repo, campaign_id, law, n: None)
    monkeypatch.setattr(M, "memory_pressure_snapshot", lambda: {"available": False})
    monkeypatch.setattr(M, "system_memory", lambda: M.MemorySnapshot(total=98746621952, available=60 * GIB))
    monkeypatch.setattr(W, "predicted_claim_peak_bytes", lambda conn, **kw: GIB // 10)
    monkeypatch.setattr(W, "hard_process_limit_bytes", lambda spec, **kw: None)
    focus.step(repo, force=True)
    yield repo, blind, law
    repo.close()


def _summary(n: int, *, refused: bool = False) -> dict:
    from graph_scale_dynamics.scaleflow import certified
    read = {"n": n, "seeds": 3, "rung_terminal_classification": "EQUILIBRATED_ACTIVE",
            "d_s": {"mean": 1.01, "se": 0.005, "n_seeds": 3}, "d_V": {"mean": 1.0, "se": 0.0, "n_seeds": 3},
            "d_B": {"mean": 0.99, "se": 0.005, "n_seeds": 3}, "d_w": {"mean": 2.0, "se": 0.02, "n_seeds": 3},
            "mean_degree": {"mean": 2.0, "se": 0.0, "n_seeds": 3},
            "connected_fraction": {"mean": 0.99, "se": 0.005, "n_seeds": 3},
            "clustering": {"mean": 0.0, "se": 0.0, "n_seeds": 3},
            "probe_refusals": {"d_s": {}, "d_V": {}, "d_B": {}, "d_w": {}}}
    if refused:
        read["refused_rung"] = certified.refused_block(
            [{"refused": certified.NOT_AT_REST, "why": [{"code": "STRUCTURAL_TREND", "detail": "still drifts"}]}], 2, 3)
    return read


def _summarised(repo, campaign: str, law: str, n: int, **kw) -> None:
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    repo.conn.execute(
        "INSERT INTO rung_summaries(campaign_id,candidate_id,n,analysis_version,summary_json,created_utc) "
        "VALUES(?,?,?,?,?,?)", (campaign, law, n, ANALYSIS_VERSION, json.dumps(_summary(n, **kw)),
                                "2026-12-11T05:00:00Z"))


def _done(repo, job: str, n: int) -> None:
    artifact = f"art-{job}"[:64].ljust(64, "0")
    repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,created_utc) "
                      "VALUES(?,?,?,?,?,?)", (artifact, 1, "application/json", job, "{}", "2026-12-11T05:00:00Z"))
    repo.conn.execute("UPDATE jobs SET status='done', result_artifact=? WHERE job_id=?", (artifact, job))
    repo.conn.execute("INSERT INTO attempts(attempt_id,job_id,number,worker,started_utc,finished_utc,exit_code,"
                      "peak_rss_bytes,wall_seconds,peak_edge_count) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      (f"a1-{job}", job, 1, "w", "2026-12-11T04:59:00Z", "2026-12-11T05:00:00Z", 0, 1000 * n,
                       n / 1000.0, n))


def _the_base_ran_in_the_blind_campaign(repo, blind: str, pushed: str, law: str) -> list[int]:
    from graph_scale_dynamics.operations import kept_runs
    from graph_scale_dynamics.scheduling.base_block import base_sizes
    spec = repo.candidate(law, blind)["spec"]
    base = [int(n) for n in base_sizes(repo.campaign(pushed)["spec"])]
    for n in base:
        for start in EVERY:
            wanted = kept_runs.wanted_spec(repo.campaign(pushed)["spec"], law, spec, n, start)
            for seed in SEEDS:
                job = f"blind-{n}-{start}-{seed}"
                repo.insert_job(job_id=job, campaign_id=blind, candidate_id=law, kind="simulate", stage="base", n=n,
                                seed=seed, start=start, spec=wanted, priority=n)
                _done(repo, job, n)
        _summarised(repo, blind, law, n)
    return base


def _queued(repo, campaign: str, law: str) -> dict[int, list[str]]:
    found: dict[int, list[str]] = {}
    for row in repo.conn.execute("SELECT job_id, n FROM jobs WHERE campaign_id=? AND candidate_id=? AND "
                                 "kind='simulate' AND status='queued' ORDER BY seed", (campaign, law)).fetchall():
        found.setdefault(int(row["n"]), []).append(str(row["job_id"]))
    return found


def _pushed_to_its_first_own_size(folder) -> tuple:
    from graph_scale_dynamics.operations import focus, push_ladder
    from graph_scale_dynamics.services.api import focus_route
    repo, blind, law = folder
    focus_route.act(repo, {"do": "push", "law": law, "campaign": blind})
    pushed = str(focus.load(repo)["campaigns"][push_ladder.PUSH])
    base = _the_base_ran_in_the_blind_campaign(repo, blind, pushed, law)
    push_ladder.tick(repo, force=True)
    queued = _queued(repo, pushed, law)
    first = min(queued)
    assert first > max(base) and len(queued[first]) == 3 * len(EVERY) and not any(n <= max(base) for n in queued), (
        "the push counts the base its law ran in the blind campaign and runs only the size above it")
    for job in queued[first]:
        _done(repo, job, first)
    return repo, blind, pushed, law, first


def test_the_push_reads_a_size_it_ran_itself_where_its_law_s_base_block_ran_in_another_campaign(folder):
    from graph_scale_dynamics.operations import kept_runs, push_ladder
    repo, blind, pushed, law, first = _pushed_to_its_first_own_size(folder)
    _summarised(repo, pushed, law, first)
    kept = kept_runs.elsewhere(repo, pushed, law, in_flight=True)
    assert push_ladder.read_at(repo, pushed, law, first, kept) == {"state": push_ladder.READ}, (
        "study 192, 2026-12-11: the push read its own size in a campaign that holds no base block, found no rung, and "
        "waited on it for good")
    push_ladder.tick(repo, force=True)
    queued = _queued(repo, pushed, law)
    following = min(queued)
    assert following > first and len(queued[following]) == 3 * len(EVERY), "a size read, the push climbs to the next"


def test_the_push_holds_at_its_own_refused_size_where_its_law_s_base_block_ran_in_another_campaign(folder):
    from graph_scale_dynamics.operations import kept_runs, push_ladder
    repo, blind, pushed, law, first = _pushed_to_its_first_own_size(folder)
    _summarised(repo, pushed, law, first, refused=True)
    found = push_ladder.read_at(repo, pushed, law, first, kept_runs.elsewhere(repo, pushed, law, in_flight=True))
    assert found["state"] == push_ladder.REFUSED and found["own"] and found["campaign"] == pushed
    assert not any(n > first for n in _queued(repo, pushed, law)), "no size above a refused one is bought"


def test_a_push_waiting_on_a_reading_says_so_on_the_law_s_page_and_the_push_list(folder):
    from graph_scale_dynamics.operations import focus, law_place, push, push_ladder
    repo, blind, pushed, law, first = _pushed_to_its_first_own_size(folder)
    push_ladder.tick(repo, force=True)
    state = focus.load(repo)
    words = f"N={first:,} is not read yet where its seeds ran (campaign {pushed})"
    assert push_ladder.waits_of(state, law) == words
    assert law_place.pushed_of(state, law)["waits"] == words
    listed = next(e for e in push.listing(state)["pushed"] if e["law"] == law)
    assert listed["waits"] == words and listed["since"] == push.since_of(state["pushed"][0])
    _summarised(repo, pushed, law, first)
    push_ladder.tick(repo, force=True)
    assert push_ladder.waits_of(focus.load(repo), law) is None, "once it climbs it waits on nothing"
