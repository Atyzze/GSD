from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from graph_scale_dynamics.operations import surfaces as S
from tests.unit.test_a_law_s_page_says_which_surfaces_its_runs_ended_as import _Blobs

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "tests" / "ui" / "law_edges_check.js"
UI_DIR = ROOT / "graph_scale_dynamics" / "resources" / "ui"
SEEDED, GROWN, WEB = "a" * 64, "b" * 64, "c" * 64
RUNS = [(SEEDED, 64, "square", "torus")] * 5 + [(SEEDED, 64, "empty", "none")] + [(GROWN, 64, "empty", "torus"), (GROWN, 64, "empty", "bottle"), (GROWN, 64, "random", "apart"), (GROWN, 64, "random", "none"), (GROWN, 256, "empty", "none")] + [(WEB, 64, "empty", "none")] * 2

node = shutil.which("node")


def _repo(limits, runs=RUNS):
    rows, asked = [{"job_id": str(at), "law": law, "n": n, "start": start, "seed": at, "compact": end} for at, (law, n, start, end) in enumerate(runs)], []

    def execute(sql, given=()):
        asked.append(sql)
        return SimpleNamespace(fetchall=lambda: [{"spec_json": json.dumps({"limits": limits})}] if "FROM campaigns" in sql else rows)
    return SimpleNamespace(conn=SimpleNamespace(execute=execute), asked=asked)


def test_the_laws_that_close_out_of_nothing_come_first_and_those_that_never_close_are_counted():
    found = S.of_folder(_repo({"run_report": "gsd-run-report-1"}), _Blobs(), folder="three")
    assert [one["law"] for one in found["laws"]] == [GROWN, SEEDED] and (found["none"], found["left"], found["asked"]) == (1, 0, True)
    [small, large] = found["laws"][0]["sizes"]
    assert small["grown"] == {"empty": [2, 2], "random": [1, 2]} and large["grown"] == {"empty": [0, 1]}
    assert (small["closed"], small["ended"], large["closed"]) == (3, 4, 0) and found["laws"][1]["sizes"][0]["grown"] == {"empty": [0, 1]}


def test_a_folder_whose_study_asks_for_no_such_reading_is_not_searched():
    repo = _repo({})
    found = S.of_folder(repo, _Blobs(), folder="four")
    assert not found["asked"] and not found["laws"] and len(repo.asked) == 1
    assert not S.of_folder(_repo({"run_report": "gsd-run-report-1"}), None)["laws"]


def test_a_large_folder_is_read_a_part_at_a_time():
    ticks = iter(range(1000))
    repo, blobs = _repo({"run_report": "gsd-run-report-1"}), _Blobs()
    first = S.of_folder(repo, blobs, folder="five", clock=lambda: next(ticks) * 0.6)
    assert first["left"] == len(RUNS) - 2
    assert S.of_folder(repo, blobs, folder="five")["left"] == 0 and len(blobs.read) == len(RUNS)


@pytest.mark.skipif(node is None, reason="node is not installed")
def test_the_box_says_from_where_they_closed_and_as_what(tmp_path):
    asks = {"run_report": "gsd-run-report-1"}

    def given(name, *of):
        return json.loads(json.dumps(S.of_folder(_repo(*of), _Blobs(), folder=name)))
    where = {"from": "/api/focus/surfaces", "box": "dexSheetsBox", "inside": "dexSheets"}
    many = [(f"{at:064x}", 64, "empty", "torus") for at in range(45)]
    answers = {"some": {**where, "given": given("six", asks), "says": ["from empty from random all starts", "64 2 of 2 1 of 2 3 of 4 1 Klein bottle 1 torus 1 as 2 closed sheets apart", "256 0 of 1", "64 0 of 1 \u2014 5 of 6 5 tori",
                                                                        "of 1 other law no run closed."]},
               "many": {**where, "given": given("seven", asks, many), "says": ["and 5 more, not listed."]},
               "none": {**where, "given": given("eight", asks, []), "says": ["no ended run has closed up yet"]},
               "not_asked": {**where, "given": given("nine", {}), "says": [], "hidden": True}}
    (tmp_path / "answers.json").write_text(json.dumps(answers))
    result = subprocess.run([node, str(CHECK), str(UI_DIR), str(tmp_path / "answers.json"), str(tmp_path / "box")], capture_output=True, text=True, timeout=180)
    if result.stdout.startswith("SKIP"):
        pytest.skip(result.stdout.strip())
    assert result.returncode == 0 and result.stdout.strip().endswith("OK"), result.stdout[-4000:] + result.stderr[-2000:]
