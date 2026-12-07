from __future__ import annotations

from graph_scale_dynamics.observability.chains_course import CONTRACT, COURSE_FIELDS, seed_chains_course
from graph_scale_dynamics.research import certificate_audit as A
from graph_scale_dynamics.scaleflow import engine_door
from graph_scale_dynamics.scaleflow.one_shot import run_one_shot

PULLED_AND_HELD = {"dsl_version": 1, "init": "empty",
                   "dynamics": {"kind": "equilibrium", "beta": 2.0, "sweeps": 12,
                                "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}},
                   "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": -0.3, "scale": "one"}},
                             {"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 0.4, "scale": "one"}}]}


def test_each_chain_s_course_carries_the_two_sides_of_its_energy_and_each_term_s_first_and_last():
    envelope = run_one_shot(PULLED_AND_HELD, 64, 0, one_shot=A.policy(A.spec_187(), 64, PULLED_AND_HELD, 8),
                            initial_multiplier=4, simulate=engine_door.simulate_of("rust"))
    course = seed_chains_course(envelope)
    assert CONTRACT == "chains-course-2" and course["fields"]["course"] == list(COURSE_FIELDS)
    assert COURSE_FIELDS[:3] == ("sweep", "energy_per_node", "mean_degree"), "the pages read the first three by place"
    for name in ("empty", "given"):
        rows = course[name]["course"]
        assert all(abs(row[3] + row[4] - row[1]) <= 1e-4 * max(1.0, abs(row[1])) for row in rows), (
            "the + side and the - side together are the energy")
        edge, anchor = course[name]["terms"]
        assert edge["op"] == "edge_count" and edge["last"] < 0, "each edge is rewarded: the - side"
        assert anchor["op"] == "degree_anchor" and anchor["last"] > 0, "a degree away from 4 is paid for: the + side"
    assert course["empty"]["terms"][1]["first"] == 6.4, "from empty every node is 4 from its anchor: 0.4 x 16 a node"
    assert course["empty"]["course"][0][3] == 6.4 and course["empty"]["course"][0][4] == 0.0
