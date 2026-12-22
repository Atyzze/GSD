from __future__ import annotations

import pytest

from tests.support.class_dex import dex

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")


def test_the_class_list_and_pages_are_kept_and_a_stale_page_goes(isolated_postgres_schema):
    from graph_scale_dynamics.classes import pages
    from graph_scale_dynamics.db.repo import Repo, init_db

    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        assert pages.listing(repo)["classes"] == [] and pages.listing(repo)["digest"] is None
        repo.put_study_state(f"{pages.PAGE}:99", "{}")
        pages.kept(repo, dex())
        keys = sorted(row["key"] for row in repo.conn.execute("SELECT key FROM study_state").fetchall())
        assert keys == [pages.LIST, f"{pages.PAGE}:1", f"{pages.PAGE}:2"], "a class no longer in the dex loses its page"
        found = pages.listing(repo)
        assert [row["number"] for row in found["classes"]] == [1, 2] and found["digest"]
        assert pages.listing(repo, since=found["digest"]) == {"contract": pages.CONTRACT, "unchanged": True, "digest": found["digest"]}
        assert pages.page(repo, "1")["laws"] == 12 and pages.page(repo, 2)["number"] == 2
        for asked in ("", "C1", None, "3"):
            with pytest.raises(ValueError):
                pages.page(repo, asked)
        smaller = dex()
        smaller["classes"]["table"]["classes"] = smaller["classes"]["table"]["classes"][:1]
        pages.kept(repo, smaller)
        assert sorted(row["key"] for row in repo.conn.execute("SELECT key FROM study_state").fetchall()) == [pages.LIST, f"{pages.PAGE}:1"]
        assert pages.listing(repo, since=found["digest"]).get("unchanged") is None, "a changed list is sent whole"


def test_the_focus_routes_answer_the_list_and_a_page(isolated_postgres_schema):
    from graph_scale_dynamics.classes import pages
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.services.api import focus_route

    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        pages.kept(repo, dex())

    class Handler:
        def __init__(self, path):
            self.path, self.sent = path, []

        def _json(self, body, status=200):
            self.sent.append((status, body))

    sent = {}
    for path in ("/api/focus", "/api/focus/top", "/api/focus/classes", "/api/focus/class?number=2", "/api/focus/class?number=8", "/api/focus/class"):
        handler = Handler(path)
        focus_route.get(handler, isolated_postgres_schema.dsn, path.split("?")[0].strip("/").split("/"))
        assert len(handler.sent) == 1, f"{path} is answered once"
        [(status, body)] = handler.sent
        sent[path] = (status, body)
    assert sent["/api/focus/classes"][0] == 200 and [row["number"] for row in sent["/api/focus/classes"][1]["classes"]] == [1, 2]
    assert sent["/api/focus/class?number=2"][0] == 200 and sent["/api/focus/class?number=2"][1]["laws"] == 3
    assert sent["/api/focus/class?number=8"][0] == 400 and "C8" in sent["/api/focus/class?number=8"][1]["error"]
    assert sent["/api/focus/class"][0] == 400
    digest = sent["/api/focus/classes"][1]["digest"]
    handler = Handler(f"/api/focus/classes?since={digest}")
    focus_route.get(handler, isolated_postgres_schema.dsn, ["api", "focus", "classes"])
    assert handler.sent == [(200, {"contract": pages.CONTRACT, "unchanged": True, "digest": digest})]
