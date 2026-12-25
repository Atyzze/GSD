from __future__ import annotations

import json
from types import SimpleNamespace

from graph_scale_dynamics.operations import law_seen as L
from graph_scale_dynamics.operations import surfaces as S
from tests.unit.test_a_law_s_page_says_which_surfaces_its_runs_ended_as import _Blobs

GROWN, WEB, BEGUN = "b" * 64, "c" * 64, "d" * 64
RUNS = [(GROWN, 64, "square", "torus"), (GROWN, 64, "empty", "torus"), (GROWN, 64, "given", "bottle"), (GROWN, 256, "empty", "apart"), (WEB, 64, "empty", "none")]
RAN = [{"law": GROWN, "n": 64, "ended": 2, "from_the_grid": 1, "under_way": 0}, {"law": GROWN, "n": 256, "ended": 1, "from_the_grid": 0, "under_way": 2}, {"law": WEB, "n": 64, "ended": 1, "from_the_grid": 0, "under_way": 0},
       {"law": BEGUN, "n": 64, "ended": 0, "from_the_grid": 0, "under_way": 1}]


def _repo(limits):
    jobs, asked = [{"job_id": str(at), "law": law, "n": n, "start": start, "seed": at, "artifact": f"a{at}", "compact": end} for at, (law, n, start, end) in enumerate(RUNS)], []

    def execute(sql, given=()):
        asked.append(sql)
        found = [{"spec_json": json.dumps({"limits": limits})}] if "FROM campaigns" in sql else RAN if sql.startswith(L.RAN_SQL) else jobs
        return SimpleNamespace(fetchall=lambda: [row for row in found if not given or row["law"] == given[0]])
    return SimpleNamespace(conn=SimpleNamespace(execute=execute), asked=asked)


def test_a_folder_tells_of_every_law_that_ran_how_many_runs_ended_and_as_what():
    found = L.of_folder(_repo({"run_report": "gsd-run-report-1"}), _Blobs(), folder="seen-one")
    assert set(found["laws"]) == {GROWN, WEB, BEGUN} and found["left"] == 0
    assert found["laws"][GROWN]["ran"] == {"ended": {"64": 2, "256": 1}, "from_the_grid": 1, "under_way": 2} and found["laws"][BEGUN] == {"ran": {"ended": {}, "from_the_grid": 0, "under_way": 1}}
    [small, large] = found["laws"][GROWN]["surfaces"]["sizes"]
    assert small == {"n": 64, "kinds": [{"kind": S.CLOSED, "name": "torus", "starts": {"square": 1, "empty": 1}}, {"kind": S.CLOSED, "name": "Klein bottle", "starts": {"given": 1}}]}
    assert (large["n"], large["kinds"][0]["name"]) == (256, "2 closed sheets apart") and found["laws"][WEB]["surfaces"]["sizes"][0]["kinds"] == [{"kind": S.NONE, "name": "no closed sheet", "starts": {"empty": 1}}]


def test_a_folder_whose_study_looks_at_no_links_tells_the_runs_alone():
    blobs = _Blobs()
    found = L.of_folder(_repo({}), blobs, folder="seen-two")
    assert set(found["laws"]) == {GROWN, WEB, BEGUN} and not any("surfaces" in one for one in found["laws"].values()) and not blobs.read


def test_one_law_is_told_as_the_folder_tells_it_and_one_that_never_ran_says_so():
    repo = _repo({"run_report": "gsd-run-report-1"})
    folder, one = L.of_folder(repo, _Blobs(), folder="seen-three")["laws"][GROWN], L.of_law(repo, _Blobs(), GROWN, folder="seen-three")
    assert one["law"] == GROWN and one["ran"] == folder["ran"] and one["surfaces"]["sizes"] == folder["surfaces"]["sizes"] and one["surfaces"]["left"] == 0
    never = L.of_law(repo, _Blobs(), "e" * 64, folder="seen-three")
    assert never["ran"] == L.NEVER == {"ended": {}, "from_the_grid": 0, "under_way": 0} and never["surfaces"] is None
    never["ran"]["ended"]["64"] = 1
    assert L.of_law(repo, _Blobs(), "e" * 64, folder="seen-three")["ran"]["ended"] == {}, "one answer is not written into the next"
