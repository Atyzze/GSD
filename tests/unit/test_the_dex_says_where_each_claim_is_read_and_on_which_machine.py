from __future__ import annotations

import json
import shutil

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.observability import law_score as L
from graph_scale_dynamics.observability import score_board
from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import dex_claims as C
from graph_scale_dynamics.operations import hosts as H

H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}}]}
SHA, OTHER = "a" * 64, "b" * 64


def _law(beta: float) -> tuple[str, dict]:
    spec = dsl.normalize(dict(H12, dynamics=dict(H12["dynamics"], beta=beta)))
    return dsl.fingerprint(spec), spec


def _seen(score, top, science=SHA, source="s"):
    return {"source": source, "study": "178", "code": None, "score": score, "top_n": top, "science": science}


def test_a_claim_is_the_smallest_size_a_score_was_recorded_at_under_the_dex_s_science():
    entry = {"seen": [_seen(38, 65536), _seen(13, 16384), _seen(12, 16384, source="t"), _seen(40, 4096, OTHER),
                      _seen(0, 4096), _seen(27, None)]}
    claim = C.claim_of(entry, SHA)
    assert claim["n"] == 16384 and claim["scores"] == [12, 13], "the first size its score can be read again"
    assert claim["deepest"] == {"n": 65536, "scores": [38]}
    assert C.claim_of({"seen": [_seen(0, 16384), _seen(9, 16384, OTHER)]}, SHA) is None, (
        "no score above zero under this science: nothing to read again")
    carried = [{"probes_from": {"d_s": {"n": 256, "start": "cubic"}}},
               {"probes_from": {"d_s": {"n": 64, "start": "square"}, "d_B": {"n": 4096, "start": "cubic"}}}]
    assert C.claim_of({"seen": []}, SHA, carried) == {
        "probes_from": {"d_s": {"n": 64, "start": "square"}, "d_B": {"n": 4096, "start": "cubic"}}}


def test_the_first_size_each_probe_reads_at_is_found_on_any_start():
    block = {"mean": 2.0, "seeds": 3, "of": 3}
    chains = {"rungs": [{"n": 64, "empty": {"d_s": None}, "random": {"d_s": None}},
                        {"n": 256, "empty": {"d_s": None}, "more_given": {"cubic": {"d_s": block, "d_V": block}}},
                        {"n": 1024, "empty": {"d_s": block, "d_w": block}}]}
    assert C.probes_from(chains) == {"d_s": {"n": 256, "start": "cubic"}, "d_V": {"n": 256, "start": "cubic"},
                                     "d_w": {"n": 1024, "start": "empty"}}


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")
def test_the_dex_carries_each_claim_each_zone_s_size_and_the_hosts_through_every_merge(tmp_path):
    a, a_spec = _law(0.188203)
    b, b_spec = _law(0.3)
    cpu = {"cpu": "AMD Ryzen 9 9950X 16-Core Processor", "logical_cpus": 32, "physical_cores": 16,
           "memory_bytes": 96 * 2 ** 30, "machine": "x86_64", "system": "Linux"}
    host = H.host_id(cpu)
    part = {"name": "study 178's folder", "kind": D.OWN, "study": "178", "science": {"sha256": SHA},
            "laws": {a: {"law": a, "spec": a_spec, "codes": ["S178-C15-G1"], "seen": [_seen(13, 16384, source="x")],
                         "verified": [], "claim": {"probes_from": {"d_s": {"n": 1024, "start": "empty"}}}},
                     b: {"law": b, "spec": b_spec, "codes": ["S178-C15-G2"], "seen": [_seen(38, 65536, source="x")],
                         "verified": []}},
            "regions": [{"study": "178", "number": 1, "name": "Z1", "zones": [{"centre": b, "held_to": 16384}],
                         "holders": [b]}],
            "chains": [{"law": a, "n": 64, "seed": 0, "replicate": 0, "chain": "empty", "init": "empty", "moves": 9,
                        "seconds": 0.4, "science": SHA, "source": "x", "host": host}],
            "rungs": [], "hosts": {host: dict(cpu, first_seen_utc="2026-11-28T16:00:00Z")}, "sources": []}
    dex = D.merge([part], science={"sha256": SHA}, made_by={"study": "178"})
    by = {e["law"]: e for e in dex["laws"]}
    assert by[a]["claim"]["n"] == 16384 and by[a]["claim"]["probes_from"]["d_s"]["n"] == 1024
    assert dex["regions"][0]["zones"][0]["verify_to"] == 65536, "a zone is read again to its centre's claim"
    assert D.document(dex)["counts"]["claims"] == 2 and D.document(dex)["counts"]["hosts"] == 1
    back = D.read_part(D.write(dex, tmp_path, "178"))
    assert back["hosts"][host]["cpu"] == cpu["cpu"] and back["chains"][0]["host"] == host
    assert back["laws"][a]["claim"]["n"] == 16384
    again = D.merge([back], science={"sha256": SHA}, made_by={"study": "179"})
    assert again["hosts"] == dex["hosts"] and {e["law"]: e for e in again["laws"]}[a]["claim"] == by[a]["claim"]
    said = json.dumps(D.readme())
    assert "never science" in said and "`claim`" in said and "`hosts`" in said
    assert "host" not in json.dumps(D.like(back["chains"][0])), "a timing's host is never part of what a run must reproduce"


class _Flags:
    def __init__(self):
        self.flags = {}

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value


def test_the_host_is_noted_once_and_again_only_when_it_changes(tmp_path):
    cpuinfo = tmp_path / "cpuinfo"
    cpuinfo.write_text("processor\t: 0\nmodel name\t: AMD Ryzen 9 9950X 16-Core Processor\n")
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal:       96468992 kB\n")
    found = H.descriptor(cpuinfo=str(cpuinfo), meminfo=str(meminfo))
    assert found["cpu"] == "AMD Ryzen 9 9950X 16-Core Processor" and found["memory_bytes"] == 96468992 * 1024
    repo = _Flags()
    first = H.note(repo, now=0.0, found=found)
    assert first is not None and H.note(repo, now=1.0, found=found) is None, "the same machine: nothing new"
    moved = H.note(repo, now=2.0, found=dict(found, cpu="Apple M4 Max"))
    seen = H.history(repo)
    assert [e["id"] for e in seen] == [first["id"], moved["id"]]
    assert H.at(seen, "1999-01-01T00:00:00Z") == first["id"], "a chain before the first note: the first machine"
    assert H.at(seen, "2999-01-01T00:00:00Z") == moved["id"]
    assert "Apple M4 Max" in H.words(H.table(seen)[moved["id"]])


def test_a_law_not_yet_read_at_16384_keeps_the_size_it_was_read_to():
    found = {"scores": {}, "zeros": ["a"], "after": "", "complete": False}
    zero = score_board.of(found, "a", 4096)
    assert zero["score"] == 0 and zero["top_n"] == 4096 and zero["top_n"] < L.LADDER[2], (
        "the page says not yet at 16,384, not that no probe settles")
    assert score_board.of(found, "a")["top_n"] is None
