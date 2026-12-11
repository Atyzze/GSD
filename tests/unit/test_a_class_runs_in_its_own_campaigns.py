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
    assert len(made) == 2 and set(state["class_campaigns"]) == {focus.SHARED, "C4"}, (
        "a law with no class number yet makes no campaigns: one set of campaigns a class, never one a law")
    assert state["campaigns"] == {"N": "11", "S": "12", "D": "20"} and state[focus.IN_FOCUS] is None, (
        "it runs in the shared campaigns until its class is known")
    assert focus.every_campaign(state) == ["11", "12", "20", "13", "14"]
    assert focus.earlier_classes(state) == ["13", "14"], "the classes not in focus, their runs set behind"
    assert [e["class_campaigns"] for e in state["events"]] == ["C4"]
    from graph_scale_dynamics.operations import class_rest
    assert class_rest.may_rest(state) == {"13", "14"}, "the class out of focus may rest; the shared campaigns never"


def test_a_repo_that_makes_no_campaigns_leaves_the_focus_as_it_is():
    state = {"study": "9", "campaigns": {"N": "11", "S": "12"}, "events": []}
    assert focus.class_campaigns(object(), state, "aaaa1", "0") == {} and state["campaigns"] == {"N": "11", "S": "12"}


class _Named(_Repo):
    def __init__(self, numbers, register):
        super().__init__(numbers)
        self.register = register

    def get_flag(self, name, default=""):
        if name == names.FLAG:
            return json.dumps(self.register)
        return super().get_flag(name, default)


WORDS = "kept|kept|melts|melts|kept|kept|another|another"


def test_a_class_is_keyed_by_its_words_and_named_by_its_number(monkeypatch):
    repo = _Named({"aaaa1": 4}, {"contract": names.CONTRACT, names.NUMBERED: {WORDS: 4}})
    made = _made(monkeypatch, repo)
    state = {"study": "9", "campaigns": {"N": "11", "S": "12"}, "events": []}
    held = focus.class_campaigns(repo, state, "aaaa1", "0")
    assert set(held) == {focus.SHARED, WORDS} and state[focus.IN_FOCUS] == WORDS
    assert repo.specs[made[0][0]]["name"].startswith("study 9: C4, its first law")
    before = {"study": "9", "campaigns": {"N": "11", "S": "12"}, "events": [],
              "class_campaigns": {focus.SHARED: {"campaigns": {"N": "11", "S": "12"}},
                                  "C4": {"campaigns": {"N": "30", "S": "31"}, "law": "aaaa1", "origin": "0"}}}
    again = focus.class_campaigns(repo, before, "aaaa1", "0")
    assert "C4" not in again and again[WORDS]["campaigns"] == {"N": "30", "S": "31"}, (
        "a class held under its number before 1022 is held under its words, its campaigns kept")
    assert len(made) == 2


def test_the_zone_search_s_campaigns_are_the_class_s_own(monkeypatch):
    repo = _Repo({"aaaa1": 4, "cccc3": 5})
    _made(monkeypatch, repo)
    state = {"study": "9", "campaigns": {"N": "11", "S": "12", "E": "17", "V": "18", "P": "19"}, "events": []}
    held = focus.class_campaigns(repo, state, "aaaa1", "0")
    assert held[focus.SHARED]["campaigns"] == {"N": "11", "S": "12", "E": "17", "V": "18"}
    assert "E" not in state["campaigns"] and "V" not in state["campaigns"], "made again for the class when first needed"
    assert state["campaigns"]["P"] == "19", "the push stays the operator's queue across classes"
    state["campaigns"]["E"] = "21"
    focus.owned_by_the_class(state, "E", "21")
    assert held["C4"]["campaigns"]["E"] == "21"
    focus.class_campaigns(repo, state, "cccc3", "7")
    assert "E" not in state["campaigns"] and held[focus.SHARED]["campaigns"]["E"] == "17", (
        "another class's search starts in a campaign of its own")
    focus.class_campaigns(repo, state, "aaaa1", "0")
    assert state["campaigns"]["E"] == "21", "the class's search goes on where it ran"
    assert "21" in focus.every_campaign(state)


def test_the_explorer_names_a_law_s_class_campaigns_beside_where_it_was_found():
    from graph_scale_dynamics.reporting import study_explorer as E
    state = {"class_campaigns": {focus.SHARED: {"campaigns": {"N": "11", "S": "12"}},
                                 WORDS: {"campaigns": {"N": "13", "S": "14", "E": "21"}},
                                 "C5": {"campaigns": {"N": "15", "S": "16"}}}}
    register = {names.NUMBERED: {WORDS: 4}}
    found = E.class_campaigns_of(state, {"aaaa1" * 4: 4, "cccc3" * 4: 5, "dddd4" * 4: 6}, register)
    assert found == {"aaaa1" * 4: "E 21, N 13, S 14", "cccc3" * 4: "N 15, S 16"}
    parts = [{"campaign": {"campaign_id": "0"}, "part": {"laws": [{"id": ("aaaa1" * 4)[:16]}, {"id": "ffff"}]}}]
    E.with_class_campaigns(parts, found)
    data = E.document(parts, title="t", study={"study_id": "9"})
    assert data["laws"]["class_campaigns"] == ["E 21, N 13, S 14", None] and data["laws"]["campaign"] == [0, 0]
    assert "class_campaigns" in [field["key"] for field in data["law_fields"]]
