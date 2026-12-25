from __future__ import annotations

from types import SimpleNamespace

import pytest

from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.operations import surfaces as S
from graph_scale_dynamics.research import closed_sheets as C


def _torus(wide: int, long: int, first: int = 0) -> list[tuple[int, int]]:
    return [(first + x + wide * y, first + (x + 1) % wide + wide * y) for x in range(wide) for y in range(long)] + [(first + x + wide * y, first + x + wide * ((y + 1) % long)) for x in range(wide) for y in range(long)]


def _klein(wide: int, long: int) -> list[tuple[int, int]]:
    over = [(x + wide * (long - 1), (wide - x) % wide) for x in range(wide)]
    return [(x + wide * y, (x + 1) % wide + wide * y) for x in range(wide) for y in range(long)] + [(x + wide * y, x + wide * (y + 1)) for x in range(wide) for y in range(long - 1)] + over


ENDS = {"torus": (64, _torus(8, 8)), "bottle": (64, _klein(8, 8)), "apart": (100, _torus(5, 10) + _torus(5, 10, 50)), "none": (64, _torus(8, 8)[1:])}


class _Blobs:
    def __init__(self):
        self.read = []

    def get_json(self, name, verify=True):
        self.read.append(name)
        if name == "gone":
            raise KeyError(name)
        n, edges = ENDS[name]
        return {"rung_terminal": {"quiet": {"report": C.ending(n, edges)}}}


def _repo(names):
    rows = [{"job_id": f"{at}", "n": 64, "start": "empty" if at % 2 else "given", "seed": at, "compact": name} for at, name in enumerate(names)]
    asked = []
    return SimpleNamespace(conn=SimpleNamespace(execute=lambda sql, given: asked.append((sql, given)) or SimpleNamespace(fetchall=lambda: rows)), asked=asked)


def test_ended_runs_are_counted_by_the_surface_their_links_make():
    blobs = _Blobs()
    repo = _repo(["torus", "torus", "bottle", "apart", "none", "gone"])
    found = S.of_law(repo, blobs, "x" * 64, folder="one")
    [size] = found["sizes"]
    assert repo.asked[0][1] == ("x" * 64,) and (size["n"], size["ended"], size["closed"], found["left"]) == (64, 6, 4, 0)
    assert [(one["kind"], one["name"], one["runs"], one["betti"]) for one in size["kinds"]] == [
        (S.CLOSED, "torus", 2, [1, 2, 1]), (S.CLOSED, "Klein bottle", 1, [1, 1, 0]), (S.APART, "2 closed sheets apart", 1, None), (S.NONE, "no closed sheet", 1, None), (S.UNREAD, "not read", 1, None)]
    assert size["kinds"][0]["starts"] == {"given": 1, "empty": 1} and size["kinds"][0]["sizes"] == {"8 round, 8 long": 2}
    S.of_law(repo, blobs, "x" * 64, folder="one")
    assert len(blobs.read) == 6, "each run is read once"


def test_a_law_with_many_runs_is_read_a_part_at_a_time_and_says_how_many_are_left():
    ticks = iter(range(100))
    found = S.of_law(_repo(["torus"] * 5), _Blobs(), "y" * 64, folder="two", clock=lambda: next(ticks) * 0.6)
    assert found["left"] == 3 and found["sizes"][0]["ended"] == 2
    assert S.of_law(_repo([]), _Blobs(), "z" * 64, folder="two") is None and S.of_law(_repo(["torus"]), None, "z" * 64) is None


@pytest.mark.parametrize("study", ["202", "203", "204"])
def test_a_sheet_is_told_at_every_size_a_study_buys_that_asks_for_it(study):
    from graph_scale_dynamics import PROJECT_ROOT
    design = SD.design_for(PROJECT_ROOT, study)
    largest = max(int(n) for n in design["ladder"]["base"])
    assert design["limits"]["run_report"] and largest <= C.READ_TO
    side = 64
    found = C.ending(side * side, _torus(side, side))
    assert found["closed"] is True and found["words"] == "a closed sheet of squares: a torus, 64 steps round and 64 long"
