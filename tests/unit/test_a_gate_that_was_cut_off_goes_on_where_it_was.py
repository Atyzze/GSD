import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from tools import lane_parts as P
from tools import test_suite

ROOT = Path(__file__).resolve().parents[2]


def _files(tmp_path, names):
    for name in names:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("def test_it():\n    pass\n")
    return names


def _pytest(fails=(), stops=()):
    ran = []

    def call(command, cwd, env):
        files = [word for word in command if word.endswith(".py")]
        ran.append(files)
        if set(files) & set(stops):
            return 2
        junit = Path(next(word for word in command if word.startswith("--junitxml=")).split("=", 1)[1])
        bad = [name for name in files if name in fails]
        junit.write_text(f'<testsuites><testsuite tests="{len(files)}" failures="{len(bad)}" errors="0" skipped="0">'
                         + "".join(f'<testcase classname="{name}" name="t" time="1.5"/>' for name in files) + "</testsuite></testsuites>")
        return 1 if bad else 0

    return call, ran


def test_a_part_that_passed_is_not_run_again_and_one_that_failed_is(tmp_path):
    names = _files(tmp_path, ["a.py", "b.py", "c.py"])
    durations = dict.fromkeys(names, 100.0)
    assert P.parts(names, durations, root=tmp_path) == [["a.py"], ["b.py"], ["c.py"]]
    assert P.parts(names, durations, most=200.0, root=tmp_path) == [["a.py", "b.py"], ["c.py"]]
    folder = tmp_path / "kept"
    folder.mkdir()
    call, ran = _pytest(fails=["b.py"])
    assert P.run(folder, tmp_path / "first.xml", names, durations, ["pytest"], call=call) == 1 and ran == [["a.py"], ["b.py"], ["c.py"]]
    counts = test_suite._junit_counts(tmp_path / "first.xml")
    assert (counts["tests"], counts["failures"]) == (3, 1), "a lane that failed says all of its tests"
    call, ran = _pytest()
    assert P.run(folder, tmp_path / "again.xml", names, durations, ["pytest"], call=call) == 0 and ran == [["b.py"]]
    assert test_suite._junit_counts(tmp_path / "again.xml")["tests"] == 3


def test_a_part_cut_off_in_the_middle_was_not_run(tmp_path):
    names = _files(tmp_path, ["a.py", "b.py"])
    folder = tmp_path / "kept"
    folder.mkdir()
    call, _ran = _pytest(stops=["b.py"])
    assert P.run(folder, tmp_path / "cut.xml", names, dict.fromkeys(names, 100.0), ["pytest"], call=call) == 2 and not (tmp_path / "cut.xml").exists()
    (folder / f"{P.name_of(['b.py'])}.xml").write_text("<testsuites/>")
    assert list(P.passed(folder).values()) == [["a.py"]], "a report without its mark is one that was cut off"


def test_what_passed_stays_passed_however_the_lanes_are_cut_the_next_time(tmp_path):
    names = _files(tmp_path, ["a.py", "b.py", "c.py", "d.py"])
    folder = tmp_path / "kept"
    folder.mkdir()
    call, ran = _pytest(fails=["d.py"])
    assert P.run(folder, tmp_path / "first.xml", names, dict.fromkeys(names, 60.0), ["pytest"], call=call) == 1 and ran == [["a.py", "b.py", "c.py"], ["d.py"]]
    call, ran = _pytest()
    lanes = [P.run(folder, tmp_path / f"{i}.xml", files, dict.fromkeys(names, 100.0), ["pytest"], call=call) for i, files in enumerate((["d.py", "b.py"], ["c.py", "a.py"]))]
    assert lanes == [0, 0] and ran == [["d.py"]], "the three that passed are not run again though their times and their lanes are others"
    assert sum(test_suite._junit_counts(tmp_path / f"{i}.xml")["tests"] for i in range(2)) == 4, "each test is counted once"


def test_what_passed_is_kept_for_one_tree_only(tmp_path):
    one = P.folder_of({"a": "1"}, tmp_path)
    assert P.folder_of({"a": "1"}, tmp_path) == one and one.is_dir()
    other = P.folder_of({"a": "2"}, tmp_path)
    assert other != one and not one.exists()


def test_a_lane_is_the_same_files_in_parts_and_its_report_is_one(tmp_path):
    lane = tmp_path / "lane.json"
    command = test_suite.in_parts(lane, tmp_path / "lane.xml", ["tests/scientific", "tests/unit/test_size_ratchet.py"], ["pytest", "-q"])
    held = json.loads(lane.read_text())
    assert command[1].endswith("tools/lane_parts.py") and command[2] == str(lane)
    files = P.every_file(held["targets"])
    assert files[-1] == "tests/unit/test_size_ratchet.py" and set(files[:-1]) == {str(path.relative_to(ROOT)) for path in (ROOT / "tests/scientific").glob("test_*.py")}
    assert [name for part in P.parts(files, held["durations"]) for name in part] == files
    whole = P.joined([_report(tmp_path, "x"), _report(tmp_path, "y")], tmp_path / "whole.xml")
    assert [case.get("name") for case in ET.parse(whole).getroot().iter("testcase")] == ["x", "y"]


def test_a_part_run_for_real_is_owned_by_its_lane_and_taken_the_second_time(tmp_path):
    from graph_scale_dynamics.operations.process_ownership import owned_env
    lane = tmp_path / "lane.json"
    folder = tmp_path / "kept"
    folder.mkdir()
    test_suite.in_parts(lane, tmp_path / "lane.xml", ["tests/unit/test_size_ratchet.py"], [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"])
    lane.write_text(json.dumps(dict(json.loads(lane.read_text()), folder=str(folder))))
    said = [subprocess.run([sys.executable, str(ROOT / "tools" / "lane_parts.py"), str(lane)], cwd=ROOT, env=owned_env(dict(os.environ)), capture_output=True, text=True, timeout=300)
            for _ in range(2)]
    assert [one.returncode for one in said] == [0, 0], said[0].stdout[-2000:] + said[0].stderr[-2000:]
    assert "0 of 1 files had passed" in said[0].stdout and "1 of 1 files had passed" in said[1].stdout and " passed" not in said[1].stdout.replace("had passed", "")


def _report(tmp_path, name):
    path = tmp_path / f"{name}.xml"
    path.write_text(f'<testsuite tests="1"><testcase classname="t" name="{name}"/></testsuite>')
    return path
