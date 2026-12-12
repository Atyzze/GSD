from __future__ import annotations

import json
from pathlib import Path

import pytest

from graph_scale_dynamics.operations import law_place, push, push_ladder, standing_controls

ROOT = Path(__file__).resolve().parents[2]
SURVEY = ROOT / "graph_scale_dynamics" / "resources" / "configs" / "campaign_engine_survey.json"
CONTROLS, PUSHED, BLIND = "8", "10", "1"


class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _Conn:
    def __init__(self, states: dict):
        self.states = states
        self.asked: list[str] = []

    def execute(self, sql: str, given=()):
        self.asked.append(sql)
        assert sql.lstrip().upper().startswith("SELECT"), "a reading of what a press would do writes nothing"
        if "FROM campaign_candidates" in sql:
            state = self.states.get((str(given[0]), str(given[1])))
            return _Rows([] if state is None else [{"state": state}])
        return _Rows([])


class _Repo:
    def __init__(self, campaigns: dict, laws: dict, states: dict):
        self.campaigns, self.laws, self.conn = campaigns, laws, _Conn(states)

    def campaign(self, campaign_id):
        return self.campaigns.get(str(campaign_id))

    def candidate(self, law, campaign_id):
        spec = self.laws.get(str(law))
        return None if spec is None or str(campaign_id) not in self.campaigns else {"spec": spec}


@pytest.fixture
def folder():
    criterion = standing_controls.load_criterion()
    survey = json.loads(SURVEY.read_text(encoding="utf-8"))
    control = standing_controls.laws(criterion)[0]
    campaigns = {CONTROLS: {"spec": standing_controls.campaign_spec(criterion)}, PUSHED: {"spec": survey},
                 BLIND: {"spec": survey}}
    law = control["candidate_id"]
    repo = _Repo(campaigns, {law: control["spec"]}, {(CONTROLS, law): "STOPPED", (BLIND, law): "STOPPED"})
    state = {"study": "187", "campaigns": {push_ladder.PUSH: PUSHED}}
    return repo, state, law, control


def test_seeds_for_a_control_that_ended_are_refused_because_its_chains_are_not_the_push_s(folder):
    repo, state, law, _control = folder
    assert not push.same_chains(repo, PUSHED, CONTROLS, law, 1024), (
        "the standing controls run chains four times the base length where the push's campaign runs the base")
    said = push.press_refusal(repo, state, law, CONTROLS, 1024)
    assert said == (f"campaign {CONTROLS}, where this law ran this size, has ended it (stopped) and ran its chains at "
                    f"another length than the push runs them: push the law to this size, and more seeds run in the "
                    f"push's campaign")
    with pytest.raises(ValueError) as refused:
        push.press_campaign(repo, state, law, CONTROLS, 1024)
    assert str(refused.value) == said, "the page is told beforehand exactly what the press would answer"


def test_the_same_chains_run_in_the_push_s_campaign_and_a_law_still_running_keeps_its_own(folder):
    repo, state, law, _control = folder
    assert push.same_chains(repo, PUSHED, BLIND, law, 1024)
    assert push.press_refusal(repo, state, law, BLIND, 1024) is None, "ended, but the push runs the very same chains"
    assert push.press_refusal(repo, state, law, PUSHED, 1024) is None, "its home is the push's campaign"
    repo.conn.states[(CONTROLS, law)] = "EXTENDING"
    assert push.press_refusal(repo, state, law, CONTROLS, 1024) is None, "a law that has not ended takes seeds at home"
    assert push.press_campaign(repo, state, law, CONTROLS, 1024) == CONTROLS


def test_a_folder_with_no_push_campaign_yet_is_not_asked_to_make_one_by_a_reading(folder):
    repo, state, law, _control = folder
    assert push.press_refusal(repo, {"study": "187", "campaigns": {}}, law, CONTROLS, 1024) is None
    assert push.press_refusal(repo, None, law, CONTROLS, 1024) is None
    assert push.presses_refused(repo, None, law, CONTROLS, [64, 1024]) == {}
    assert push.presses_refused(repo, state, law, None, [64, 1024]) == {}


def test_the_law_page_is_told_which_sizes_a_press_would_be_refused_at_and_why(folder):
    repo, state, law, _control = folder
    sizes = [64, 256, 1024, 4096, 16384]
    found = push.presses_refused(repo, state, law, CONTROLS, sizes)
    assert sorted(found, key=int) == [str(n) for n in sizes] and len(set(found.values())) == 1
    assert found["1024"].startswith("campaign 8, where this law ran this size, has ended it")
    assert push.presses_refused(repo, state, law, BLIND, sizes) == {}
    assert all(sql.lstrip().upper().startswith("SELECT") for sql in repo.conn.asked)


def test_a_size_whose_chains_cannot_be_keyed_is_left_to_the_press_itself(folder, monkeypatch):
    repo, state, law, _control = folder
    from graph_scale_dynamics.operations import kept_runs

    keyed = kept_runs.wanted_key

    def no_start_reaches_it(campaign_spec, law_id, candidate_spec, n):
        if int(n) == 192:
            raise ValueError("no lattice folds to 192 nodes")
        return keyed(campaign_spec, law_id, candidate_spec, n)

    monkeypatch.setattr(kept_runs, "wanted_key", no_start_reaches_it)
    found = push.presses_refused(repo, state, law, CONTROLS, [192, 1024, 1024])
    assert list(found) == ["1024"], "a reading never fails the law page: what it cannot say, the press says"


def test_a_standing_control_s_page_is_told_it_is_one_and_which_two_starts_it_runs(folder):
    repo, _state, law, control = folder
    said = standing_controls.said_of(repo, CONTROLS, law)
    assert said["label"] == control["label"] == "P1" and said["campaign"] == CONTROLS
    assert said["starts"] == ["empty", "the square lattice"] and said["answer_family"] == "periodic_square_lattice"
    assert said["said"].endswith("one from empty and one started at its answer, the square lattice")
    assert "not the eight starts" in said["said"]
    cubic = next(each for each in standing_controls.laws(standing_controls.load_criterion()) if each["label"] == "C1")
    repo.laws[cubic["candidate_id"]] = cubic["spec"]
    assert standing_controls.said_of(repo, CONTROLS, cubic["candidate_id"])["starts"] == ["empty", "the cubic lattice"]
    assert standing_controls.said_of(repo, BLIND, law) is None, "a study's own campaign is no control"
    assert standing_controls.said_of(repo, None, law) is None
    assert law_place.CONTRACT == "gsd-law-place-6"
