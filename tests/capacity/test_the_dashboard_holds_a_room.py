from __future__ import annotations

import pytest

from tools import load_dashboard as L


@pytest.fixture(scope="module")
def one() -> dict:
    return L.measure(viewers=1, tabs=20, hidden=10, seconds=60.0)


@pytest.fixture(scope="module")
def room() -> dict:
    return L.measure(viewers=50, tabs=3, seconds=120.0)


def test_fifty_viewers_of_three_tabs_hold_the_target(room, one):
    assert L.judge(room, alone=one) == [], room["routes"]


def test_twenty_tabs_of_one_browser_all_update(one):
    assert L.judge(one) == [], one["routes"]
    counted = one["seconds"] * 3 / 4
    for route in L.TARGET["routes"]:
        assert one["routes"][route]["answered"] >= 10 * counted / 4.0 * 0.8, (route, one["routes"][route])
    assert one["routes"]["work heard"]["asked"] > 0, "the hidden tabs' one stream hears the work"


def test_fifty_browsers_opening_at_once_are_every_one_answered(room):
    opening = room["opening"]
    assert opening["page"]["answered"] == opening["page"]["asked"] == 50 * 3 * 3
    assert opening["page"]["p99_s"] <= L.TARGET["opening_seconds"], opening["page"]
    assert all(said["answered"] == said["asked"] for said in opening.values()), opening


def test_the_dashboard_s_servers_use_at_most_one_core(room):
    assert room["servers"]["cpu_cores"] is not None and room["servers"]["cpu_cores"] <= L.TARGET["cores"], room["servers"]


def test_the_operator_s_press_is_answered_within_two_seconds_beside_the_room(room):
    pressed = room["routes"]["make-bundle"]
    assert pressed["asked"] >= 10 and pressed["answered"] == pressed["asked"], pressed
    assert pressed["max_s"] <= L.TARGET["press_seconds"], pressed


def test_the_database_work_does_not_grow_with_the_viewers(room, one):
    assert room["database"]["in_requests_per_minute"] == 0.0
    most = one["database"]["queries_per_minute"] * (1.0 + L.TARGET["database_share"])
    assert room["database"]["queries_per_minute"] <= most, (room["database"], one["database"])
