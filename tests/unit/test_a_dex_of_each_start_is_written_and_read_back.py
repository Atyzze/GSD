from __future__ import annotations

import gzip
import json

import pytest

from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import dex3 as X
from graph_scale_dynamics.operations import dex_contracts as DC
from graph_scale_dynamics.research import certificate_audit as A
from graph_scale_dynamics.scaleflow.engine_door import simulate_of
from tests.unit.test_a_dex_carries_its_calibration_table_and_reads_as_before import _second


def _chain(law: str, n: int, seed: int, chain: str, **verdict) -> dict:
    return {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": chain, "ran": True, "campaign_id": "1",
            "certified": verdict.pop("certified", False), "refused": verdict.pop("refused", "AT_CEILING"), **verdict}


def _with_chains(found: dict, rows: list[dict]) -> dict:
    return dict(found, **{D.CHAINS: gzip.compress("".join(json.dumps(row) + "\n" for row in rows).encode())})


ROWS = [_chain("a", 256, seed, "empty", refused_alone=None, held_by=None) for seed in (0, 1, 2)] + [
    _chain("a", 256, seed, "fcc", refused_alone="AT_CEILING", held_by=["STATIONARITY_DRIFT"]) for seed in (0, 1)] + [
    _chain("a", 256, 2, "fcc", refused_alone=None)] + [
    _chain("b", 64, 0, "square", certified=True, refused=None)]


def test_a_dex_of_contract_4_is_written_and_read_back_with_each_start_s_verdict():
    found = _with_chains(_second(), ROWS)
    packed = X.pack(found, None, contract=DC.EACH_START)
    manifest = json.loads(packed[X.MANIFEST])
    assert manifest["contract"] == "gsd-dex-4" and X.STARTS in manifest["tables"]
    assert manifest["root_sha256"] == X.manifest_hash(manifest), "rooted, as the rooted 3"
    read = X.unpack(packed, wanted={D.NAME, D.CHAINS, D.STARTS})
    starts = {(row["law"], row["n"], row["start"]): row for row in D._rows(read[D.STARTS])}
    assert starts[("a", 256, "empty")] == {"law": "a", "n": 256, "start": "empty", "seeds": 3, "certified": 3,
                                           "refused": None, "ends": {}}
    assert starts[("a", 256, "fcc")]["refused"] == "AT_CEILING" and starts[("a", 256, "fcc")]["ends"] == {
        "AT_CEILING": 2}
    assert starts[("b", 64, "square")]["certified"] == 1, "a row from before 1020 reads by its seed's verdict"
    assert list(D._rows(read[D.CHAINS])) == ROWS, "every chain run kept as it was written"
    assert json.loads(read[D.NAME]) == json.loads(X.unpack(X.pack(found, None))[D.NAME])


def test_a_dex_of_contract_4_is_one_the_one_reader_reads(tmp_path):
    packed = X.pack(_with_chains(_second(), ROWS), None, contract=DC.EACH_START)
    folder = tmp_path / "dex_each_start"
    folder.mkdir()
    for member, raw in packed.items():
        (folder / member).parent.mkdir(parents=True, exist_ok=True)
        (folder / member).write_bytes(raw)
    files = D.files(folder)
    assert D.STARTS in files and D.NAME in files and D.CHAINS in files


def test_a_dex_of_contract_4_with_a_table_its_manifest_does_not_name_is_refused():
    packed = X.pack(_with_chains(_second(), ROWS), None, contract=DC.EACH_START)
    manifest = json.loads(packed[X.MANIFEST])
    manifest["tables"].pop(X.STARTS)
    manifest["root_sha256"] = X.manifest_hash(manifest)
    packed[X.MANIFEST] = json.dumps(manifest).encode()
    assert X.unpack(packed, wanted={D.NAME})[D.NAME], "with no table of the starts it is the rooted 3 of before 1020"
    assert D.STARTS not in X.unpack(packed, wanted={D.NAME, D.STARTS})
    assert DC.written_as("4") == DC.EACH_START and DC.EACH_START in DC.every()


def test_the_certificate_audit_reads_each_start_on_its_own():
    pytest.importorskip("gsd_engine_rs")
    spec = A.spec_187()
    law = A.er_law(A.er_c0(256, 4.0))
    found = A.run_once(law, 256, 3, 64, spec, simulate_of("rust"))
    alone = found["alone"]
    assert set(alone) >= {"empty", "given"}, "every start the seed ran"
    if found["reason"] in ("completed", "frozen"):
        assert all(verdict["certified"] for verdict in alone.values()), "a certified seed certifies every start"
    for verdict in alone.values():
        assert verdict["certified"] or verdict["why"] or verdict["checks"] < 2, "a start refused on its own says why"
