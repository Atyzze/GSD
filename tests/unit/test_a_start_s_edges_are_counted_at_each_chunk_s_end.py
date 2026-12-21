from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
import pytest

from graph_scale_dynamics.observability import course as C
from tests.support.starts import EVERY as STARTS

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "graph_scale_dynamics" / "resources" / "configs"
SIDE = 32
N = SIDE * SIDE


def _torus(side: int = SIDE) -> list[tuple[int, int]]:
    return ([(r * side + c, r * side + (c + 1) % side) for r in range(side) for c in range(side)]
            + [(r * side + c, ((r + 1) % side) * side + c) for r in range(side) for c in range(side)])


def _counts(edges) -> dict:
    return C.start_counts(N, edges, C.keys_of(_torus(), N))


def test_a_lattice_no_move_touched_lost_nothing_and_gained_nothing():
    assert _counts(_torus()) == {"kept": 2 * N, "lost_nodes": 0, "lost_most": 0, "new_nodes": 0, "new_most": 0}
    assert _counts([(b, a) for a, b in reversed(_torus())])["kept"] == 2 * N, "an edge is the same edge either way round"


def test_a_lattice_with_k_edges_deleted_lost_k_and_gained_nothing():
    gone = [(0, 1), (2 * SIDE, 2 * SIDE + 1), (4 * SIDE, 4 * SIDE + 1), (6 * SIDE, 6 * SIDE + 1), (8 * SIDE, 8 * SIDE + 1)]
    found = _counts([edge for edge in _torus() if edge not in gone])
    assert found == {"kept": 2 * N - 5, "lost_nodes": 10, "lost_most": 1, "new_nodes": 0, "new_most": 0}
    at_one_node = [(0, 1), (0, SIDE), (0, SIDE - 1)]
    found = _counts([edge for edge in _torus() if tuple(sorted(edge)) not in at_one_node])
    assert (found["kept"], found["lost_nodes"], found["lost_most"]) == (2 * N - 3, 4, 3), "where the lost edges sit"


def test_a_lattice_with_k_edges_added_lost_nothing_and_gained_k():
    found = _counts(_torus() + [(0, 2 * SIDE + 2), (5, 7 * SIDE + 9), (11, 3 * SIDE + 20)])
    assert found == {"kept": 2 * N, "lost_nodes": 0, "lost_most": 0, "new_nodes": 6, "new_most": 1}


def test_a_lattice_after_k_double_swaps_lost_at_most_2k_and_gained_at_most_2k():
    edges, swaps = set(_torus()), 0
    for row in range(0, SIDE, 4):
        a, b, c, d = row * SIDE, row * SIDE + 1, (row + 2) * SIDE + 8, (row + 2) * SIDE + 9
        edges -= {(a, b), (c, d)}
        edges |= {(a, c), (b, d)}
        swaps += 1
    found = _counts(sorted(edges))
    assert found["kept"] == 2 * N - 2 * swaps and len(edges) == 2 * N
    assert (found["lost_nodes"], found["lost_most"], found["new_nodes"], found["new_most"]) == (4 * swaps, 1, 4 * swaps, 1)


def test_an_edge_deleted_and_added_again_leaves_the_start_whole():
    without = [edge for edge in _torus() if edge != (0, 1)]
    assert _counts(without)["kept"] == 2 * N - 1
    assert _counts(without + [(1, 0)]) == {"kept": 2 * N, "lost_nodes": 0, "lost_most": 0, "new_nodes": 0, "new_most": 0}


def test_a_random_graph_at_the_lattice_s_own_degree_lost_nearly_all_of_it():
    rng = random.Random(1107)
    drawn: set[tuple[int, int]] = set()
    while len(drawn) < 2 * N:
        a, b = rng.randrange(N), rng.randrange(N)
        if a != b:
            drawn.add((min(a, b), max(a, b)))
    found = _counts(sorted(drawn))
    assert found["kept"] <= 0.02 * 2 * N, "2 x 1,024 edges drawn among 523,776 pairs meet the lattice's in about 8"


def test_the_empty_start_has_no_edge_to_lose_and_every_edge_it_ends_with_is_new():
    found = C.start_counts(8, [(0, 1), (1, 2), (1, 3)], C.keys_of([], 8))
    assert found == {"kept": 0, "lost_nodes": 0, "lost_most": 0, "new_nodes": 4, "new_most": 3}


def test_the_largest_piece_is_read_as_a_path_a_ring_or_a_branched_tree_by_its_leaves_and_degrees():
    path = C.metrics_of(8, [(0, 1), (1, 2), (2, 3), (3, 4)], degrees_of_the_giant=True)
    assert (path["giant"], path["cycle_rank"], path["giant_leaves"], path["giant_max_degree"]) == (0.625, 0, 2, 2)
    assert path["giant_degrees"] == [0, 2, 3]
    ring = C.metrics_of(8, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)], degrees_of_the_giant=True)
    assert (ring["cycle_rank"], ring["giant_leaves"], ring["giant_max_degree"], ring["giant_degrees"]) == (1, 0, 2, [0, 0, 6])
    star = C.metrics_of(8, [(0, 1), (0, 2), (0, 3), (0, 4), (6, 7)], degrees_of_the_giant=True)
    assert (star["cycle_rank"], star["giant_leaves"], star["giant_max_degree"]) == (0, 4, 4)
    assert "giant_degrees" not in C.metrics_of(8, [(0, 1)]), "the histogram is the end's alone"


def test_a_chain_is_read_again_only_where_it_accepted_a_move_since_the_last_point(monkeypatch):
    starts = {"empty": C.keys_of([], 16), "square": C.keys_of([(0, 1), (1, 2), (2, 3)], 16)}
    still = {"add": 0, "delete": 0, "swap": 0}
    checkpoint = {"cumulative_sweeps": 30, "cumulative_moves": 480,
                  "chains": [{"start": "empty", "edge_list": [(4, 5)], "accepted": dict(still, add=1)},
                             {"start": "square", "edge_list": [(0, 1), (2, 3), (7, 8)], "accepted": dict(still, add=1, delete=1)},
                             {"start": "fcc", "edge_list": [(0, 1)], "accepted": still}]}
    first = C.point(checkpoint, 16, starts=starts)
    assert first["chains"]["square"]["kept"] == 2 and first["chains"]["square"]["new_nodes"] == 2
    assert [first["chains"][name]["accepted"] for name in ("empty", "square", "fcc")] == [1, 2, 0]
    assert first["chains"]["empty"]["kept"] == 0 and "kept" not in first["chains"]["fcc"], "a start with no graph given is not counted"
    read: list[int] = []
    whole = C.metrics_of
    monkeypatch.setattr(C, "metrics_of", lambda n, edges, *a, **k: read.append(len(edges)) or whole(n, edges, *a, **k))
    swapped = {"start": "square", "edge_list": [(0, 2), (1, 3), (7, 8)], "accepted": dict(still, add=1, delete=1, swap=1),
               "ended": {"reason": "work_budget"}}
    later = dict(checkpoint, cumulative_sweeps=60, chains=[checkpoint["chains"][0], swapped, checkpoint["chains"][2]])
    second = C.point(later, 16, starts=starts, before=first)
    assert read == [3], "only the chain that accepted a move since is read again"
    assert (second["chains"]["square"]["edges"], second["chains"]["square"]["kept"]) == (3, 0), (
        "it ended inside the chunk on as many edges as before and on another graph: it is read, not carried")
    assert second["chains"]["empty"] == first["chains"]["empty"] and second["chains"]["fcc"] == first["chains"]["fcc"]
    third = C.point(dict(later, cumulative_sweeps=120), 16, starts=starts, before=second)
    assert read == [3] and third["chains"] == second["chains"], "where no chain moved, none is read"
    before_1107 = {"chains": {name: {key: value for key, value in found.items() if key != "accepted"}
                              for name, found in second["chains"].items()}}
    fourth = C.point(dict(later, cumulative_sweeps=240), 16, starts=starts, before=before_1107)
    assert read == [3, 1, 3, 1] and fourth["chains"] == second["chains"], "a point that names no moves is never carried"
    course = C.course_of([first], dict(second, sweeps=60), starts=starts)
    assert course["starts"] == {"empty": 0, "square": 3} and course["contract"] == "gsd-course-2"
    assert ["giant_degrees" in found["chains"]["square"] for found in course["points"]] == [False, True], (
        "the largest piece's degrees are kept at the end alone")
    assert "giant_degrees" in first["chains"]["square"], "and held at every point until then, so an end that did not move is not read again"


def test_a_run_paused_before_the_counts_were_kept_is_counted_from_where_it_is_taken_up():
    starts = {"empty": C.keys_of([], 16), "square": C.keys_of([(0, 1), (1, 2), (2, 3)], 16)}
    before = {"sweeps": 30, "moves": 480, "units": None, "seconds": 0.0, "chains": {"empty": {
        "edges": 1, "max_degree": 1, "components": 15, "giant": 0.125, "cycle_rank": 0, "assortativity": None,
        "diameter_lower": 1, "diameter_upper": 1}}}
    blocks = [{"start": "empty", "edge_list": [(4, 5)], "accepted": {"add": 1, "delete": 0, "swap": 0}},
              {"start": "square", "edge_list": [(0, 1), (2, 3), (7, 8)], "accepted": {"add": 1, "delete": 1, "swap": 0}}]
    later = C.point({"cumulative_sweeps": 60, "cumulative_moves": 960, "chains": blocks}, 16, starts=starts, before=before)
    assert later["chains"]["empty"]["kept"] == 0, "the old point named no count: the graph is read, not carried"
    compact = {"n": 16, "course": C.course_of([before], later, starts=starts)}
    square, empty = C.start_of_chain(compact, "square"), C.start_of_chain(compact, "empty")
    assert (square["edges"], square["points"], square["least"], square["kept"], square["end_edges"]) == (3, 1, 2, 2, 3)
    assert (empty["edges"], empty["points"], empty["kept"], empty["new_nodes"]) == (0, 1, 0, 2), "the old point is not among those counted"
    assert C.largest_piece_of_chain(compact, "square")["degrees"] == [0, 2]


def test_the_late_window_says_which_of_the_start_s_own_edges_it_lost_and_gave_back():
    starts = {"square": C.keys_of([(0, 1), (1, 2), (2, 3)], 16)}
    envelope = {"n": 16, "sampling_checkpoint": {"chains": [
        {"start": "square", "edge_list": [(0, 1), (2, 3), (7, 8)],
         "late_change": {"from_move": 400, "added": [(7, 8), (3, 2)], "removed": [(1, 2), (9, 10)]}},
        {"start": "empty", "edge_list": [], "late_change": None}]}}
    assert C.late_of(envelope, starts) == {"square": {"from_move": 400, "added": 2, "removed": 2, "start_lost": 1,
                                                    "start_back": 1}}
    assert C.late_of(envelope, {}) == {}


def test_a_chain_s_start_counts_are_read_off_its_course_at_every_size():
    point = {"sweeps": 30, "units": 5, "chains": {"square": {"edges": 9, "kept": 7, "lost_nodes": 2, "lost_most": 1,
                                                            "new_nodes": 4, "new_most": 1, "giant": 0.5,
                                                            "cycle_rank": 0, "giant_leaves": 2, "giant_max_degree": 2}}}
    last = {"sweeps": 60, "units": 9, "chains": {"square": dict(point["chains"]["square"], kept=8, lost_nodes=0, lost_most=0,
                                                              giant_degrees=[0, 2, 6])}}
    compact = {"n": 64, "course": {"points": [point, last], "starts": {"square": 8, "empty": 0},
                                   "late": {"square": {"start_lost": 0, "start_back": 1, "from_move": 700, "added": 1,
                                                       "removed": 0}}}}
    assert C.start_of_chain(compact, "square") == {
        "edges": 8, "end_edges": 9, "points": 2, "least": 7, "least_sweeps": 30, "kept": 8, "lost_nodes": 0, "lost_most": 0,
        "new_nodes": 4, "new_most": 1, "late_lost": 0, "late_back": 1, "late_from_move": 700, "late_added": 1, "late_removed": 0}
    assert C.start_of_chain(compact, "empty") is None and C.start_of_chain({"n": 64}, "square") is None
    assert C.largest_piece_of_chain(compact, "square") == {"share": 0.5, "cycle_rank": 0, "leaves": 2, "max_degree": 2,
                                                          "degrees": [0, 2, 6]}
    assert C.of_chain(compact, "square") is None, "the whole course stays in the folder below 4,096"


def _law() -> dict:
    return json.loads((CONFIGS / "candidate_sparse_anchor.json").read_text())


def _policy(law: dict, n: int) -> dict:
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from tests.support import designs
    design = designs.a_design()
    return one_shot_policy(SD.campaign_spec(design, control.shipped_spec(), design["campaigns"][0], 0), n,
                           fingerprint(law), law)


def test_every_start_s_own_graph_is_built_again_from_its_family_size_and_seed():
    from graph_scale_dynamics.scheduling.job_creation import of_one_start
    from graph_scale_dynamics.measurements.calibration import control_family_edges
    from graph_scale_dynamics.scaleflow.one_shot import edges_of_a_family
    policy = _policy(_law(), 256)
    found = C.starts_of(policy, 256, 5)
    names = ["given"] + [str(start["name"]) for start in policy["more_given"]]
    assert sorted(found) == sorted(["empty", *names]) == sorted(STARTS) and found["empty"].size == 0
    assert [list(C.starts_of(of_one_start(policy, name), 256, 5)) for name in STARTS] == [[name] for name in STARTS]
    for start in policy["more_given"]:
        edges = edges_of_a_family(str(start["family"]), 256, 5, control_family_edges)
        assert found[str(start["name"])].size == len({tuple(sorted(edge)) for edge in edges})
    assert found["square"].size == 2 * 256 and np.all(np.diff(found["square"]) > 0)
    assert C.starts_of(policy, 2 * C.CENSUS_UP_TO, 5) == {} and C.starts_of(None, 256, 5) == {}


def _job(blobs: Path, n: int, seed: int, start: str) -> dict:
    from graph_scale_dynamics.domain.version import ROOT as PKG_ROOT, environment_fingerprint, source_fingerprint
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.scheduling.job_creation import of_one_start
    law = _law()
    return {"job_id": "e" * 64, "candidate_spec": law, "candidate_id": fingerprint(law), "n": n, "seed": seed, "start": start,
            "record_points": 60, "engine_version": ENGINE_VERSION, "publish_blob_root": str(blobs),
            "execution_provenance": {"source_fingerprint": source_fingerprint(PKG_ROOT),
                                     "environment_fingerprint": environment_fingerprint(), "build_number": 1107,
                                     "lease_generation": 1, "worker_owner": "test"},
            "execution": {"sweeps_multiplier": 1, "one_shot": of_one_start(_policy(law, n), start), "engine": "python"}}


@pytest.mark.parametrize("start", STARTS)
def test_a_run_s_counts_hold_the_six_identities_from_every_start_and_leave_its_bytes_alone(tmp_path, start):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.artifact_store.chain_record import read_record
    from graph_scale_dynamics.operations import graph_keep as G
    from graph_scale_dynamics.operations import zone_bench as B
    from graph_scale_dynamics.reporting import study_tables as ST
    from graph_scale_dynamics.services.worker import child
    from tools import study_195_reading as T
    n, seed = 256, 5
    job = _job(tmp_path / "var" / "blobs", n, seed, start)
    (tmp_path / "job.json").write_text(json.dumps(job))
    assert child._run([str(tmp_path / "job.json"), str(tmp_path / "out.json")]) == 0
    manifest = json.loads((tmp_path / "out.json").read_text())
    store = BlobStore.reader(tmp_path / "var" / "blobs")
    compact = store.get_json(manifest["compact_digest"])
    course = compact["course"]
    assert [str(chain["start"]) for chain in compact["chains"]] == [start] == sorted(course["starts"])
    assert all(sorted(point["chains"]) == [start] for point in course["points"]), "at every chunk's end"
    assert all("kept" in found for point in course["points"] for found in point["chains"].values())
    record = read_record(store, manifest["record_digest"])
    finals = {chain["start"]: chain["graph"]["edges"] for chain in record["chains"]}
    assert {name: found["edges"] for name, found in course["points"][-1]["chains"].items()} == finals
    rows = [dict(row, candidate_id=job["candidate_id"], n=n, seed=seed) for row in ST.evidence_rows(compact, n, None)]
    assert [T.identities_broken(row) for row in rows] == [[]], "the six identities"
    assert all(sum(row["accepted_by_kind"].values()) == row["accepted_moves"] > 0 for row in rows)
    alone = B.run_again(job["candidate_spec"], B.execution_of(job), n, seed, "python")
    assert {chain["start"]: chain["graph"]["sha256"] for chain in record["chains"]} == G.digests_of(alone), (
        "counting a start's edges reads the run; it does not change it")


def test_a_run_paused_and_resumed_counts_what_the_same_run_left_alone_counts():
    from graph_scale_dynamics.operations.graph_keep import digests_of
    from graph_scale_dynamics.scaleflow.one_shot import run_one_shot
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    n, seed = 256, 3
    policy = dict(_policy(_law(), n), work_budget=10 ** 15, max_sweeps_multiplier=8, mean_degree_cap=16.0)
    starts = C.starts_of(policy, n, seed)

    def run(points: list, states: list, **kwargs):
        def keep(state: dict) -> None:
            found = C.at_the_chunk(state, n, starts=starts, before=points[-1] if points else None)
            if found is not None:
                points.append(found)
                states.append(dict(state, course=list(points)))
        return run_one_shot(_law(), n, seed, one_shot=policy, initial_multiplier=1, record_points=60,
                            simulate=simulate_of("python"), on_chunk=keep, **kwargs)

    def plain(points: list) -> list:
        return [{key: value for key, value in point.items() if key != "seconds"} for point in points]

    alone_points, alone_states = [], []
    alone = run(alone_points, alone_states)
    assert len(alone_points) >= 2, "the case needs a chunk to stop at and one after it"
    again_points = list(alone_states[0]["course"])
    again = run(again_points, [], resume=alone_states[0])
    assert digests_of(again) == digests_of(alone)
    assert plain(again_points) == plain(alone_points), "the same counts at every checkpoint"
    end = lambda envelope: plain([C.at_the_end(envelope, starts=starts)])
    assert end(again) == end(alone) and C.late_of(again, starts) == C.late_of(alone, starts)
    carried = plain([C.at_the_end(alone, starts=starts, before=alone_points[-1])])
    assert carried == end(alone), "an end carried from the last point where no move was accepted since is the end read"
