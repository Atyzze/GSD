from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools import behaviour_reading as T

ROOT = Path(__file__).resolve().parents[2]


def _table() -> bytes:
    from graph_scale_dynamics import calibration
    return Path(calibration.durable_artifact_path(None)).read_bytes()


def test_the_tree_s_own_table_is_the_one_a_bundle_made_on_it_carries():
    assert T.table_refusal("a bundle", _table()) is None
    assert T.table_refusal("a bundle of before the table was carried", None) is None


def test_a_bundle_read_on_another_table_is_refused_with_both_hashes():
    table = json.loads(_table())
    key = sorted(table["cells"])[0]
    table["cells"][key] = dict(table["cells"][key], moved=True)
    why = T.table_refusal("study_x", json.dumps(table).encode("utf-8"))
    assert why is not None and "is not the one study_x was read on" in why and "install the table study_x carries" in why
    with pytest.raises(ValueError, match="is not the one study_x was read on"):
        T.on_its_table("study_x", json.dumps(table).encode("utf-8"))


def test_a_tree_with_no_table_in_force_reads_no_bundle(tmp_path, monkeypatch):
    from graph_scale_dynamics import calibration
    monkeypatch.setattr(calibration, "durable_artifact_path", lambda root=None: tmp_path / "probe_calibration.json")
    why = T.table_refusal("study_x", _table_of(ROOT))
    assert why is not None and "no calibration table in force" in why and "kept and another would be other words" in why
    (tmp_path / "probe_calibration.json").write_text(json.dumps({"contract": "another", "cells": {}}))
    assert "no calibration table in force" in T.table_refusal("study_x", None), "a table of another contract is none"


def _table_of(root: Path) -> bytes:
    return (root / "calibration" / "seed_table.json").read_bytes()


def test_the_words_of_dex_194_s_reader_rest_on_the_references_the_table_gives():
    from graph_scale_dynamics.observability import conditions as C
    refs = C.references()
    assert sorted(refs) == ["bcc", "cubic", "fcc", "honeycomb", "square", "tesseract", "triangular"]
    read = {"d_s": 3.9, "d_V": 3.9}
    assert C.own("tesseract", read, 64, refs={}) is True, "with no reference the whole dimension is the bar: 4"
    held = refs["tesseract"][4096]
    apart = {probe: value + 0.3 for probe, value in held.items()}
    assert C.own("tesseract", dict(held), 4096, refs=refs) is True and C.own("tesseract", apart, 4096, refs=refs) is False
