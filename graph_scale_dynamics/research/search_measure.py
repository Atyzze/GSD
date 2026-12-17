from __future__ import annotations

import hashlib
import json
import math

from graph_scale_dynamics.research.proposal_intelligence import proposal_coordinates

SEARCH_MEASURE_VERSION = "search-measure-1"


def _encoded(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def dependence_unit(spec: dict) -> tuple[str, str]:
    coordinates = proposal_coordinates(spec)
    family_id = coordinates["family_id"]
    return f"family:{family_id}", coordinates["family_label"]


def exposure_record(spec: dict, *, source: str, lineage_parent: str | None,
                    pool_id: str, pool_index: int, selected: bool = False,
                    candidate_id: str | None = None) -> dict:
    coordinates = proposal_coordinates(spec)
    unit_id, unit_label = dependence_unit(spec)
    fingerprint_payload = {
        "version": SEARCH_MEASURE_VERSION,
        "pool_id": pool_id,
        "pool_index": int(pool_index),
        "proposal": coordinates["physical_equivalence_id"],
        "source": source,
        "lineage_parent": lineage_parent,
    }
    event_id = hashlib.sha256(_encoded(fingerprint_payload).encode()).hexdigest()
    return {
        "event_id": event_id,
        "version": SEARCH_MEASURE_VERSION,
        "pool_id": pool_id,
        "pool_index": int(pool_index),
        "source": source,
        "lineage_parent": lineage_parent,
        "selected": bool(selected),
        "candidate_id": candidate_id,
        "dependence_unit_id": unit_id,
        "dependence_unit_label": unit_label,
        "coordinates": coordinates,
    }


def _bin_center(value: float, width: float) -> float:
    return (math.floor(value / width) + 0.5) * width
