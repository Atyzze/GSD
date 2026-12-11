from graph_scale_dynamics.operations import class_rest, focus


def _state(in_focus, now):
    return {
        focus.IN_FOCUS: in_focus,
        "campaigns": now,
        "class_campaigns": {
            focus.SHARED: {"campaigns": {"N": "shared-N", "S": "shared-S"}},
            "C4": {"campaigns": {"N": "c4-N", "S": "c4-S"}},
            "C9": {"campaigns": {"N": "c9-N", "S": "c9-S", "E": "c9-E"}},
        },
    }


def test_only_a_class_out_of_focus_may_rest():
    assert class_rest.may_rest(_state("C9", {"N": "c9-N", "S": "c9-S"})) == {"c4-N", "c4-S"}


def test_the_shared_campaigns_never_rest():
    assert not {"shared-N", "shared-S"} & class_rest.may_rest(_state(None, {}))
    assert class_rest.may_rest(_state(None, {})) == {"c4-N", "c4-S", "c9-N", "c9-S", "c9-E"}


def test_a_campaign_the_focus_runs_now_never_rests():
    assert "c4-S" not in class_rest.may_rest(_state("C9", {"N": "c9-N", "S": "c4-S"}))


def test_no_focus_held_rests_nothing():
    assert class_rest.may_rest(None) == set()
    assert class_rest.may_rest({}) == set()
