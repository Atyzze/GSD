from __future__ import annotations

from collections import Counter
import hashlib
import json
import math

from graph_scale_dynamics.research.proposal_intelligence import proposal_coordinates

SEARCH_MEASURE_VERSION = "search-measure-1"
DEFAULT_BIN_WIDTH = 0.25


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


def exposure_summary(events: list[dict]) -> dict:
    opportunities = [row for row in events if row.get("version") == SEARCH_MEASURE_VERSION]
    selected = [row for row in opportunities if row.get("selected")]
    units = Counter(str(row.get("dependence_unit_id") or "unknown") for row in opportunities)
    sources = Counter(str(row.get("source") or "unknown") for row in opportunities)
    return {
        "version": SEARCH_MEASURE_VERSION,
        "opportunities": len(opportunities),
        "selected": len(selected),
        "selection_rate": (len(selected) / len(opportunities) if opportunities else None),
        "dependence_units": len(units),
        "unit_exposure": dict(units),
        "sources": dict(sources),
    }


def _bin_center(value: float, width: float) -> float:
    return (math.floor(value / width) + 0.5) * width
