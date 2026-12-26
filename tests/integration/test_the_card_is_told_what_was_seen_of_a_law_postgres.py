from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from tests.integration.test_a_law_written_by_hand_is_kept_run_from_its_starts_and_filmed_postgres import _cubic, folder  # noqa: F401

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")


def _asked(monkeypatch, repo, path):
    from graph_scale_dynamics.services.api import focus_route

    class Held:
        def __enter__(self):
            return repo

        def __exit__(self, *_a):
            return False
    said = []
    monkeypatch.setattr(focus_route, "Repo", lambda _path: Held())
    focus_route.get(SimpleNamespace(path=path, _json=lambda body, status=200: said.append((status, json.loads(json.dumps(body))))), "db", path.split("?")[0].strip("/").split("/"))
    return said[-1]


def test_the_runs_of_a_law_are_counted_as_they_begin_and_end_without_those_from_the_grid(folder, monkeypatch):  # noqa: F811
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import law_seen as L
    from graph_scale_dynamics.services.api import focus_route
    repo, base = folder
    law = dsl.fingerprint(_cubic())
    focus_route.act(repo, {"do": "craft", "from": base, "spec": _cubic()})
    assert _asked(monkeypatch, repo, f"/api/focus/seen?law={law}") == (200, {"contract": L.CONTRACT, "law": law, "ran": L.NEVER, "surfaces": None}), "runs that only wait are no runs yet"
    repo.conn.execute("UPDATE jobs SET status='leased' WHERE candidate_id=? AND start='bcc'", (law,))
    repo.conn.execute("UPDATE jobs SET status='done' WHERE candidate_id=? AND start IN ('empty','given','square')", (law,))
    sizes = sorted(int(row["n"]) for row in repo.conn.execute("SELECT DISTINCT n FROM jobs WHERE candidate_id=?", (law,)).fetchall())
    ran = {"ended": {str(n): 2 for n in sizes}, "from_the_grid": len(sizes), "under_way": len(sizes)}
    assert _asked(monkeypatch, repo, f"/api/focus/seen?law={law}")[1]["ran"] == ran
    status, every = _asked(monkeypatch, repo, "/api/focus/seen")
    assert status == 200 and every["contract"] == L.FOLDER_CONTRACT and every["laws"][law]["ran"] == ran
    assert _asked(monkeypatch, repo, f"/api/focus/law?law={law}")[1]["ran"] == ran, "the page of a law is told the same"
