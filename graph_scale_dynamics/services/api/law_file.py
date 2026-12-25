from __future__ import annotations

import json
from urllib.parse import parse_qs, urlparse

from graph_scale_dynamics.domain import clock
from graph_scale_dynamics.infrastructure.json_values import normalize_json
from graph_scale_dynamics.operations import hand_fed, law_code

HISTORY = "history"
HISTORY_CONTRACT = "gsd-specimen-capsule-1"
HISTORY_KEYS = ("reproduction", "candidate", "law_dynamics", "campaign", "four_rung_phenotype", "locality_audit", "rungs",
                "equilibration", "transitions", "engine_decisions", "proposal_assessments", "measurements", "provenance",
                "compute", "active_work")
MADE_WITH = ("build_number", "engine_version", "search_space_version", "runtime_fingerprint", "environment_fingerprint")
SAID = ("one law of GSD, whole: its terms, their weights and how it moves, and the build that reads them so. Nothing of "
        "its runs is in this file. Put it in a study's import folder to have the law run, or upload it on the Custom "
        "page to start from it")


def named(payload: dict) -> dict:
    law = payload["candidate"]
    return {"law": law["candidate_id"], "label": law_code.short(law["candidate_id"]), "formula": law["law"]}


def makeup(payload: dict) -> dict:
    made = payload["reproduction"]
    study = (((made.get("campaign") or {}).get("spec") or {}).get("study_design") or {}).get("study")
    return {**named(payload), "said": SAID, "spec": payload["candidate"]["spec"], "dynamics_in_full": payload["law_dynamics"],
            "made_with": {"study": study, **{key: made.get(key) for key in MADE_WITH}}, "contract": hand_fed.CONTRACT}


def history(payload: dict) -> dict:
    return {**named(payload), "capsule_contract": HISTORY_CONTRACT, "exported_utc": clock.utc_text(),
            **{key: payload.get(key) for key in HISTORY_KEYS}}


def written(document: dict) -> str:
    return json.dumps(normalize_json(document), allow_nan=False, ensure_ascii=False, indent=2) + "\n"


def answer(handler, payload: dict):
    if parse_qs(urlparse(handler.path).query).get("file") == [HISTORY]:
        return handler._send_bytes(written(history(payload)).encode("utf-8"), "application/json; charset=utf-8")
    return handler._json(dict(payload, law_file=written(makeup(payload))))


__all__ = ["HISTORY", "HISTORY_CONTRACT", "HISTORY_KEYS", "MADE_WITH", "SAID", "answer", "history", "makeup", "named", "written"]
