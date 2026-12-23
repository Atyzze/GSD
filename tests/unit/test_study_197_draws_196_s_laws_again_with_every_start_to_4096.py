from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import focus
from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
SIZES = [64, 256, 1024, 4096]


def test_197_is_196_but_for_the_rules_of_length_it_names():
    from graph_scale_dynamics.decisions.engine import Policy
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.scheduling import proved_starts, run_length_floor
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    was, now = SD.design_for(ROOT, "196"), SD.design_for(ROOT, "197")
    changed = {key for key in set(was) | set(now) if was.get(key) != now.get(key)}
    assert changed == {"study", "name", "question", "decided", "engine", "ladder", "limits", "dex", "path", "sha256"}
    assert now["search_seeds"] == was["search_seeds"], "the same laws are drawn again"
    assert {k: v for k, v in now["engine"].items() if was["engine"].get(k) != v} == {"every_start_to": 4096}
    assert now["ladder"] == dict(was["ladder"], longest=1048576) and set(now["limits"]) - set(was["limits"]) == {
        "unmoved_starts_run_to", "run_length_floor_of", "proved_starts_run_short", "moving_starts_run_to"}
    SD.lengths_agree(now)
    blind = SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, 0), 0)
    dex = SD.ladder_to(SD.campaign_spec(now, control.shipped_spec(), SD.dex_entry(now), 1), now, SD.verify_level(now))
    for spec in (blind, dex):
        assert validate_campaign(spec) == [] and Policy.from_spec(spec).every_start_to == 4096
        assert spec["sampling_contract"]["max_sweeps_multiplier"] == 1048576 and run_length_floor.of_policy(spec, 1024)["run_length_floor_of"] == "rested"
    assert proved_starts.armed(blind) and not proved_starts.armed(dex), "a dex's proved starts run as long as their record, to be compared with it"
    assert focus.by_hand({"plan": focus.plan_for(ROOT, "197")})


def test_its_criterion_stands_on_its_design_and_names_its_reader():
    from graph_scale_dynamics.domain.science_identity import READER_FILES
    from tools import study_197_reading as T
    criterion = json.loads((READINGS / "study_197_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((ROOT / criterion["design"]).read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == set(T.BARS) and "tools/study_197_reading.py" in READER_FILES
    before = json.loads((READINGS / "study_196_criterion.json").read_text(encoding="utf-8"))["bars"]
    assert (criterion["bars"]["V7"], criterion["bars"]["V8"]) == (before["Q7"], before["Q8"])
    assert criterion["bars"]["V3"]["multiples"] == SD.design_for(ROOT, "197")["limits"]["unmoved_starts_run_to"]


def _row(chain: str, n: int, seed: int = 21, **more) -> dict:
    return dict({"candidate_id": "law", "chain": chain, "n": n, "seed": seed, "ran": True, "ended_at_cap": False, "seed_ended": "completed",
                 "certified": True, "accepted_moves": 5, "moves": 100 * n}, **more)


EVERY = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def test_a_start_without_a_size_fails_the_first_bar_unless_it_hit_the_cap():
    from tools import study_197_reading as T
    whole = [_row(start, n) for start in EVERY for n in SIZES]
    law = [{"candidate_id": "law"}]
    assert T.v1(T.by_law(whole), law, SIZES)["holds"] is True and T.v1({}, [], SIZES)["holds"] is None
    lost = [row for row in whole if row["chain"] != "cubic" or row["n"] == 64]
    assert T.v1(T.by_law(lost), law, SIZES)["missed"] == {"law": [["cubic", 256], ["cubic", 1024], ["cubic", 4096]]}
    capped = [dict(row, ended_at_cap=row["chain"] == "cubic") for row in lost]
    assert T.v1(T.by_law(capped), law, SIZES)["holds"] is True
    small = [_row(start, 64) for start in EVERY]
    assert T.v1(T.by_law(small), law, SIZES)["holds"] is True, "a law a gate stopped at 64 ran 64 alone, from every start"


def test_a_run_that_ends_at_a_length_and_a_lattice_called_at_rest_too_soon_are_named():
    from tools import study_197_reading as T
    assert T.v2([_row("bcc", 64), _row("bcc", 256, seed_ended="budget")])["holds"] is True
    assert T.v2([_row("bcc", 64, seed_ended="ceiling")])["holds"] is False
    members = {"law": {"spec": {"dynamics": {"zero_temperature": True, "sweeps": 30}}}}
    still = {"accepted_moves": 0}
    can = T.paper([_row("bcc", 64, **still), _row("fcc", 64, moves=4096 * 30 * 64, **still), _row("given", 64, **still)], members, lambda *_: False)
    assert can["early"] == [["law", "bcc", 64, 21]] and can["waited"] == 1 and T.v3(can)["holds"] is False
    cannot = T.paper([_row("bcc", 64, **still), _row("fcc", 64)], members, lambda *_: True)
    assert T.v4(cannot)["holds"] is False and cannot["proved"] == 2 and cannot["moved"] == [["law", "fcc", 64, 21]]


def test_the_laws_both_studies_drew_are_set_side_by_side():
    from tools import study_197_reading as T
    now = T.by_law([_row(start, 4096) for start in EVERY])
    was = T.by_law([_row(start, 4096) for start in EVERY[:4]] + [_row("empty", 4096, candidate_id="other")])
    assert T.beside(now, was) == {"laws": 1, "all_eight_now": 1, "all_eight_before": 0, "starts_now": 8, "starts_before": 4}


def test_a_larger_size_waits_for_the_smaller_ones_of_its_law_and_that_is_no_wait_for_a_slot():
    from tools import study_197_reading as T
    runs = [{"campaign_id": "3", "candidate_id": "law", "n": 1024, "created_utc": "2026-12-22T20:04:08Z", "finished_utc": "2026-12-22T20:27:17Z"},
            {"campaign_id": "3", "candidate_id": "law", "n": 4096, "created_utc": "2026-12-22T20:09:51Z", "finished_utc": "2026-12-22T20:38:11Z"},
            {"campaign_id": "0", "candidate_id": "law", "n": 4096, "created_utc": "2026-12-22T20:09:51Z", "finished_utc": None}]
    assert [row["created_utc"][11:19] for row in T.once_free(runs)] == ["20:04:08", "20:27:17", "20:09:51"]
