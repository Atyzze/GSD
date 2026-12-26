from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
CARD = {"terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}}, {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                  {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
        "dynamics": {"beta": 4.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}}}
COOLING = {"from_beta": 1.0, "over_sweeps": 1000}


def _old(sweeps: int, beta: float = 4.0) -> dict:
    return dict(CARD, dsl_version=1, init="empty", dynamics=dict(CARD["dynamics"], kind="equilibrium", sweeps=sweeps, beta=beta))


@pytest.fixture
def folder(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, study_map
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "187"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    blind = sorted((str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
    older = study_map._insert(repo, blind, _old(30, beta=5.0))
    focus.step(repo, force=True)
    yield repo, blind, older
    repo.close()


def _press(repo, **body) -> dict:
    from graph_scale_dynamics.services.api import focus_route
    return focus_route.act(repo, {"do": "craft", **body})["crafted"]


def _jobs(repo, law: str) -> list[dict]:
    return [dict(row, execution=json.loads(row["spec_json"])["execution"], spec=json.loads(row["spec_json"])["candidate_spec"]) for row in repo.conn.execute(
        "SELECT * FROM jobs WHERE candidate_id=? AND kind='simulate' ORDER BY n, start, seed", (law,)).fetchall()]


def test_a_law_is_kept_under_the_name_of_its_card_whatever_else_is_given_with_it(folder):
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import hand_crafted as H, study_map
    repo, blind, _older = folder
    name = dsl.fingerprint(_old(250))
    assert H.checked(repo, CARD)["law"] == H.checked(repo, _old(30))["law"] == name == _press(repo, spec=dict(CARD, dynamics=dict(CARD["dynamics"], sweeps=30)), sizes=[64], starts=["empty"])["law"]
    [job] = _jobs(repo, name)
    assert job["spec"]["dynamics"]["sweeps"] == 250 and "cooling" not in job["execution"]["one_shot"] and job["seed"] == 0
    assert study_map._insert(repo, blind, _old(250)) == name, "the same law written the older way is the same law, not a clash"
    assert repo.conn.execute("SELECT COUNT(*) AS k FROM candidate_specs WHERE candidate_id=?", (name,)).fetchone()["k"] == 1


def test_a_law_held_under_an_older_name_goes_on_under_it_and_is_found_by_both(folder):
    from graph_scale_dynamics.operations import hand_crafted as H, law_names
    repo, _blind, older = folder
    card = dict(CARD, dynamics=dict(CARD["dynamics"], beta=5.0))
    today = law_names.today(card)
    found = H.checked(repo, card)
    assert today != older and (found["law"], found["today"], found["here"]) == (older, today, True) and found["spec"]["dynamics"]["sweeps"] == 30
    assert H.laws_named(repo, older[:12]) == H.laws_named(repo, today[:12]) == H.laws_named(repo, f"{today[:4]}~{today[28:36]}~{today[-4:]}") == [older]
    assert H.reading(repo, today[:12])["base"]["law"] == older == law_names.held_as(repo, today) and law_names.others(repo, older) == [today]
    pressed = _press(repo, **{"from": older}, spec=card, sizes=[64], starts=["empty"])
    assert pressed["law"] == older and pressed["changed"] == [] and {job["spec"]["dynamics"]["sweeps"] for job in _jobs(repo, older)} == {30}
    assert law_names.held_as(repo, "f" * 64) == "f" * 64


def test_a_law_s_runs_are_cooled_when_asked_and_stand_apart_from_its_others(folder):
    from graph_scale_dynamics.domain import seeds
    from graph_scale_dynamics.operations import hand_crafted as H, law_seen, push
    repo, _blind, _older = folder
    plain = _press(repo, spec=CARD, sizes=[64], starts=["empty"])
    hot = _press(repo, spec=CARD, sizes=[64], starts=["empty"], seeds=2, cooling=COOLING)
    assert hot["law"] == plain["law"] and "cooled from beta 1 over 1,000 sweeps" in hot["said"] and hot["queued"] == 2
    steady, *cooled = _jobs(repo, hot["law"])
    assert steady["seed"] == 0 and [job["seed"] for job in cooled] == [seeds.COOLED_FROM, seeds.COOLED_FROM + 1]
    assert all(job["execution"]["one_shot"]["cooling"] == COOLING and job["execution"]["sweeps_multiplier"] == job["execution"]["one_shot"]["min_sweeps_multiplier"] == 8 for job in cooled)
    assert all(job["spec"] == steady["spec"] and job["execution"]["one_shot"]["work_budget"] >= H.WORK * 0.999 for job in cooled), "the law itself is not touched"
    assert [run["cooled"] for run in H.reading(repo)["laws"][0]["runs"]] == [None, *["cooled from beta 1 over 1,000 sweeps"] * 2]
    again = _press(repo, spec=CARD, sizes=[64], starts=["empty"])
    assert again["queued"] == 1 and [job["seed"] for job in _jobs(repo, hot["law"])][:2] == [0, 1]
    assert push.next_seeds(push.seeds_ran(repo, hot["law"]), "empty", 64, 1) == [2], "a seed of a cooled run is never given to another"
    repo.conn.execute("UPDATE jobs SET status='done' WHERE candidate_id=?", (hot["law"],))
    assert {int(n): runs for n, runs in law_seen.ran(repo, hot["law"])["ended"].items()} == {64: 2}, "two of its four ended runs are its own way of moving"


def test_a_cooling_that_cannot_be_is_refused_and_nothing_is_queued(folder):
    repo, _blind, _older = folder
    for cooling, why in (({"from_beta": 4.0, "over_sweeps": 10}, "hotter than the law"), ({"from_beta": 1.0, "over_sweeps": 0}, "1 to 100,000 sweeps")):
        with pytest.raises(ValueError, match=why):
            _press(repo, spec=CARD, sizes=[64], starts=["empty"], cooling=cooling)
    with pytest.raises(ValueError, match="as cold as it gets"):
        _press(repo, spec=dict(CARD, dynamics=dict(CARD["dynamics"], zero_temperature=True)), sizes=[64], starts=["empty"], cooling=COOLING)
    assert repo.conn.execute("SELECT COUNT(*) AS k FROM jobs WHERE requested_by LIKE ?", ("a hand-crafted law%",)).fetchone()["k"] == 0


def test_the_command_line_cools_as_the_page_does(folder, capsys, monkeypatch, isolated_postgres_schema, tmp_path):
    import main
    from graph_scale_dynamics.dsl import dsl
    repo, _blind, _older = folder
    monkeypatch.setattr(main, "paths", lambda _args: (isolated_postgres_schema.dsn, None, None))
    given = tmp_path / "law.json"
    given.write_text(json.dumps(CARD))
    asked = ["craft", "--file", str(given), "--sizes", "64", "--starts", "empty", "--cool-from", "1"]
    assert main.cmd_craft(main.build_parser().parse_args(asked)) == 2 and "1 to 100,000 sweeps" in capsys.readouterr().out
    assert main.cmd_craft(main.build_parser().parse_args([*asked, "--cool-over", "1000"])) == 0
    [job] = _jobs(repo, dsl.fingerprint(_old(250)))
    assert job["execution"]["one_shot"]["cooling"] == COOLING


def test_a_longer_round_of_a_cooled_run_is_cooled_in_the_same_way(folder):
    from graph_scale_dynamics.domain.model import utc_now
    from graph_scale_dynamics.operations import to_the_end
    repo, _blind, _older = folder
    law = _press(repo, spec=CARD, sizes=[64], starts=["empty"], cooling=COOLING)["law"]
    [first] = _jobs(repo, law)
    repo.conn.execute("UPDATE jobs SET status='done', updated_utc=? WHERE job_id=?", (utc_now(), first["job_id"]))
    assert to_the_end.finish(repo, law=law, n=64, start="empty", seed=first["seed"]) == 1
    [longer] = [job for job in _jobs(repo, law) if job["job_id"] != first["job_id"]]
    assert longer["seed"] == first["seed"] and longer["execution"]["one_shot"]["cooling"] == COOLING and longer["execution"]["sweeps_multiplier"] == 8


def test_what_a_cooled_run_measured_has_no_say_in_what_is_read_of_the_law(folder):
    from graph_scale_dynamics.domain import seeds
    from graph_scale_dynamics.domain.model import utc_now
    from graph_scale_dynamics.measurements.version import ANALYSIS_VERSION
    repo, _blind, _older = folder
    done = _press(repo, spec=CARD, sizes=[64], starts=["empty"])
    for seed in (0, seeds.COOLED_FROM):
        repo.conn.execute("INSERT INTO artifacts(artifact_hash,size_bytes,media_type,producer_job,meta_json,created_utc) VALUES(?,?,?,?,?,?)", (f"{seed:064d}", 1, "application/json", None, "{}", utc_now()))
        repo.conn.execute("INSERT INTO measurements(campaign_id,analysis_id,candidate_id,n,seed,start,analysis_version,input_artifact,metrics_json,created_utc) VALUES(?,?,?,?,?,?,?,?,?,?)",
                          (done["campaign"], f"a{seed}", done["law"], 64, seed, "empty", ANALYSIS_VERSION, f"{seed:064d}", "{}", utc_now()))
    assert [row["seed"] for row in repo.runs(done["law"], ANALYSIS_VERSION, done["campaign"])] == [0]
    assert [row["seed"] for row in repo.measurement_keys(ANALYSIS_VERSION, [done["campaign"]], [done["law"]])] == [0]
    assert repo.conn.execute("SELECT COUNT(*) AS k FROM measurements WHERE candidate_id=?", (done["law"],)).fetchone()["k"] == 2, "it stays on record"
