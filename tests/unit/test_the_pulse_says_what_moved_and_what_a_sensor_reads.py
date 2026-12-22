from __future__ import annotations

import json
import random
import time

import pytest

from graph_scale_dynamics.domain.cadence import PAGE_SECONDS
from graph_scale_dynamics.services.api import events, pulse

GIB = 1 << 30


def _host(**changed) -> dict:
    return {"cpu_percent": 41.2, "memory_used_bytes": 6 * GIB, "disk_read_bytes_per_second": None, "hostname": "not a sensor",
            "memory_bandwidth": {"bandwidth_gbps": 3.0, "utilization_percent": 9.0, "history_gbps": [3.0], "sampler": "not drawn"}} | changed


def test_a_reading_is_said_to_the_digit_a_page_draws_and_only_what_a_page_draws():
    said = pulse.shown(_host(cpu_percent=41.46))
    assert said["cpu_percent"] == 41.0 and said["disk_read_bytes_per_second"] is None and "hostname" not in said
    assert said["memory_bandwidth"] == {"bandwidth_gbps": 3.0, "utilization_percent": 9.0, "history_gbps": [3.0]}
    assert pulse.shown(_host(memory_used_bytes=6 * GIB + 1000)) == pulse.shown(_host()), "a kilobyte is no change on a page"
    assert pulse.shown(None) == {}


def test_a_beat_carries_what_changed_since_the_page_s_last_and_nothing_when_nothing_did():
    host, clock, moves, kept = [_host()], [1000.2], pulse.Moves(), []
    beat = pulse.Pulse(lambda: host[0], moves, keep=lambda: kept.append(1), clock=lambda: clock[0])
    moves.moved("overview", 1)
    first, second = beat.follow(), beat.follow()
    said = first.beat()
    assert said["at"] == 1_000_000 and said["host"] == pulse.shown(_host()) and "moved" not in said, "news from before the page opened is none"
    clock[0] = 1000.45
    assert first.beat() is None and len(kept) == 2
    host[0] = _host(cpu_percent=77.0)
    moves.moved("overview", 1)
    moves.moved("landscape", "study")
    assert first.beat() == {"at": 1_000_000, "host": {"cpu_percent": 77.0}, "moved": ["landscape:study", "overview:1"]}
    clock[0] = 1001.0
    assert first.beat() == {"at": 1_001_000}, "a second went by: the clock is said once a second"
    assert set(second.beat()["host"]) == set(pulse.shown(_host())), "each page is told from its own beginning"
    assert second.beat() is None


def test_a_page_asked_for_is_kept_new_for_three_ticks_and_then_let_go():
    clock = [0.0]
    asked = pulse.Asked(clock=lambda: clock[0])
    asked.ask(1)
    clock[0] = 6.0
    asked.ask("study")
    clock[0] = pulse.FOLLOWED_SECONDS
    assert asked.still() == ["1", "study"]
    clock[0] = pulse.FOLLOWED_SECONDS + 0.1
    assert asked.still() == ["study"], "nobody looks at it: it is not read again"


class _Page:
    def __init__(self):
        self.wfile, self.status, self.close_connection, self.said = self, None, False, []

    def send_response(self, code):
        self.status = code

    def send_header(self, _key, _value):
        pass

    def end_headers(self):
        pass

    def write(self, data):
        self.said.append((time.monotonic(), data))

    def flush(self):
        pass


class _Repo:
    raw = None

    def __init__(self):
        self.conn = self

    def listen_for_work(self):
        pass

    def close(self):
        pass


def test_the_stream_beats_four_times_a_second_whatever_the_fleet_says_between():
    read = iter(range(1, 90))
    page, rand = _Page(), random.Random(3)

    def notes(_raw, timeout):
        time.sleep(timeout)
        return [json.dumps({"table": "jobs", "op": "UPDATE", "status": "queued"})] if rand.random() < 0.5 else []

    beats = pulse.Pulse(lambda: _host(cpu_percent=float(next(read))), pulse.Moves())
    events.stream(page, _Repo, pulse=beats, rounds=12, notes=notes)
    pulses = [(at, data) for at, data in page.said if data.startswith(b"event: pulse")]
    assert page.status == 200 and len(pulses) == 12 and any(data.startswith(b"event: work") for _at, data in page.said)
    assert abs((pulses[-1][0] - pulses[0][0]) / 11 - PAGE_SECONDS) < 0.2 * PAGE_SECONDS
    assert json.loads(pulses[0][1].split(b"data: ")[1])["host"]["cpu_percent"] == 1.0
    assert json.loads(pulses[5][1].split(b"data: ")[1])["host"] == {"cpu_percent": 6.0}


def test_a_beat_that_came_late_is_not_made_up_for():
    clock = [0.0]
    beat = events.Beat(1.0, clock=lambda: clock[0])
    assert beat.left() == 1.0
    clock[0] = 1.25
    assert beat.left() == 0.75
    clock[0] = 9.5
    assert beat.left() == 0.0
    clock[0] = 9.6
    assert beat.left() == pytest.approx(0.9), "one beat at once and then the next a whole beat on, not seven"
