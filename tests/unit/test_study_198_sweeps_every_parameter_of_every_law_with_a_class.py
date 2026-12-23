from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import focus, hand_fed
from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def test_198_is_197_with_the_limits_swept_and_laws_of_its_own():
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import limit_sweeps
    from graph_scale_dynamics.scheduling import fleet_engine
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    was, now = SD.design_for(ROOT, "197"), SD.design_for(ROOT, "198")
    changed = {key for key in set(was) | set(now) if was.get(key) != now.get(key)}
    assert changed == {"study", "name", "question", "decided", "limits", "search_seeds", "focus_plan", "path", "sha256"}
    assert {key: value for key, value in now["limits"].items() if was["limits"].get(key) != value} == {limit_sweeps.KEY: 0.5, fleet_engine.KEY: "vector"}
    assert not set(now["search_seeds"]) & {seed for study in SD.designed_studies(ROOT) if study != "198" for seed in SD.design_for(ROOT, study).get("search_seeds") or []}
    for spec in (SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, 0), 0), SD.ladder_to(SD.campaign_spec(now, control.shipped_spec(), SD.dex_entry(now), 1), now, SD.verify_level(now))):
        assert validate_campaign(spec) == [] and spec["limits"][limit_sweeps.KEY] == 0.5 and spec["limits"][fleet_engine.KEY] == "vector"
    plan = focus.plan_for(ROOT, "198")
    assert focus.by_hand({"plan": plan}) and plan["search"]["hand_fed"] == ["lattice_lock_laws.json"]


def test_its_criterion_stands_on_its_design_and_names_its_reader():
    from graph_scale_dynamics.domain.science_identity import READER_FILES
    from tools import study_198_reading as T
    criterion = json.loads((READINGS / "study_198_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((ROOT / criterion["design"]).read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == set(T.BARS) and "tools/study_198_reading.py" in READER_FILES
    assert set(T.JUDGED_AT_LAWS) == set(criterion["bars"])


class Flags:
    def __init__(self):
        self.held = {}

    def get_flag(self, name, default=None):
        return self.held.get(name, default)

    def set_flag(self, name, value):
        self.held[name] = value


def test_the_laws_put_in_by_hand_are_put_in_once_by_the_program_itself(tmp_path):
    repo, state = Flags(), {"plan": {"search": {"hand_fed": ["lattice_lock_laws.json"]}}}
    assert hand_fed.given_by_the_design(repo, tmp_path, state) == ["lattice_lock_laws.json"]
    held = tmp_path / "lattice_lock_laws.json"
    assert held.read_bytes() == (hand_fed.KNOWN_ANSWERS.parent / held.name).read_bytes() and [path.name for path in tmp_path.iterdir()] == [held.name]
    held.unlink()
    assert hand_fed.given_by_the_design(repo, tmp_path, state) == [] and not held.exists(), "one taken out by hand stays out"
    assert hand_fed.given_by_the_design(Flags(), tmp_path, {"plan": {"search": {}}}) == [] and hand_fed.given_by_the_design(Flags(), tmp_path, None) == []
    held.write_text("[]")
    assert hand_fed.given_by_the_design(Flags(), tmp_path, state) == ["lattice_lock_laws.json"] and held.read_text() == "[]", "a file that is there is not written over"


def _side(at=None, to=None, **more):
    return dict({"same_to": 0.5, "other_at": at}, **({"to": to or {"fcc": "ends in pieces"}} if at is not None else {}), **more)


def _swept(law, status="done", **more):
    from graph_scale_dynamics.research import limit_sweep as LS
    reading = {"weights": [{"term": "w", "value": 1.0, "down": _side(0.4, again={"fcc": "ends in pieces"}, proved={"fcc": True}), "up": _side()}], LS.TEMPERATURE: {"value": 0.0, "up": _side()},
               LS.LOCALITY: {"value": 0.5, "down": _side(), "up": _side(0.75)}, LS.SWAP: {"value": 0.3, "down": _side(), "up": _side(0.97)}}
    return dict({"law": law, "status": status, "carried": False, "wall_seconds": 360.0, "error": None, "reading": reading if status == "done" else None}, **more)


def test_a_law_that_is_owed_leaves_the_first_bar_open_and_one_that_failed_ends_it():
    from tools import study_198_reading as T
    assert T.w1([_swept("a"), _swept("b", carried=True)], {"a", "b", "c"}, {"c"})["holds"] is True
    owed = T.w1([_swept("a")], {"a", "b"}, set())
    assert owed["holds"] is None and owed["owed"] == ["b"] and "1 swept here in 0.1 core hours" in owed["read"]
    assert T.w1([_swept("a"), _swept("b", "failed", error="it broke")], {"a", "b"}, set())["failed"] == [["b", "it broke"]] and T.w1([], set(), set())["holds"] is None


def test_a_locked_start_that_moved_is_named_wherever_it_ran():
    from tools import study_198_reading as T
    row = _swept("a")
    assert T.w2([row])["holds"] is True and T.w2([])["holds"] is None
    row["reading"]["weights"][0]["down"]["proved"]["fcc"] = False
    assert T.w2([row]) == {"holds": False, "read": "1 locked starts run beside the edge that would end their lock, 1 moved", "moved": [["a", "w", "down", "fcc"]]}
    made = T.by_hand()
    assert len(made) == 13 and all(made.values())
    chains = [{"candidate_id": law, "chain": start, "n": 64, "seed": 21, "ran": True, "accepted_moves": 0} for law, starts in made.items() for start in starts]
    assert T.w3(chains, made)["holds"] is True and T.w3(chains[1:], made)["holds"] is None
    assert T.w3([dict(chains[0], accepted_moves=3), *chains[1:]], made)["holds"] is False


def test_the_13_laws_lock_what_they_are_said_to_on_paper():
    from graph_scale_dynamics.research import lattice_locks
    held = json.loads((hand_fed.KNOWN_ANSWERS.parent / "lattice_lock_laws.json").read_text(encoding="utf-8"))
    assert all(set(lattice_locks.locked(law["spec"])) == set(law["locks"]) for law in held["laws"])


def test_the_edges_and_the_moves_are_counted_against_their_bars():
    from graph_scale_dynamics.research import limit_sweep as LS
    from tools import study_198_reading as T
    edge = {"locked_first": True, "kind": LS.LOCK, "again": True, "law": "a", "term": "w", "side": "up", "chance": {LS.LOCK: 0.1, LS.NEITHER: 0.9}}
    edges = [edge] * 9 + [dict(edge, kind=LS.NEITHER, again=False)]
    assert T.w4(edges, {"share": 0.9})["holds"] is True and T.w4(edges[1:], {"share": 0.9})["holds"] is False and T.w4([], {"share": 0.9})["holds"] is None
    assert T.w5(edges, {"share": 0.7})["read"].startswith("9 of 10")
    cold, warm = {"dynamics": {"zero_temperature": True}}, {"dynamics": {"zero_temperature": False}}
    found = T.w6([_swept("a"), _swept("b")], {"a": cold, "b": warm}, {"share": 0.4, "at_most": 0.9})
    assert found["holds"] is True and "of 1 laws at zero temperature 1 have a limit in the moves: 1 in the locality, 0 in the share of swaps" in found["read"]
    said = T.reported(edges, [_swept("a")])
    assert said["edges"][LS.LOCK] == {"edges": 9, "by_chance": 1.0} and said["a_limit_in_every_parameter"] == 0


def test_a_law_with_a_start_not_read_has_no_class_and_owes_no_limits():
    from tools import study_198_reading as T
    rows = [{"law": "a", "class": "kept: bcc; dark: empty, random, square, triangular, cubic, fcc, 4D"},
            {"law": "b", "class": "refused: square; dark: empty, random, triangular, cubic, bcc, fcc, 4D"}, {"law": "c", "class": "dark: empty; unread: random"}, {"law": "d", "class": None}]
    assert T.with_a_class(rows) == {"a"}
