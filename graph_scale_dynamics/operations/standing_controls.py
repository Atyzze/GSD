from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics import PROJECT_ROOT

STANDING_CONTROLS_CONTRACT = "gsd-standing-controls-1"
NAME = "campaign-standing-controls"
CRITERION = Path(PROJECT_ROOT) / "graph_scale_dynamics" / "resources" / "readings" / "controls_criterion_2.json"
BASE_SPEC = Path(PROJECT_ROOT) / "graph_scale_dynamics" / "resources" / "configs" / "campaign_engine_survey.json"
LEAST_BUDGET_SECONDS = 4 * 3600.0
NOT_MADE = ("no campaign of the standing controls is made in a new folder since 1001: the dex is the control, and a "
            "law of known answer is hand fed through the study's import folder "
            "(graph_scale_dynamics/resources/hand_fed/known_answers.json holds the five)")


def load_criterion(path: Path = CRITERION) -> dict | None:
    path = Path(path)
    from graph_scale_dynamics.resources import committed
    return committed.read(path) if path.is_file() else None


def laws(criterion: dict) -> list[dict]:
    from graph_scale_dynamics.dsl.dsl import fingerprint
    return [dict(law, candidate_id=fingerprint(law["spec"])) for law in criterion["laws"]]


def campaign_spec(criterion: dict, base: dict | None = None) -> dict:
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.scheduling.ladder_spec import engine_ladder
    from graph_scale_dynamics.scheduling.limits import units_for_seconds
    spec = json.loads(json.dumps(base if base is not None else json.loads(BASE_SPEC.read_text(encoding="utf-8"))))
    spec["proposer"] = {"pool_min": 1}
    spec["search_policy"] = {"contract": "gsd-hand-1", "kind": "hand"}
    policy_of_base = Policy.from_spec(spec)
    sizes = [int(n) for n in criterion["rungs"]]
    least = units_for_seconds(spec, LEAST_BUDGET_SECONDS)
    engine_ladder(spec, base_sizes=sizes, deep_sizes=[], seeds=int(criterion["seeds"]),
                  budgets={n: max(policy_of_base.work_budget(n), least) for n in sizes})
    policy = spec["policy"]
    policy["initial_sweeps_multiplier"] = {str(n): 4 for n in sizes}
    policy["max_sweeps_multiplier"] = 16
    known = laws(criterion)
    spec["sampling_contract"] = dict(spec.get("sampling_contract") or {}, max_sweeps_multiplier=16,
                                     given_start_by_law={law["candidate_id"]: dict(law["given_start"])
                                                          for law in known})
    spec["sampling_contract"].pop("given_start", None)
    spec["operator_whitelist"] = sorted({term["op"] for law in known for term in law["spec"]["terms"]})
    spec["name"] = criterion.get("campaign_name") or NAME
    spec["complexity_budget"] = 12
    spec["max_active_candidates"] = len(known)
    spec["controls_criterion"] = criterion["contract"]
    spec["description"] = criterion.get("campaign_description") or (
        "The standing controls: laws whose answer is known, each with a chain started at the answer, at "
        "every size of the survey's ladder, three seeds, the audit sample at 100% below 16,384 and the deep salt's "
        "0.5% from it (a review's finding L19), no proposals; every probe reads "
        "both chains. The criterion, committed before any run: graph_scale_dynamics/resources/readings/controls_criterion_2.json; judge it "
        "with tools/positive_control.py check <bundle>.")
    return spec


def existing(repo, name: str = NAME) -> list[dict]:
    return [c for c in repo.all_campaigns() if str((c.get("spec") or {}).get("name")) == name]


def _insert_laws(repo, campaign_id: str, spec: dict, criterion: dict) -> int:
    from graph_scale_dynamics.domain.model import CandidateState
    from graph_scale_dynamics.dsl import dsl
    held = {str(c["candidate_id"]) for c in repo.candidates(campaign_id)}
    added = 0
    for law in laws(criterion):
        if law["candidate_id"] in held:
            continue
        raw = law["spec"]
        problems = dsl.validate(raw, complexity_budget=spec["complexity_budget"],
                                operator_whitelist=spec["operator_whitelist"])
        if problems:
            raise ValueError(f"law of known answer {law['label']} is not a valid law: {problems}")
        normalized = dsl.normalize(raw)
        repo.insert_candidate(law["candidate_id"], campaign_id, normalized, normalized["dynamics"]["kind"],
                              dsl.complexity(normalized), CandidateState.PROPOSED.value)
        added += 1
    return added


def ensure(repo, *, criterion: dict | None = None) -> dict:
    criterion = criterion if criterion is not None else load_criterion()
    if criterion is None:
        return {"contract": STANDING_CONTROLS_CONTRACT, "created": None, "why": "no committed criterion"}
    found = existing(repo, criterion.get("campaign_name") or NAME)
    if not found:
        return {"contract": STANDING_CONTROLS_CONTRACT, "created": None, "why": NOT_MADE}
    campaign = found[0]
    campaign_id = str(campaign["campaign_id"])
    if str(campaign.get("status")) == "archived":
        return {"contract": STANDING_CONTROLS_CONTRACT, "created": None, "archived": campaign_id,
                "why": "archived by the operator; given no laws"}
    added = _insert_laws(repo, campaign_id, campaign.get("spec") or {}, criterion)
    return {"contract": STANDING_CONTROLS_CONTRACT, "created": None, "added": added, "campaign_id": campaign_id,
            "why": "made before 1001; kept as it is"}


ANSWERS = {"periodic_square_lattice": "the square lattice", "periodic_cubic_quotient": "the cubic lattice"}
HAND_FED_WORDS = ("a law of known answer this folder was given before 1001 in a campaign of its own, the check that "
                  "the instrument on this build and host reads right; it runs two chains a seed there, not the eight "
                  "starts of a study's law: one from empty and one started at its answer")


def said_of(repo, campaign_id: str | None, law: str) -> dict | None:
    campaign_of = getattr(repo, "campaign", None)
    if not campaign_id or not callable(campaign_of):
        return None
    spec = (campaign_of(str(campaign_id)) or {}).get("spec") or {}
    if not spec.get("controls_criterion"):
        return None
    given = ((spec.get("sampling_contract") or {}).get("given_start_by_law") or {}).get(str(law)) or {}
    family = str(given.get("family") or "")
    answer = ANSWERS.get(family) or family.replace("_", " ") or "its declared answer"
    known = next((each for each in laws(load_criterion() or {"laws": []}) if each["candidate_id"] == str(law)), {})
    return {"contract": STANDING_CONTROLS_CONTRACT, "campaign": str(campaign_id), "label": known.get("label"),
            "role": known.get("role"), "what": known.get("what"), "criterion": spec.get("controls_criterion"),
            "starts": ["empty", answer], "answer": answer, "answer_family": family or None,
            "said": f"{HAND_FED_WORDS}, {answer}"}


def repair(repo) -> dict:
    return ensure(repo)


def render(result: dict) -> list[str]:
    if not result.get("added"):
        return []
    return [f"hand fed: Campaign {result['campaign_id']}, the laws of known answer this folder was given before "
            f"1001, given the {result['added']} of them it lacked"]
