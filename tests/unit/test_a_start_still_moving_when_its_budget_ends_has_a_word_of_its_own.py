from __future__ import annotations

from graph_scale_dynamics.classes import reader as R
from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.observability import schemes as S
from graph_scale_dynamics.operations import law_place, names
from graph_scale_dynamics.research import study_record
from graph_scale_dynamics.scaleflow import certified

LINE = {"d_s": {"mean": 1.0}, "d_V": {"mean": 1.0}, "mean_degree": {"mean": 2.0}, "giant_fraction": {"mean": 1.0}, "ended_at_cap": {"seeds": 0, "of": 3}}


def _lost(ran_out: int = 0, at_rest_yet_short: int = 0, **ends) -> dict:
    lost = sum(ends.values())
    found = [certified.seed({"health": {"rung_terminal": {
        "reason": "budget" if at < ran_out + at_rest_yet_short else "ceiling", "passes_required": 2, "passes_in_a_row": 2 if ran_out <= at < ran_out + at_rest_yet_short else 0,
        "failures": [{"code": "NOT_AT_REST"}] if at < ran_out or at >= ran_out + at_rest_yet_short else []}}}) for at in range(lost)]
    return {"refused_rung": certified.refused_block(found, 3 - lost, 3), "ended_at_cap": {"seeds": 0, "of": 3}}


def _chains(**starts) -> dict:
    sides = {name: starts.get(name, LINE) for name in C.ORDER}
    return {"rungs": [{"n": 4096, "empty": sides.pop("empty"), "given": sides.pop("given"), "more_given": sides}]}


def test_the_word_stands_only_where_the_budget_ended_every_seed_that_did_not_rest():
    found = C.of_chains(_chains(cubic=_lost(1, lost=1), bcc=_lost(lost=1), fcc=_lost(1, lost=2), square=_lost(0, 1, lost=1)))["starts"]
    assert found["cubic"]["state"] == C.IS_MOVING and found["cubic"]["d"] is None and found["cubic"]["seeds"] == "2 of 3"
    assert found["bcc"]["state"] == found["fcc"]["state"] == C.IS_REFUSED, "a run that ended at its length and not at its budget has no word yet"
    assert found["square"]["state"] == C.IS_REFUSED, "a run at rest that its budget kept from the length a smaller size needed is not still moving"


def test_its_law_gets_a_class_and_a_refused_start_still_keeps_one_from_it():
    moving, refused = (C.of_chains(_chains(cubic=block)) for block in (_lost(2, lost=2), _lost(lost=2)))
    words = R.settled_words(moving)
    assert words[C.ORDER.index("cubic")] == "still moving" and R.whole(words) and "still moving: cubic" in R.name_of(words)
    registry = names.empty()
    assert names.numbered_laws(registry, {"a" * 64: moving, "b" * 64: refused}) == {"a" * 64: 1}
    assert S.class_settled(moving)[0] != C.UNREAD_CLASS and not C.refused_names(moving)
    assert "still moving" in study_record.LETTERS and len(set(study_record.LETTERS.values())) == len(study_record.LETTERS)


def test_its_page_does_not_say_that_the_start_is_missing():
    assert law_place.lacks_of(_chains(cubic=_lost(1, lost=1))) is None
    assert law_place.lacks_of(_chains(cubic=_lost(lost=1)))["said"] == "cubic not at rest at N=4,096"
