from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import damaged_torus as D

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("damaged_torus_tool", ROOT / "tools" / "damaged_torus.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)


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


def _made_up(criterion: dict) -> list[dict]:
    return [_record(n, seed, way, beta, sweeps, probe=probe) for n, way, beta, sweeps, seed, probe in T.jobs(criterion)]


def _with(records: list[dict], start: str, change, *, where=lambda r: True) -> list[dict]:
    return [dict(r, chains={**r["chains"], start: change(dict(r["chains"][start]), r)}) if where(r) else r
            for r in records]


def test_each_prediction_holds_on_what_it_says_and_fails_on_what_it_denies():
    criterion = T.criterion()
    good = _made_up(criterion)
    found = D.judged(good, criterion)
    assert found["holds"] == {name: True for name in criterion["predictions"]} and found["passes"], found["holds"]
    assert found["failing"] == [] and found["not_read"] == []
    def fails(records) -> list[str]:
        return D.judged(records, criterion)["failing"]
    own_cold = lambda r: r["way"] == D.OWN and r["beta"] != 1.0
    assert fails(_with(good, "whole", lambda c, r: dict(c, differ=1), where=lambda r: own_cold(r) and r["beta"] == 4.0)) == ["D1"]
    assert fails(_with(good, "whole", lambda c, r: dict(c, differ=r["n"] // 100),
                       where=lambda r: own_cold(r) and r["beta"] == 2.0 and r["seed"] == criterion["seeds"][1])) == ["D1"]
    assert fails(_with(good, "whole", lambda c, r: dict(c, differ=r["n"]), where=lambda r: r["beta"] == 1.0
                       and r["seed"] == criterion["seeds"][0])) == ["D2"]
    healed = lambda c, r: dict(c, differ=0, energy=-4.0 * r["n"])
    assert fails(_with(good, "one_in_256", healed, where=lambda r: own_cold(r) and r["n"] == 1024
                       and r["seed"] == criterion["seeds"][2])) == ["D3"]
    assert fails(_with(good, "one_in_64", lambda c, r: dict(c, differ=c["differed"] - 1),
                       where=lambda r: r["way"] == D.WALK and r["beta"] != 1.0)) == ["D4"]
    assert fails(_with(good, "one_in_16", lambda c, r: dict(c, differ=int(1.5 * c["differed"])),
                       where=lambda r: r["beta"] != 1.0 and r["sweeps"] == 2500)) == ["D5"]
    assert fails(_with(good, "one_in_4", lambda c, r: dict(c, energy=c["energy"] + 0.05 * r["torus_energy"]),
                       where=lambda r: own_cold(r) and r["sweeps"] == 2500)) == ["D6"]
    assert fails(_with(good, "empty", lambda c, r: dict(c, energy=0.9 * r["torus_energy"]),
                       where=lambda r: r["n"] == 16384)) == ["D7"]
    assert fails(_with(good, "one_in_256", lambda c, r: dict(c, half_volume_radius=c["half_volume_radius"] / 0.7 * 0.95),
                       where=lambda r: "plain" in r and r["way"] == D.OWN)) == ["D8"]
    assert fails(_with(good, "whole", lambda c, r: dict(c, differ=0), where=lambda r: r["way"] == D.WALK
                       and r["beta"] == 2.0 and r["seed"] == criterion["seeds"][4])) == ["D9"]
    assert fails(_with(good, "whole", lambda c, r: dict(c, local_d_s=2.4), where=lambda r: "plain" in r
                       and r["way"] == D.WALK)) == ["D9"]
    unprobed = [{**r, "chains": {name: {k: v for k, v in c.items() if k not in D.PROBED} for name, c in r["chains"].items()}}
                for r in good]
    assert D.judged(unprobed, criterion)["not_read"] == ["D8", "D9"], "a prediction not read is not a pass"
    assert D.judged([r for r in good if r["beta"] != 1.0], criterion)["not_read"] == ["D2"]


def test_what_is_mended_is_said_for_each_way_temperature_and_length():
    criterion = T.criterion()
    good = _made_up(criterion)
    found = D.judged(good, criterion)
    by = {(m["way"], m["temperature"], m["sweeps"]): m for m in found["mended"]}
    assert len(by) == 12 and by[(D.OWN, "2", 250)]["sizes"] == [1024, 4096, 16384]
    assert by[(D.OWN, "2", 250)] == {"way": D.OWN, "temperature": "2", "sweeps": 250, "sizes": [1024, 4096, 16384],
                                     "whole_torus_kept": 15, "whole_torus_runs": 15, "whole_torus_differ_most": 0,
                                     "largest_ending_nearer": None, "largest_mended_whole": None}
    assert by[(D.OWN, "1", 250)]["whole_torus_kept"] == 0 and by[(D.WALK, "2", 250)]["whole_torus_kept"] == 0
    assert by[(D.WALK, "2", 250)]["whole_torus_differ_most"] == 40 and by[(D.OWN, "1", 250)]["whole_torus_runs"] == 5
    healed = _with(good, "one_in_256", lambda c, r: dict(c, differ=0, energy=-4.0 * r["n"]), where=lambda r: r["way"] == D.OWN
                   and r["beta"] is None)
    better = _with(healed, "one_in_64", lambda c, r: dict(c, differ=c["differed"] - 2), where=lambda r: r["way"] == D.OWN
                   and r["beta"] is None)
    cold = {(m["way"], m["temperature"], m["sweeps"]): m for m in D.judged(better, criterion)["mended"]}[(D.OWN, "zero", 250)]
    assert cold["largest_mended_whole"] == "one_in_256" and cold["largest_ending_nearer"] == "one_in_64"
    text = T.render(found, criterion, "runs.json")
    assert "**Every prediction holds.**" in text and "| D9 |" in text and "## The damage ladder, at beta 2" in text
    assert "## The temperature profile" in text and "## Ten times the sweeps" in text
    assert "| the law's own moves | beta 2 | 250 | 1,024, 4,096, 16,384 | 15 of 15 | 0 | none | none |" in text
    assert "| the local walk | zero temperature | 250 | 4,096 | 5 of 5 | 0 | none | none |" in text
    assert "Where a prediction fails" not in text
    assert "| the law's own moves | beta 2 | 250 | 1,024 | 1 in 256 rewired | 16 | 32 (32 to 32) | 0 of 5 | 0 of 5 | 0.950 | 0.970 |" in text
    assert "2.00 (2.00) | 16.0 (16.0) |" in text
    broken = D.judged(healed, criterion)
    assert list(broken["broken"]) == ["D3"] and broken["broken"]["D3"][0]["start"] == "one_in_256"
    text = T.render(broken, criterion, "runs.json")
    assert "**Failing: D3.**" in text and "## Where a prediction fails" in text
    assert "* **D3**, the law's own moves, zero temperature, 250 sweeps, N=4,096, 1 in 256 rewired: 5 of 5 seeds at the torus's energy" in text


def test_the_criterion_names_its_seeds_its_arms_and_its_bands_before_any_of_them_is_run():
    criterion = T.criterion()
    assert len(set(criterion["seeds"])) == 5 and tuple(criterion["predictions"]) == tuple(f"D{i}" for i in range(1, 10))
    assert criterion["ladder"] == [None, 256, 64, 16, 4, 1]
    wanted = T.jobs(criterion)
    assert len(wanted) == 90 and len({(n, way, D.temperature(beta), sweeps, seed) for n, way, beta, sweeps, seed, _ in wanted}) == 90
    assert sum(1 for job in wanted if job[5]) == 6, "the probes read the ladder's first seed, both ways, three sizes"
    assert wanted[0][0] == 1024 and wanted[-1][0] in (4096, 16384), "the cheap runs first"
    assert {D.temperature(job[2]) for job in wanted} == {"1", "2", "4", "8", "zero"}, "four temperatures beside zero"
    assert set(criterion["bands"]) == {"kept_at_beta_2_differ_at_most_a_node", "melted_differ_above_a_node",
                                       "spread_from_one_in_16_at_least", "forgotten_within", "from_empty_below",
                                       "plain_d_s_within", "plain_radius_within", "radius_one_in_256_below",
                                       "walk_keeps_energy_share_at_least"}
    assert "seeds 5 and 6" in criterion["committed_before"], "what was tried while the harness was written is said"
    assert set(criterion["ways"]) == set(D.WAYS)
    assert json.loads((ROOT / "graph_scale_dynamics" / "resources" / "readings" / D.LAW_FILE).read_text(encoding="utf-8"))


def test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree():
    criterion = T.criterion()
    held = ROOT / "graph_scale_dynamics" / "resources" / "readings"
    records = json.loads((held / "damaged_torus_1_runs.json").read_text(encoding="utf-8"))["records"]
    wanted = {(n, way, D.temperature(beta), sweeps, seed) for n, way, beta, sweeps, seed, _ in T.jobs(criterion)}
    assert {T.key_of(record) for record in records} == wanted and len(records) == 90, (
        "the file holds the criterion's runs, every one and no other")
    judged = D.judged(records, criterion)
    assert judged == json.loads((held / "damaged_torus_1_judged.json").read_text(encoding="utf-8"))
    page = (ROOT / "docs" / "readings" / "damaged_torus_1_judged.md").read_text(encoding="utf-8")
    assert page == T.render(judged, criterion, "damaged_torus_1_runs.json")
    assert judged["failing"] == ["D1", "D8"] and judged["not_read"] == [] and not judged["passes"], (
        "two predictions fail on the criterion's runs, and the page says which")
    assert all(m["largest_ending_nearer"] is None and m["largest_mended_whole"] is None for m in judged["mended"]), (
        "no damage is mended by either way of moving at any temperature")
    kept = next(r for r in records if T.key_of(r) == (1024, D.OWN, "2", 250, criterion["seeds"][1]))
    again = D.run_one(kept["n"], kept["seed"], kept["way"], kept["beta"], kept["sweeps"], criterion["ladder"])
    assert again["chains"] == kept["chains"], "a run of the file, run again, is the same"
