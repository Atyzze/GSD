from __future__ import annotations

import gzip
import json

from graph_scale_dynamics.operations import dex_claims as C
from graph_scale_dynamics.operations import dex_kept as K


def test_what_is_kept_is_read_back_only_under_the_same_build_and_science(tmp_path):
    kept = K.opened(tmp_path, build=1081, science="abc")
    assert kept.probes == {} and kept.evidence == {} and kept.read == {K.PROBES: 0, K.EVIDENCE: 0, K.SECONDS: 0, K.VALUES: 0}
    kept.probes["7|law"] = [24, {"d_s": {"n": 1024, "start": "bcc"}}]
    kept.keep_evidence("job-1", "hash|null", [{"chain": "empty", "ran": True, "moves": 10}])
    kept.keep_seconds("job-1", "analysis-1@2026-12-13T19:00:00Z", '{"empty": 6.5}')
    assert kept.seconds_of("job-1", "analysis-1@2026-12-13T19:00:00Z") == '{"empty": 6.5}' and kept.used[K.SECONDS] == 0
    assert kept.save()
    same = K.opened(tmp_path, build=1081, science="abc")
    assert same.read == {K.PROBES: 1, K.EVIDENCE: 1, K.SECONDS: 1, K.VALUES: 0}
    assert same.probes == kept.probes and same.evidence_of("job-1", "hash|null") == [
        {"chain": "empty", "ran": True, "moves": 10}]
    assert same.evidence_of("job-1", "other|null") is None and same.evidence_of("job-2", "hash|null") is None
    assert same.seconds_of("job-1", "analysis-1@2026-12-13T19:00:00Z") == '{"empty": 6.5}' and same.used[K.SECONDS] == 1
    assert not same.has_seconds("job-1", "analysis-2@2026-12-13T20:00:00Z"), "measured again: its seconds read again"
    same.only({"job-9"})
    assert same.evidence == {} and same.seconds == {}, "a run the folder's dex no longer reads is let go"
    assert same.said()["dropped"] == {K.EVIDENCE: 1, K.SECONDS: 1, K.VALUES: 0}, "1082: and the write says what it let go"
    assert K.opened(tmp_path, build=1082, science="abc").evidence == {}, "another build reads none of it"
    assert K.opened(tmp_path, build=1081, science="abd").probes == {}, "another science reads none of it"


def test_a_file_that_cannot_be_read_is_left_unread_and_written_anew(tmp_path):
    path = K.path_of(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"not gzip")
    kept = K.opened(tmp_path, build=1081, science="abc")
    assert kept.evidence == {} and kept.probes == {}
    with gzip.open(path, "wt") as out:
        out.write("{ half a")
    assert K.opened(tmp_path, build=1081, science="abc").evidence == {}
    kept.keep_evidence("job-1", "hash|null", [{"chain": "empty"}])
    assert kept.save()
    with gzip.open(path, "rt") as held:
        assert json.load(held)["stamp"] == K.stamp_of(1081, "abc")
    assert [child.name for child in path.parent.iterdir()] == [K.NAME], "nothing half written is left beside it"


def test_rows_that_would_not_come_back_the_same_are_not_kept(tmp_path):
    kept = K.opened(tmp_path, build=1081, science="abc")
    kept.keep_evidence("job-1", "hash|null", [{"held_by": ("a", "b")}])
    kept.keep_evidence("job-2", "hash|null", [{"moves": float("nan")}])
    kept.keep_evidence("job-3", None, [{"chain": "empty"}])
    assert kept.evidence == {} and kept.made[K.EVIDENCE] == 0, (
        "a tuple comes back a list and a NaN is no JSON: what a kept row would change is read again instead")


def test_a_folder_that_cannot_be_written_keeps_nothing_and_fails_no_write(tmp_path):
    blocked = tmp_path / "var"
    blocked.write_text("a file where the folder would be")
    kept = K.opened(tmp_path, build=1081, science="abc")
    kept.keep_evidence("job-1", "hash|null", [{"chain": "empty"}])
    assert kept.save() is False


class _Conn:
    def __init__(self, held):
        self.held = held

    def execute(self, _sql, _args):
        held = self.held

        class Found:
            def fetchone(self):
                return {"c": held}
        return Found()


class _Repo:
    db_target = "folder-kept-test"

    def __init__(self, held):
        self.conn = _Conn(held)


def test_a_law_s_probes_kept_under_its_measurements_are_not_read_again_until_one_is_added(monkeypatch):
    from graph_scale_dynamics.operations import law_reading
    found = {"d_s": {"n": 1024, "start": "bcc"}}
    loads = []
    monkeypatch.setattr(law_reading.LawReading, "load", classmethod(lambda cls, repo, campaign, law: loads.append(
        (campaign, law)) or cls((), None)))
    monkeypatch.setattr(C, "_PROBES_FROM", {})
    repo = _Repo(24)
    assert C.restore(repo, {"7|law-a": [24, found], "7|law-b": [3, {}], "bad": [1, {}], "7|law-c": "no"}) == 2
    assert C.probes_of_law(repo, "7", "law-a") == found and loads == [], (
        "193 at 19:02Z: what the probes read of 648 laws read again at every write, 52.7 s of its 97.7, since a "
        "write in a process of its own remembers nothing")
    assert C.probes_of_law(_Repo(27), "7", "law-a") == {} and loads == [("7", "law-a")], (
        "three more measurements of the law: read again")
    assert C.kept_of(repo)["7|law-a"] == [27, {}] and C.kept_of(repo)["7|law-b"] == [3, {}]
    assert C.restore(repo, {"7|law-a": [24, found]}) == 0, "what this process read is not replaced by what was kept"
