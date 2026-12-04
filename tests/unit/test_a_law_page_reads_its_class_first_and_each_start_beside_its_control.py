from __future__ import annotations

from graph_scale_dynamics.operations import law_place
from graph_scale_dynamics.services.api import focus_route

ORDER = ("empty", "given", "square", "triangular", "cubic", "bcc", "fcc", "tesseract")


def _found(words: dict, square_d: float | None = None, above: dict | None = None) -> dict:
    starts = {name: {"state": words.get(name, "dark"), "did": "untouched" if words.get(name) == "kept" else "a graph"}
              for name in ORDER}
    numbers = {name: {} for name in ORDER}
    if square_d is not None:
        numbers["square"] = {"d_s": [square_d, 0.01], "d_V": [square_d, 0.01], "d_w": [2.0, 0.01]}
    states = {name: cell["state"] for name, cell in starts.items()} | (above or {})
    return {"n": 4096, "starts": starts, "numbers": numbers, "above": {"read": True, "n": 16384, "seeds": 1, "states": states}}


def _refs() -> dict:
    from graph_scale_dynamics.classes import outcomes as O
    cells = {f"{family}:4096": {"family": family, "n": 4096, "channels": {
        probe: {"valid": True, "value": float(d)} for probe in ("d_s", "d_V", "d_w")}}
        for d, family in O.DIMENSIONS.items()}
    return O.references({"cells": cells})


class _Conn:
    def __init__(self, answers: dict[str, list[dict]]):
        self.answers, self.asked = answers, []

    def execute(self, sql, values=()):
        self.asked.append((sql, tuple(values)))
        view = next(name for name in self.answers if f" FROM {name}" in sql)
        rows = self.answers[view]
        return type("Rows", (), {"fetchall": lambda _self: list(rows), "fetchone": lambda _self: rows[0] if rows else None})()


class _Repo:
    def __init__(self, answers):
        self.conn = _Conn(answers)


def test_the_class_is_its_eight_settled_words_with_916_as_its_projection_and_each_start_s_anchor():
    found = _found({"square": "kept"}, square_d=2.0, above={"fcc": "another"})
    settled = law_place.settled_of(found, _refs())
    assert settled["words"]["square"] == "kept" and settled["words"]["fcc"] == "unsettled"
    assert settled["name"].startswith("kept: square") and "unsettled: fcc" in settled["name"]
    assert settled["unsettled"] == ["fcc"] and settled["anchors"] == {"square": "d2"}
    assert settled["projection_916"] and law_place.settled_of({"starts": {}}, _refs()) is None


def test_each_start_reads_over_n_beside_its_control_lattice_at_the_nearest_size():
    row = {"campaign_id": "8", "candidate_id": "a" * 64, "n": 4096, "analysis_version": "v", "start": "square",
           "d_s": 2.01, "d_s_se": 0.02, "d_v": 2.2, "d_v_se": 0.05, "d_b": None, "d_b_se": None, "d_w": 2.1, "d_w_se": 0.03,
           "mean_degree": 4.4, "giant_fraction": 1.0}
    repo = _Repo({"rung_readings": [row, dict(row, start="empty", n=1024)]})
    refs = {"periodic_square_lattice": {1024: {"start": {"d_s": {"mean": 1.9}}},
                                        8192: {"start": {"d_s": {"mean": 1.99}, "d_V": {"mean": 2.04}}}}}
    curves = law_place.curves_of(repo, "a" * 64, "8", refs)
    assert curves["square"] == [{"n": 4096, "d_s": [2.01, 0.02], "d_V": [2.2, 0.05], "d_B": [None, None],
                                 "d_w": [2.1, 0.03], "mean_degree": 4.4, "giant_fraction": 1.0,
                                 "control": {"n": 8192, "d_s": 1.99, "d_V": 2.04, "d_B": None, "d_w": None}}]
    assert curves["empty"][0]["control"] is None, "a start with no lattice of its own has no control"
    assert law_place.curves_of(object(), "a" * 64, "8", refs) == {} and law_place.curves_of(repo, "a" * 64, None, refs) == {}


def test_the_top_page_reads_the_classes_the_dex_wrote():
    classes = [{"name": "kept: square", "words": '["kept"]', "laws": 2, "zones": "[1]", "projection_916": '{"keeps square": 2}',
                "outcomes": '{"kept d2": 2}'}]
    repo = _Repo({"classes": classes, "outcomes": [{"name": "kept d2", "readings": 2, "laws": 2, "starts": '{"square": 2}'}],
                  "study_state": [{"written_utc": "2026-12-03T21:00:00Z"}]})
    found = focus_route.classes_of(repo)
    assert found["laws"] == 2 and found["written_utc"] == "2026-12-03T21:00:00Z"
    assert found["classes"][0]["projection_916"] == {"keeps square": 2} and found["outcomes"][0]["starts"] == {"square": 2}
    assert focus_route.classes_of(object()) is None
