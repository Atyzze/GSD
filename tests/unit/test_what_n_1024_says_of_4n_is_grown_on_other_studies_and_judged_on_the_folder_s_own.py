from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.research import low_n as L

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "graph_scale_dynamics" / "resources" / "readings"
OWN, OTHER = L.source_of("193"), L.source_of("192")


def _rung(law: str, n: int, source: str, **starts) -> dict:
    return {"law": law, "n": n, "source": source,
            "per_start": {start: {p: [value, 0.01] for p, value in probes.items()} for start, probes in starts.items()}}


def _rungs() -> list[dict]:
    return [_rung("a", 1024, OTHER, empty={}, square={"d_s": 2.0}), _rung("a", 4096, OTHER, empty={}, square={"d_s": 2.05}),
            _rung("b", 1024, OTHER, empty={}), _rung("b", 4096, OTHER, empty={"d_s": 1.0}),
            _rung("c", 1024, OWN, empty={}, square={"d_s": 2.0, "d_V": 2.0}),
            _rung("c", 4096, OWN, empty={}, square={"d_s": 2.3, "d_V": 2.02}),
            _rung("d", 4096, OWN, given={}), _rung("d", 16384, OWN, given={"d_V": 1.0})]


def test_a_rule_is_grown_on_the_readings_of_other_studies_and_judged_on_the_folder_s_own():
    frozen = L.criterion(_rungs(), own=OWN, dex="dex_x", sha256="0" * 64)
    assert frozen["grown_on"] == {OTHER: 3}, "the folder's own readings are not used to grow a rule"
    grown = {rule["key"]: rule for rule in frozen["rules"]}
    assert grown["dark|twin|1024"]["pairs"] == 2 and grown["dark|twin|1024"]["exceptions"] == 1
    assert grown["holds|d_s|1024"] == dict(grown["holds|d_s|1024"], pairs=1, exceptions=0)
    found = L.judged(frozen, _rungs(), {("d", 16384, "given"): 3600.0, ("c", 4096, "empty"): 1800.0})
    rules = {rule["key"]: rule for rule in found["rules"]}
    assert rules["dark|twin|1024"]["verdict"] == "holds" and rules["dark|twin|1024"]["hours_spared"] == 0.5
    assert rules["holds|d_s|1024"]["verdict"] == "fails" and rules["holds|d_s|1024"]["named"] == [
        "c square N=1,024: d_s 2.00 to 2.30"], "each exception is named, the probe's move with it"
    assert "dark|twin|4096" not in rules, "a rule not grown elsewhere is not judged here"
    assert found["holds"] == 1 and found["fails"] == 1
    assert L.lines(found)[0] == f"{OWN}: 1 rules hold, 1 fail (the criterion grown on dex_x)"


def test_193_s_reading_is_judged_on_the_criterion_committed_with_it():
    frozen = json.loads((READINGS / "low_n_criterion_1.json").read_text(encoding="utf-8"))
    found = json.loads((READINGS / "study_193_low_n_reading.json").read_text(encoding="utf-8"))
    assert frozen["contract"] == found["contract"] == L.CONTRACT and frozen["own"] == found["own"] == OWN
    assert OWN not in frozen["grown_on"] and set(frozen["grown_on"]) == {L.source_of(s) for s in ("190", "191", "192")}
    assert [r["key"] for r in found["rules"]] == [r["key"] for r in frozen["rules"]]
    verdicts = {r["key"]: r["verdict"] for r in found["rules"]}
    assert verdicts["dark|lattice|16384"] == verdicts["dark|twin|16384"] == "holds", (
        "no start that no probe reads at 16,384 reads at 65,536, on 193's own laws")
    assert verdicts["dark|twin|1024"] == "fails" and found["holds"] == 2
