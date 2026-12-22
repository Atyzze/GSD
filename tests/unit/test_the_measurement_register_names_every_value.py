from __future__ import annotations

import json
from pathlib import Path

from graph_scale_dynamics.observability import measurement_register as R

ROOT = Path(__file__).resolve().parents[2]
COLUMNS = ROOT / "tests" / "fixtures" / "register_columns.json"


def _columns() -> set[str]:
    found = json.loads(COLUMNS.read_text(encoding="utf-8"))
    return R.columns_of({**{f"dex {k}": v for k, v in found["dex"].items()},
                         **{f"bundle {k}": v for k, v in found["bundle"].items()}}, found["nested"])


def test_every_value_the_operator_s_dex_and_bundle_carry_is_named_once():
    register = R.load()
    assert R.unnamed(register, _columns()) == [], (
        "a column of dex_192_2026-12-11T09-20-37Z or study_192_2026-12-11T09-22-44Z that no entry, rule or key owns")
    twice = {value: who for value, who in R.owners(register).items() if len(who) > 1}
    assert twice == {}, f"a value owned by two: {twice}"
    assert len(_columns()) == 177


def test_every_entry_points_at_code_that_exists():
    register = R.load()
    assert R.missing_references(register) == []
    for entry in register["entries"]:
        if entry["status"] == "built":
            assert entry["reference"], f"{entry['name']} is built and points at no code"
        else:
            assert not entry["reference"] and entry["status"] in ("planned", "proposed"), entry["name"]
            assert entry["status"] == "proposed" or entry["since"], f"{entry['name']} is planned with no build"


def test_no_name_belongs_to_two_entries_and_every_field_holds_a_known_value():
    register = R.load()
    names = [e["name"] for e in register["entries"]] + [r["name"] for r in register["rules"]] + list(register["keys"])
    assert len(names) == len(set(names)), "one name, one entry"
    fields = {"name", "kind", "definition", "reference", "values", "version", "calibration", "criterion", "vote",
              "cost", "since", "status", "directed", "on_a_graph", "of_central_laws", "lands", "dex"}
    for entry in register["entries"]:
        assert set(entry) == fields, entry["name"]
        assert entry["kind"] in R.KINDS and entry["vote"] in register["votes"]
        assert entry["directed"] in register["directed"] and entry["status"] in register["statuses"]
        assert entry["kind"] != "probe" or entry["status"] != "built" or entry["calibration"], (
            f"{entry['name']}: a probe means something only against its known answers")
    known = set(names)
    for rule in register["rules"]:
        assert set(rule["reads"]) <= known, (rule["name"], set(rule["reads"]) - known)
    assert {e["kind"] for e in register["entries"]} == set(R.KINDS)


def test_the_register_holds_the_operator_s_new_entries_without_a_vote():
    register = {e["name"]: e for e in R.load()["entries"]}
    assert register["seed spread"]["status"] == "built" and register["seed spread"]["since"] == 1052
    assert register["healing of the law's own space"]["status"] == "built"
    assert register["healing of the law's own space"]["since"] == 1054
    for name in ("seed spread", "healing of the law's own space", "the final graph's name"):
        assert register[name]["vote"] == "none", "a new entry gains a vote only by a criterion committed first"


def test_the_page_is_written_from_the_register():
    assert R.PAGE.read_text(encoding="utf-8") == R.page(R.load()), (
        "docs/MEASUREMENT_REGISTER.md is behind its file: python3 tools/measurement_register.py page --write")


def test_a_column_the_register_does_not_name_is_found(tmp_path):
    register = R.load()
    assert R.unnamed(register, {"d_s", "a_new_readout"}) == ["a_new_readout"]
    assert R.defined(ROOT / "graph_scale_dynamics/measurements/estimators.py", "fit_ds")
    assert not R.defined(ROOT / "graph_scale_dynamics/measurements/estimators.py", "fit_nothing")
    assert not R.defined(tmp_path / "absent.py", "anything")


def _has(answer, dotted: str) -> bool:
    for part in dotted.split("."):
        if not isinstance(answer, dict) or part not in answer:
            return False
        answer = answer[part]
    return True


def test_each_reader_of_one_graph_answers_every_key_it_names():
    import inspect

    import numpy as np

    from graph_scale_dynamics.operations import graph_keep as G
    side = 32
    torus = np.asarray([(r * side + c, r * side + (c + 1) % side) for r in range(side) for c in range(side)]
                       + [(r * side + c, ((r + 1) % side) * side + c) for r in range(side) for c in range(side)])
    register = R.load()
    readers = R.readers(register)
    assert set(readers) >= {"nodes and edges", "cycle rank", "d_V", "d_s", "d_B", "d_w", "edge curvature",
                            "q_alpha, q_decay"}
    answers: dict = {}
    for entry in register["entries"]:
        if not entry.get("on_a_graph"):
            continue
        reader, keys = G.reader_of(entry)
        if entry["on_a_graph"]["reader"] not in answers:
            takes = set(inspect.signature(reader).parameters)
            answers[entry["on_a_graph"]["reader"]] = reader(side * side, torus.tolist(), **({"seed": 1} if "seed" in takes
                                                                                    else {}))
        answer = answers[entry["on_a_graph"]["reader"]]
        assert keys and all(_has(answer, key) for key in keys), (entry["name"], [k for k in keys
                                                                                 if not _has(answer, k)])


def test_a_reading_s_version_in_the_register_is_the_one_its_code_writes():
    from graph_scale_dynamics.observability import along, course, doubling, law_score, rung_run, seed_spread, two_chains
    from graph_scale_dynamics.scaleflow import certified
    said = {entry["name"]: entry["dex"].get("version") for entry in R.load()["entries"]}
    assert {name: said[name] for name in ("effective samples", "moved, still", "when the starts came to rest", "the course of a run",
                                          "the last doubling of a run", "seed spread", "the four probes along the run", "the piece the score reads")} == {
        "effective samples": certified.CONTRACT, "moved, still": two_chains.CONTRACT, "when the starts came to rest": rung_run.CONTRACT,
        "the course of a run": course.CONTRACT, "the last doubling of a run": doubling.CONTRACT, "seed spread": seed_spread.CONTRACT,
        "the four probes along the run": along.CONTRACT, "the piece the score reads": law_score.CONTRACT}
