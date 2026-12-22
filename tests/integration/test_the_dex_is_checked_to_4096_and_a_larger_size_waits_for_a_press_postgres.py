from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_is_read_again_law_by_law_to_its_level_postgres as J

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT, SURVEY = J.ROOT, J.SURVEY
SIZES = (64, 256, 1024, 4096)


class Log:
    def __init__(self):
        self.lines = []

    def write(self, event, **more):
        self.lines.append((event, more))


def _dex(work: Path, folder: Path, laws, label: str) -> Path:
    from graph_scale_dynamics.operations import dex as D
    bundle = work / label / f"study_{label}_2026-11-26T19-33-48Z"
    (bundle / "tables").mkdir(parents=True)
    (bundle / "study.json").write_text(json.dumps({"study_id": label, "built_utc": "2026-11-26T19:33:48Z", "build_number": 885,
                                                   "science": J._science()}))
    with gzip.open(bundle / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for i, (code, law, spec, score) in enumerate(laws):
            handle.write(json.dumps({"campaign_id": "12", "candidate_id": law, "code": code, "spec": spec,
                                     "law_score": {"score": score}, "graph": i + 1}) + "\n")
    (bundle / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": []}))
    part = D.read_part(bundle)
    part["chains"] = [dict(J._chain(law, n, seed, part["name"]), study=label, moves=1000 * n, seconds=n / 100.0) for _c, law, _s, _sc in laws
                      for n in SIZES for seed in (0, 1, 2)]
    return D.write(D.merge([part], science=J._science(), made_by={"study": label, "build": 885}), folder, label)


@pytest.fixture
def folder_196(isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex_check, imports, study
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "196" / "main" / "var"
    folder = study.make_import_folder(var)
    dex_check._LAST.clear()
    imports.STEADY.clear()
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="196", log=lambda *_a: None)
        yield repo, folder, var.parent, tmp_path


def _read_in(repo, folder):
    from graph_scale_dynamics.operations import imports
    return [found for _ in range(4) for found in imports.settle(repo, folder)]


def _whole(repo, campaign, law, sizes=SIZES):
    for n in sizes:
        for seed in range(3):
            J._job(repo, campaign, law, n, seed, status="done")


def _decided(repo, campaign, law, next_n):
    from graph_scale_dynamics.operations import push_ladder
    store = push_ladder._store(repo, campaign)
    repo.conn.execute("UPDATE campaign_candidates SET state='EXTENDING' WHERE campaign_id=? AND candidate_id=?", (campaign, law))
    made = store.enqueue_seeds(campaign, law, next_n, seeds=3, queue_order=1)
    works = store.law_has_work(campaign, law)
    store.record_decision(campaign, {"law": law, "at_n": 4096, "next_n": next_n, "action": "run_next", "rule": "climb", "reason": "goes on",
                                     "jobs_created": made, "engine": "test"})
    return made, works


def _here(monkeypatch, paths, *, differs=()):
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, dex_groups
    monkeypatch.setattr(dex_check, "decided", lambda *_a: False)
    monkeypatch.setattr(dex_groups, "group", lambda *_a, **_k: None)
    rows = {}
    for path in paths:
        for row in D.read_part(path)["chains"]:
            rows.setdefault((row["law"], row["n"], row["seed"], row["chain"]), row)
    monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
        dict(row, source="study 196's folder", final_edges=row["final_edges"] + (row["law"] in differs)) for row in rows.values() if row["law"] in wanted])


def test_a_dex_not_read_yet_is_said_to_be_read_in_and_the_page_never_reads_it_itself(folder_196, monkeypatch):
    from graph_scale_dynamics.operations import dex_progress, imports
    repo, folder, _root, tmp_path = folder_196
    laws, _by = J._laws()
    path = _dex(tmp_path / "work", folder, laws, "177")
    (folder / "dex_cut_2026-01-01T00-00-00Z.tar.zst").write_bytes(b"cut short")
    monkeypatch.setattr(imports, "read_one", lambda _path: pytest.fail("the page read the archive"))
    told = dex_progress.reading(repo, None, None, imports.listing(folder, reader=None))
    assert {one["name"]: (one["state"], one["bytes"] > 0) for one in told["dexes"]} == {
        path.name: (dex_progress.READING_IN, True), "dex_cut_2026-01-01T00-00-00Z.tar.zst": (dex_progress.READING_IN, True)}
    assert told["folder"] == str(folder) and told["check"] is None and told["level"] is None and told["larger"] == []
    monkeypatch.undo()
    _read_in(repo, folder)
    told = _progress(repo, folder)
    assert {one["name"]: one["state"] for one in told["dexes"]} == {path.name: dex_progress.CHECKING, "dex_cut_2026-01-01T00-00-00Z.tar.zst": dex_progress.NOT_READ}
    path.unlink()
    _read_in(repo, folder)
    assert {one["bundle"]: one["state"] for one in _progress(repo, folder)["dexes"]}[path.name.removesuffix(".tar.zst")] == dex_progress.LET_GO


def _progress(repo, folder):
    from graph_scale_dynamics.operations import dex_groups, dex_progress, focus, imports
    state = focus.load(repo)
    return dex_progress.reading(repo, state, dex_groups.sync(repo, state), imports.listing(folder, seeded=(state or {}).get("seeded")))


def test_a_law_through_4096_waits_until_a_larger_size_is_pressed_and_then_goes_on(folder_196, monkeypatch):
    from graph_scale_dynamics.operations import bottom_up, dex_check, dex_level, focus, stranded_laws, study_seed
    repo, folder, root, tmp_path = folder_196
    laws, _by = J._laws()
    path = _dex(tmp_path / "work", folder, laws, "177")
    assert len(_read_in(repo, folder)) == 1
    home = str(study_seed.campaign_of(focus.load(repo)))
    assert repo.campaign(home)["spec"]["ladder"] == [64, 256, 1024, 4096, 16384, 65536], "the campaign can go on to 65,536"
    assert dex_level.keep(repo) == {"n": 4096, "set": True, "let_go": 0, "again": 0, "opened": False}
    assert dex_level.keep(repo)["set"] is False
    _here(monkeypatch, [path])
    ids = [law for _c, law, _s, _sc in laws]
    for law in ids:
        _whole(repo, home, law)
        assert _decided(repo, home, law, 16384) == (0, True), "the larger size makes no run, and the law is neither parked nor decided again"
    assert repo.conn.execute("SELECT COUNT(*) AS c FROM jobs WHERE campaign_id=? AND n>4096", (home,)).fetchone()["c"] == 0
    assert stranded_laws.lasting(repo, now_utc="2027-01-30T00:00:00Z") == [], "a law that waits for a press is no stranded law"
    assert bottom_up.keep(repo)["n"] <= 4096 and sorted(int(n) for n in bottom_up.kept(repo)["sizes"]) != [16384]
    found = dex_check.keep(repo, root, blobs=None, force=True)
    assert (found["checked"], found["owed"]) == (5, 0)
    state = focus.load(repo)
    assert state[dex_check.ZONE]["why"] == dex_check.CHECK_ENDED and state[dex_check.STATE]["verify_to"] == 4096
    told = _progress(repo, folder)
    assert told["check"]["ended"] and told["check"]["laws"] == 5 and told["check"]["matching"] == 5 and told["check"]["differ"] == []
    assert [row["n"] for row in told["larger"]] == [16384, 65536] and told["larger"][0]["laws"] == 5
    assert told["larger"][1]["seeds"] == 2 * told["larger"][0]["seeds"] == 2 * 5 * 24, "65,536 counts the size on the way to it"
    low, high = told["larger"][0]["between_seconds"]
    assert low < told["larger"][0]["seconds"] < high

    with pytest.raises(ValueError, match="one of N=4,096, N=16,384, N=65,536"):
        dex_level.press(repo, 8192)
    assert dex_level.press(repo, 16384) == {"n": 16384, "before": 4096, "laws": 5, "let_go": 0}
    state = focus.load(repo)
    assert dex_check.ZONE not in state and "done_utc" not in state[dex_check.STATE] and state[dex_check.STATE]["laws"] == {}
    marked = {row["candidate_id"] for row in repo.conn.execute(
        "SELECT candidate_id FROM engine_decisions_latest WHERE campaign_id=? AND jobs_seen LIKE 'decide again:%'", (home,)).fetchall()}
    assert marked == set(ids), "every law that waited is decided again at once"
    assert _decided(repo, home, ids[0], 16384) == (24, True) and _decided(repo, home, ids[1], 65536) == (0, True)
    assert dex_check.read_to_level(repo, home) == set()
    one = _progress(repo, folder)["dexes"][0]
    assert (one["checked"], one["compared"], one["share"], one["state"]) == (0, 5, 0.8, "being checked"), "through four of the five sizes it is now checked to"
    turn = bottom_up.keep(repo)
    assert turn["n"] == 16384, "the laws are through and compared to 4,096 already: the larger size opens at once"
    told = _progress(repo, folder)
    assert not told["check"]["ended"] and told["level"] == 16384 and told["check"]["now"]["n"] == 16384 and told["check"]["next"] is None
    assert [row["n"] for row in told["larger"]] == [65536]


def test_over_a_folder_already_at_a_larger_size_the_runs_under_way_finish_and_the_queued_ones_wait(folder_196, monkeypatch):
    from graph_scale_dynamics.operations import dex_check, dex_level, focus, study_seed
    repo, folder, root, tmp_path = folder_196
    laws, _by = J._laws()
    path = _dex(tmp_path / "work", folder, laws, "177")
    _read_in(repo, folder)
    home = str(study_seed.campaign_of(focus.load(repo)))
    _here(monkeypatch, [path])
    ids = [law for _c, law, _s, _sc in laws]
    for law in ids:
        _whole(repo, home, law)
    from tests.support.starts import asked
    starts = asked(repo, home)
    assert _decided(repo, home, ids[0], 65536) == (24, True), "before the level is held the size is bought as it was"
    first = repo.conn.execute("SELECT job_id FROM jobs WHERE campaign_id=? AND n=65536 ORDER BY job_id LIMIT 1", (home,)).fetchone()["job_id"]
    repo.conn.execute("UPDATE jobs SET status='leased', attempts=1 WHERE job_id=?", (first,))
    repo.insert_job(job_id="pushed", campaign_id=home, candidate_id=ids[1], kind="simulate", stage="push", n=65536, seed=9, start=starts[0], spec={},
                    priority=1, requested_by="the N-push")
    assert dex_level.keep(repo) == {"n": 4096, "set": True, "let_go": 23, "again": 0, "opened": False}
    left = {row["job_id"]: row["status"] for row in repo.conn.execute(
        "SELECT job_id, status FROM jobs WHERE campaign_id=? AND n=65536 AND status<>'cancelled'", (home,)).fetchall()}
    assert left == {first: "leased", "pushed": "queued"}, "what runs goes on, and a law pressed on its own page is not held back"
    found = dex_check.keep(repo, root, blobs=None, force=True)
    assert found["checked"] == 5 and focus.load(repo)[dex_check.ZONE]["why"] == dex_check.CHECK_ENDED
    repo.conn.execute("UPDATE jobs SET status='done' WHERE job_id=?", (first,))
    assert _decided(repo, home, ids[0], 65536) == (0, True)
    assert dex_level.press(repo, 65536)["laws"] == 1
    assert _decided(repo, home, ids[0], 65536)[0] == 23, "the runs let go come back when the size is pressed"
    assert dex_level.press(repo, 4096) == {"n": 4096, "before": 65536, "laws": 0, "let_go": 23}


def test_three_dexes_with_laws_in_common_are_one_pool_and_each_law_runs_once_and_is_compared_with_every_record(folder_196, monkeypatch):
    from graph_scale_dynamics.operations import dex_check, dex_level, dex_progress, focus, study_seed
    repo, folder, root, tmp_path = folder_196
    laws, by = J._laws()
    a = _dex(tmp_path / "work", folder, laws[:3], "171")
    b = _dex(tmp_path / "work", folder, laws[1:4], "172")
    assert [found["laws_added"] for found in _read_in(repo, folder)] == [3, 1], "a law both hold is put in once"
    home = str(study_seed.campaign_of(focus.load(repo)))
    assert repo.conn.execute("SELECT COUNT(*) AS c FROM campaign_candidates WHERE campaign_id=?", (home,)).fetchone()["c"] == 4
    dex_level.keep(repo)
    ids = [law for _c, law, _s, _sc in laws]
    c = _dex(tmp_path / "made", tmp_path / "waits", laws[2:5], "173")
    _here(monkeypatch, [a, b, c])
    for law in ids[:3]:
        _whole(repo, home, law)
    dex_check.keep(repo, root, blobs=None, force=True)
    before = focus.load(repo)[dex_check.STATE]["laws"]
    assert set(before) == set(ids[:3]) and {len(before[law]["against"]) for law in ids[1:3]} == {2}, "a law two dexes hold is compared with both"
    lines = {one["bundle"]: one for one in _progress(repo, folder)["dexes"]}
    assert [(one["laws"], one["new"], one["shared"], one["checked"]) for one in lines.values()] == [(3, 3, 2, 3), (3, 1, 2, 2)]
    for entry in before.values():
        entry["at"] = "2026-11-27T00:00:00Z"
    state = focus.load(repo)
    state[dex_check.STATE]["laws"] = before
    focus.save(repo, state)
    shutil.copy(c, folder / c.name)
    assert [found["laws_added"] for found in _read_in(repo, folder)] == [1], "one put in while the others are being checked is read in"
    assert dex_level.keep(repo)["again"] == 2, "a law judged before a dex that holds it came is compared again, with no run"
    assert repo.conn.execute("SELECT COUNT(*) AS c FROM campaign_candidates WHERE campaign_id=?", (home,)).fetchone()["c"] == 5
    for law in ids[3:]:
        _whole(repo, home, law)
    found = dex_check.keep(repo, root, blobs=None, force=True)
    assert found["owed"] == 0
    judged = focus.load(repo)[dex_check.STATE]["laws"]
    assert [len(judged[law]["against"]) for law in ids] == [1, 2, 3, 2, 1]
    told = _progress(repo, folder)
    assert [(one["laws"], one["new"], one["shared"], one["checked"], one["state"]) for one in told["dexes"]] == [
        (3, 3, 2, 3, dex_progress.CHECKED), (3, 1, 3, 3, dex_progress.CHECKED), (3, 1, 2, 3, dex_progress.CHECKED)]
    assert told["check"]["ended"] and told["check"]["laws"] == 5
    assert dex_level.keep(repo)["opened"] is False
    (folder / a.name).unlink()
    _read_in(repo, folder)
    d = _dex(tmp_path / "work", folder, [("S174-C1-G1", *J._law(0.25), 7)], "174")
    _here(monkeypatch, [b, c, d])
    assert [found.get("laws_added") for found in _read_in(repo, folder)] == [1] and dex_level.keep(repo)["opened"] is True, "a dex put in after the check opens it again"
    told = _progress(repo, folder)
    assert not told["check"]["ended"] and told["check"]["laws"] == 5 and told["check"]["matching"] == 4, "of the laws it holds now, the one only the dex taken out brought not among them"
