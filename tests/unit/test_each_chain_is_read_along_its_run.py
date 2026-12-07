from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.artifact_store import retention
from graph_scale_dynamics.domain import chain_list as CL
from graph_scale_dynamics.observability import along as AL
from graph_scale_dynamics.reporting import study_tables as T
from graph_scale_dynamics.research import certificate_audit as A
from graph_scale_dynamics.research import damaged_torus as DT
from graph_scale_dynamics.scaleflow import engine_door
from graph_scale_dynamics.scaleflow import one_shot as OS
from graph_scale_dynamics.scheduling.job_creation import one_shot_policy


def _run(law, n, cap, **settings):
    policy = dict(A.policy(A.spec_187(), n, law, cap), **settings)
    return OS.run_one_shot(law, n, 0, one_shot=policy, initial_multiplier=4, simulate=engine_door.simulate_of("rust"))


SHARE = 2.0
ROOT = Path(__file__).resolve().parents[2]


def test_the_probes_are_read_at_the_run_s_own_checks_within_their_share_of_its_work():
    law = A.er_law(A.er_c0(256, 4.0))
    envelope = _run(law, 256, 64, required_consecutive_passes=99, probe_share_along=SHARE)
    checks = envelope["sampling_checkpoints"]
    probed = [row for row in checks if row.get("probes")]
    assert probed and not checks[-1].get("probes"), "the last check is read by the analysis, not twice"
    for at, row in enumerate(checks):
        spent = sum(int(r.get("probe_units") or 0) for r in checks[:at + 1])
        assert spent <= SHARE * int(row["work_units"]), "never more than the share of the work so far"
    first = probed[0]["probes"]
    assert list(first)[0] == "empty" and first["empty"]["contract"] == OS.ALONG_CONTRACT
    assert all(len(first["empty"][probe]) == 3 for probe in AL.PROBES)
    again = _run(law, 256, 64, required_consecutive_passes=99, probe_share_along=SHARE)
    assert [row.get("probes") for row in again["sampling_checkpoints"]] == [row.get("probes") for row in checks], (
        "where and what is read along a run is the same on every run of it: priced in work, not in seconds")
    cheap = _run(law, 256, 64, required_consecutive_passes=99)
    assert not any(row.get("probes") for row in cheap["sampling_checkpoints"]), (
        "at a quarter, a run this cheap cannot pay for one chain's probes: a probe of N=256 is priced at 2.56e9 units")
    assert OS.PROBE_UNITS_A_NODE * 256 == 2_560_000_000


def test_the_readings_along_a_run_reach_the_bundle_and_the_dex_and_name_where_they_held():
    envelope = _run(A.er_law(A.er_c0(256, 4.0)), 256, 64, required_consecutive_passes=99, probe_share_along=SHARE)
    along = retention.along_points(envelope["sampling_checkpoints"])
    assert along and "empty" in along
    compact = retention.compact_payload(envelope, {})
    assert compact["along"] == along
    row = T.along_of_chain(compact, "empty")
    assert row == along["empty"] and all(len(point[probe]) == 3 for point in row for probe in AL.PROBES), (
        "the dex keeps each reading with its error and whether it read, so where a chain held can be found again from the dex")
    assert isinstance(AL.plateaus(row), list) and T.along_of_chain(compact, "nowhere") is None
    assert "along" in T.CHAIN_FIELDS
    steady = [{"sweeps": s, "multiplier": m, "d_s": [2.0, 0.1, True], "d_V": [2.1, 0.2, True], "d_B": [None, None, False],
               "d_w": [2.0, 0.3, True]} for s, m in ((48, 4), (96, 8), (192, 16))]
    moved = dict(steady[2], sweeps=384, multiplier=32, d_s=[3.0, 0.1, True])
    assert AL.plateaus(steady) == [{"from_sweeps": 48, "to_sweeps": 192, "checks": 3}]
    assert AL.plateaus([*steady, moved]) == [{"from_sweeps": 48, "to_sweeps": 192, "checks": 3}], (
        "a probe that moves beyond twice its error ends the plateau")
    assert AL.agree([2.0, 0.1, True], [2.25, 0.1, True]) is True and AL.agree([2.0, 0.1, True], [None, None, False]) is None


def _torus(side: int) -> list[tuple[int, int]]:
    return sorted({(min(a, b), max(a, b)) for i in range(side) for j in range(side)
                   for a, b in ((i * side + j, i * side + (j + 1) % side), (i * side + j, ((i + 1) % side) * side + j))})


def test_a_lattice_the_law_keeps_reads_as_that_lattice_from_its_first_check_and_holds():
    campaign = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text(encoding="utf-8"))
    policy = dict(one_shot_policy(campaign), work_budget=400_000_000_000, max_sweeps_multiplier=64, mean_degree_cap=32.0,
                  given_start={"name": "random", "family": "random_mean_degree_4.0"},
                  more_given=[{"name": "square", "family": "periodic_square_lattice"}], probe_share_along=50.0)
    envelope = OS.run_one_shot(DT.law(None, 30), 256, 1, one_shot=policy, initial_multiplier=4, record_points=240)
    read = AL.points_of(envelope["sampling_checkpoints"])["square"]
    torus = OS.chain_probes(256, _torus(16), seed=1, name="square")
    assert read[0]["d_s"] == [torus["d_s"]["value"], torus["d_s"]["se"], True], (
        "P1 keeps the square torus at zero temperature: its first check reads the torus itself, to the digit")
    assert read[0]["d_V"][2] and abs(read[0]["d_V"][0] - 2.0) < 0.05
    final = OS.chain_probes(256, CL.block(envelope, "square").get("edge_list") or [], seed=1, name="square")
    metrics = {"health": {"sampling_checkpoints": envelope["sampling_checkpoints"]}, "chain_probes": {"square": final}}
    held = AL.along_of(metrics)["chains"]["square"]["plateaus"]
    assert held and held[0]["from_sweeps"] == read[0]["sweeps"] and held[0]["checks"] == len(read) + 1, (
        "the lattice holds from its first check to its end", held)
