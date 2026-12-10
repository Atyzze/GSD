from __future__ import annotations

from pathlib import Path

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import campaign_laws

ROOT = Path(__file__).resolve().parents[2]
RAW = {"dsl_version": 1, "init": "empty",
       "dynamics": {"kind": "equilibrium", "beta": 2.0, "sweeps": 30, "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}},
       "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}]}


class _Repo:
    def __init__(self) -> None:
        self.held: dict[tuple[str, str], tuple] = {}

    def candidate(self, law: str, campaign_id: str):
        found = self.held.get((str(law), str(campaign_id)))
        return None if found is None else {"candidate_id": law, "state": found[-1]}

    def insert_candidate(self, law, campaign_id, spec, dynamics, complexity, state):
        self.held.setdefault((str(law), str(campaign_id)), (spec, dynamics, complexity, state))


def test_a_law_is_put_by_its_normalized_spec_under_its_fingerprint_in_the_state_named():
    repo = _Repo()
    normalized = dsl.normalize(RAW)
    law = campaign_laws.put(repo, "7", RAW, "PROPOSED")
    assert law == dsl.fingerprint(normalized)
    assert repo.held[(law, "7")] == (normalized, "equilibrium", dsl.complexity(normalized), "PROPOSED")
    assert campaign_laws.put(repo, "8", RAW, "HELD", law=law) == law and repo.held[(law, "8")][-1] == "HELD"
    assert campaign_laws.put(repo, "7", RAW, "EXTENDING", only_if_absent=True) == law
    assert repo.held[(law, "7")][-1] == "PROPOSED", "a law already in the campaign keeps its state"


def test_the_operations_put_a_law_into_a_campaign_only_through_it():
    places = ("register.py", "standing_controls.py", "push_ladder.py", "study_design.py", "study_map.py")
    for name in places:
        source = (ROOT / "graph_scale_dynamics" / "operations" / name).read_text(encoding="utf-8")
        assert "campaign_laws.put(" in source and "insert_candidate(" not in source, name
    others = [path.name for path in (ROOT / "graph_scale_dynamics" / "operations").glob("*.py")
              if path.name != "campaign_laws.py" and "insert_candidate(" in path.read_text(encoding="utf-8")]
    assert others == [], others
