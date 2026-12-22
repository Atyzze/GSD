from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.calibration import contract as C
from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import dex3 as X
from graph_scale_dynamics.reporting import science_contract

ROOT = Path(__file__).resolve().parents[2]
SHIPPED = ROOT / C.DURABLE_DIR / C.SEED_TABLE_NAME
HOST = "0ffb4c1e3a1e"


def _gz(rows) -> bytes:
    return D._gz(rows)


def _second(table: bytes | None = None) -> dict[str, bytes]:
    science = {"sha256": "s" * 64, "calibration_cells_sha256": science_contract.cells_sha256(table) if table else "x"}
    law = {"spec": {"terms": []}, "codes": ["S1-C1-G1"], "seen": [], "verified": [], "role": "member"}
    document = {"contract": D.CONTRACT, "made_utc": "2026-12-03T00:00:00Z", "science": science,
                "made_by": {"study": "1", "host": HOST}, "classes": {"found": {}},
                "zones": [{"zone": 1, "key": "k1", "status": "mapped", "laws": {"a" * 64: law, "b" * 64: law}},
                          {"zone": 2, "key": "k2", "status": "not mapped", "laws": {"c" * 64: law}}]}
    readings = [{"law": "a" * 64, "n": 64, "seed_list": [0, 1], "d_s": 1.5, "source": "s1", "campaign_id": "1",
                 "here": True, "hosts": [HOST], "science": "s", "study": "1", "via": "v", "zone": 1},
                {"law": "a" * 64, "n": 64, "seed_list": [0, 1], "d_s": 1.5, "source": "s2", "campaign_id": "2",
                 "here": False, "hosts": [], "science": "s", "study": "0", "via": "w", "zone": 1},
                {"law": "c" * 64, "n": 256, "seed_list": [0], "d_s": None, "source": "s1", "campaign_id": "1",
                 "here": True, "hosts": [], "science": "s", "study": "1", "via": "v", "zone": 2, "folder": "f"}]
    chains = [{"law": "a" * 64, "n": 64, "seed": 0, "chain": "empty", "moves": 10, "seconds": 0.5},
              {"law": "c" * 64, "n": 256, "seed": 0, "chain": "square", "moves": 20, "again": [{"source": "x"}]}]
    return {D.NAME: json.dumps(document, sort_keys=True, indent=1).encode("utf-8"), D.READINGS: _gz(readings),
            D.CHAINS: _gz(chains), D.EXECUTIONS: _gz([{"key": "e1", "engine": "rs"}])}


def _same(a: dict[str, bytes], b: dict[str, bytes]) -> None:
    assert sorted(a) == sorted(b)
    for name in a:
        if name.endswith(".json"):
            assert json.loads(a[name]) == json.loads(b[name]), name
        else:
            assert list(D._rows(a[name])) == list(D._rows(b[name])), name


def test_contract_3_holds_every_field_of_contract_2_and_one_row_a_distinct_reading():
    found = _second()
    third = X.pack(found, None)
    _same(found, X.unpack(third))
    manifest = X.checked(third)
    assert manifest["contract"] == X.CONTRACT and manifest["document_contract"] == D.CONTRACT
    assert manifest["tables"][X.READINGS]["rows"] == 2 and manifest["tables"][X.READING_ROWS]["rows"] == 3
    assert manifest["tables"][X.CHAIN_RUNS]["layout"] == "columns"
    assert manifest["calibration"] is None


def test_a_table_moved_in_the_dex_is_refused_by_its_hash():
    third = X.pack(_second(), None)
    rows = X.table_rows(third, json.loads(third[X.MANIFEST]), X.LAWS)
    rows[0]["law"] = "d" * 64
    third[X.LAWS] = X.gzipped(b"".join(X.line(row) for row in rows))
    try:
        X.checked(third)
    except ValueError as exc:
        assert "laws.ndjson.gz" in str(exc)
    else:
        raise AssertionError("a changed table was read")


def _folder(base: Path, third: dict[str, bytes], name: str = "dex_1_2026-12-03T00-00-00Z") -> Path:
    top = base / name
    for member, payload in third.items():
        (top / member).parent.mkdir(parents=True, exist_ok=True)
        (top / member).write_bytes(payload)
    return top


def test_a_folder_reads_a_contract_3_dex_as_it_reads_contract_2(tmp_path):
    table = SHIPPED.read_bytes()
    found = _second(table)
    third = X.pack(found, table)
    folder = _folder(tmp_path / "import", third)
    assert D.is_dex_path(folder) and X.is_folder(folder)
    _same({name: payload for name, payload in found.items()}, D.files(folder, D.DEX_FILES))
    assert D.table_in(folder) == table
    assert D.manifest_in(folder)["calibration"]["matches_the_science"] is True
    part = D.read_part(folder)
    assert [zone["zone"] for zone in part["zones"]] == [1, 2] and part["contract"] == D.CONTRACT


def test_a_dex_archive_of_contract_3_is_read_whole_and_converted_back(tmp_path):
    table = SHIPPED.read_bytes()
    found = _second(table)
    third = X.pack(found, table)
    order = [X.MANIFEST] + [name for name in third if name != X.MANIFEST]
    archive = D.archives.write(tmp_path / "dex_1_2026-12-03T00-00-00Z.zip",
                         [(f"dex_1_2026-12-03T00-00-00Z/{name}", third[name]) for name in reversed(order)])
    _same(found, D.files(archive, D.DEX_FILES))
    back = D.converted(archive, tmp_path / "back", contract=D.CONTRACT)
    _same(found, D.files(back, D.DEX_FILES))
    assert D.manifest_in(back) is None and D.table_in(back) is None
    again = D.converted(back, tmp_path / "again", contract=X.CONTRACT, table=table)
    assert D.table_in(again) == table


def test_a_fresh_folder_installs_the_table_its_dex_carries_without_measuring_a_cell(tmp_path, monkeypatch):
    from tests.support.calibration_table import skip_if_recalibration_owed
    skip_if_recalibration_owed()
    from graph_scale_dynamics.calibration import adopt, suite
    from graph_scale_dynamics.operations import dex_table as from_dex

    def refuse(*_, **__):
        raise AssertionError("a calibration cell was measured")

    monkeypatch.setattr(suite, "run_suite", refuse)
    monkeypatch.setattr(adopt, "verify_and_adopt", refuse)
    monkeypatch.setattr(adopt, "spot_check", refuse)
    monkeypatch.setattr(from_dex, "this_host", lambda: HOST)
    here = tmp_path / "main"
    (here / C.DURABLE_DIR).mkdir(parents=True)
    table = SHIPPED.read_bytes()
    _folder(here / "import", X.pack(_second(table), table))
    lines: list[str] = []
    status = suite.ensure_calibration(root=here, var=here / "var", log=lines.append, profile=C.PROFILE_FULL)
    assert status["table_source"] == from_dex.SOURCE and status["dex_same_host"] is True
    assert status["computed"] == 0 and "spot_check" not in status
    installed = (here / C.DURABLE_DIR / C.DURABLE_NAME).read_bytes()
    assert science_contract.cells_sha256(installed) == science_contract.cells_sha256(table)
    assert any("no cell is measured" in line for line in lines), lines


def test_a_dex_made_on_another_host_model_is_spot_checked(tmp_path, monkeypatch):
    from graph_scale_dynamics.operations import dex_table as from_dex
    here = tmp_path / "main"
    table = SHIPPED.read_bytes()
    _folder(here / "import", X.pack(_second(table), table))
    monkeypatch.setattr(from_dex, "this_host", lambda: "another")
    found = from_dex.candidates(here / "var")
    assert [entry["same_host"] for entry in found] == [False] and found[0]["made_on"] == HOST
    _folder(here / "import", X.pack(_second(), table), name="dex_2_2026-12-03T00-00-00Z")
    assert len(from_dex.candidates(here / "var")) == 1, "a table whose cells are not the dex's science is no candidate"
