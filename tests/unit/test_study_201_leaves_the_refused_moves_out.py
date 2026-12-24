from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import study_design as SD
from graph_scale_dynamics.services.worker import quiet_phase as P

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
BABE = "a283415b" + "0" * 56


def _specs(study: str) -> list[dict]:
    from graph_scale_dynamics.operations import campaign_control as control
    now = SD.design_for(ROOT, study)
    return [SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, 0), 0), SD.ladder_to(SD.campaign_spec(now, control.shipped_spec(), SD.dex_entry(now), 1), now, SD.verify_level(now))]


def test_201_is_200_with_the_quiet_engine_and_no_laws_of_its_own():
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    was, now = SD.design_for(ROOT, "200"), SD.design_for(ROOT, "201")
    assert {key for key in set(was) | set(now) if was.get(key) != now.get(key)} == {"study", "name", "question", "decided", "limits", "focus_plan", "search_seeds", "path", "sha256"}
    assert {key: value for key, value in now["limits"].items() if was["limits"].get(key) != value} == {P.KEY: P.CONTRACT} and set(was["limits"]) < set(now["limits"])
    assert set(was["focus_plan"]["search"]) - set(now["focus_plan"]["search"]) == {"hand_fed"}, "nothing is put into the import folder that the operator did not put there"
    assert not set(now["search_seeds"]) & {seed for study in SD.designed_studies(ROOT) if study != "201" for seed in SD.design_for(ROOT, study).get("search_seeds") or []}
    assert all(validate_campaign(spec) == [] for spec in _specs("201"))


def test_each_job_of_201_asks_for_the_quiet_engine_and_none_of_200_does():
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    for at in (0, 1):
        was, now = (one_shot_policy(_specs(study)[at], 64, BABE, {"dynamics": {}}) for study in ("200", "201"))
        assert P.asked(now) and not P.asked(was) and {key for key in now if now[key] != was.get(key)} == {P.KEY}


def test_its_criterion_stands_on_its_design_and_names_its_reader():
    from graph_scale_dynamics.domain.science_identity import READER_FILES
    from tools import study_201_reading as T
    criterion = json.loads((READINGS / "study_201_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((ROOT / criterion["design"]).read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == set(T.BARS) and "tools/study_201_reading.py" in READER_FILES


def test_the_reading_says_at_which_sweep_the_runs_of_a_size_went_quiet():
    from tools import study_201_reading as T
    rows = [{"n": 64, "ran": True, "quiet_from_sweep": sweep, "seconds": 3600.0} for sweep in (1000, 3000, 9000, None)] + [{"n": 4096, "ran": True, "seconds": 1.0}, {"n": 64, "ran": False}]
    assert T.quiet(rows) == {"64": {"runs": 4, "quiet": 3, "middle_sweep": 3000, "core_hours": 4.0}, "4096": {"runs": 1, "quiet": 0, "middle_sweep": None, "core_hours": 0.0}}


def test_a_run_that_went_quiet_is_not_held_to_the_bit_of_a_record_that_did_not():
    from graph_scale_dynamics.operations import dex as D

    def row(**more):
        return dict({"law": BABE, "n": 64, "seed": 1, "replicate": 0, "chain": "empty", "init": "empty", "moves": 640, "ran": True, "science": "s", "source": "dex", "accepted_moves": 5, "final_edges": 128}, **more)
    here = dict(row(), source="here")
    same = D.verify([row()], [here], by="here", science="s")[BABE]
    assert (same["agree"], same["differ"], same["other_length"]) == (1, 0, 0)
    assert D.verify([row()], [dict(here, accepted_moves=6)], by="here", science="s")[BABE]["differ"] == 1
    both = D.verify([row(), row(seed=2)], [dict(here, accepted_moves=6, quiet_from_sweep=5), dict(here, seed=2)], by="here", science="s")[BABE]
    assert (both["agree"], both["differ"], both["other_length"]) == (1, 0, 1), "it is another run of its seed, as one of another length is"
