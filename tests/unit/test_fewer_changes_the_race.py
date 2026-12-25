from __future__ import annotations

import itertools
import json
import math
import random
from pathlib import Path

import numpy as np
import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import closed_sheets
from graph_scale_dynamics.research import quiet_moves as Q
from graph_scale_dynamics.research import race as R
from graph_scale_dynamics.research import sheet_moves as S
from graph_scale_dynamics.resources import committed

ROOT = Path(__file__).resolve().parents[2]
CRITERION, LATER = committed.read(committed.path(R.CRITERION)), committed.read(committed.path("race_2_criterion.json"))


def _torus(across, along, *, triangles):
    steps = [(1, 0), (0, 1), (1, -1)] if triangles else [(1, 0), (0, 1)]
    at = {place: number for number, place in enumerate(itertools.product(range(across), range(along)))}
    return sorted({tuple(sorted((at[x, y], at[(x + dx) % across, (y + dy) % along]))) for x, y in at for dx, dy in steps})


def _row(way, seed, seconds, *, ended=True, keeps=R.THE_SAME_ENDS, law="a283415b", changes=10, tries=1.0):
    return {"law": law, "way": way, "seed": seed, "seconds": seconds if ended else 300.0, "ended": ended, "keeps": keeps, "changes": changes, "tries": tries, "time_given": 300.0, "floor_told_by": "by hand",
            "sheet": ["a closed sheet of squares: a torus"] if ended else None}


def test_the_laws_of_the_race_are_the_two_it_names_and_their_sheets_have_the_lowest_energy():
    for name, sheet in (("a283415b", _torus(8, 8, triangles=False)), ("ad81c988", _torus(8, 8, triangles=True))):
        spec = R.law(name)
        assert dsl.fingerprint(spec).startswith(name)
        floor, told_by = R.floor_of(spec, 64)
        assert E.configuration_energy(spec, 64, sheet) == pytest.approx(floor) and closed_sheets.read(64, sheet)["flat"]
        assert told_by == "degree_screen" and floor == {"a283415b": -256.0, "ad81c988": -704.0}[name]
    with pytest.raises(ValueError, match="no lowest energy"):
        R.floor_of({**R.law("ad81c988"), "terms": R.law("ad81c988")["terms"][:-1]}, 64)


def test_the_energy_of_the_law_of_triangles_counts_what_is_wrong_with_its_sheet():
    draw, spec = random.Random(3), R.law("ad81c988")
    for _ in range(40):
        n = draw.choice([7, 10, 14])
        edges = [pair for pair in itertools.combinations(range(n), 2) if draw.random() < draw.choice([0.2, 0.5, 0.8])]
        near = [{b if a == u else a for a, b in edges if u in (a, b)} for u in range(n)]
        fours = sum(all(b in near[a] for a, b in itertools.combinations(four, 2)) for four in itertools.combinations(range(n), 4))
        assert E.configuration_energy(spec, n, edges) + 11 * n == pytest.approx(sum((len(one) - 6) ** 2 for one in near) + sum((len(near[a] & near[b]) - 2) ** 2 for a, b in edges) + 3 * fours)


def test_a_graph_followed_from_the_log_is_the_graph_the_run_ended_on():
    for name, seed in itertools.product(R.TERMS, range(3)):
        spec, edges, last = R.law(name), [], 0.0
        for _ in range(3):
            part = Q.run(spec, 24, edges, seed, moves_to=1e15, last=last, most=300, log=True)
            assert R.followed(edges, [move for _at, _change, move in part["log"]]) == sorted(tuple(sorted(pair)) for pair in part["edges"])
            edges, last = part["edges"], part["last"]
    with pytest.raises(ArithmeticError):
        R.followed([(0, 1), (2, 3), (0, 2)], [(2, 0, 1, 2, 3)])
    with pytest.raises(ArithmeticError):
        R.followed([(0, 1)], [(0, 0, 1, 0, 0)])


@pytest.mark.parametrize("name", sorted(R.TERMS))
def test_the_quiet_way_stops_at_the_first_graph_of_the_energy_asked_for(name):
    spec, n = R.law(name), 20
    empty = E.configuration_energy(spec, n, [])
    log = Q.run(spec, n, [], 5, moves_to=1e15, most=900, log=True)["log"]
    along = empty + np.cumsum([change for _at, change, _move in log])
    floor = float(along[600:].min())
    first = int(np.flatnonzero(np.abs(along - floor) < 1e-6)[0])
    steps = [R._logged, R.functools.partial(R._logged_by, Q), *([R.functools.partial(R._logged, sheets=True)] if S.covers(spec, n) else [])]
    for step in steps:
        told = R.quietly(spec, n, 5, floor=floor, seconds=60, step=step)
        assert told["changes"] == first + 1 and told["tries"] == log[first][0]
        assert E.configuration_energy(spec, n, told["edges"]) == pytest.approx(floor) and told["edges"] == R.followed([], [move for _at, _change, move in log[:first + 1]])


def test_the_race_reads_the_end_itself(monkeypatch):
    sheet, broken = _torus(8, 8, triangles=True), _torus(8, 8, triangles=True)[1:]
    here = {"edges": sheet}
    monkeypatch.setattr(R, "way_of", lambda asked: (asked, R.THE_SAME_ENDS, lambda *_a, **_k: {"edges": here["edges"], "changes": 1, "tries": 1.0, "says": "ended"}))
    row = R.enter("any", "ad81c988", 64, 1, 60)
    assert row["ended"] and row["above_the_floor"] == 0 and row["sheet"] == ["a closed sheet of triangles: a torus"]
    here["edges"] = broken
    row = R.enter("any", "ad81c988", 64, 1, 60)
    assert not row["ended"] and row["above_the_floor"] == 6 and row["sheet"] is None
    here["edges"] = sheet
    clock = iter([0.0, 61.0])
    monkeypatch.setattr(R.time, "process_time", lambda: next(clock))
    assert not R.enter("any", "ad81c988", 64, 1, 60)["ended"], "past its time is longer than its time"


def test_a_seed_that_did_not_end_is_longer_than_its_time_and_never_equal_to_it():
    values, ended = [1.0, 2.0, 3.0, 300.0, 300.0], [True, True, True, False, False]
    assert R.quantile(values, ended, 0.5, 0.9)["at"] == {"value": 3.0, "longer": False}
    assert R.quantile(values, ended, 0.9, 0.9)["at"] == {"value": 300.0, "longer": True}
    assert R.quantile([9.0, 40.0, 70.0], [True, False, False], 0.5, 0.9)["at"] == {"value": None, "longer": True}, "how many changes a seed made that did not end says nothing of how many it needs"
    assert R.quantile([300.0] * 3 + [5.0, 6.0], [False] * 3 + [True] * 2, 0.5, 0.9)["at"]["longer"]
    both = R.sooner([300.0] * 10, [False] * 10, [300.0] * 10, [False] * 10)
    assert both["share"] == 0.5 and both["p_sooner"] == both["p_later"] == 1.0, "two that did not end say nothing of each other"
    mixed = R.sooner([299.0] * 10, [True] * 10, [300.0] * 10, [False] * 10)
    assert mixed["share"] == 1.0 and mixed["p_sooner"] < 0.001 and mixed["p_later"] == 1.0
    assert R.sooner([5.0, 7.0], [True, True], [6.0, 6.0], [True, True], shuffled=50)["share"] == 0.5
    assert R._scores([300.0, 300.0, 4.0], [True, False, True]).tolist() == [0, -2, 2], "a seed that ended at the last moment is sooner than one that did not end"


def test_the_errors_hold_as_often_as_they_say():
    draw = np.random.default_rng(5)
    held, draws, given = {0.5: 0, 0.9: 0}, 3000, 400.0
    for _ in range(draws):
        values = draw.exponential(100.0, size=30)
        for share in held:
            found = R.quantile(np.minimum(values, given), values <= given, share, 0.9)
            exact, low, high = -100 * math.log(1 - share), found["from"], found["to"]
            held[share] += low["value"] <= exact and (high is None or high["longer"] or high["value"] >= exact)
    for share in held:
        low, high = (R.stats.binom.ppf(at, 30, share) for at in (0.05, 0.95))
        on_paper = R.stats.binom.cdf(high, 30, share) - R.stats.binom.cdf(low - 1, 30, share)
        assert on_paper >= 0.9 and abs(held[share] / draws - on_paper) < 4 * math.sqrt(on_paper * (1 - on_paper) / draws)
    found = R.times_as_fast([10.0] * 20 + [300.0] * 10, [True] * 20 + [False] * 10, [300.0] * 30, [False] * 30, 0.5, 0.9)
    assert found["at_least"] == 30 and found["at_most"] is None and found["from"] >= 0 and found["to"] is None
    found = R.times_as_fast([300.0] * 30, [False] * 30, [10.0] * 30, [True] * 30, 0.5, 0.9)
    assert found["at_least"] == 0 and found["at_most"] == pytest.approx(1 / 30)


def test_a_verdict_needs_both_the_seeds_and_the_size():
    draw = random.Random(2)
    quiet = [_row(R.QUIET, seed, 20 * draw.lognormvariate(0, 0.5), keeps=R.THE_SAME_WAY) for seed in range(30)]
    told = {}
    for name, times in (("much", 4.0), ("a_little", 1.1), ("same", 1.0), ("behind", 0.2)):
        rows = [_row(name, seed, 20 * draw.lognormvariate(0, 0.5) / times) for seed in range(30)]
        judged = R.judge([*quiet, *rows], CRITERION)
        told[name] = next(cell["verdict"] for cell in judged["cells"] if cell["way"] == name)
        assert judged["worth_something"] == {name: name == "much"}
        assert name in R.render(judged, CRITERION)
    assert told == {"much": R.FASTER, "a_little": R.NEITHER, "same": R.NEITHER, "behind": R.SLOWER}
    steady = [_row(R.QUIET, seed, 20 + seed / 1000, keeps=R.THE_SAME_WAY) for seed in range(30)]
    little = R.judge([*steady, *[_row("little", seed, 19 + seed / 1000) for seed in range(30)]], CRITERION)
    assert little["cells"][1]["compared"]["share"] == 1.0 and little["cells"][1]["verdict"] == R.NEITHER, "always sooner by a twentieth is not faster"


def test_ways_of_one_law_that_do_not_end_are_told_apart_by_the_tries_they_passed():
    quiet = [_row(R.QUIET, seed, 0, ended=False, keeps=R.THE_SAME_WAY, tries=100.0 + seed) for seed in range(30)]
    same = R.judge([*quiet, *[_row("same", seed, 0, ended=False, keeps=R.THE_SAME_WAY, tries=3 * (100.0 + seed)) for seed in range(30)]], CRITERION)["cells"][1]
    assert same["verdict"] == R.FASTER and same["times_as_fast"]["middle"]["at_least"] == pytest.approx(3) and same["measured_by"].startswith("tries")
    other = R.judge([*quiet, *[_row("other", seed, 0, ended=False, tries=3 * (100.0 + seed)) for seed in range(30)]], CRITERION)["cells"][1]
    assert other["verdict"] == R.NEITHER, "the tries of another kind of move are no measure"


def test_the_way_the_others_are_set_beside_is_named_by_the_rule():
    rows = [_row(way, seed, seconds + seed / 100, keeps=R.THE_SAME_WAY) for way, seconds in ((R.QUIET, 20.0), ("sheet", 1.0), ("other", 5.0)) for seed in range(30)]
    first, later = ({cell["way"]: cell.get("verdict") for cell in R.judge(rows, criterion)["cells"]} for criterion in (CRITERION, LATER))
    assert first == {R.QUIET: None, "sheet": R.FASTER, "other": R.FASTER} and later == {R.QUIET: R.SLOWER, "sheet": None, "other": R.SLOWER}
    assert "sooner than sheet" in R.render(R.judge(rows, LATER), LATER)


def test_ways_not_run_on_the_same_seeds_are_not_set_side_by_side():
    with pytest.raises(ValueError, match="same seeds"):
        R.judge([_row(R.QUIET, 1, 2.0), _row(R.QUIET, 2, 2.0), _row("other", 1, 2.0), _row("other", 3, 2.0)], CRITERION)


def test_the_ways_take_turns_and_what_is_run_is_not_run_again(tmp_path, monkeypatch):
    criterion = {**CRITERION, "seeds": {"first": 7, "count": 3}}
    ways = ["quiet", "one=some.module", "two=other.module:way"]
    first = R.jobs(criterion, ["a283415b"], ways, [])
    assert [left[0] for _law, _seed, left in first] == ways and all(sorted(left) == sorted(ways) for _law, _seed, left in first)
    assert R.jobs(criterion, ["a283415b"], ways, [{"law": "a283415b", "seed": 7, "way": way} for way in ("quiet", "one")])[0][2] == ["two=other.module:way"]
    own = {**criterion, "entered": {"a283415b": ["quiet", "turned"], "ad81c988": ["quiet"]}}
    assert [(law, sorted(left)) for law, _seed, left in R.jobs(own, ["a283415b", "ad81c988"], ["quiet", "turned", "one=some.module"], [])[:2]] == [("a283415b", ["one=some.module", "quiet", "turned"]), ("ad81c988", ["one=some.module", "quiet"])]
    ran = []

    def entered(command, **_how):
        asked = dict(zip(command[4::2], command[5::2], strict=True))
        ran.append((asked["--core"], asked["--seed"], asked["--way"]))
        return R.subprocess.CompletedProcess(command, 0, "noise\n" + json.dumps({**_row(asked["--way"].partition("=")[0], int(asked["--seed"]), 1.5), "above_the_floor": 0.0}), "")
    monkeypatch.setattr(R.subprocess, "run", entered)
    rows = R.run(criterion, rows=tmp_path / "rows.jsonl", laws=["a283415b"], ways=ways, cores=[0, 1], say=lambda _line: None)
    assert len(rows) == 9 and len({(seed, way) for _core, seed, way in ran}) == 9 and all(len({core for core, seed, _way in ran if seed == str(at)}) == 1 for at in (7, 8, 9)), "one seed's ways run on one core"
    assert R.run(criterion, rows=tmp_path / "rows.jsonl", laws=["a283415b"], ways=ways, cores=[0], say=lambda _line: None) == rows and len(ran) == 9
    monkeypatch.setattr(R.subprocess, "run", lambda command, **_how: R.subprocess.CompletedProcess(command, 1, "", "it broke"))
    with pytest.raises(RuntimeError, match="it broke"):
        R.run(criterion, rows=tmp_path / "others.jsonl", laws=["a283415b"], ways=ways, cores=[0], say=lambda _line: None)


@pytest.mark.parametrize("name", sorted(R.WAYS))
def test_every_way_of_the_race_can_be_entered(name):
    if "sheet" in name and S.lacking():
        pytest.skip("this processor cannot run the sheet engine")
    assert name in {way for ways in LATER["entered"].values() for way in ways} and CRITERION["keeps"].get(name, R.THE_SAME_WAY).startswith(R.WAYS[name][0])
    row = R.enter(name, "a283415b", 64, 11, 0.3)
    assert row["way"] == name and row["keeps"] == R.WAYS[name][0] and row["changes"] > 0 and row["tries"] > 0 and (row["ended"] or row["seconds"] >= 0.3)


def test_a_way_is_entered_by_its_name_or_by_where_it_is():
    assert R.way_of("quiet")[:2] == ("quiet", R.THE_SAME_WAY)
    name, keeps, run = R.way_of("sheet=graph_scale_dynamics.research.quiet_moves")
    spec, n = R.law("a283415b"), 16
    floor = float(E.configuration_energy(spec, n, _torus(4, 4, triangles=False)))
    assert name == "sheet" and keeps == R.THE_SAME_WAY
    assert run(spec, n, 1, floor=floor - 1000, seconds=0.2)["changes"] > 0 and run(spec, n, 1, floor=floor, seconds=0)["changes"] == 0
    row = R.enter("quiet", "a283415b", 64, 1, 0.3)
    assert row["way"] == "quiet" and not row["ended"] and row["seconds"] >= 0.3 and row["changes"] > 0 and row["processor"]


@pytest.mark.parametrize(("race", "rows"), [("race_1", ["race_1_rows.json"]), ("race_2", ["race_1_rows.json", "race_2_rows.json"])])
def test_the_races_read_again_from_their_rows_say_what_was_filed(race, rows, tmp_path):
    names = [str(committed.path(name)) for name in rows]
    asked = ["table", "--criterion", str(committed.path(f"{race}_criterion.json")), *(part for name in names for part in ("--rows", name)), "--judged", str(tmp_path / "judged.json"), "--page", str(tmp_path / "page.md")]
    assert R.main(asked) == 0
    assert json.loads((tmp_path / "judged.json").read_text(encoding="utf-8")) == committed.read(committed.path(f"{race}_judged.json"))
    assert (tmp_path / "page.md").read_text(encoding="utf-8") == (ROOT / "docs" / "readings" / f"{race}_judged.md").read_text(encoding="utf-8")


def test_the_sheet_engine_made_the_quiet_engine_s_runs_in_the_race():
    quiet, sheet = ({(row["law"], row["seed"]): row for name in ("race_1_rows.json", "race_2_rows.json") for row in R.kept(committed.path(name)) if row["way"] == way} for way in (R.QUIET, "sheet"))
    ended = [key for key, row in quiet.items() if row["ended"]]
    assert len(ended) == 42 and all((sheet[key]["changes"], sheet[key]["tries"], sheet[key]["sheet"]) == (quiet[key]["changes"], quiet[key]["tries"], quiet[key]["sheet"]) for key in ended)
