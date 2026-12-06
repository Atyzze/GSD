from __future__ import annotations

from copy import deepcopy
import random

import pytest

from graph_scale_dynamics.artifact_store.blobstore import BlobStore
from graph_scale_dynamics.artifact_store.chain_record import build_record, decode_record
from graph_scale_dynamics.artifact_store.edge_validation import array_edge_index
from graph_scale_dynamics.artifact_store.envelope import EnvelopeValidationError, validate_raw_envelope
from graph_scale_dynamics.artifact_store.retention import compact_raw_envelope
from graph_scale_dynamics.artifact_store.streaming_envelope import StreamingEnvelopeError, publish_envelope_artifacts
from graph_scale_dynamics.domain.numeric import finite_number, strict_integer
from tests.unit.test_validation_contracts import valid_envelope


def changed(envelope, path, value):
    node = envelope
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    return envelope


BLOCK = ("sampling_checkpoint", "chains", 0)


@pytest.mark.parametrize("path,value", [
    (BLOCK + ("edge_list", 0, 0), 0.25),
    (BLOCK + ("edge_list", 0, 0), "0"),
    (BLOCK + ("edge_list", 0, 0), False),
    (BLOCK + ("edge_list", 0), [1, 0]),
    (BLOCK + ("edge_list", 0), [0, 4]),
    (BLOCK + ("edge_list", 0), [0, 0]),
    (BLOCK + ("edge_list", 0), [1, 2]),
    (BLOCK + ("edge_list",), {}),
    (BLOCK + ("trajectory",), {}),
    (BLOCK + ("trajectory",), [{"energy": float("nan")}]),
    (BLOCK + ("start",), "unknown"),
    (BLOCK + ("start",), []),
    (BLOCK, None),
    (("sampling_checkpoint",), []),
    (("sampling_checkpoint", "chains"), []),
    (("chains", 1, "start"), "empty"),
    (("chains", 1, "start"), []),
    (("chains", 1), None),
    (("chains", 0, "acceptance"), []),
    (("chains", 0, "final", "edge_count"), 3),
    (("chains", 0, "final", "mean_degree"), float("inf")),
    (("chains", 0, "final", "mean_degree"), 0.5),
    (("provenance", "environment"), "bad"),
    (("provenance", "environment_fingerprint"), "short"),
    (("provenance", "lease_generation"), 0),
    (("provenance", "build_number"), True),
    (("execution_spec_hash",), "not-a-hash"),
    (("sweeps_multiplier",), False),
    (("declared_sweeps",), 3),
    (("candidate_fingerprint",), "d" * 64),
    (("resource_usage",), {"seconds": float("inf")}),
])
def test_invalid_envelopes_never_reach_publication(path, value):
    envelope = changed(valid_envelope(), path, value)
    with pytest.raises(EnvelopeValidationError):
        validate_raw_envelope(envelope)
    with pytest.raises(StreamingEnvelopeError):
        publish_envelope_artifacts(None, envelope)


@pytest.mark.parametrize("late", [
    {"from_move": 4, "added": [[0, 1]], "removed": [[0, 1]]},
    {"from_move": 4, "added": [[0, 3]], "removed": []},
    {"from_move": 4, "added": [], "removed": [[1, 2]]},
    {"from_move": 4, "added": [[0, 1], [0, 1]], "removed": []},
    {"from_move": 4, "added": [[0, 1.5]], "removed": []},
    {"from_move": True, "added": [], "removed": []},
])
def test_late_changes_obey_the_same_graph_invariants(late):
    envelope = changed(valid_envelope(), BLOCK + ("late_change",), late)
    with pytest.raises(EnvelopeValidationError):
        validate_raw_envelope(envelope)
    with pytest.raises(StreamingEnvelopeError):
        publish_envelope_artifacts(None, envelope)


def test_duplicate_checkpoint_blocks_are_rejected_before_publication():
    envelope = valid_envelope()
    blocks = envelope["sampling_checkpoint"]["chains"]
    blocks.append(deepcopy(blocks[0]))
    with pytest.raises(EnvelopeValidationError, match="once"):
        validate_raw_envelope(envelope)
    with pytest.raises(StreamingEnvelopeError, match="once"):
        publish_envelope_artifacts(None, envelope)


@pytest.mark.parametrize("expected", [{"expected_n": 5}, {"expected_seed": 8},
                                      {"expected_job_id": "other"}, {"expected_candidate_id": "d" * 64}])
def test_the_producing_job_is_checked_before_publication(expected):
    envelope = valid_envelope()
    with pytest.raises(EnvelopeValidationError, match="producing job"):
        validate_raw_envelope(envelope, **expected)
    with pytest.raises(StreamingEnvelopeError, match="producing job"):
        publish_envelope_artifacts(None, envelope, **expected)


@pytest.mark.parametrize("keep_checkpoint", [False, True])
@pytest.mark.parametrize("with_skipped_block", [False, True])
def test_both_paths_preserve_valid_evidence(tmp_path, keep_checkpoint, with_skipped_block):
    envelope = valid_envelope()
    envelope["sampling_checkpoint"]["chains"][0]["late_change"] = {
        "from_move": 4, "added": [[1, 2]], "removed": [[0, 3]]}
    if with_skipped_block:
        envelope["sampling_checkpoint"]["chains"].append({
            "start": "given", "edge_list": [], "trajectory": [],
            "final": {"edge_count": 0, "mean_degree": 0.0}})
    before = deepcopy(envelope)
    assert validate_raw_envelope(envelope) is envelope
    store = BlobStore(tmp_path)
    manifest = publish_envelope_artifacts(store, envelope, keep_checkpoint=keep_checkpoint)
    assert store.get_json(manifest["compact_digest"]) == compact_raw_envelope(envelope)
    assert decode_record(store.get_bytes(manifest["record_digest"])) == build_record(envelope)
    assert store.get_json(manifest["raw_digest"]) == envelope
    if keep_checkpoint:
        assert store.get_json(manifest["checkpoint_digest"])["sampling_checkpoint"] == envelope["sampling_checkpoint"]
    else:
        assert manifest["checkpoint_digest"] is None
    assert envelope == before


def test_array_edge_relations_agree_with_the_set_reference():
    rng = random.Random(971)
    pairs = [(u, v) for u in range(20) for v in range(u + 1, 20)]
    for _ in range(200):
        a, b = [rng.sample(pairs, rng.randrange(len(pairs) + 1)) for _ in range(2)]
        ai, bi = [array_edge_index(edges, 20, "edges") for edges in (a, b)]
        assert ai.issubset(bi) == set(a).issubset(b)
        assert ai.isdisjoint(bi) == set(a).isdisjoint(b)
        assert len(ai) == len(a)


def test_array_edge_keys_do_not_wrap_at_signed_integer_limit():
    n = 2**32
    a = [(n - 2, n - 1), (0, 1)]
    b = [(n - 2, n - 1)]
    ai, bi = [array_edge_index(edges, n, "edges") for edges in (a, b)]
    assert bi.issubset(ai)
    assert not ai.isdisjoint(bi)
    assert not ai.issubset(bi)


def test_strict_numeric_primitives_reject_coercion_and_overflow():
    for value in (True, False, 1.0, "1", None):
        assert not strict_integer(value)
    assert strict_integer(1)
    for value in (True, "1", None, float("nan"), float("inf"), 10**1000):
        assert finite_number(value) is None
    assert finite_number(1) == 1.0


def test_a_skipped_chain_with_a_block_still_has_to_match_its_graph():
    envelope = valid_envelope()
    envelope["sampling_checkpoint"]["chains"].append({
        "start": "given", "edge_list": [[0, 1]], "trajectory": [],
        "final": {"edge_count": 0, "mean_degree": 0.0}})
    with pytest.raises(EnvelopeValidationError, match="edge_count"):
        validate_raw_envelope(envelope)
    with pytest.raises(StreamingEnvelopeError, match="edge_count"):
        publish_envelope_artifacts(None, envelope)


def test_edge_relations_across_search_chunks():
    n = 70001
    edges = [(0, v) for v in range(1, n)]
    index = array_edge_index(edges, n, "edges")
    without_last = array_edge_index(edges[:-1], n, "edges")
    last = array_edge_index(edges[-1:], n, "edges")
    assert without_last.issubset(index)
    assert not index.issubset(without_last)
    assert last.isdisjoint(without_last)
    assert not last.isdisjoint(index)


def test_large_keys_outside_the_array_range_use_exact_pairs():
    n = 2**32 + 1
    pairs = [(n - 2, n - 1), (0, 1)]
    assert array_edge_index(pairs, n, "edges") == set(pairs)
