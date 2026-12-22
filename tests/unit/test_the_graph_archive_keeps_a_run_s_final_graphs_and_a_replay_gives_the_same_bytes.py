from __future__ import annotations

import json
import tarfile
from pathlib import Path

import numpy as np
import pytest

from graph_scale_dynamics.artifact_store import graph_archive as A
from graph_scale_dynamics.artifact_store.chain_record import graph_digest, read_record, sorted_pairs
from graph_scale_dynamics.operations import graph_keep as G
from tests.support.starts import EVERY as STARTS

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "graph_scale_dynamics" / "resources" / "configs"
N, SEED = 256, 3
SMALL = 64


def _law() -> dict:
    return json.loads((CONFIGS / "candidate_sparse_anchor.json").read_text())


def _policy() -> dict:
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    campaign = json.loads((ROOT / "tests/fixtures/campaign_5rung_sparse_survey.json").read_text())
    return dict(one_shot_policy(campaign), work_budget=10 ** 15, max_sweeps_multiplier=4, mean_degree_cap=16.0)


def _eight_starts(law: dict, n: int) -> dict:
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.operations import study_design as SD
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    from tests.support import designs
    design = designs.a_design()
    campaign = SD.campaign_spec(design, control.shipped_spec(), design["campaigns"][0], 0)
    return one_shot_policy(campaign, n, fingerprint(law), law)


def _available(name: str) -> bool:
    from graph_scale_dynamics.services.worker.engine_registry import available_engines
    return bool(available_engines().get(name, {}).get("available"))


def _the_fleet_s_engine() -> str:
    from graph_scale_dynamics.services.worker.engine_registry import DEFAULT_ENGINE
    return DEFAULT_ENGINE if _available(DEFAULT_ENGINE) else "python"


def _job(blobs: Path, *, start: str = "empty", asked: bool = True, n: int = N) -> dict:
    from graph_scale_dynamics.domain.version import ROOT as PKG_ROOT, environment_fingerprint, source_fingerprint
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.scheduling.job_creation import of_one_start
    law = _law()
    job = {"job_id": f"{STARTS.index(start):x}" * 64, "candidate_spec": law, "candidate_id": fingerprint(law), "n": n, "seed": SEED,
           "start": start,
           "record_points": 60, "engine_version": ENGINE_VERSION, "publish_blob_root": str(blobs),
           "execution_provenance": {"source_fingerprint": source_fingerprint(PKG_ROOT),
                                    "environment_fingerprint": environment_fingerprint(), "build_number": 1051,
                                    "lease_generation": 1, "worker_owner": "test"},
           "execution": {"sweeps_multiplier": 1, "one_shot": of_one_start(_eight_starts(law, n) if n == N else _policy(), start),
                         "engine": _the_fleet_s_engine()}}
    if asked:
        job["graph_archive"] = {"root": str(G.root_of(blobs)), "why": G.PUSHED, "campaign_id": "7"}
    return job


def _run_child(tmp: Path, job: dict) -> dict:
    from graph_scale_dynamics.services.worker import child
    job_file, out_file = tmp / "job.json", tmp / "out.json"
    job_file.write_text(json.dumps(job))
    assert child._run([str(job_file), str(out_file)]) == 0
    return json.loads(out_file.read_text())


@pytest.fixture(scope="module")
def ran(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("kept")
    blobs = tmp / "var" / "blobs"
    jobs = {start: _job(blobs, start=start) for start in STARTS}
    manifests = {start: _run_child(tmp, job) for start, job in jobs.items()}
    return {"tmp": tmp, "blobs": blobs, "jobs": jobs, "manifests": manifests, "archive": A.GraphArchive(G.root_of(blobs))}


def _torus(side: int) -> list[tuple[int, int]]:
    return ([(r * side + c, r * side + (c + 1) % side) for r in range(side) for c in range(side)]
            + [(r * side + c, ((r + 1) % side) * side + c) for r in range(side) for c in range(side)])


def test_a_graph_reads_back_to_its_own_edges_and_is_named_by_the_digest_its_run_s_record_carries():
    from graph_scale_dynamics.measurements import known_answers as K
    rng = np.random.default_rng(11)
    drawn = rng.integers(0, 4096, size=(12_000, 2))
    cases = [(64, []), (2, [(1, 0)]), (100, [(5, 3), (0, 1), (99, 98)]), (1024, _torus(32)),
             (4096, [tuple(pair) for pair in drawn[drawn[:, 0] != drawn[:, 1]]]),
             (65_536, K.edges(K.BODY_CENTRED_CUBIC, 65_536))]
    for n, edges in cases:
        pairs = np.unique(sorted_pairs(edges), axis=0) if edges else sorted_pairs(edges)
        blob = A.encode_pairs(n, pairs)
        held, back, header = A.decode(blob)
        assert held == n and np.array_equal(back, pairs)
        assert header["sha256"] == graph_digest(pairs)["sha256"] and header["directed"] is False
    random_bytes = len(A.encode_pairs(4096, np.unique(sorted_pairs(cases[4][1]), axis=0)))
    assert random_bytes < 2.6 * len(cases[4][1]), "a graph of unordered labels costs about 2 bytes an edge"
    assert len(A.encode_pairs(65_536, sorted_pairs(cases[5][1]))) < 4096, "a lattice costs next to nothing"
    with pytest.raises(A.ArchiveError):
        A.encode_pairs(4, np.array([[0, 4]]))
    with pytest.raises(A.ArchiveError):
        A.decode(A.encode_pairs(4, np.array([[0, 1]]))[:-3] + b"\x00\x00\x00")


def test_the_archive_writes_each_graph_and_entry_once_and_its_check_finds_a_changed_file(tmp_path):
    archive = A.GraphArchive(tmp_path / "graphs")
    first = archive.put_graph(1024, _torus(32))
    again = archive.put_graph(1024, list(reversed([(v, u) for u, v in _torus(32)])))
    assert first["new"] and not again["new"] and first["sha256"] == again["sha256"]
    other_size = archive.put_graph(2048, _torus(32))
    assert other_size["new"], "the same edges at another N are another graph"
    entry = {"contract": A.ENTRY_CONTRACT, "name": "e1", "n": 1024, "chains": [{"start": "square",
                                                                                "sha256": first["sha256"]}]}
    assert archive.add(entry) and not archive.add(dict(entry, kept_utc="later"))
    assert json.loads(archive.entry_path("e1").read_bytes()).get("kept_utc") is None, "an entry is never rewritten"
    with pytest.raises(A.ArchiveError):
        archive.add({"contract": A.ENTRY_CONTRACT, "name": "e2", "n": 1024, "chains": [{"sha256": "ab" * 32}]})
    assert archive.check() == []
    path = archive.graph_path(1024, first["sha256"])
    blob = bytearray(path.read_bytes())
    blob[-1] ^= 0xFF
    path.write_bytes(bytes(blob))
    assert any(first["sha256"][:12] in problem or "square" in problem or "graphs/1024" in problem
               for problem in archive.check())


def test_the_child_keeps_the_final_graph_of_each_start_s_run_of_a_law_it_is_asked_to_under_its_record_s_digest(ran):
    from graph_scale_dynamics.artifact_store.blobstore import BlobStore
    from graph_scale_dynamics.reporting import science_contract
    entries = {entry["name"]: entry for entry in ran["archive"].entries()}
    assert sorted(entries) == sorted(job["job_id"] for job in ran["jobs"].values()), "an entry a run, a run a start"
    for start, job in ran["jobs"].items():
        manifest, entry = ran["manifests"][start], entries[job["job_id"]]
        note = manifest["graph_archive"]
        assert note["contract"] == G.CONTRACT and note["entry"] is True and note["graphs"] == 1, note
        assert [chain["start"] for chain in entry["chains"]] == [start]
        assert (entry["law"], entry["n"], entry["seed"], entry["campaign_id"], entry["why"], entry["source"]) == (
            job["candidate_id"], N, SEED, "7", G.PUSHED, G.RUN)
        assert entry["engine"] == _the_fleet_s_engine() and entry["directed"] is False and entry["build"] == 1051
        assert entry["science"] == science_contract.science()[0]["sha256"], "made under the science it names"
        assert entry["certified"] in (True, False) and entry["seed_ended"]
        record = read_record(BlobStore.reader(ran["blobs"]), manifest["record_digest"])
        recorded = {chain["start"]: chain["graph"]["sha256"] for chain in record["chains"]}
        assert {chain["start"]: chain["sha256"] for chain in entry["chains"]} == recorded, (
            "a run's graph is archived under the digest its record carries")
        for chain in entry["chains"]:
            edges = ran["archive"].graph(N, chain["sha256"])
            assert len(edges) == chain["edges"] and {"held_back", "held_by", "refused_alone"} <= set(chain)
        assert ran["archive"].spec(A.LAWS, entry["law_spec"]) == job["candidate_spec"]
    assert ran["archive"].check() == []


def test_a_child_not_asked_keeps_nothing(tmp_path):
    manifest = _run_child(tmp_path, _job(tmp_path / "var" / "blobs", asked=False, n=SMALL))
    assert "graph_archive" not in manifest and not (tmp_path / "var" / G.FOLDER).exists()


def test_a_replay_of_each_archived_entry_gives_the_same_bytes_on_both_engines(ran):
    engines = ["python", "rust"] + [name for name in ("c", "asm") if _available(name)]
    if not _available("rust"):
        pytest.skip("the rust engine is not built on this host")
    for engine, entry in ((engine, entry) for engine in engines for entry in ran["archive"].entries()):
        found = G.replay(ran["archive"], entry, engine)
        if found.get("outside"):
            assert engine in ("c", "asm"), found
            continue
        assert found["same"] and found["apart"] == [] and found["chains"] == 1, found


def test_a_replay_names_the_starts_whose_bytes_differ(ran, tmp_path):
    entry = dict(ran["archive"].entries()[0])
    chains = [dict(chain) for chain in entry["chains"]]
    chains[0]["sha256"] = "0" * 64
    found = G.replay(ran["archive"], dict(entry, chains=chains), _the_fleet_s_engine())
    assert not found["same"] and found["apart"] == [chains[0]["start"]]


def test_a_register_entry_runs_over_the_archive_and_reads_what_its_reader_reads_on_the_graph(ran):
    from graph_scale_dynamics.measurements.structure_census import census
    from graph_scale_dynamics.observability import measurement_register as R
    register = {e["name"]: e for e in R.load()["entries"]}
    pairs = G.chosen(ran["archive"], sizes=[N])
    assert pairs and all(entry["n"] == N for entry, _ in pairs)
    rows = G.read(ran["archive"], register["cycle rank"], pairs)
    for row, (entry, chain) in zip(rows, pairs, strict=True):
        direct = census(N, [tuple(map(int, p)) for p in ran["archive"].graph(N, chain["sha256"])])
        assert row["largest_component.cycle_rank"] == direct["largest_component"]["cycle_rank"]
        assert (row["start"], row["seed"], row["law"]) == (chain["start"], SEED, entry["law"])
    probes = G.read(ran["archive"], register["d_s"], pairs[:1])
    assert set(probes[0]["d_s"]) >= {"valid", "value", "se", "refusal"}
    with pytest.raises(ValueError, match="reads no graph alone"):
        G.read(ran["archive"], register["energy"], pairs)
    assert G.chosen(ran["archive"], starts=["no such start"]) == []


def test_a_run_the_dex_records_fills_the_archive_only_where_it_runs_again_to_the_bit(tmp_path):
    from graph_scale_dynamics.dsl.dsl import fingerprint
    from graph_scale_dynamics.engine.engine import ENGINE_VERSION
    from graph_scale_dynamics.operations import zone_bench as B
    law = _law()
    held = B.execution_of({"execution": {"sweeps_multiplier": 1, "one_shot": _policy()}, "record_points": 60,
                           "engine_version": ENGINE_VERSION})
    key = B.key_of(held)
    envelope = B.run_again(law, held, SMALL, SEED, "python")
    weights = (held["execution"]["one_shot"].get("work_unit") or {}).get("weights")
    recorded = B.digests_of(envelope, SMALL, weights)
    job = {"law": fingerprint(law), "n": SMALL, "seed": SEED, "run": key, "recorded": recorded, "campaign_id": "2",
           "host": "h1"}
    spec = {"contract": B.SPEC_CONTRACT, "dex": "dex_192_test", "laws": {job["law"]: law},
            "executions": {key: held}, "jobs": [job, dict(job, seed=SEED + 1, recorded={
                start: dict(found, final_edges=-1) for start, found in recorded.items()})]}
    archive = A.GraphArchive(tmp_path / "graphs")
    found = G.fill(archive, spec, "python")
    assert (found["runs"], found["kept"], found["apart"]) == (2, 1, 1), found
    entry = archive.entries()[0]
    assert (entry["source"], entry["why"], entry["dex"], entry["host"]) == (G.FROM_A_DEX, G.REPLAYED,
                                                                            "dex_192_test", "h1")
    assert {c["start"]: c["sha256"] for c in entry["chains"]} == G.digests_of(envelope)
    assert G.replay(archive, entry, "python")["same"]
    assert G.fill(archive, spec, "python")["results"][0]["entry"] is False, "a second fill adds no second entry"


def test_an_export_holds_its_entries_whole_and_reads_as_an_archive_where_it_is_unpacked(ran, tmp_path):
    out = tmp_path / "export" / "graphs_test.tar"
    said = G.export(ran["archive"], G.chosen(ran["archive"]), out)
    assert said["entries"] == len(STARTS) and said["graphs"] >= 1 and said["bytes"] > 0
    with tarfile.open(out) as tar:
        tar.extractall(tmp_path / "unpacked", filter="data")
    unpacked = A.GraphArchive(tmp_path / "unpacked")
    assert unpacked.check() == [] and sorted(e["name"] for e in unpacked.entries()) == sorted(
        job["job_id"] for job in ran["jobs"].values())
    assert json.loads((tmp_path / "unpacked" / "archive.json").read_text())["contract"] == A.CONTRACT


def test_the_laws_kept_are_the_pushed_ones_and_each_class_s_central_law():
    from graph_scale_dynamics.operations import class_pushes
    state = {"pushed": [{"law": "a1", "of": "3"}, {"law": "b2", "of": "4", "by": class_pushes.BY.format(name="tree")}],
             "pushed_done": [{"law": "c3", "of": "5"}], "central": [{"law": "d4", "of": "6"}],
             class_pushes.KEY: {"classes": {"ring": {"law": "e5"}}}}
    assert G.laws_of(state) == {"a1": G.PUSHED, "b2": G.CENTRAL, "c3": G.PUSHED, "d4": G.CENTRAL, "e5": G.CENTRAL}
    assert G.laws_of(None) == {}


class _Flags:
    def __init__(self):
        self.flags: dict[str, str] = {}

    def get_flag(self, key, default=""):
        return self.flags.get(key, default)

    def set_flag(self, key, value):
        self.flags[key] = value


def test_the_worker_is_told_where_and_why_once_the_controller_marks_the_law(monkeypatch, tmp_path):
    from graph_scale_dynamics.operations import focus
    repo = _Flags()
    monkeypatch.setattr(G, "_MARKED", {})
    monkeypatch.setattr(G, "_READ", {"at": None, "laws": {}})
    monkeypatch.setattr(focus, "load", lambda repo: {"pushed": [{"law": "a1", "of": "3"}]})
    blobs = tmp_path / "var" / "blobs"
    assert G.archive_of(repo, blobs, {"candidate_id": "a1", "campaign_id": "3"}) == {}
    assert G.mark(repo, now=0.0) == {"laws": 1, "changed": True}
    assert G.mark(repo, now=1.0) is None and G.mark(repo, now=100.0) == {"laws": 1, "changed": False}
    assert G.archive_of(repo, blobs, {"candidate_id": "a1", "campaign_id": "3"}) == {}, "read again a minute on"
    assert G.why_of(repo, "a1", now=10 ** 6) == G.PUSHED
    told = G.archive_of(repo, blobs, {"candidate_id": "a1", "campaign_id": "3"})
    assert told == {"graph_archive": {"root": str(tmp_path / "var" / G.FOLDER), "why": G.PUSHED, "campaign_id": "3"}}
    assert G.archive_of(repo, blobs, {"candidate_id": "z9", "campaign_id": "3"}) == {}
    repo.flags[G.FLAG] = "not json"
    monkeypatch.setattr(G, "_READ", {"at": None, "laws": {}})
    assert G.archive_of(repo, blobs, {"candidate_id": "a1"}) == {}, "a flag it cannot read keeps nothing"


def test_the_laws_read_last_stand_while_the_database_is_away_and_a_repo_without_flags_keeps_nothing(monkeypatch):
    from graph_scale_dynamics.db.connection import DatabaseOperationalError
    from graph_scale_dynamics.operations import focus
    repo = _Flags()
    monkeypatch.setattr(G, "_MARKED", {})
    monkeypatch.setattr(G, "_READ", {"at": None, "laws": {}})
    monkeypatch.setattr(focus, "load", lambda repo: {"pushed": [{"law": "a1", "of": "3"}]})
    G.mark(repo, force=True)
    assert G.why_of(repo, "a1", now=0.0) == G.PUSHED

    def away(*_args, **_kwargs):
        raise DatabaseOperationalError("the database is away")
    monkeypatch.setattr(repo, "get_flag", away)
    assert G.why_of(repo, "a1", now=120.0) == G.PUSHED
    monkeypatch.setattr(G, "_READ", {"at": None, "laws": {}})
    assert G.why_of(object(), "a1", now=0.0) is None


def test_a_failure_to_keep_never_fails_the_run(tmp_path, monkeypatch):
    blocked = tmp_path / "blocked"
    blocked.write_text("a file where the archive's folder would go")
    found = G.kept_quietly({"n": 4, "seed": 0}, {"graph_archive": {"root": str(blocked / "graphs")}, "job_id": "x",
                                                 "candidate_id": "y", "candidate_spec": {}})
    assert found["error"].startswith(("NotADirectoryError", "FileExistsError", "OSError")), found
    assert G.kept_quietly({}, {"job_id": "x"}) is None

    def missing(*_args, **_kwargs):
        raise ModuleNotFoundError("a module the host lacks")
    monkeypatch.setattr(G, "keep", missing)
    assert G.kept_quietly({}, {"graph_archive": {"root": str(tmp_path)}})["error"].startswith("ModuleNotFoundError")
