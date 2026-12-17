from __future__ import annotations

import json

from graph_scale_dynamics.observability import central_held as CH
from graph_scale_dynamics.observability import measurement_register as R
from graph_scale_dynamics.research import own_space_healing as H
from graph_scale_dynamics.research import own_space_screen as S


def _torus(side: int) -> list[tuple[int, int]]:
    out = []
    for i in range(side):
        for j in range(side):
            node = i * side + j
            out += [(node, i * side + (j + 1) % side), (node, ((i + 1) % side) * side + j)]
    return out


def _recording(simulate, seen: list):
    def run(law, n, seed, **kw):
        seen.append(kw.get("target_sweeps"))
        return simulate(law, n, seed, **kw)
    return run


def test_ten_times_longer_resumes_the_chain_at_2500_and_the_first_two_lengths_read_as_they_did():
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    seen_two, seen_three = [], []
    two = H.continued(H.gas(), 64, 3, _torus(8), simulate=_recording(simulate_of("python"), seen_two), label="a")
    three = H.continued(H.gas(), 64, 3, _torus(8), simulate=_recording(simulate_of("python"), seen_three), label="a",
                        lengths=H.THREE)
    assert seen_two == [None, H.LONG] and seen_three == [None, H.LONG, H.LONGEST], (
        "each length runs on from the one before it, one chain")
    for length in H.LENGTHS:
        assert three[length]["edges"] == two[length]["edges"] and three[length]["energy"] == two[length]["energy"], (
            "the third length changes nothing the first two read, to the bit")
    assert set(three) - {"seconds"} == set(H.THREE)


def test_the_probes_are_read_at_each_length_named_and_the_words_carry_three_lengths():
    from graph_scale_dynamics.services.worker.engine_registry import simulate_of
    probed = []

    def read(n, edges, seed, name, probes=True):
        probed.append(probes)
        return {"mean_degree": 2 * len(edges) / n, "giant": 1.0}
    record = H.run_start(H.gas(), 64, 3, "square", _torus(8), simulate=simulate_of("python"), engine="python",
                         damages=[(H.NONE, 1)], read=read, probes_at=(H.LONG, H.LONGEST), lengths=H.THREE)
    assert set(record["whole"]) == {H.AT_START, "250", "2500", "25000"}
    assert probed.count(True) == 4 and probed.count(False) == 4, "probes at 2,500 and 25,000, readouts elsewhere"
    cells = H.words([dict(record, seed=s) for s in (3, 4)], damages=[(H.NONE, 1)], lengths=H.THREE)
    assert [c["length"] for c in cells] == list(H.THREE)
    rows = [dict(record, law="l", n=64, start="square", seed=s) for s in (3, 4)]
    summary = S.summary_of(rows, damages=[(H.NONE, 1)], lengths=H.THREE)
    assert len(summary[0]["words"]["none_1"]) == 3 and S.longer_summary_of(rows, damages=[(H.NONE, 1)]) == summary


def test_the_register_asks_it_of_the_central_laws_as_an_entry_of_its_own_with_its_own_version():
    needs = {need["name"]: need for need in CH.required()}
    first, longer = needs["healing of the law's own space"], needs["healing of the law's own space, ten times longer"]
    assert first["version"] == f"{H.CONTRACT}+{H.CRITERION.removesuffix('.json')}", "the readings held stay held"
    assert longer["version"] == first["version"] + "+25000" and longer["sizes"] == [1024, 4096] and longer["seeds"] == 3
    assert CH.function_of(longer["reads"]) is S.of_longer_envelope and CH.function_of(longer["said"]) is S.longer_summary_of
    assert [s["step"] for s in R.steps()][-2:] == ["heal", "heal longer"], "the Dex page draws it as a step after heal"
    assert json.dumps(longer)
