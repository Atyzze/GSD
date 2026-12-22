from __future__ import annotations

import json

import numpy as np
import pytest

from graph_scale_dynamics.research import film as F

LAW = "334ee9a54f99bd5f360c3da8dd0103cad67305aa066ddac825afe868c98ecdca"
SPEC = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 5.11008, "kind": "equilibrium", "locality": 0.813754, "sweeps": 30, "zero_temperature": True,
                     "move_mix": {"add": 0.016128, "delete": 0.016128, "swap": 0.967744}},
        "terms": [{"coeff": {"c0": 4.67761, "scale": "one"}, "op": "degree_anchor_abs", "params": {"k": 25}},
                  {"coeff": {"c0": 0.353496, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}


def _spec():
    from graph_scale_dynamics.dsl import dsl
    return dsl.normalize(json.loads(json.dumps(SPEC)))


def _ran(n, seed, sweeps, **starts):
    from graph_scale_dynamics.engine import engine as E
    out = E.run_simulation(_spec(), n, seed, target_sweeps=sweeps, **starts, **F.work_of(n))
    return {c["start"]: np.array(c["edge_list"], dtype=np.int64).reshape(-1, 2) for c in out["sampling_checkpoint"]["chains"]}


def _record(edges, n, moves, label="empty"):
    end = F.end_of(edges, n)
    return {"moves": moves, "final_edges": end["edges"], "max_degree": end["max_degree"], "init": label,
            "census": {"components": {"size_histogram": dict(end["sizes"])}}}


def test_the_stages_are_spaced_evenly_in_the_logarithm_and_end_at_the_record_s_sweeps():
    found = F.marks(7680)
    assert found[0] == 1 and found[-1] == 7680 and found == sorted(set(found)) and len(found) == 165
    assert F.marks(7, 220) == [1, 2, 3, 4, 5, 6, 7]
    with pytest.raises(ValueError):
        F.marks(0)
    assert F.family_of("family_periodic_square_lattice") == "periodic_square_lattice" and F.family_of("square") == "square"


def test_the_share_of_edges_kept_counts_the_new_stage_s_edges_found_in_the_last():
    before = np.array([[0, 1], [1, 2], [2, 3], [3, 4]])
    after = np.array([[0, 1], [1, 2], [5, 6], [6, 7]])
    assert F.kept_share(before, after, 8) == 0.5
    assert F.kept_share(before, np.zeros((0, 2), dtype=np.int64), 8) == 1.0


def test_a_chain_run_again_from_each_kind_of_start_ends_as_the_fleet_s_own_run_of_it_ends(tmp_path):
    from graph_scale_dynamics.scaleflow.one_shot import given_start_of_the_chunk, starts_of_the_chunk
    n, seed, sweeps = 64, 3, 90
    random_label, square_label = "family_random_mean_degree_4.5", "family_periodic_square_lattice"
    fleet = _ran(n, seed, sweeps, given_start=given_start_of_the_chunk({"family": "random_mean_degree_4.5"}, None, n, seed),
                 more_given=starts_of_the_chunk([{"name": "square", "family": "periodic_square_lattice"}], None, n, seed))
    for start, label in (("empty", None), ("given", random_label), ("square", square_label)):
        stages = F.replay(_spec(), n, seed, start, label, sweeps, 12)
        assert stages[-1]["sweeps"] == sweeps and len(stages) == len(F.marks(sweeps, 12))
        assert sorted(map(tuple, stages[-1]["edges"].tolist())) == sorted(map(tuple, fleet[start].tolist())), start


def test_a_film_is_made_only_where_its_last_stage_is_its_record_s_end(tmp_path):
    n, seed, sweeps = 64, 5, 60
    ended = _ran(n, seed, sweeps)["empty"]
    record = _record(ended, n, sweeps * n)
    said = F.film(law=LAW, class_number=9, spec=SPEC, start="empty", n=n, seed=seed, record=record,
                  out=tmp_path / "film.mp4", stages=10)
    assert (tmp_path / "film.mp4").stat().st_size > 0 and said["end"]["edges"] == len(ended)
    kept = json.loads((tmp_path / "film.json").read_text(encoding="utf-8"))
    assert kept["contract"] == F.CONTRACT and kept["stages"] == len(F.marks(sweeps, 10)) and kept["name"] == "C9 334e~03cad673~cdca"
    cuts = sum(1 for share in kept["kept"][1:] if share < F.MORPH_KEPT)
    assert kept["frames"] == (kept["stages"] - 1) * F.STEPS + F.HOLD and 0 <= cuts <= kept["stages"] - 1
    with pytest.raises(ValueError, match="not its record's end"):
        F.film(law=LAW, class_number=9, spec=SPEC, start="empty", n=n, seed=seed,
               record=dict(record, final_edges=record["final_edges"] + 1), out=tmp_path / "wrong.mp4", stages=10)
    assert not (tmp_path / "wrong.mp4").exists(), "nothing is written for a film that is refused"
    with pytest.raises(ValueError, match="whole sweeps"):
        F.film(law=LAW, class_number=9, spec=SPEC, start="empty", n=n, seed=seed, record=dict(record, moves=sweeps * n + 1),
               out=tmp_path / "odd.mp4")
    with pytest.raises(ValueError, match="cap"):
        F.film(law=LAW, class_number=9, spec=SPEC, start="empty", n=n, seed=seed, record=dict(record, ended_at_cap=True),
               out=tmp_path / "cap.mp4")


def test_the_film_s_head_is_the_law_page_s_name_composition_rows_and_paper_screen():
    from graph_scale_dynamics.operations import law_code
    from graph_scale_dynamics.research import degree_screen
    from graph_scale_dynamics.services.api.overview import law_label
    head = F.header(LAW, 9, _spec(), start="empty", n=1024, seed=15)
    assert head["name"] == law_code.name(LAW, 9) == "C9 334e~03cad673~cdca"
    assert head["label"] == law_label(_spec()) and head["lowest"] == pytest.approx(float(degree_screen.screen(_spec())["per_node"]))
    assert all(len(text) <= F.WRAP for _, text in head["rows"])
    joined = " ".join(text for _, text in head["rows"])
    assert "zero: a move is taken only if it does not raise the energy; the beta drawn with the law, 5.11008, is not used" in joined
    assert "81.4% of the moves are local" in joined and "add 1.6% \u00b7 delete 1.6% \u00b7 swap 96.8%" in joined
    assert "every node wants degree 2" in joined
    assert F.file_name(head) == "C9_334e-03cad673-cdca_empty_N1024_seed15.mp4"
