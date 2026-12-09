import json

from graph_scale_dynamics.operations import campaign_control, focus, names


class _Repo:
    def __init__(self, numbers):
        self.numbers = numbers
        self.specs = {"11": {"name": "study 9: neighbours of the law in focus (group N)", "description": "shared"},
                      "12": {"name": "study 9: more seeds of the law in focus (group N)", "description": "shared"}}

    def campaign(self, campaign_id):
        spec = self.specs.get(str(campaign_id))
        return {"campaign_id": str(campaign_id), "spec": spec} if spec else None

    def get_flag(self, name, default=""):
        return json.dumps(self.numbers) if name == names.LAWS_FLAG else default


def _made(monkeypatch, repo):
    made = []

    def create(repo_, spec, *, search_seed=None, reason=None, **_):
        campaign_id = str(13 + len(made))
        repo_.specs[campaign_id] = spec
        made.append((campaign_id, spec, search_seed, reason))
        return {"campaign_id": campaign_id}

    monkeypatch.setattr(campaign_control, "create_campaign", create)
    monkeypatch.setattr(focus, "label", lambda repo_, campaign_id, law, known=None: f"S9-C{campaign_id}-{law[:4]}")
    return made


def test_a_class_s_first_law_makes_its_own_campaigns_and_keeps_where_it_was_found(monkeypatch):
    repo = _Repo({"aaaa1": 4, "bbbb2": 4})
    made = _made(monkeypatch, repo)
    state = {"study": "9", "campaigns": {"N": "11", "S": "12", "D": "20"}, "events": []}

    held = focus.class_campaigns(repo, state, "aaaa1", "0")
    assert [m[0] for m in made] == ["13", "14"] and state["campaigns"] == {"N": "13", "S": "14", "D": "20"}
    assert held[focus.SHARED]["campaigns"] == {"N": "11", "S": "12"}, "the shared campaigns stay as earlier laws' home"
    assert held["C4"]["campaigns"] == {"N": "13", "S": "14"} and held["C4"]["origin"] == "0" and held["C4"]["law"] == "aaaa1"
    assert repo.specs["14"]["name"] == "study 9: C4, its first law S9-C0-aaaa (group N)"
    assert "found in campaign 0, where it stays" in repo.specs["14"]["description"]
    assert len({m[2] for m in made}) == 2, "each part of each class its own search seed"

    focus.class_campaigns(repo, state, "bbbb2", "0")
    assert len(made) == 2 and state["campaigns"]["N"] == "13", "a second law of the class runs in the same campaigns"

    focus.class_campaigns(repo, state, "cccc3", "7")
    key = "the class of S9-C7-cccc"
    assert state["class_campaigns"][key]["campaigns"] == {"N": "15", "S": "16"} and state["campaigns"]["S"] == "16", (
        "a law with no class number yet is held under its own label until it has one")
    assert focus.every_campaign(state) == ["15", "16", "20", "11", "12", "13", "14"]
    assert focus.earlier_classes(state) == ["11", "12", "13", "14"], "the classes not in focus, their runs set behind"
    assert [e["class_campaigns"] for e in state["events"]] == ["C4", key]


def test_a_repo_that_makes_no_campaigns_leaves_the_focus_as_it_is():
    state = {"study": "9", "campaigns": {"N": "11", "S": "12"}, "events": []}
    assert focus.class_campaigns(object(), state, "aaaa1", "0") == {} and state["campaigns"] == {"N": "11", "S": "12"}
