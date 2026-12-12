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
              "cost", "since", "status", "directed", "lands"}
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


def test_the_register_holds_the_operator_s_new_entries_unbuilt_and_without_a_vote():
    register = {e["name"]: e for e in R.load()["entries"]}
    for name, build in (("seed spread", 1053), ("healing of the law's own space", 1054)):
        assert register[name]["status"] == "planned" and register[name]["since"] == build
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
