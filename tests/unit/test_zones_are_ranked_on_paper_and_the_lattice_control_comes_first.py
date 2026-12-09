from __future__ import annotations

RINGS_TERMS = [("degree_anchor", {"k": 9}, 0.0587954), ("degree_anchor_abs", {"k": 2}, 2.0562)]
DEGREE_TERMS = [("degree_anchor_abs", {"k": 19}, 15.917488849), ("degree_cube_sum", {}, 0.0968841508252),
                ("square_count", {}, -0.0131179918623)]
SHAPED_TERMS = [("degree_anchor", {"k": 4}, 5.0), ("induced_square_count", {}, -6.0)]


def _law(terms, scale: float = 1.0) -> dict:
    from graph_scale_dynamics.dsl import dsl
    return dsl.normalize({"dsl_version": 1, "init": "empty",
                          "dynamics": {"beta": 0.5, "kind": "equilibrium", "sweeps": 30, "zero_temperature": True,
                                       "move_mix": {"add": 0.425, "delete": 0.425, "swap": 0.15}},
                          "terms": [{"coeff": {"c0": c * scale, "scale": "one"}, "op": op, "params": params}
                                    for op, params, c in terms]})


def _laws(rows) -> dict[str, dict]:
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import zone_choice as Z
    return {dsl.fingerprint(spec): {"spec": spec, "verdict": Z.CONFIRMED, "code": code, "score": score, "control": False}
            for code, spec, score in rows}


def test_a_law_open_on_paper_is_zoned_before_bigger_families_whose_degree_decides_or_forces():
    from graph_scale_dynamics.operations import zone_choice as Z
    rows = [(f"R{i}", _law(RINGS_TERMS, 1.0 + 0.01 * i), 38) for i in range(6)]
    rows += [(f"D{i}", _law(DEGREE_TERMS, 1.0 + 0.01 * i), 45) for i in range(4)]
    rows += [("S1", _law(SHAPED_TERMS), 1)]
    found = Z.first(_laws(rows), radius=0.1)
    assert found["chosen"]["code"] == "S1" and found["chosen"]["near"] == 1, (
        "one law whose squares can choose its structure goes before four whose degree decides it")
    assert [g["paper"]["verdict"] for g in found["groups"]] == ["shaped", "set by degree", "forced"]
    assert [p["code"] for p in found["paper"]] == [g["code"] for g in found["groups"] if Z.on_paper(g)]
    rings = found["paper"][0]
    assert rings["laws"] == 6 and rings["paper"]["class"] == "rings" and rings["edges"], (
        "the ring family is written on paper with its degree edges and never run")
    assert "written on paper, no run" in found["why"] and "a set of rings" in found["why"]


def test_a_dex_of_forced_families_alone_leaves_no_zone_to_run():
    from graph_scale_dynamics.operations import zone_choice as Z
    found = Z.first(_laws([(f"R{i}", _law(RINGS_TERMS, 1.0 + 0.01 * i), 38) for i in range(3)]), radius=0.1)
    assert found["chosen"] is None and found["why"].startswith("no verified law left whose degree terms leave")
    assert found["paper"][0]["paper"]["verdict"] == "forced"


def test_the_lattice_control_is_chosen_once_before_any_law_of_the_dex():
    from graph_scale_dynamics.operations import standing_controls as S
    from graph_scale_dynamics.operations import zone_choice as Z
    controls = S.laws(S.load_criterion())
    first = Z.known_first(controls, done=set())
    p1 = next(c for c in controls if c["label"] == "P1")
    assert first["code"] == "P1" and first["centre"] == p1["candidate_id"] and first["control"] == "P1"
    assert first["paper"]["verdict"] == "shaped" and first["spec"] == p1["spec"] and first["near"] == 1
    assert Z.known_first(controls, done={p1["candidate_id"]}) is None, "zoned once"


def test_the_dex_check_puts_the_lattice_control_into_the_seeds_campaign_and_names_it_first(monkeypatch):
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import dex_check, focus
    inserted = []

    def insert(repo, campaign_id, spec):
        inserted.append(campaign_id)
        return dsl.fingerprint(spec)

    monkeypatch.setattr(focus, "_insert", insert)
    state = {"campaigns": {focus.SEEDS: "12"}, "zones": [], "zones_chosen": []}
    assert dex_check.known_first(None, state, set()) is None and inserted == [], (
        "1001: the lattice law of known answer leads only once it is read in")
    from graph_scale_dynamics.operations import standing_controls as S
    p1 = next(c for c in S.laws(S.load_criterion()) if c["label"] == "P1")["candidate_id"]
    state["seeded"] = [{"bundle": "known_answers.json", "selected": True, "hand_fed": True, "laws": {},
                        "laws_only": {p1: None}}]
    known = dex_check.known_first(None, state, set())
    assert known["code"] == "P1" and known["centre"] == p1 and known["campaign"] == "12" and inserted == ["12"]
    assert known["members"] == [known["centre"]] == known["near_laws"]
    state["zones_chosen"].append({"centre": known["centre"]})
    assert dex_check.known_first(None, state, set()) is None


def test_a_zone_steps_its_centre_within_the_centre_s_own_terms_and_budget():
    from graph_scale_dynamics.operations import standing_controls as S
    from graph_scale_dynamics.operations import zone_search
    from graph_scale_dynamics.research import neighbourhood as N
    p1 = next(c for c in S.laws(S.load_criterion()) if c["label"] == "P1")["spec"]
    state = {"complexity_budget": 6, "whitelist": ["degree_anchor", "induced_square_count", "square_count"]}
    child = zone_search.stepped(p1, ("terms", 0, "c0"), 1, 0.1)
    assert N.valid(child, complexity_budget=6, whitelist=state["whitelist"]) is not None, (
        "the study's budget and whitelist alone refuse the control's own terms")
    assert zone_search.step_problem(state, p1, child) is None
    foreign = dict(child, terms=child["terms"] + [{"coeff": {"c0": 1.0, "scale": "one"}, "op": "triangle_count",
                                                   "params": {}}])
    assert zone_search.step_problem(state, p1, foreign) is not None, "a term the centre lacks is still refused"
