from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.operations import study_design as SD

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
BABE = "a283415b" + "0" * 56


def test_199_is_198_with_every_chain_ended_by_what_is_seen_of_it_and_the_dex_first():
    from graph_scale_dynamics.operations import campaign_control as control
    from graph_scale_dynamics.scaleflow import settled
    from graph_scale_dynamics.scheduling import spent_budgets
    from graph_scale_dynamics.scheduling.campaign import validate_campaign
    from graph_scale_dynamics.scheduling.job_creation import one_shot_policy
    was, now = SD.design_for(ROOT, "198"), SD.design_for(ROOT, "199")
    changed = {key for key in set(was) | set(now) if was.get(key) != now.get(key)}
    assert changed == {"study", "name", "question", "decided", "limits", "search_seeds", "path", "sha256"}
    assert {key for key in set(was["limits"]) | set(now["limits"]) if was["limits"].get(key) != now["limits"].get(key)} == {settled.KEY, "limit_sweeps_share", spent_budgets.KEY}
    assert not set(now["search_seeds"]) & {seed for study in SD.designed_studies(ROOT) if study != "199" for seed in SD.design_for(ROOT, study).get("search_seeds") or []}
    for spec in (SD.campaign_spec(now, control.shipped_spec(), SD.entry_of(now, 0), 0), SD.ladder_to(SD.campaign_spec(now, control.shipped_spec(), SD.dex_entry(now), 1), now, SD.verify_level(now))):
        assert validate_campaign(spec) == [] and one_shot_policy(spec, 64, BABE, {"dynamics": {}})[settled.KEY] == settled.CONTRACT


def test_its_criterion_stands_on_its_design_and_names_its_reader():
    from graph_scale_dynamics.domain.science_identity import READER_FILES
    from tools import study_199_reading as T
    criterion = json.loads((READINGS / "study_199_criterion.json").read_text(encoding="utf-8"))
    assert criterion["design_sha256"] == hashlib.sha256((ROOT / criterion["design"]).read_bytes()).hexdigest()
    assert set(criterion["predictions"]) == set(T.BARS) and "tools/study_199_reading.py" in READER_FILES


def _row(n: int = 64, start: str = "empty", seed: int = 0, moves: int = 1, **more) -> dict:
    return dict({"candidate_id": BABE, "n": n, "chain": start, "seed": seed, "ran": True, "moves": moves * n, "certified": False, "ended_at_cap": False, "seconds": 1.0,
                 "final_edges": 2 * n, "max_degree": 4}, **more)


def test_a_chain_counts_once_by_the_furthest_of_its_runs_and_one_that_goes_on_leaves_the_bar_open():
    from graph_scale_dynamics.operations import to_the_end
    from tools import study_199_reading as T
    seeds = T.seeds_of([_row(moves=10), _row(moves=80, certified=True), _row(start="fcc", ended_at_cap=True), _row(start="bcc", moves=5)])
    found = T.x1(seeds, [])
    assert found["holds"] is None and found["ends"] == {T.SETTLED: 1, T.AT_THE_CAP: 1, T.GOES_ON: 1}
    assert T.x1(T.seeds_of([_row(certified=True)]), [])["holds"] is True
    assert T.x1(seeds, [{"candidate_id": BABE, "n": 64, "seed": 0, "requested_by": to_the_end.BY, "status": "failed"}])["holds"] is False
    assert T.reported(seeds)["chains_by_runs"] == {"1": 2, "2": 1}


def test_the_lattice_law_must_end_as_the_closed_lattice_from_all_eight_starts():
    from tools import study_199_reading as T
    bar, starts = T.criterion()["bars"]["X2"], ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")
    every = [_row(start=start, certified=True) for start in starts]
    assert T.x2(T.seeds_of(every), bar)["holds"] is True and T.x2(T.seeds_of(every[:7]), bar)["holds"] is None
    assert T.x2(T.seeds_of([*every, _row(seed=1)]), bar)["holds"] is None, "one of its chains goes on"
    assert T.x2(T.seeds_of([*every, _row(seed=1, certified=True, final_edges=127)]), bar)["holds"] is False
