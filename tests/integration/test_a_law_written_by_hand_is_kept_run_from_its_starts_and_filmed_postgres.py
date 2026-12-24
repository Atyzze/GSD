from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
SQUARES = {"dsl_version": 1, "init": "empty",
           "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 5.0, "scale": "one"}},
                     {"op": "induced_square_count", "params": {}, "coeff": {"c0": -6.0, "scale": "one"}},
                     {"op": "square_edge_overlap", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}],
           "dynamics": {"kind": "equilibrium", "beta": 4.0, "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}, "sweeps": 250}}
EVERY = {"empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract"}


@pytest.fixture
def folder(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, study_map
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    repo = Repo(isolated_postgres_schema.dsn)
    SD.start(repo, SD.design_for(ROOT, "187"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
    blind = sorted((str(c["campaign_id"]) for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind"), key=int)[0]
    law = study_map._insert(repo, blind, SQUARES)
    focus.step(repo, force=True)
    yield repo, law
    repo.close()


def _cubic() -> dict:
    from graph_scale_dynamics.operations import hand_crafted as H
    return H.edited(SQUARES, weights=["degree_anchor=1", "induced_square_count=-14"])


def _jobs(repo, law: str) -> list[dict]:
    return [dict(row, one_shot=json.loads(row["spec_json"])["execution"]["one_shot"]) for row in repo.conn.execute(
        "SELECT * FROM jobs WHERE candidate_id=? AND kind='simulate' ORDER BY n, start, seed", (law,)).fetchall()]


def test_a_law_changed_by_hand_is_saved_as_its_own_and_every_start_of_it_is_queued_first(folder):
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import focus, hand_crafted as H, law_place
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.api import focus_route
    repo, base = folder
    opened = H.reading(repo, base[:10])
    assert opened["base"]["law"] == base and opened["base"]["spec"] == dsl.normalize(SQUARES) and opened["laws"] == []
    assert {one["op"] for one in opened["operators"]} == set(dsl.OPERATORS)
    done = focus_route.act(repo, {"do": "craft", "from": base, "spec": _cubic(), "note": "does it make space?"})["crafted"]
    law = dsl.fingerprint(_cubic())
    assert done["law"] == law != base and done["queued"] == 16 and done["changed"] == ["degree_anchor k=4 +5 to +1", "induced_square_count -6 to -14"]
    jobs = _jobs(repo, law)
    assert {(job["n"], job["start"]) for job in jobs} == {(n, start) for n in H.FIRST for start in EVERY}
    assert all(pressed.is_pressed(job) and job["status"] == "queued" for job in jobs), "a law written by hand runs before the fleet's other work"
    assert all(job["one_shot"]["work_budget"] >= H.WORK * 0.999 for job in jobs), "each run may work long enough to end by itself"
    assert law_place.reading(repo, focus.load(repo), law, done["campaign"])["crafted"] == {
        "law": law, "from": base, "changed": done["changed"], "made_utc": H.document(repo)["laws"][0]["made_utc"], "note": "does it make space?"}
    assert law_place.reading(repo, focus.load(repo), base, None)["crafted"] is None
    again = focus_route.act(repo, {"do": "craft", "from": law, "spec": _cubic(), "sizes": [64], "starts": ["empty"]})["crafted"]
    assert again["queued"] == 1 and [job["seed"] for job in _jobs(repo, law) if (job["n"], job["start"]) == (64, "empty")] == [0, 1], "saved again, it runs one more seed"
    [entry] = H.reading(repo)["laws"]
    assert entry["from"] == base and entry["note"] == "does it make space?" and len(entry["runs"]) == 17 and entry["going"]
    many = focus_route.act(repo, {"do": "craft", "from": base, "spec": SQUARES, "sizes": [64], "starts": ["fcc"], "seeds": H.SEEDS_AT_ONCE})["crafted"]
    seeds = [job["seed"] for job in _jobs(repo, base) if (job["n"], job["start"]) == (64, "fcc")]
    assert many["law"] == base and many["queued"] == 32 and len(set(seeds)) == len(seeds) >= 32, "a law as it stands is given many fresh seeds at once"
    with pytest.raises(ValueError, match="one to 32 at a time"):
        focus_route.act(repo, {"do": "craft", "from": base, "spec": SQUARES, "sizes": [64], "seeds": 33})


def test_each_run_of_it_is_filmed_once_it_is_in_and_a_stop_lets_the_rest_go(folder, monkeypatch):
    from graph_scale_dynamics.operations import films, hand_crafted as H
    from graph_scale_dynamics.services.api import focus_route
    repo, base = folder
    law = focus_route.act(repo, {"do": "craft", "from": base, "spec": _cubic(), "sizes": [64], "starts": ["empty", "square", "cubic", "fcc"]})["crafted"]["law"]
    asked = []
    repo.conn.execute("UPDATE jobs SET status='leased',lease_owner='w',lease_generation=3 WHERE candidate_id=? AND start='cubic'", (law,))

    def ask(_repo, **what):
        asked.append((what["n"], what["start"], what["seed"]))
        return {"refused": "it grew past the cap"} if what["start"] == "fcc" else {"asked": True}

    monkeypatch.setattr(films, "ask", ask)
    assert H.keep(repo) == 0 and asked == [], "nothing is filmed before it has run"
    repo.conn.execute("UPDATE jobs SET status='done' WHERE candidate_id=? AND start IN ('empty','fcc')", (law,))
    assert H.keep(repo) == 1 and sorted(asked) == [(64, "empty", 0), (64, "fcc", 0)]
    assert H.keep(repo) == 0 and len(asked) == 2, "asked once each, also where the film was refused or later deleted"
    runs = {run["start"]: run for run in H.reading(repo)["laws"][0]["runs"]}
    assert runs["fcc"]["refused"] == "it grew past the cap" and runs["square"]["status"] == "queued"
    stopped = focus_route.act(repo, {"do": "craft_stop", "law": law})["crafted"]
    assert (stopped["let_go"], stopped["ended"]) == (1, 1) and {job["start"]: job["status"] for job in _jobs(repo, law)} == {"empty": "done", "fcc": "done", "square": "cancelled", "cubic": "cancelled"}
    held = repo.conn.execute("SELECT lease_owner, lease_generation FROM jobs WHERE candidate_id=? AND start='cubic'", (law,)).fetchone()
    assert held["lease_owner"] is None and held["lease_generation"] == 4, "a run without a limit under way would hold its worker after the stop: it has lost its lease, so its worker ends it"
    assert "stopped" in H.words(H.reading(repo)) and H.reading(repo)["laws"][0]["going"] is False


def test_what_is_no_law_is_refused_in_words_and_changes_nothing(folder):
    from graph_scale_dynamics.operations import hand_crafted as H
    from graph_scale_dynamics.services.api import focus_route
    repo, base = folder
    for change, why in (({"terms": []}, "non-empty list"), ({"dynamics": dict(SQUARES["dynamics"], beta=0)}, "beta must lie in"),
                        ({"terms": [{"op": "cube_count", "params": {}, "coeff": {"c0": 1.0, "scale": "one"}}]}, "unknown operator")):
        spec = dict(SQUARES, **change)
        assert any(why in problem for problem in H.checked(repo, spec)["problems"])
        with pytest.raises(ValueError, match=why):
            focus_route.act(repo, {"do": "craft", "from": base, "spec": spec})
    with pytest.raises(ValueError, match="choose sizes from N?64"):
        focus_route.act(repo, {"do": "craft", "from": base, "spec": _cubic(), "sizes": [100]})
    with pytest.raises(ValueError, match="no law of this folder has .ffff0000. in its name"):
        focus_route.act(repo, {"do": "craft", "from": "ffff0000", "spec": _cubic()})
    assert H.document(repo)["laws"] == [] and H.checked(repo, _cubic())["here"] is False
    found = H.checked(repo, SQUARES)
    assert found["law"] == base and found["here"] and found["floor"] == -4.0


def test_the_command_line_writes_the_same_law_as_the_page(folder, capsys, monkeypatch, isolated_postgres_schema):
    import main
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import hand_crafted as H
    repo, base = folder
    monkeypatch.setattr(main, "paths", lambda _args: (isolated_postgres_schema.dsn, None, None))
    parsed = main.build_parser().parse_args(["craft", "--from", base[:8], "--set", "degree_anchor=1", "--set", "induced_square_count=-14",
                                             "--temperature", "0.25", "--sizes", "64", "--starts", "empty,random"])
    assert main.cmd_craft(parsed) == 0
    law = dsl.fingerprint(_cubic())
    assert law in capsys.readouterr().out and {(job["n"], job["start"]) for job in _jobs(repo, law)} == {(64, "empty"), (64, "given")}
    assert [one["law"] for one in H.document(repo)["laws"]] == [law]


def test_two_laws_written_in_a_folder_that_pushed_nothing_yet_share_one_campaign(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, hand_crafted as H, push_ladder
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, SD.design_for(ROOT, "198"), json.loads(json.dumps(SURVEY)), tree=ROOT, log=lambda *_a: None)
        assert push_ladder.PUSH not in focus.load(repo)["campaigns"]
        made = {H.press(repo, {"spec": dict(H.BLANK, dynamics=dict(H.BLANK["dynamics"], beta=beta)), "sizes": [64], "starts": ["empty"]})["campaign"] for beta in (1.0, 2.0)}
        assert len(made) == 1 and focus.load(repo)["campaigns"][push_ladder.PUSH] in made
        assert set(H.reading(repo)["starts"]) == EVERY, "the page knows which starts it can run"
