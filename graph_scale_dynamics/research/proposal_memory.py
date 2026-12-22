from __future__ import annotations


from graph_scale_dynamics.research.hamiltonian_preflight import preflight_assessment
from graph_scale_dynamics.research.proposal_intelligence import (
    candidate_family, coefficient_region, scaling_profile,
)

FAMILY_MEMORY_VERSION = "family-memory-3"

def proposal_assessment(spec: dict, family_memory: dict[str, dict],
                        config: dict | None = None) -> dict:
    cfg = {
        "exploration_floor": 0.08,
        "unseen_region_boost": 1.35,
        "saturated_region_multiplier": 0.25,
        "positive_region_multiplier": 1.75,
        "exploration_override_fraction": 1.0,
    } | (config or {})
    family_id, family_label = candidate_family(spec)
    region_id, region_label = coefficient_region(spec)
    profile = scaling_profile(spec)
    preflight = preflight_assessment(spec)
    preflight_multiplier = float(preflight.get("allocation_multiplier") or 1.0)
    memory = family_memory.get(family_id)
    if memory is None:
        weight = max(float(cfg["exploration_floor"]), 1.5 * preflight_multiplier)
        return {
            "version": FAMILY_MEMORY_VERSION, "family_id": family_id,
            "family_label": family_label, "coefficient_region_id": region_id,
            "coefficient_region_label": region_label, "scaling_profile": profile,
            "physical_equivalence_id": preflight["physical_equivalence_id"],
            "physical_classification": preflight["classification"],
            "preflight": preflight,
            "score": weight, "allocation_weight": weight, "category": "novel",
            "exhausted": False, "saturated": False, "region_saturated": False,
            "would_admit": True, "exploration_floor": float(cfg["exploration_floor"]),
            "reasons": ["structural Hamiltonian family is unseen", *preflight["warnings"]],
        }
    reasons = [
        f"family has {memory['candidates']} candidates",
        f"terminal/park rejection rate {memory['reject_rate']:.3f}",
        f"family category {memory['category']}",
        f"recent proposal share {memory['recent_share']:.3f}",
    ]
    weight = float(memory.get("allocation_weight", 1.0)) * preflight_multiplier
    reasons.extend(preflight["warnings"])
    region = (memory.get("regions") or {}).get(region_id)
    region_saturated = bool(region and region.get("saturated"))
    if region is None:
        weight *= float(cfg["unseen_region_boost"])
        reasons.append("coefficient neighbourhood is unseen inside this family")
    elif region.get("positive"):
        weight *= float(cfg["positive_region_multiplier"])
        reasons.append("coefficient neighbourhood has positive downstream evidence")
    elif region_saturated:
        weight *= float(cfg["saturated_region_multiplier"])
        reasons.append("coefficient neighbourhood repeatedly rejected; strongly downweighted")
    if memory.get("exhausted"):
        reasons.append("homogeneous family exhaustion detected; exploration floor retained")
    elif memory.get("saturated"):
        reasons.append("broad no-yield family saturation detected; new regions remain explorable")
    elif memory.get("positive"):
        reasons.append("family has positive downstream evidence")
    elif memory.get("active"):
        reasons.append("family still has active members")
    weight = max(float(cfg["exploration_floor"]), weight)
    return {
        "version": FAMILY_MEMORY_VERSION, "family_id": family_id,
        "family_label": family_label, "coefficient_region_id": region_id,
        "coefficient_region_label": region_label, "scaling_profile": profile,
        "physical_equivalence_id": preflight["physical_equivalence_id"],
        "physical_classification": preflight["classification"],
        "preflight": preflight,
        "score": weight, "allocation_weight": weight,
        "category": memory.get("category", "uncertain"),
        "exhausted": bool(memory.get("exhausted")),
        "saturated": bool(memory.get("saturated")),
        "region_saturated": region_saturated,
        "would_admit": True,
        "exploration_floor": float(cfg["exploration_floor"]),
        "reasons": reasons,
    }
