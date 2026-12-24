from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.integration.test_a_law_written_by_hand_is_kept_run_from_its_starts_and_filmed_postgres import EVERY, SQUARES, _cubic, _jobs, folder

pytestmark = pytest.mark.usefixtures("isolated_postgres_schema")
__all__ = ["folder"]


def _ended(states: dict[str, str]) -> dict:
    return {"contract": "gsd-conditions-1", "n": 1024, "starts": {start: {"state": states.get(start, "dark")} for start in EVERY}}


def test_any_part_of_a_law_s_name_finds_it(folder):
    from graph_scale_dynamics.operations import hand_crafted as H, law_code
    from graph_scale_dynamics.operations import study_map
    repo, base = folder
    blind = repo.conn.execute("SELECT campaign_id FROM campaign_candidates WHERE candidate_id=?", (base,)).fetchone()["campaign_id"]
    other = study_map._insert(repo, str(blind), _cubic())
    assert base.endswith("babe")
    for text in ("babe", "a283", law_code.short(base), f"C0 {law_code.short(base)}", "C12 " + law_code.short(base), base, base[20:30], "BABE", "a283 babe"):
        assert H.laws_named(repo, text) == [base], text
        assert H.reading(repo, find=text)["found"] == [base] and H.reading(repo, text)["base"]["law"] == base
    assert H.laws_named(repo, "not a law") == H.laws_named(repo, "") == H.laws_named(repo, "%") == []
    both = {digit for digit in "0123456789abcdef" if digit in base and digit in other}
    assert set(H.laws_named(repo, sorted(both)[0])) == {base, other}
    with pytest.raises(ValueError, match="more than one law"):
        H.reading(repo, sorted(both)[0])


def test_a_law_saved_here_is_read_by_the_import_folder_as_the_law_it_is(folder, tmp_path):
    from graph_scale_dynamics.dsl import dsl
    from graph_scale_dynamics.operations import hand_crafted as H, hand_fed
    repo, base = folder
    law = H.press(repo, {"from": base, "spec": _cubic(), "note": "sheet?", "sizes": [64], "starts": ["empty"]})["law"]
    found = H.reading(repo)
    row = found["laws"][0]["saved"]
    assert row["law"] == law and row["note"] == "sheet?" and dsl.fingerprint(row["spec"]) == law
    path = tmp_path / "mine.json"
    path.write_text(json.dumps(hand_fed.file_of([row], "saved")))
    assert hand_fed.is_file(path) and hand_fed.file_of([row], "saved")["contract"] == found["file"]
    assert [one["law"] for one in json.loads(hand_fed.document(path.read_bytes()))["laws"]] == [law]
    for shape in (row["spec"], {"spec": row["spec"]}, {"capsule_contract": "gsd-specimen-capsule-1", "candidate": {"candidate_id": law, "spec": row["spec"]}}, [row["spec"]]):
        assert [one["law"] for one in json.loads(hand_fed.document(json.dumps(shape).encode()))["laws"]] == [law]


def test_a_law_that_ends_as_no_other_joins_the_list_and_gets_the_dex_s_runs(folder, tmp_path, monkeypatch):
    from graph_scale_dynamics.operations import dex_groups, hand_crafted as H, imports, study_seed
    from graph_scale_dynamics.operations import focus
    repo, base = folder
    root = tmp_path
    law = H.press(repo, {"from": base, "spec": _cubic(), "sizes": [64, 1024]})["law"]
    states = {law: _ended({"square": "still moving"})}
    monkeypatch.setattr(dex_groups, "conditions_of", lambda _repo, _campaign, which, at_n=4096, chains=None: states.get(which))
    monkeypatch.setattr(H, "_classes_there", lambda _root, _state, _at: {json.dumps(["keeps", ["square"]]): base})
    assert H.join(repo, root) == [], "not before every start of it has run at 1,024"
    repo.conn.execute("UPDATE jobs SET status='done' WHERE candidate_id=? AND n=1024 AND start<>'fcc'", (law,))
    assert H.join(repo, root) == []
    repo.conn.execute("UPDATE jobs SET status='done' WHERE candidate_id=? AND n=1024", (law,))
    assert H.join(repo, root) == [], "nor while a start of it still moves"
    states[law] = _ended({"square": "kept"})
    [told] = H.join(repo, root)
    assert told["new"] is False and told["file"] is None and not (root / imports.FOLDER).exists()
    judged = H.reading(repo)["laws"][0]["judged"]
    assert judged["like"] == base and judged["name"] == "keeps square" and H.join(repo, root) == [], "judged once"

    held = H.document(repo)
    held["laws"][0].pop("judged")
    H._keep(repo, held)
    states[law] = _ended({"square": "kept", "bcc": "kept"})
    [told] = H.join(repo, root)
    [file] = list((root / imports.FOLDER).iterdir())
    assert told["new"] and told["file"] == file.name == H.reading(repo)["laws"][0]["judged"]["file"]
    assert [one["law"] for one in json.loads(imports_document(file))["laws"]] == [law]
    imports.settle(repo, root / imports.FOLDER, steady=imports.stamps_of(root / imports.FOLDER))
    state = focus.load(repo)
    assert study_seed.hand_fed(state) == {law} and law in {
        row["candidate_id"] for row in repo.conn.execute("SELECT candidate_id FROM campaign_candidates WHERE campaign_id=?", (study_seed.campaign_of(state),)).fetchall()}


def imports_document(path: Path) -> bytes:
    from graph_scale_dynamics.operations import hand_fed
    return hand_fed.document(path.read_bytes())


def test_a_law_where_nothing_reads_never_joins(folder, tmp_path, monkeypatch):
    from graph_scale_dynamics.operations import dex_groups, hand_crafted as H
    repo, base = folder
    law = H.press(repo, {"from": base, "spec": dict(SQUARES, dynamics=dict(SQUARES["dynamics"], beta=2.0)), "sizes": [1024]})["law"]
    assert len(_jobs(repo, law)) == len(EVERY)
    repo.conn.execute("UPDATE jobs SET status='done' WHERE candidate_id=?", (law,))
    monkeypatch.setattr(dex_groups, "conditions_of", lambda _repo, _campaign, which, at_n=4096, chains=None: _ended({}) if which == law else None)
    [told] = H.join(repo, tmp_path)
    assert told["new"] is False and told["file"] is None and not (tmp_path / "import").exists()
