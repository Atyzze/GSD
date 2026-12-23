from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")

LAW = "a" * 64


def _state() -> dict:
    from graph_scale_dynamics.operations import focus
    zones = [{"region": "Z1", "label": "S950-C1-aaaaaaaa", "of": "1", "kind": "still", "stage": "mapped",
              "class": {"name": "keeps square", "role": "keeps"}, "central": {"law": LAW}, "centre": LAW,
              "held_to": 16384, "ended_utc": "2026-12-03T20:00:00Z",
              "edges": {"term 1 c0 +": {"param": "term 1 c0", "sign": 1, "lo": 0.5, "hi": 0.75, "lo_law": LAW,
                                        "hi_law": "b" * 64, "held": True, "changed": False},
                        "term 1 c0 -": {"param": "term 1 c0", "sign": -1, "lo": 0.25, "hi": 0.5, "lo_law": "c" * 64,
                                        "hi_law": LAW, "held": False, "changed": True}}},
             {"region": "Z2", "label": "S950-C1-dddddddd", "of": "1", "kind": "still", "stage": "boundaries",
              "class": {"name": "the rest dark", "role": "nothing"}, "central": {"law": "d" * 64}, "centre": "d" * 64}]
    return {"contract": focus.CONTRACT, "study": "950", "queue": [{"law": "e" * 64, "label": "S950-C1-eeeeeeee"}],
            "lean": 0.5, "zones": zones, "dex_groups": {"laws": 2, "zones": [{"laws": [LAW]}]},
            "done": [{"law": LAW, "label": "S950-C1-aaaaaaaa", "of": "1"}], "names": {LAW: "S950-Z1-G0"}}


def test_the_study_s_state_is_rows_beside_a_flag_that_steers(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, rows

    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        state = _state()
        focus.save(repo, json.loads(json.dumps(state)))
        assert focus.load(repo) == state, "the state reads back whole"
        repo.put_study_state("class_page:1", json.dumps({"laws": ["x" * 64] * 1000}))
        assert sorted(focus.stored(repo)[1]) == ["dex_groups", "done", "names", "zones"], "the focus reads its own rows and no other"
        flag = json.loads(repo.get_flag(focus.FLAG, ""))
        assert set(flag) == {"contract", "study", "queue", "lean", focus.IN_ROWS}
        assert flag[focus.IN_ROWS] == ["dex_groups", "done", "names", "zones"]
        held = {row["key"]: row for row in repo.conn.execute("SELECT * FROM study_state WHERE key NOT LIKE 'class_page:%'").fetchall()}
        assert {key: json.loads(row["body_json"]) for key, row in held.items()} == {
            key: state[key] for key in ("dex_groups", "done", "names", "zones")}

        repo.conn.execute("UPDATE study_state SET written_utc='2000-01-01T00:00:00Z'")
        state["done"].append({"law": "d" * 64, "label": "S950-C1-dddddddd", "of": "1"})
        state["queue"] = []
        del state["names"]
        focus.save(repo, json.loads(json.dumps(state)))
        written = {row["key"]: row["written_utc"] for row in repo.conn.execute(
            "SELECT key, written_utc FROM study_state WHERE key NOT LIKE 'class_page:%'").fetchall()}
        assert written["zones"] == written["dex_groups"] == "2000-01-01T00:00:00Z", "a row is written when it changes"
        assert written["done"] != "2000-01-01T00:00:00Z"
        assert "names" not in written, "a key the state no longer holds leaves its row"
        assert focus.load(repo) == state

        assert [(z["zone"], z["batch"], z["class"], z["role"], z["central_law"], z["held_to"])
                for z in rows.zones(repo)] == [("Z1", "1", "keeps square", "keeps", LAW, 16384),
                                               ("Z2", "1", "the rest dark", "nothing", "d" * 64, None)]
        edges = rows.zone_edges(repo)
        assert [(e["zone"], e["edge"], e["sign"], e["lo"], e["hi"], e["held"]) for e in edges] == [
            ("Z1", "term 1 c0 +", 1, 0.5, 0.75, True), ("Z1", "term 1 c0 -", -1, 0.25, 0.5, False)]


def test_two_saves_at_once_end_as_the_last_one_whole(isolated_postgres_schema):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus

    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as first, Repo(isolated_postgres_schema.dsn) as second:
        base = _state()
        focus.save(first, json.loads(json.dumps(base)))
        mine = json.loads(json.dumps(base))
        mine["done"] = []
        theirs = json.loads(json.dumps(base))
        theirs["zones"] = theirs["zones"][:1]
        pid = first.conn.execute("SELECT pg_backend_pid() AS pid").fetchone()["pid"]
        first.begin_transaction()
        focus.save(first, mine)
        assert second.conn.execute("SELECT count(*) AS held FROM pg_locks WHERE locktype='advisory' AND granted "
                                   "AND pid=?", (pid,)).fetchone()["held"] == 1, (
            "a save holds the study's state while it writes")
        first.conn.execute("COMMIT")
        focus.save(second, theirs)
        assert focus.load(first) == theirs, "the last save is the state, whole, as one flag was"


def test_the_class_reader_s_block_reads_as_classes_law_class_and_outcomes(isolated_postgres_schema):
    from graph_scale_dynamics.classes import reader
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import rows

    block = {"contract": reader.CONTRACT,
             "classes": [{"name": "kept: square; dark: empty", "key": ["dark", "kept"], "laws": 2, "zones": [1],
                          "projection_916": {"keeps square": 2}, "outcomes": {"kept d2": 2}},
                         {"name": "dark: empty, square", "key": ["dark", "dark"], "laws": 1, "zones": [2],
                          "projection_916": {"the rest dark": 1}, "outcomes": {}}],
             "law_class": {LAW: "kept: square; dark: empty", "b" * 64: "kept: square; dark: empty",
                           "c" * 64: "dark: empty, square"},
             "outcomes": [{"name": "kept d2", "readings": 2, "laws": 2, "starts": {"square": 2}}]}
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        assert rows.classes(repo) == [] and rows.law_class(repo) == {} and rows.outcomes(repo) == []
        repo.put_study_state(reader.ROW, json.dumps(block))
        assert [(c["name"], c["laws"], c["words"], c["projection_916"]) for c in rows.classes(repo)] == [
            ("kept: square; dark: empty", 2, ["dark", "kept"], {"keeps square": 2}),
            ("dark: empty, square", 1, ["dark", "dark"], {"the rest dark": 1})]
        assert rows.law_class(repo) == block["law_class"]
        assert rows.outcomes(repo) == [{"name": "kept d2", "readings": 2, "laws": 2, "starts": {"square": 2}}]


def test_a_study_bundle_carries_the_rows_as_tables(isolated_postgres_schema):
    import gzip

    from graph_scale_dynamics.classes import reader
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, rows
    from graph_scale_dynamics.reporting import study_tables

    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        focus.save(repo, _state())
        repo.put_study_state(reader.ROW, json.dumps({"classes": [{"name": "kept: square", "key": ["kept"], "laws": 1,
                                                                  "zones": [1], "projection_916": {"keeps square": 1},
                                                                  "outcomes": {"kept d2": 1}}],
                                                     "law_class": {LAW: "kept: square"},
                                                     "outcomes": [{"name": "kept d2", "readings": 1, "laws": 1,
                                                                   "starts": {"square": 1}}]}))
        found = study_tables.tables(repo, [])
        zones = rows.zones(repo)
    readme = json.loads(found["README.json"])["tables"]
    read = {name: [json.loads(line) for line in gzip.decompress(found[name]).splitlines()]
            for name in study_tables.row_tables()}
    assert {name: readme[name]["rows"] for name in study_tables.row_tables()} == {
        "readings.ndjson.gz": 0, "rung_readings.ndjson.gz": 0, "zones.ndjson.gz": 2, "zone_edges.ndjson.gz": 2,
        "classes.ndjson.gz": 1, "limits.ndjson.gz": 0, "law_class.ndjson.gz": 1, "outcomes.ndjson.gz": 1, "runs.ndjson.gz": 0}
    assert read["zones.ndjson.gz"] == json.loads(json.dumps(zones, default=str))
    assert read["law_class.ndjson.gz"] == [{"law": LAW, "class": "kept: square"}]
    assert read["classes.ndjson.gz"][0]["projection_916"] == {"keeps square": 1}


def test_guarded_study_mutations_preserve_both_changes(isolated_postgres_schema):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.db.control_documents import mutation_lock
    from graph_scale_dynamics.operations import focus

    dsn = isolated_postgres_schema.dsn
    init_db(dsn)
    with Repo(dsn) as repo:
        focus.save(repo, _state())
    start = Barrier(2)
    def edit(key, value):
        with Repo(dsn) as repo:
            start.wait(timeout=10)
            with mutation_lock(repo, focus.FLAG):
                state = focus.load(repo)
                state[key] = value
                focus.save(repo, state)
    with ThreadPoolExecutor(2) as pool:
        a = pool.submit(edit, 'lean', .75)
        b = pool.submit(edit, 'queue', [])
        a.result(timeout=30)
        b.result(timeout=30)
    with Repo(dsn) as repo:
        state = focus.load(repo)
        assert state['lean'] == .75 and state['queue'] == []


def test_an_action_gives_up_and_a_controller_pass_waits_while_the_state_is_held(isolated_postgres_schema, monkeypatch):
    import threading
    import time
    from graph_scale_dynamics.db.control_documents import StudyBusy, mutation_lock, patient_pass
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus

    monkeypatch.setenv("GSD_DATABASE_LOCK_TIMEOUT_MS", "300")
    dsn = isolated_postgres_schema.dsn
    init_db(dsn)
    held, let_go = threading.Event(), threading.Event()

    def holder():
        with Repo(dsn) as repo:
            with mutation_lock(repo, focus.FLAG):
                held.set()
                let_go.wait(timeout=60)

    thread = threading.Thread(target=holder)
    thread.start()
    try:
        assert held.wait(timeout=60)
        with Repo(dsn) as repo:
            started = time.monotonic()
            with pytest.raises(StudyBusy, match="ask again"):
                with mutation_lock(repo, focus.FLAG):
                    raise AssertionError("the body runs only under the lock")
            assert time.monotonic() - started < 10.0
            assert repo.get_flag("paused", "0") == "0", "the connection serves on after the refusal"
        beats = []
        threading.Timer(1.0, let_go.set).start()
        with Repo(dsn) as repo:
            with patient_pass(lambda: beats.append(1)) as spans:
                with mutation_lock(repo, focus.FLAG, what="focus.step"):
                    state = focus.load(repo)
        assert state is None and beats and spans[0]["what"] == "focus.step" and spans[0]["waited"] >= 0.5
    finally:
        let_go.set()
        thread.join(timeout=60)
