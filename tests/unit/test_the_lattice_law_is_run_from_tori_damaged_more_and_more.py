from __future__ import annotations

from pathlib import Path

import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import damaged_torus as D

ROOT = Path(__file__).resolve().parents[2]


def test_a_damaged_torus_has_a_share_of_its_edges_taken_out_and_as_many_put_between_random_pairs():
    whole = D.torus_of(256)
    assert len(whole) == 512 and D.damaged(256, None, 7) == sorted(whole)
    for one_in, count in ((256, 2), (64, 8), (16, 32), (4, 128), (1, 512)):
        edges = set(D.damaged(256, one_in, 7))
        assert len(edges) == 512 and len(whole - edges) == count and len(edges - whole) == count, one_in
        assert all(0 <= a < b < 256 for a, b in edges)
    assert D.damaged(256, 16, 7) == D.damaged(256, 16, 7) and D.damaged(256, 16, 7) != D.damaged(256, 16, 8)
    assert not set(D.damaged(256, 1, 7)) & whole, "with every edge rewired no torus edge is left"
    assert [D.start_name(k) for k in (None, 256, 1)] == ["whole", "one_in_256", "all"]
    assert [D.one_in_of(name) for name in ("whole", "empty", "one_in_64", "all")] == [None, None, 64, 1]
    with pytest.raises(ValueError):
        D.torus_of(200)


def test_the_torus_holds_a_square_a_node_every_node_at_degree_four_and_the_law_s_lowest_energy():
    whole = D.torus_of(64)
    assert D.squares_and_fours(64, whole) == (64, 64)
    assert D.squares_and_fours(4, [(0, 1), (1, 2), (2, 3), (0, 3)]) == (1, 0), "one cycle of four"
    assert D.squares_and_fours(4, [(a, b) for a in range(4) for b in range(a + 1, 4)])[0] == 3, "the complete graph on four"
    assert D.squares_and_fours(5, [(a, b) for a in (0, 1) for b in (2, 3, 4)])[0] == 3, "two nodes joined to the same three"
    assert E.configuration_energy(D.law(2.0, 250), 64, sorted(whole)) == -4.0 * 64
    spec = D.law(None, 30)
    assert spec["dynamics"]["zero_temperature"] is True and spec["dynamics"]["sweeps"] == 30
    assert D.law(4.0, 250)["dynamics"]["beta"] == 4.0 and "zero_temperature" not in D.law(4.0, 250)["dynamics"]
    assert [term["op"] for term in D.base_law()["terms"]] == ["degree_anchor", "induced_square_count", "square_edge_overlap"]
    assert D.temperature(None) == "zero" and D.temperature(2.0) == "2" and D.temperature(0.5) == "0.5"


def test_a_run_holds_the_chain_from_empty_and_one_from_each_start_and_both_engines_read_alike():
    ladder = [None, 16, 1]
    cold = D.run_one(64, 3, D.OWN, None, 40, ladder, simulate=E.run_simulation, engine="python")
    assert list(cold["chains"]) == ["empty", "whole", "one_in_16", "all"] and cold["torus_energy"] == -256.0
    whole = cold["chains"]["whole"]
    assert whole["differed"] == 0 and whole["differ"] == 0 and whole["energy"] == -256.0, (
        "at zero temperature nothing downhill leaves the torus")
    assert whole["squares"] == 64 and whole["degree_four"] == 64 and whole["energy_at_start"] == -256.0
    hurt = cold["chains"]["one_in_16"]
    assert hurt["differed"] == 16 and hurt["energy_at_start"] > -256.0 and hurt["energy"] <= hurt["energy_at_start"]
    assert hurt["kept"] + hurt["other"] == hurt["edges"] and hurt["differ"] == (128 - hurt["kept"]) + hurt["other"]
    assert cold["chains"]["empty"]["differed"] == 128 and cold["chains"]["empty"]["energy_at_start"] == 5.0 * 16 * 64
    assert cold["chains"]["all"]["differed"] == 256
    found = D.run_one(64, 3, D.OWN, None, 40, ladder)
    assert {k: v for k, v in found.items() if k != "engine"} == {k: v for k, v in cold.items() if k != "engine"}, (
        "the engine the host resolves makes the chain the Python engine makes")
    walked = D.run_one(64, 3, D.WALK, 2.0, 40, ladder, probe=True)
    assert walked["way"] == D.WALK and walked["beta"] == 2.0 and set(walked["plain"]) == set(D.PROBED)
    assert set(D.PROBED) <= set(walked["chains"]["whole"]) and walked["plain"]["giant_fraction"] == 1.0
    assert walked["chains"]["empty"] == {**D.run_one(64, 3, D.OWN, 2.0, 40, ladder)["chains"]["empty"],
                                         **{k: walked["chains"]["empty"][k] for k in D.PROBED}}, (
        "the chain from empty moves by the law's own moves whichever way the given starts move")
    assert [s.get("kernel") for s in D.starts(64, ladder, 3, D.WALK)] == ["local_walk"] * 3
    assert all("kernel" not in s for s in D.starts(64, ladder, 3, D.OWN))
    with pytest.raises(ValueError):
        D.starts(64, ladder, 3, "a jump")


def _chain(n: int, differed: int, differ: int, share: float, *, start_share: float | None = None,
           radius: float | None = None, d_s: float | None = 2.0) -> dict:
    floor = -4.0 * n
    found = {"edges": 2 * n, "differed": differed, "differ": differ, "kept": 2 * n - differ // 2, "other": differ // 2,
             "energy": share * floor, "energy_at_start": (share if start_share is None else start_share) * floor,
             "squares": int(n * share), "degree_four": n}
    if radius is not None:
        found.update(local_d_s=d_s, half_volume_radius=radius, giant_fraction=1.0)
    return found


def _record(n: int, seed: int, way: str, beta, sweeps: int, *, probe: bool = False) -> dict:
    hot = beta == 1.0
    side = float(int(n ** 0.5) // 2)
    radius = (lambda value: value if probe else None)
    share = 0.2 if hot else 1.0
    empty = 0.75 - 0.1 * {1024: 0, 4096: 1, 16384: 2}[n]
    drift = 40 if way == D.WALK and beta == 2.0 else 0
    chains = {
        "empty": _chain(n, 2 * n, 4 * n, empty, start_share=-20.0, radius=radius(6.0), d_s=4.0),
        "whole": _chain(n, 0, 2 * n + 9 if hot else drift, share if hot else (0.998 if drift else 1.0), start_share=1.0,
                        radius=radius(side)),
        "one_in_256": _chain(n, n // 64, n // 32, 0.97 * share, start_share=0.95, radius=radius(side * 0.7), d_s=2.3),
        "one_in_64": _chain(n, n // 16, n // 8, 0.9 * share, start_share=0.8, radius=radius(side * 0.5), d_s=2.9),
        "one_in_16": _chain(n, n // 4, n, 0.7 * share, start_share=0.23, radius=radius(side * 0.4), d_s=3.5),
        "one_in_4": _chain(n, n, 3 * n, (empty + 0.01) * (0.3 if hot else 1.0), start_share=-1.7, radius=radius(6.5), d_s=4.0),
        "all": _chain(n, 4 * n, 4 * n, (empty - 0.01) * (0.3 if hot else 1.0), start_share=-5.0, radius=radius(6.2), d_s=4.0)}
    record = {"n": n, "seed": seed, "way": way, "beta": beta, "sweeps": sweeps, "engine": "made up",
              "torus_edges": 2 * n, "torus_energy": -4.0 * n, "chains": chains}
    if probe:
        record["plain"] = {"local_d_s": 2.0, "half_volume_radius": side, "giant_fraction": 1.0}
    return record


def _with(records: list[dict], start: str, change, *, where=lambda r: True) -> list[dict]:
    return [dict(r, chains={**r["chains"], start: change(dict(r["chains"][start]), r)}) if where(r) else r
            for r in records]
