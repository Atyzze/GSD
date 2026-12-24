from __future__ import annotations

from datetime import datetime, timedelta, timezone

from graph_scale_dynamics.operations import behaviour_list, bottom_up, eta
from graph_scale_dynamics.scheduling import work_groups

NOW = datetime(2026, 12, 16, 20, 0, tzinfo=timezone.utc)
SIZES = [64, 256, 1024]


def _turn(before, laws, now=NOW, **held):
    return bottom_up.turn(before, SIZES, laws, now=now, **{"reached": {}, "compared": {}, "live": {}, **held})


def test_no_law_starts_a_size_before_every_law_has_run_the_one_below_and_been_compared():
    laws = ["a", "b", "c"]
    assert _turn(None, laws, live={"a": 256, "b": 64, "c": 0})["n"] == 64, "c has not begun and b still runs"
    done = {"a": 64, "b": 64, "c": 64}
    waits = _turn(None, laws, reached=done, compared={"a": 64, "b": 64}, live={"a": 256, "b": 256, "c": 256})
    assert (waits["n"], waits["held"], waits["by"]) == (64, 1, bottom_up.COMPARING), "the last one is not compared yet"
    assert _turn(waits, laws, reached=done, compared=done, live={"a": 256, "b": 256, "c": 256})["n"] == 256
    deep = {"a": 1024, "b": 256, "c": 256}
    assert _turn(None, laws, reached=deep, compared={"a": 1024, "b": 256, "c": 64}, live={"b": 1024, "c": 1024})["n"] == 256
    assert _turn(None, laws, reached=deep, compared=deep, live={"b": 1024, "c": 1024}) == {
        "n": 1024, "held": 2, "by": bottom_up.RUNS, "waits_utc": None}
    assert _turn(None, [])["n"] == 1024 and _turn(None, laws, reached=dict.fromkeys(laws, 1024), compared=dict.fromkeys(laws, 1024))["by"] is None


def test_a_law_that_never_goes_on_or_is_never_compared_holds_the_others_for_a_while_and_not_for_good():
    stuck = {"reached": {"a": 64, "b": 256}, "compared": {"a": 64, "b": 256}, "live": {"b": 1024}}
    first = _turn(None, ["a", "b"], **stuck)
    assert (first["n"], first["by"]) == (256, bottom_up.BETWEEN) and first["waits_utc"] == "2026-12-16T20:00:00Z"
    again = _turn(first, ["a", "b"], now=NOW + timedelta(seconds=60), **stuck)
    assert again["n"] == 256 and again["waits_utc"] == first["waits_utc"]
    assert _turn(again, ["a", "b"], now=NOW + timedelta(seconds=bottom_up.IDLE_SECONDS), **stuck)["n"] == 1024
    unread = {"reached": {"a": 64}, "compared": {}, "live": {"a": 256}}
    held = _turn(None, ["a"], **unread)
    assert held["by"] == bottom_up.COMPARING
    assert _turn(held, ["a"], now=NOW + timedelta(seconds=bottom_up.COMPARE_SECONDS), **unread)["n"] == 256


def test_workers_take_the_dex_up_to_the_open_size_then_the_listed_laws_then_the_dex_above_it():
    from graph_scale_dynamics.services.worker.main import offers
    rows = [{"campaign_id": "4", "design_kind": "seed", "work_group": "A", "focus_part": None, "workers_target": None, "leased": 0, "queued": 9, "behind": 0},
            {"campaign_id": "2", "design_kind": "focus", "work_group": "N", "focus_part": "N", "workers_target": None, "leased": 0, "queued": 0, "behind": 0},
            {"campaign_id": "1", "design_kind": "listed", "work_group": "A", "focus_part": None, "workers_target": None, "leased": 0, "queued": 5, "behind": 0}]
    found = offers(rows, {}, 256)
    assert found[0][0] == ("4",) and found[0][2] == {"order": work_groups.BY_LAW, "max_n": 256}
    assert found[1][0] == ("1",), "the listed laws come before the dex above the open size"
    assert found[2] == (("4",), None, {"order": work_groups.SMALLEST_FIRST, "min_n": 257}), (
        "a slot with nothing else to take runs the dex's smallest size above the open one: the open size leads, it never "
        "bars (195's bundle of 2026-12-20 20:49: 1,014 seeds at 65,536 waited 431 s on one law's two seeds at 16,384)")
    drawn = [*rows, {"campaign_id": "0", "design_kind": "blind", "work_group": "A", "focus_part": None, "workers_target": None, "leased": 0, "queued": 7, "behind": 3}]
    assert [campaigns for campaigns, _under, _bounds in offers(drawn, {}, 256)][:4] == [("4",), ("1",), ("4",), ("0",)], (
        "the blind draw runs whenever nothing else waits: the dex's next size goes before it (198: 5,544 runs at N=256 stood behind it for two and a half hours)")
    assert all(bounds.get("order") != work_groups.SMALLEST_FIRST for _c, _u, bounds in offers(rows, {}, None)), (
        "with no size open there is no bound to lead")


def test_every_law_of_the_dex_is_opened_at_once_and_no_other_campaign_s():
    class Repo:
        def __init__(self, text):
            self.text = text

        def get_flag(self, _name, default=""):
            return self.text or default
    on = Repo('{"contract":"gsd-bottom-up-1","campaign":"4","n":64}')
    assert bottom_up.admits(on, "4", 48, 48) == 48 + bottom_up.ADMIT_AT_ONCE
    assert bottom_up.admits(on, "1", 48, 48) == 48 and bottom_up.admits(Repo(""), "4", 48, 10) == 48
    assert bottom_up.kept(Repo("{]")) == {} and bottom_up.kept(Repo('{"contract":"else","n":64}')) == {}


def test_a_size_well_past_its_expected_time_is_said():
    began = (NOW - timedelta(minutes=20)).strftime(eta.UTC)
    assert bottom_up.late(began, 600.0, 480.0, NOW) == {"takes_seconds": 1680.0, "expected_seconds": 600.0, "times": 2.8}
    assert bottom_up.late(began, 1500.0, 480.0, NOW) is None and bottom_up.late(None, 600.0, 480.0, NOW) is None
    assert bottom_up.late((NOW - timedelta(seconds=40)).strftime(eta.UTC), 10.0, 5.0, NOW) is None, "under a minute off is no news"
    assert bottom_up.expected(64, {64: 320}, {64: 1.0}, ["a", "b"], {"a": {"64": 4.0}}, 16) == 20.0
    assert bottom_up.expected(64, {64: 32}, {64: 1.0}, ["a", "b"], {"a": {"64": 45.0}}, 16) == 45.0, "no size is over before its slowest seed"


def test_the_strip_has_one_step_for_the_listed_laws_with_the_share_of_their_work():
    found = {"parts": [{"part": "the list", "laws": 350, "read_to": {"64": 40, "65536": 2}, "ended": 5}, {"part": "the dex", "laws": 710}]}
    steps = behaviour_list.strip(found, [{"key": "read", "state": "done", "done": 710, "of": 710, "share": 1}], 0.04)["steps"]
    assert [step["step"] for step in steps] == ["re-run", "the listed laws"], "one bar a step, none a size, and no bar for the import, which ends in seconds"
    assert (steps[-1]["done"], steps[-1]["of"], steps[-1]["share"], steps[-1]["state"]) == (7, 350, 0.04, "under way")
    assert behaviour_list.strip(None, None)["steps"] == []
    assert eta.through(["a", "b", "c"], [64, 256], 3, {("a", 64): {"done": 3}, ("b", 64): {"done": 2}}, {"c"}) == {"64": 2, "256": 1}
