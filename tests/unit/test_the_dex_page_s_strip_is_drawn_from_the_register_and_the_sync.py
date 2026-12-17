from __future__ import annotations

import copy

from graph_scale_dynamics.observability import measurement_register as R
from graph_scale_dynamics.operations import central_work, dex_groups, dex_strip

TIMELINE = [
    {"key": "read", "name": "import", "state": "done", "share": 1.0, "done": 614, "of": 614},
    {"key": "verify", "name": "re-run", "state": "done", "share": 1.0, "done": 299, "of": 299},
    {"key": "class", "name": "classify", "state": "under way", "share": 0.4, "done": 40, "of": 100, "left_seconds": 3600.0},
    {"key": "zone", "name": "bounds", "state": "not begun", "share": 0.0, "done": 0, "of": 0},
    {"key": "push", "name": "push", "state": "not begun", "share": 0.0, "done": 0, "of": 0},
]
CENTRAL = {"at": "2026-12-12T22:00:00Z", "laws": 70, "owed": 120, "under_way": 6, "waits": 3,
           "held_laws": {"healing of the law's own space": 45}}


def test_the_strip_runs_from_the_import_to_the_last_requirement_of_central_laws_in_the_register_s_order():
    found = dex_strip.of(TIMELINE, central=CENTRAL)
    assert [one["step"] for one in found["steps"]] == [one["step"] for one in R.steps()]
    assert [one["step"] for one in found["steps"]] == ["import", "re-run", "classify", "bounds", "push", "heal",
                                                       "heal longer"], "1085: the healing ten times longer, a step"
    assert found["steps"][-1]["kind"] == "central"
    assert found["current"] == "classify"
    assert set(found["now"]) == {"classify", "heal", "heal longer"}
    classify = found["steps"][2]
    assert (classify["done"], classify["of"], classify["left_seconds"]) == (40, 100, 3600.0)
    heal = next(one for one in found["steps"] if one["kind"] == "central")
    longer = found["steps"][-1]
    assert longer["sizes"] == [1024, 4096] and longer["seeds"] == 3 and longer["of"] == 70
    assert (heal["done"], heal["of"], heal["state"], heal["unit"]) == (45, 70, "under way", "central laws")
    assert heal["what"].startswith("healing of the law's own space: a law's own end state")
    assert heal["sizes"] == [1024, 4096, 16384]


def test_a_second_requirement_of_central_laws_is_a_step_with_no_page_edit():
    register = copy.deepcopy(R.load())
    first = next(entry for entry in register["entries"] if (entry.get("dex") or {}).get("scope") == R.CENTRAL)
    second = copy.deepcopy(first)
    second["name"] = "a second requirement"
    second["dex"] = dict(second["dex"], step="hold")
    register["entries"].append(second)
    found = dex_strip.of(TIMELINE, register=register, central=dict(CENTRAL, held_laws={"a second requirement": 70}))
    names = [one["step"] for one in found["steps"]]
    assert names == ["import", "re-run", "classify", "bounds", "push", "heal", "heal longer", "hold"]
    hold = found["steps"][7]
    assert (hold["key"], hold["done"], hold["state"]) == ("a second requirement", 70, "done")


def test_a_strip_before_anything_is_read_in_says_not_begun():
    found = dex_strip.of([], central={})
    assert all(one["state"] == "not begun" for one in found["steps"])
    assert found["current"] == "import" and found["now"] == []


def test_the_writing_of_the_dex_is_no_step_of_the_strip():
    found = dex_strip.of(TIMELINE, central=CENTRAL)
    assert all(one["kind"] in ("phase", "central") for one in found["steps"])
    assert not any("written" in one["step"] for one in found["steps"])
    done = dex_strip.of([dict(phase, state="done", share=1.0) for phase in TIMELINE],
                        central=dict(CENTRAL, held_laws={"healing of the law's own space": 70,
                                                         "healing of the law's own space, ten times longer": 70}))
    assert done["current"] is None and done["now"] == []


def test_the_phases_are_named_as_the_strip_names_its_steps_and_keep_their_stored_keys():
    assert dex_groups.PHASES == (("read", "import"), ("verify", "re-run"), ("class", "classify"), ("zone", "bounds"),
                                 ("push", "push"))
    assert dict(dex_groups.PHASES) == {dex_strip.PHASE_OF[name]: name for name in dex_strip.PHASE_OF}


def test_the_central_work_counts_the_laws_that_owe_nothing_for_each_requirement():
    laws = [{"law": "a"}, {"law": "b"}, {"law": "c"}]
    needs = [{"name": "heal"}, {"name": "hold"}]
    owed = [{"requirement": "heal", "law": "a"}, {"requirement": "heal", "law": "a"}]
    waits = [{"requirement": "hold", "law": "b"}, {"requirement": "hold", "law": "c"}]
    assert central_work.held_laws(laws, needs, owed, waits) == {"heal": 2, "hold": 1}
