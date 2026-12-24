from __future__ import annotations

import json

import pytest

from graph_scale_dynamics.reporting.study_bundle import INDEX_NAME, bundles_dir, read_index
from graph_scale_dynamics.services.api import readings_route, study_route
from tests.support import dashboard_servers as D


def _bundle(base, stem: str, size: int) -> dict:
    folder = bundles_dir(base)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{stem}.zip").write_bytes(b"z" * size)
    (folder / f"{stem}.gate_trees.svg").write_bytes(b"<svg/>")
    (folder / f"{stem}.classify_maps.svg").write_bytes(b"<svg></svg>")
    return {"filename": f"{stem}.zip", "svg": f"{stem}.gate_trees.svg", "maps": f"{stem}.classify_maps.svg",
            "built_utc": stem}


def test_a_listed_bundle_its_gate_trees_and_its_row_are_removed(tmp_path):
    rows = [_bundle(tmp_path, "study_252_2026-09-30T00-34-35Z", 100), _bundle(tmp_path, "study_252_2026-09-26T23-19-00Z", 40)]
    (bundles_dir(tmp_path) / INDEX_NAME).write_text(json.dumps({"bundles": rows}))
    out = study_route.delete(tmp_path, "study_252_2026-09-26T23-19-00Z.zip")
    assert out == {"deleted": "study_252_2026-09-26T23-19-00Z.zip", "freed_bytes": 57, "left": 1}, (
        "the archive, its gate trees and its Classify maps (559)")
    assert [b["filename"] for b in read_index(tmp_path)["bundles"]] == ["study_252_2026-09-30T00-34-35Z.zip"]
    left = sorted(p.name for p in bundles_dir(tmp_path).iterdir())
    assert left == [INDEX_NAME, "study_252_2026-09-30T00-34-35Z.classify_maps.svg",
                    "study_252_2026-09-30T00-34-35Z.gate_trees.svg", "study_252_2026-09-30T00-34-35Z.zip"]


def test_a_bundle_since_578_goes_with_its_pages(tmp_path):
    folder = bundles_dir(tmp_path)
    folder.mkdir(parents=True)
    stem = "study_252_2026-10-03T12-40-00Z"
    sizes = {"zip": 30, "explorer.html": 7, "gate_trees.html": 5, "index.html": 3, "advice.json": 2}
    for suffix, size in sizes.items():
        (folder / f"{stem}.{suffix}").write_bytes(b"x" * size)
    row = {"filename": f"{stem}.zip", "explorer": f"{stem}.explorer.html", "gates": f"{stem}.gate_trees.html",
           "front": f"{stem}.index.html", "advice": f"{stem}.advice.json", "built_utc": stem}
    keep = _bundle(tmp_path, "study_252_2026-09-30T00-34-35Z", 100)
    (folder / INDEX_NAME).write_text(json.dumps({"bundles": [row, keep]}))
    out = study_route.delete(tmp_path, f"{stem}.zip")
    assert out == {"deleted": f"{stem}.zip", "freed_bytes": sum(sizes.values()), "left": 1}
    assert not [p for p in folder.iterdir() if p.name.startswith(stem)], "every file beside it goes"
    assert (folder / "study_252_2026-09-30T00-34-35Z.gate_trees.svg").is_file(), "another bundle's picture stays"


def test_its_explorer_goes_with_it(tmp_path):
    row = _bundle(tmp_path, "study_253_x", 10)
    (bundles_dir(tmp_path) / "study_253_x.explorer.html").write_bytes(b"<!doctype html>")
    row["explorer"] = "study_253_x.explorer.html"
    (bundles_dir(tmp_path) / INDEX_NAME).write_text(json.dumps({"bundles": [row]}))
    assert study_route.delete(tmp_path, "study_253_x.zip")["freed_bytes"] == 10 + 6 + 11 + 15
    assert sorted(p.name for p in bundles_dir(tmp_path).iterdir()) == [INDEX_NAME]


def test_its_front_page_and_advice_go_with_it(tmp_path):
    row = _bundle(tmp_path, "study_253_y", 10)
    (bundles_dir(tmp_path) / "study_253_y.index.html").write_bytes(b"<!doctype html>")
    (bundles_dir(tmp_path) / "study_253_y.advice.json").write_bytes(b"{}")
    row.update(front="study_253_y.index.html", advice="study_253_y.advice.json")
    (bundles_dir(tmp_path) / INDEX_NAME).write_text(json.dumps({"bundles": [row]}))
    assert study_route.delete(tmp_path, "study_253_y.zip")["freed_bytes"] == 10 + 6 + 11 + 15 + 2
    assert sorted(p.name for p in bundles_dir(tmp_path).iterdir()) == [INDEX_NAME]


def test_only_a_file_the_index_lists_can_be_deleted(tmp_path):
    rows = [_bundle(tmp_path, "study_252_x", 10)]
    (bundles_dir(tmp_path) / INDEX_NAME).write_text(json.dumps({"bundles": rows}))
    (tmp_path / "keep.txt").write_text("the folder's own file")
    for name in ("not_listed.zip", "../keep.txt", "", INDEX_NAME):
        with pytest.raises(KeyError):
            study_route.delete(tmp_path, name)
    assert (tmp_path / "keep.txt").is_file() and (bundles_dir(tmp_path) / "study_252_x.zip").is_file()


def test_the_route_is_the_admin_only_readings_dispatch(tmp_path, monkeypatch):
    from graph_scale_dynamics.services.api import main as api_main
    assert readings_route.handles(["api", "study-bundles", "delete"])
    monkeypatch.setattr(readings_route.study_route, "REPORT_ROOT", readings_route.study_route.REPORT_ROOT)
    api_main.build_handler("unused", str(tmp_path / "var" / "blobs"), "t", 0)
    assert readings_route.study_route.REPORT_ROOT == (tmp_path / "var" / "reports").resolve()


def test_a_log_kept_in_export_is_listed_with_its_time_served_from_there_and_deleted_there(tmp_path, monkeypatch):
    from graph_scale_dynamics.reporting import study_bundle
    base = tmp_path / "var" / "reports"
    bundles_dir(base).mkdir(parents=True)
    (tmp_path / "export").mkdir()
    log, older = "log_199_a.zip", _bundle(base, "log_199_b", 10)
    (tmp_path / "export" / log).write_bytes(b"z" * 30)
    (tmp_path / "export" / "dex_199_a.zip").write_bytes(b"dex")
    rows = [{"filename": log, "folder": "export", "seconds": 12.7}, dict(older, steps=[{"step": "tables", "seconds": 3.0}, {"step": "archive", "seconds": 1.5}]),
            {"filename": "log_199_c.zip", "folder": "export"}]
    (bundles_dir(base) / INDEX_NAME).write_text(json.dumps({"bundles": rows}))
    assert [(one["filename"], one["seconds"], one["there"]) for one in study_bundle.listed(base)] == [(log, 12.7, True), ("log_199_b.zip", 4.5, True), ("log_199_c.zip", None, False)]
    found = D.serve(monkeypatch, tmp_path, reports=base)
    try:
        assert D.ask(found.web, f"/reports/study/bundles/{log}")[:2] == (200, "z" * 30) and D.ask(found.web, "/reports/study/bundles/log_199_b.zip")[:2] == (200, "z" * 10)
        for name in ("dex_199_a.zip", "log_199_c.zip", "..%2F..%2F..%2F..%2Fexport%2Fdex_199_a.zip"):
            assert D.ask(found.web, f"/reports/study/bundles/{name}")[0] == 404, "only what the list names is served"
    finally:
        D.stop(found)
    assert study_route.delete(base, log) == {"deleted": log, "freed_bytes": 30, "left": 2} and not (tmp_path / "export" / log).exists()
    assert study_route.delete(base, "log_199_c.zip")["freed_bytes"] == 0 and (tmp_path / "export" / "dex_199_a.zip").is_file()
