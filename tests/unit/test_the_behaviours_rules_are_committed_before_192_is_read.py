from __future__ import annotations

import hashlib
import json
from pathlib import Path

from graph_scale_dynamics.research import compression as K
from tests.unit.test_the_classes_are_compressed_to_the_fewest_rules import _dex
from tools import compression_prediction as CP

ROOT = Path(__file__).resolve().parents[2]
COMMITTED = ROOT / "graph_scale_dynamics" / "resources" / "readings" / CP.CRITERION
PINNED = "4d5d945abfb5228e2c487f4549954439f1b9836ebd2dca3f78cc3710c4a5459c"


def test_the_committed_rules_are_the_ones_grown_on_dex_191_and_never_rewritten():
    raw = COMMITTED.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PINNED, "the criterion was committed before 192 was read: never rewrite it"
    criterion = json.loads(raw)
    rules = criterion["behaviour_rules"]
    assert rules["source"] == "dex_191_2026-12-10T22-17-49Z" and rules["rules"] == 18 and len(rules["behaviours"]) == 33
    trained = rules["trained_on"]
    assert trained["count"] == len(trained["laws"]) == 290
    assert hashlib.sha256("\n".join(trained["laws"]).encode()).hexdigest() == trained["sha256"]
    assert criterion["floor"] == 0.35 and criterion["beat"] == 0.15 and set(criterion["predictions"]) == {"C1", "C2"}


def _rows(monkeypatch, rows):
    dex = _dex(rows)
    laws = [entry["law"] for entry in dex["laws"]]
    monkeypatch.setattr(K, "zones_of", lambda _dex: {law: (f"Z{index}", law) for index, law in enumerate(laws)})
    return dex, laws


def test_frozen_rules_tell_a_new_law_and_count_each_zone_once(monkeypatch):
    dex, laws = _rows(monkeypatch, [(-2.0 - i / 10, 4, 0.2, "C1") for i in range(6)]
                      + [(1.0 + i / 10, 4, 0.2, "C2") for i in range(6)])
    rules = K.frozen(dex, rules=4, source="dex_1")
    assert rules["rules"] == 2 and rules["trained_on"]["count"] == 12
    assert {leaf["behaviour"] for leaf in rules["leaves"]} == {"B1", "B2"}
    spec = dex["laws"][0]["spec"]
    assert K.told_by(rules, spec) == K.told_by(rules, dex["laws"][1]["spec"]), "laws of one side read alike"
    assert K.agreeing(rules, {"triangular": "unsettled"}) == ["B1", "B2"], "an unread start agrees with any behaviour"
    judged = K.judged(rules, dex)
    assert judged["laws"] == 0, "the rules' own laws are left out"
    mine = K.judged(rules, dex, with_trained=True)
    assert mine["laws"] == 12 and mine["zones"] == 12 and mine["told"] == 1.0 and mine["told_by_zone"] == 1.0
    assert mine["common_by_zone"] == 0.5


def test_the_verdicts_wait_for_ten_zones_then_judge_the_floor_and_the_bar():
    criterion = {"floor": 0.35, "beat": 0.15}
    assert CP.verdicts({"zones": 9, "told_by_zone": 0.9, "common_by_zone": 0.1}, criterion)["C1"]["verdict"] == "not yet"
    said = CP.verdicts({"zones": 20, "told_by_zone": 0.40, "common_by_zone": 0.30}, criterion)
    assert said["C1"]["verdict"] == "holds" and said["C2"]["verdict"] == "fails"
    said = CP.verdicts({"zones": 20, "told_by_zone": 0.30, "common_by_zone": 0.05}, criterion)
    assert said["C1"]["verdict"] == "fails" and said["C2"]["verdict"] == "holds"
