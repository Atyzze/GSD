from __future__ import annotations

from types import SimpleNamespace

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import films
from graph_scale_dynamics.research import film as F
from graph_scale_dynamics.research import planted_control
from graph_scale_dynamics.services.worker import quiet_phase

SPEC = {"dsl_version": 1, "init": "empty",
        "dynamics": {"beta": 8.0, "kind": "equilibrium", "locality": 0.88, "move_mix": {"add": 0.095, "delete": 0.81, "swap": 0.095}, "sweeps": 250},
        "terms": [{"coeff": {"c0": 5.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 4}}, {"coeff": {"c0": -6.0, "scale": "one"}, "op": "induced_square_count", "params": {}},
                  {"coeff": {"c0": 1.0, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}
N, SHORT = 64, 40
OF_204 = {"moves": 8_589_934_592_000, "accepted_moves": 38_449, "final_edges": 128, "max_degree": 4, "energy": -256.0, "seed": 1, "init": "family_random_mean_degree_29.362803"}


def _chain(seed=3, start="empty", init=None, engine=None):
    return F.Chain(dsl.normalize(SPEC), N, seed, start, init, engine)


def _record(stage):
    made = F.end_of(stage["edges"], N)
    return {"moves": stage["sweeps"] * N, "accepted_moves": stage["accepted"], "final_edges": made["edges"], "max_degree": made["max_degree"], "init": "empty",
            "census": {"components": {"size_histogram": made["sizes"]}}}


def test_a_run_of_study_204_past_a_thousand_budgets_is_made_again_to_its_record_s_end():
    engine = SimpleNamespace(run_simulation=quiet_phase.over("rust", quiet_phase.DRAWN))
    run = F.replay(_chain(OF_204["seed"], "given", OF_204["init"], engine), OF_204["moves"] // N)
    assert OF_204["moves"] * planted_control.survey(N)["weights"][0] > 1000 * planted_control.survey(N)["budget"], "longer than what a film was allowed until 1160"
    assert (run[-1]["accepted"], run[-1]["energy"]) == (OF_204["accepted_moves"], OF_204["energy"])
    assert F.differs(dict(F.end_of(run[-1]["edges"], N), accepted=run[-1]["accepted"]), OF_204) == []


def test_a_film_asks_no_budget_whatever_the_survey_says_one_is(monkeypatch):
    whole = F.replay(_chain(), SHORT, 8)
    said = planted_control.survey(N)
    monkeypatch.setattr(planted_control, "survey", lambda n: dict(said, budget=0))
    again = F.replay(_chain(), SHORT, 8)
    assert [F.graph_digest(stage["edges"]) for stage in again] == [F.graph_digest(stage["edges"]) for stage in whole] and again[-1]["proposed"] == whole[-1]["proposed"] > 0


def test_a_run_that_stops_before_its_stage_is_no_stage_of_a_film():
    chain = _chain()
    chain.to(2)
    chain.given["work_budget"] = 1
    with pytest.raises(ValueError, match=r"stopped at move [\d,]+ of 2,560 \(work_budget\)"):
        chain.to(SHORT)
    assert chain.at == 2, "it stands where its last whole stage left it"


def test_a_film_whose_graph_looks_right_but_whose_changes_are_not_its_record_s_is_refused(tmp_path):
    record = _record(F.replay(_chain(), SHORT, 8)[-1])
    kept = {key: dict(record, accepted_moves=record["accepted_moves"] + 1).get(key) for key in films.RECORD_KEPT}
    with pytest.raises(ValueError, match="not its record's end: [\\d,]+ changes made where the record made [\\d,]+$"):
        F.film(law="7eb4960fd95e86c5087d362f34d91c2c9ff09502d84eb1b8816d0a3166023572", class_number=0, spec=SPEC, start="empty", n=N, seed=3, record=kept, out=tmp_path / "other.mp4", stages=8)
    assert not (tmp_path / "other.mp4").exists()
    assert F.differs(dict(F.end_of(F.replay(_chain(), SHORT, 8)[-1]["edges"], N), accepted=record["accepted_moves"]), record) == [] and F.differs({"edges": 1, "max_degree": 1, "sizes": {}}, {"accepted_moves": 9}) == []
