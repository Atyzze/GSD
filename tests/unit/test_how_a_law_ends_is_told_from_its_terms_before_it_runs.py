import json

from graph_scale_dynamics.observability.conditions import ORDER
from graph_scale_dynamics.operations import ends_shadow
from graph_scale_dynamics.research import ends_told as ET


def law(*terms, zero=True, beta=1.0, swap=0.3):
    rest = (1.0 - swap) / 2.0
    return {"terms": [{"op": op, "params": {} if k is None else {"k": k}, "coeff": {"c0": c, "scale": "one"}} for op, k, c in terms],
            "dynamics": {"zero_temperature": zero, "beta": beta, "locality": 0.5, "move_mix": {"add": rest, "delete": rest, "swap": swap}, "sweeps": 30}}


EMPTIES = {name: "empty" for name in ORDER}
DARK = {name: "dark" for name in ORDER}
LOCKS_FCC = law(("degree_fourth_sum", None, 0.0113654), ("square_count", None, -7.27957475))


def dex(laws, words):
    return {"laws": [{"law": f"{i:064x}", "spec": spec} for i, spec in enumerate(laws)],
            "classes": {"numbers": {f"{i:064x}": 1 + (word is DARK) for i, word in enumerate(words)},
                        "table": {"classes": [{"number": 1, "words": EMPTIES}, {"number": 2, "words": DARK}]}}}


def pool(first=0):
    laws = [law(("degree_square_sum", None, 1.0 + 0.1 * i), ("triangle_count", None, 0.5)) for i in range(12)]
    laws += [law(("degree_anchor", 3, 1.0 + 0.1 * i), ("wedge_count", None, 0.01)) for i in range(12)]
    return dex(laws, [EMPTIES] * 12 + [DARK] * 12)


def test_a_start_no_single_move_can_leave_is_told_as_certain_and_only_at_zero_temperature():
    held = ET.index([ET.row(one["law"], one["spec"], EMPTIES) for one in pool()["laws"]])
    said = ET.told(ET.row("x", LOCKS_FCC, {}), held)
    assert said["fcc"] == {"word": "kept", "share": 1.0, "certain": True} and said["empty"]["certain"] and said["empty"]["word"] == "empty"
    assert not said["bcc"]["certain"] and len(said["bcc"]["laws"]) == ET.NEAREST
    warm = dict(LOCKS_FCC, dynamics=dict(LOCKS_FCC["dynamics"], zero_temperature=False))
    assert not any(found["certain"] for found in ET.told(ET.row("x", warm, {}), held).values())


def test_a_law_is_told_as_the_laws_nearest_to_it_ended_and_never_by_itself():
    rows = ends_shadow.rows_of(pool())
    held = ET.index(rows)
    emptying = ET.told(ET.row("new", law(("degree_cube_sum", None, 0.7)), {}), held)
    anchored = ET.told(ET.row("new", law(("degree_anchor_abs", 4, 2.0)), {}), held)
    assert emptying["given"]["word"] == "empty" and anchored["given"]["word"] == "dark"
    assert all(rows[0]["law"] != near for found in ET.told(rows[0], held).values() for near, _word in found.get("laws", []))


def test_a_law_is_tested_only_by_laws_of_other_terms():
    rows = ends_shadow.rows_of(pool())
    said = ET.told(rows[0], ET.index(rows), other_terms=True)
    assert {word for found in said.values() for _law, word in found.get("laws", [])} == {"dark"}
    count = ET.tested(rows, ET.index(rows))
    assert count["laws"] == 24 and count["commonest"]["given"]["share"] == 0.5
    assert count["starts"]["given"]["right"] == 0, "of two sets of terms each is told by the other, so none is right"


def test_a_start_that_was_not_read_tells_nothing_and_is_not_judged():
    whole = pool()
    whole["classes"]["table"]["classes"][1]["words"] = dict(DARK, fcc="refused")
    rows = ends_shadow.rows_of(whole)
    assert all("fcc" not in one["words"] for one in rows[12:]) and "fcc" in rows[0]["words"]
    count = ET.tested(rows, ET.index(rows))
    assert count["starts"]["fcc"]["told"] == 0 and count["starts"]["given"]["told"] == 24, "no law of other terms has that start read"


def test_a_law_classed_since_the_last_dex_was_told_by_the_laws_before_it():
    whole = pool()
    fewer = dict(whole, classes=dict(whole["classes"], numbers={law_id: number for i, (law_id, number) in enumerate(sorted(whole["classes"]["numbers"].items())) if i not in (3, 15)}))
    first = ends_shadow.made(fewer)
    assert first["since"]["laws"] == 0 and len(first["rows"]) == 22
    second = ends_shadow.made(whole, json.loads(json.dumps(first)))
    assert second["since"]["laws"] == 2 and second["since"]["all"] == 2 and second["wrong"] == []
    third = ends_shadow.made(whole, json.loads(json.dumps(second)))
    assert third["since"] == second["since"], "a law is judged once"
    turned = dict(whole, classes=dict(whole["classes"], numbers=dict(whole["classes"]["numbers"], **{f"{3:064x}": 2})))
    told_wrong = ends_shadow.made(turned, json.loads(json.dumps(first)))
    assert {row["law"] for row in told_wrong["wrong"]} == {f"{3:064x}"} and told_wrong["wrong"][0]["told"] == "empty" and told_wrong["wrong"][0]["came"] == "dark"


def test_what_another_way_of_telling_wrote_is_begun_again():
    whole = pool()
    first = dict(ends_shadow.made(whole), told_by="another")
    assert ends_shadow.made(whole, first)["since"]["laws"] == 0
    assert ends_shadow.made({"laws": []})["tested"] is None
