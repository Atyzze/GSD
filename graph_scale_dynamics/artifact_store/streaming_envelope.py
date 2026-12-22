from __future__ import annotations

from graph_scale_dynamics.artifact_store.blobstore import BlobStore
from graph_scale_dynamics.artifact_store.edge_validation import array_edge_index
from graph_scale_dynamics.artifact_store.envelope import EnvelopeValidationError, validate_raw_envelope
from graph_scale_dynamics.artifact_store.retention import compact_payload, degree_histogram
from graph_scale_dynamics.domain import chain_list as CL


StreamingEnvelopeError = EnvelopeValidationError


def publish_envelope_artifacts(
    store: BlobStore,
    envelope: dict,
    *,
    expected_n: int | None = None,
    expected_seed: int | None = None,
    expected_start: str | None = None,
    expected_job_id: str | None = None,
    expected_candidate_id: str | None = None,
    keep_checkpoint: bool = True,
    compresslevel: int = 1,
) -> dict:
    histograms = {}

    def remember_histogram(name, n, edges):
        histograms[name] = degree_histogram(n, edges, compact=True)

    validate_raw_envelope(
        envelope, expected_n=expected_n, expected_seed=expected_seed, expected_start=expected_start,
        expected_job_id=expected_job_id, expected_candidate_id=expected_candidate_id,
        edge_index=array_edge_index, on_chain_edges=remember_histogram,
    )
    compact = compact_payload(envelope, histograms)
    compact_digest, compact_size = store.put_json_stream(compact, compresslevel=compresslevel)
    from graph_scale_dynamics.artifact_store.chain_record import XZ_PRESET, encode_record
    record_digest, record_size = store.put_bytes(encode_record(envelope))
    checkpoint_digest = None
    checkpoint_size = 0
    checkpoint_body_state = None
    if keep_checkpoint:
        checkpoint = envelope["sampling_checkpoint"]
        checkpoint_payload = {
            "schema": "simulation-resume-checkpoint-v1",
            "source_schema": envelope.get("schema"),
            "job_id": envelope.get("job_id"),
            "candidate_id": envelope.get("candidate_id"),
            "candidate_fingerprint": envelope.get("candidate_fingerprint"),
            "execution_spec_hash": envelope.get("execution_spec_hash"),
            "n": envelope.get("n"),
            "seed": envelope.get("seed"),
            "sweeps_multiplier": envelope.get("sweeps_multiplier", 1),
            "sampling_checkpoint": checkpoint,
        }
        checkpoint_digest, checkpoint_size = store.put_json_stream_transient(
            checkpoint_payload, compresslevel=compresslevel
        )
        checkpoint_body_state = "transient"
    raw_digest, raw_size, raw_uncompressed_size = store.put_json_stream_transient_with_stats(
        envelope, compresslevel=compresslevel
    )
    final = CL.record(envelope, CL.FROM_EMPTY).get("final") or {}
    peak = int(final.get("peak_edge_count", 0) or 0)
    if peak <= 0:
        for row in CL.trajectory(envelope, CL.FROM_EMPTY):
            if isinstance(row, dict):
                peak = max(peak, int(row.get("edges", 0) or 0))
        peak = max(peak, int(final.get("edge_count", 0) or 0))
    from graph_scale_dynamics.artifact_store.retention import chain_summaries
    return {
        "artifact_manifest_contract": "simulation-artifact-manifest-v1",
        "chains": chain_summaries(compact, (envelope.get("rung_terminal") or {}).get("timing")),
        "execution_key": compact.get("execution_spec_hash"),
        "raw_digest": raw_digest,
        "raw_size": int(raw_size),
        "raw_uncompressed_size": int(raw_uncompressed_size),
        "raw_body_state": "transient",
        "raw_storage_tier": "tmpfs",
        "raw_encoding": f"gzip-{max(1, min(9, int(compresslevel)))}",
        "compact_digest": compact_digest,
        "compact_size": int(compact_size),
        "record_digest": record_digest,
        "record_size": int(record_size),
        "record_encoding": f"xz-{XZ_PRESET}",
        "checkpoint_digest": checkpoint_digest,
        "checkpoint_size": int(checkpoint_size),
        "checkpoint_body_state": checkpoint_body_state,
        "checkpoint_storage_tier": ("tmpfs" if checkpoint_body_state == "transient" else None),
        "checkpoint_encoding": f"gzip-{max(1, min(9, int(compresslevel)))}",
        "final": final,
        "resource_usage": envelope.get("resource_usage") if isinstance(envelope.get("resource_usage"), dict) else {},
        "trajectory_diagnostics": envelope.get("trajectory_diagnostics") if isinstance(envelope.get("trajectory_diagnostics"), dict) else {},
        "peak_edge_count": int(peak),
    }
