import json
from pathlib import Path

import pytest

from graph_scale_dynamics.research.control_family import control_family_match, control_family_reference, family_of

ROOT = Path(__file__).resolve().parents[2]
_TABLE_PATH = ROOT / "calibration" / "probe_calibration.json"
if not _TABLE_PATH.is_file():
    pytest.skip("no durable calibration table on this host; run "
                "`python tools/probe_calibration.py --write` or restore one from "
                "var/calibration/history/", allow_module_level=True)
from tests.support.calibration_table import skip_if_recalibration_owed  # noqa: E402

try:
    skip_if_recalibration_owed()
except pytest.skip.Exception as skipped:
    pytest.skip(str(skipped), allow_module_level=True)
TABLE = json.loads(_TABLE_PATH.read_text())
SIZES = [64, 256, 1024, 4096, 16384]
REF = control_family_reference(TABLE)

G70612 = {"d_s": [1.189, 1.086, 1.038, 1.018, 1.007], "d_V": [1.055, 1.272, 1.322, 1.224, 1.097],
          "d_B": [None, 0.898, 1.005, 0.972, 0.964], "d_w": [1.934, 1.931, 1.949, 1.981, 1.983]}
G70612_SE = {"d_s": [1.247, .44, .196, .107, .056], "d_V": [.301, 1.262, 1.429, 1.484, 1.278],
             "d_B": [None, .19, .134, .064, .032], "d_w": [.119, .093, .089, .068, .062]}
G70612_DEGREE = [2.063, 2.029, 2.02, 2.008, 2.004]


def test_the_reference_carries_the_shipped_families_at_the_base_rungs():
    assert {"periodic_ring", "periodic_square_lattice", "periodic_cubic_lattice"} <= set(REF)
    assert all(n in REF["periodic_ring"] for n in SIZES)


def _vectors(values, errors, degrees, sizes=None, giants=None) -> dict:
    return {"sizes": list(sizes or SIZES), "values": values, "errors": errors, "degrees": degrees, "giant_degrees": giants or [],
            "d_s_buckets": []}


def test_g70612_is_a_ring():
    assert family_of(_vectors(G70612, G70612_SE, G70612_DEGREE), REF) == "periodic_ring"
    match = control_family_match(G70612, G70612_DEGREE, SIZES, REF, probe_se_vectors=G70612_SE)
    assert match["rungs_matched"] == 5


def test_the_degree_check_reads_the_giant_component_s_own_degree():
    sizes = [1024, 4096, 16384]
    reference = {"erdos_renyi_sparse": {n: {"d_s": {"mean": 1.80, "se": 0.02}} for n in sizes}}
    probes = {"d_s": [1.80] * 3, "d_V": [None] * 3, "d_B": [None] * 3, "d_w": [None] * 3}
    assert family_of(_vectors(probes, {}, [2.40] * 3, sizes), reference) is None
    assert family_of(_vectors(probes, {}, [2.40] * 3, sizes, [2.80] * 3), reference) == "erdos_renyi_sparse"


def test_a_tree_is_not_a_ring_and_a_ring_at_the_wrong_degree_is_not_either():
    tree = {"d_s": [1.25] * 5, "d_V": [None] * 5, "d_B": [None] * 5, "d_w": [None] * 5}
    assert control_family_match(tree, [2.25] * 5, SIZES, REF)["family"] in (None, "erdos_renyi_degree_2")
    without = {family: rows for family, rows in REF.items() if family != "erdos_renyi_degree_2"}
    assert control_family_match(tree, [2.25] * 5, SIZES, without)["family"] is None
    wrong_degree = control_family_match(G70612, [3.0] * 5, SIZES, REF, probe_se_vectors=G70612_SE)
    assert wrong_degree["family"] is None
    assert wrong_degree["candidates"]["periodic_ring"]["disagreed"]


def test_without_a_reference_nothing_is_named():
    assert family_of(_vectors(G70612, G70612_SE, G70612_DEGREE), None) is None


def test_a_match_must_include_the_top_measured_rung():
    ref = {"periodic_square_lattice": {n: {"d_s": {"mean": 2.0, "se": 0.02}} for n in SIZES}}
    passing_through = {"d_s": [1.3, 1.9, 2.0, 2.05, 2.6], "d_V": [None] * 5,
                       "d_B": [None] * 5, "d_w": [None] * 5}
    match = control_family_match(passing_through, [4.0] * 5, SIZES, ref)
    assert match["family"] is None
    assert match["candidates"]["periodic_square_lattice"]["disagreed"]
    settled_early = {"d_s": [None, 2.0, 2.0, 2.02, None], "d_V": [None] * 5,
                     "d_B": [None] * 5, "d_w": [None] * 5}
    match = control_family_match(settled_early, [4.0] * 5, SIZES, ref)
    assert match["family"] == "periodic_square_lattice"
    assert match["candidates"]["periodic_square_lattice"]["top_rung_compared"]


def test_a_phenotype_s_columns_are_read_whole_or_from_its_cells():
    from graph_scale_dynamics.research.control_family import vectors_of_phenotype
    cells = {str(n): {"mean_degree": degree, "giant_mean_degree": degree, "probes": {
        probe: {"value": G70612[probe][i], "se": G70612_SE[probe][i], "bucket": None} for probe in G70612}}
        for i, (n, degree) in enumerate(zip(SIZES, G70612_DEGREE, strict=True))}
    law = {"base_sizes": SIZES[:4], "extension_sizes": SIZES[4:], "per_n": {str(n): cells[str(n)] for n in SIZES[:4]},
           "extension_per_n": {str(SIZES[4]): cells[str(SIZES[4])]}}
    stored = dict(law, probe_vectors={probe: G70612[probe][:4] for probe in G70612}, mean_degree_vector=G70612_DEGREE[:4],
                  probe_se_vectors={probe: G70612_SE[probe][:4] for probe in G70612})
    assert vectors_of_phenotype(law) == vectors_of_phenotype(stored)
    assert vectors_of_phenotype(law)["values"]["d_s"] == G70612["d_s"] and family_of(vectors_of_phenotype(law), REF) == "periodic_ring"
