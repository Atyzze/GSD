from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.operations import focus


class _Flags:
    def __init__(self):
        self.flags: dict[str, str] = {}

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value


class _Rows(_Flags):
    def __init__(self):
        super().__init__()
        self.rows: dict[str, str] = {}
        self.writes: list[str] = []

    def study_state(self, flag, keys):
        return self.flags.get(flag, ""), {key: body for key, body in self.rows.items() if key in keys}

    def save_study_state(self, flag, value, rows, owned):
        for key, body in rows.items():
            if self.rows.get(key) != body:
                self.rows[key] = body
                self.writes.append(key)
        for key in set(self.rows) & set(owned) - set(rows):
            del self.rows[key]
        self.flags[flag] = value


def _state() -> dict:
    return {"contract": focus.CONTRACT, "study": "950", "lean": 0.5, "queue": [{"law": "a" * 64}],
            "zones": [{"region": "Z1", "centre": "a" * 64}], "done": [], "dex_groups": {"laws": 1}}


def test_a_repo_without_rows_keeps_the_whole_state_in_its_flag():
    repo = _Flags()
    focus.save(repo, _state())
    assert json.loads(repo.flags[focus.FLAG]) == _state() and focus.load(repo) == _state()


def test_the_readings_are_rows_and_a_row_is_written_only_when_it_changes():
    repo = _Rows()
    focus.save(repo, _state())
    assert set(repo.rows) == {"zones", "done", "dex_groups"} and focus.load(repo) == _state()
    assert set(json.loads(repo.flags[focus.FLAG])) == {"contract", "study", "lean", "queue", focus.IN_ROWS}
    repo.writes.clear()
    again = _state()
    again["done"] = [{"law": "a" * 64}]
    focus.save(repo, again)
    assert repo.writes == ["done"]
    del again["dex_groups"]
    focus.save(repo, again)
    assert "dex_groups" not in repo.rows and focus.load(repo) == again
    repo.rows["held by another writer"] = "{}"
    focus.save(repo, again)
    assert "held by another writer" in repo.rows, "a row the state does not own is never removed by it"


def test_a_state_whose_rows_are_missing_is_said_not_read_as_empty():
    repo = _Rows()
    focus.save(repo, _state())
    del repo.rows["done"]
    with pytest.raises(RuntimeError, match="done"):
        focus.load(repo)


def test_every_row_key_is_a_reading_or_a_record_and_the_steering_stays():
    steering = {"queue", "push_now", "zone_now", "contenders", "plan", "zone_chosen", "current", "lean", "ticks", "waits"}
    assert not steering & set(focus.ROWS)
    assert {"dex_groups", "regions", "zones", "register", "names", "universality"} <= set(focus.ROWS)
