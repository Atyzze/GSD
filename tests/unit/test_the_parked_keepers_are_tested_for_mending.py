from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import mender_screen as S

ROOT = Path(__file__).resolve().parents[2]
HELD = ROOT / "graph_scale_dynamics" / "resources" / "readings"
_spec = importlib.util.spec_from_file_location("mender_screen_tool", ROOT / "tools" / "mender_screen.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
BANDS = dict(T.criterion()["bands"], one_in=256)
P1 = next(law for law in json.loads((HELD / "positive_control_criterion.json").read_text(encoding="utf-8"))["laws"]
          if law["label"] == "P1")["spec"]


def test_each_lattice_a_law_is_started_from_has_its_edges_and_a_damage_takes_out_as_many_as_it_puts_in():
    for start, degree in (("square", 4), ("triangular", 6), ("cubic", 6), ("bcc", 8), ("fcc", 12), ("tesseract", 8)):
        edges = S.lattice(start, 4096)
        assert len(edges) == degree * 4096 // 2 == len(set(edges)), start
        assert all(0 <= a < b < 4096 for a, b in edges)
    whole = S.lattice("square", 4096)
    hurt = S.rewired(whole, 4096, 256, 7, "square")
    assert len(hurt["removed"]) == len(hurt["added"]) == 32 and len(hurt["edges"]) == len(whole)
    assert set(hurt["removed"]) <= set(whole) and not set(hurt["added"]) & set(whole)
    assert set(hurt["edges"]) == (set(whole) - set(hurt["removed"])) | set(hurt["added"])
    assert S.rewired(whole, 4096, 256, 7, "square") == hurt and S.rewired(whole, 4096, 256, 8, "square") != hurt
    with pytest.raises(ValueError):
        S.lattice("empty", 4096)
    with pytest.raises(ValueError):
        S.lattice("square", 5000)


def _cell(state: str) -> dict:
    return {"state": state, "did": "untouched", "reads": "its own", "d": 2.0, "flags": []}


def test_the_keepers_of_a_dex_are_the_laws_its_own_classing_parks_each_with_the_lattices_it_keeps():
    from graph_scale_dynamics.observability import conditions as C
    starts = {"empty": _cell(C.IS_EMPTY), "given": _cell(C.IS_DARK), "square": _cell(C.IS_KEPT),
              "bcc": _cell(C.IS_KEPT), "cubic": _cell(C.IS_DARK)}
    dex = {"laws": [
        {"law": "a" * 64, "codes": ["S1-C1-G1", "S2-C2-G2"], "spec": P1, "conditions": {"n": 4096, "starts": starts}},
        {"law": "b" * 64, "codes": [], "spec": P1,
         "conditions": {"n": 4096, "starts": dict(starts, square=_cell(C.IS_ANOTHER))}},
        {"law": "c" * 64, "spec": P1, "conditions": {}},
        {"law": "d" * 64, "conditions": {"n": 4096, "starts": starts}}]}
    found = S.keepers(dex)
    assert [k["law"] for k in found] == ["a" * 64], "a law that changes a lattice, or has no reading, is not a keeper"
    assert found[0]["kept"] == ["square", "bcc"] and found[0]["label"] == "S2-C2-G2" and found[0]["read_at"] == 4096
    assert found[0]["class"] == "keeps square and bcc"


def _shares(**over) -> dict:
    base = {"seeds": 3, "kept_whole": 1.0, "other_whole": 0.0, "untouched": 3, "still_there": 1.0, "back": 0.0,
            "back_in_whole": 1.0, "kept_damaged": 1.0 - 1 / 256, "other_damaged": 1 / 256, "damage_as_put": 3}
    return dict(base, **over)


def test_a_law_is_given_the_word_of_what_it_does_with_its_lattice_damaged():
    put = 1 / 256
    assert S.classed(_shares(), BANDS) == S.FROZEN
    assert S.classed(_shares(kept_whole=0.4), BANDS) == S.LOSES
    mended = _shares(still_there=0.0, back=0.95, kept_damaged=1.0, other_damaged=0.0, damage_as_put=0)
    assert S.classed(mended, BANDS) == S.MENDS and S.apart_of_put(mended, BANDS) == 0.0
    churning = _shares(untouched=0, kept_whole=0.87, other_whole=0.05, back_in_whole=0.85, still_there=0.03, back=0.8,
                       kept_damaged=0.87, other_damaged=0.0502, damage_as_put=0)
    assert S.classed(churning, BANDS) == S.MENDS, (
        "a law that moves its lattice's edges is held against what it does to the whole lattice, not to the lattice")
    cleared = _shares(still_there=0.0, back=0.03, kept_damaged=1.0 - put, other_damaged=0.0, damage_as_put=0)
    assert S.classed(cleared, BANDS) == S.CLEARS and S.apart_of_put(cleared, BANDS) == 0.5
    eased = _shares(still_there=0.0, back=0.05, kept_damaged=1.0 - put, other_damaged=0.5 * put, damage_as_put=0)
    assert S.classed(eased, BANDS) == S.EASES, "the edges put in are gone, and it made others: not clear"
    spread = _shares(still_there=0.2, kept_damaged=1.0 - 1.3 * put, other_damaged=2.1 * put, damage_as_put=0)
    assert S.classed(spread, BANDS) == S.SPREADS and S.apart_of_put(spread, BANDS) == 1.7
    fallen = _shares(still_there=0.0, kept_damaged=0.04, other_damaged=0.9, damage_as_put=0)
    assert S.classed(fallen, BANDS) == S.COLLAPSES
    stuck = _shares(damage_as_put=2, untouched=3)
    assert S.classed(stuck, BANDS) == S.EASES, "frozen only where the damage is as it was put on every seed"
    probes = {"plain": {"local_d_s": 2.0, "half_volume_radius": 32.0, "giant_fraction": 1.0},
              "whole": {"local_d_s": 2.0, "half_volume_radius": 32.0, "giant_fraction": 1.0},
              "damaged": {"local_d_s": 2.05, "half_volume_radius": 30.0, "giant_fraction": 1.0}}
    assert S.reads_as_whole(probes, BANDS) is True and S.reads_as_whole(None, BANDS) is None
    assert S.reads_as_whole(dict(probes, damaged=dict(probes["damaged"], half_volume_radius=16.5)), BANDS) is False
    assert S.reads_as_whole(dict(probes, damaged=dict(probes["damaged"], local_d_s=None)), BANDS) is False


def test_a_pair_is_run_from_the_lattice_whole_and_damaged_and_both_engines_read_alike():
    cold = dict(P1, dynamics=dict(P1["dynamics"], zero_temperature=True))
    by_hand = S.run_pair(cold, "square", 256, 3, 40, 16, simulate=E.run_simulation, engine="python")
    assert by_hand["edges"] == 512 and by_hand["rewired"] == 32 and by_hand["sweeps"] == 40
    assert by_hand["whole"] == {"kept": 512, "other": 0, "of_the_removed_present": 32}, (
        "at zero temperature nothing downhill leaves the lattice law's torus")
    hurt = by_hand["damaged"]
    assert 0 <= hurt["added_still_there"] <= 32 and 0 <= hurt["removed_back"] <= 32
    assert hurt["kept"] >= 512 - 32 - 512 // 4 and by_hand["energy"]["whole"] == -1024.0 < by_hand["energy"]["damaged"]
    found = S.run_pair(cold, "square", 256, 3, 40, 16, probe=True)
    assert {k: v for k, v in found.items() if k not in ("engine", "probes")} == {
        k: v for k, v in by_hand.items() if k != "engine"}, "the engine the host resolves makes the chain the Python engine makes"
    assert found["stopped_in"] is None and found["ended"] == {} and found["sweeps_made"] == {"whole": 40.0, "damaged": 40.0}
    assert set(found["probes"]) == {"plain", "whole", "damaged"} and found["probes"]["plain"] == found["probes"]["whole"]
    assert S.law_at(P1, 250)["dynamics"]["sweeps"] == 250 and P1["dynamics"]["sweeps"] == 250
    one = S.shares([by_hand])
    assert one["untouched"] == 1 and one["kept_whole"] == 1.0 and one["back_in_whole"] == 1.0 and one["seeds"] == 1


def test_a_run_is_called_as_a_survey_s_job_is_and_one_its_budget_stops_is_read_where_it_stopped(monkeypatch):
    held = S.job_limits(4096)
    assert held == {"mean_degree_cap": 16.0, "work_budget": 400_000_000_000, "work_weights": [241, 1889, 0, 10, 19, 39]}
    cold = dict(P1, dynamics=dict(P1["dynamics"], zero_temperature=True))

    def under(budget: int) -> dict:
        monkeypatch.setattr(S, "job_limits", lambda n: dict(held, work_budget=int(budget)))
        return S.run_pair(cold, "square", 256, 3, 40, 16)
    spent = under(1_000_000)
    assert spent["stopped_in"] == "empty" and "before the damaged start began" in spent["unread"]
    assert "damaged" not in spent and spent["edges"] == 512 and spent["rewired"] == 32, "nothing is made up for it"
    seen = [under(budget) for budget in range(60_000_000, 400_000_000, 20_000_000)]
    assert [r["stopped_in"] for r in seen if r["stopped_in"]] and seen[-1]["stopped_in"] is None, (
        "a budget large enough stops nothing")
    late = next(r for r in seen if r["stopped_in"] == "damaged")
    assert "unread" not in late and late["sweeps_made"]["whole"] == 40.0 > late["sweeps_made"]["damaged"] > 0, (
        "stopped in the damaged start, a run is read where it stopped and says so")
    assert late["whole"]["kept"] == 512 and 0 <= late["damaged"]["added_still_there"] <= 32
    assert any(r.get("unread") and r["stopped_in"] == "given" for r in seen), (
        "stopped in the whole start, the damaged one never began and the run is not read")
    monkeypatch.setattr(S, "job_limits", lambda n: held)
    fills = {"dsl_version": 1, "init": "empty", "terms": [{"op": "edge_count", "params": {}, "coeff": {"c0": -1.0, "scale": "one"}}],
             "dynamics": {"kind": "equilibrium", "beta": 2.0, "zero_temperature": True, "sweeps": 30,
                          "move_mix": {"add": 0.8, "delete": 0.1, "swap": 0.1}}}
    full = S.run_pair(fills, "square", 256, 3, 40, 16)
    assert full["unread"] == ("the chain from empty ended at mean_degree_cap and the run ended before the lattice's "
                              "starts began") and full["stopped_in"] is None, (
        "a law that fills its graph from empty ends its run at the survey's cap, as in a job, and is not read")
    capped = dict(late, stopped_in=None, ended={"damaged": "mean_degree_cap"}, law="c", label="capped")
    rows = S.summary([capped, dict(spent, law="u", label="unread"), dict(full, law="u", label="unread", seed=4),
                      dict(late, law="l", label="late")], BANDS)
    by = {row["label"]: row for row in rows}
    assert by["unread"]["word"] is None and by["unread"]["unread"] == 2 and by["unread"]["seeds"] == 0
    assert by["capped"]["capped"] == 1 and by["capped"]["capped_whole"] == 0 and by["capped"]["stopped"] == 0
    assert by["late"]["stopped"] == 1 and by["late"]["word"] in S.ORDER
    assert sum(S.counted(rows)["square"].values()) == 2, "a pair no seed read is given no word"
    criterion = T.criterion()
    judged = S.judged([dict(r, control=None, **{"class": "keeps square"}) for r in (
        capped, dict(spent, law="u", label="unread"), dict(late, law="l", label="late"))], criterion)
    assert judged["runs"] == {"all": 3, "unread": 1, "stopped_at_the_budget": 2, "damaged_ended_at_the_cap": 1,
                              "whole_ended_at_the_cap": 0}
    assert judged["not_read_pairs"] == [{"label": "unread", "start": "square"}] and judged["pairs"] == 2
    text = T.render(judged, criterion, "runs.json")
    assert "| unread | keeps square | square | not read |" in text and "Pairs with no seed read: unread from square." in text
    assert "the damaged start ended at the cap in 1 and the whole start in 0; the budget stopped 2, of which 1 before" in text


def _record(law: str, start: str, seed: int, word: str, *, control: str | None = None, back: float = 0.0,
            probe: bool = False) -> dict:
    edges, k = 8192, 32
    made = {S.MENDS: (0, k, edges, 0), S.CLEARS: (0, 1, edges - k, 0), S.EASES: (0, 1, edges - k, 16),
            S.SPREADS: (6, 1, edges - 40, 65), S.COLLAPSES: (0, 0, 300, 9000), S.FROZEN: (k, 0, edges - k, k)}[word]
    still, came, kept, other = made
    came = max(came, round(back * k)) if word not in (S.MENDS, S.FROZEN) else came
    record = {"law": law, "label": law[:6], "class": "the control" if control else "keeps " + start,
              "control": control, "start": start, "n": 4096,
              "seed": seed, "sweeps": 250, "one_in": 256, "engine": "made up", "edges": edges, "rewired": k,
              "whole": {"kept": edges, "other": 0, "of_the_removed_present": k},
              "damaged": {"kept": kept, "other": other, "added_still_there": still, "removed_back": came},
              "energy": {"whole": -1.0, "damaged": -0.9}}
    if probe:
        near = word in (S.MENDS, S.CLEARS)
        record["probes"] = {"plain": {"local_d_s": 2.0, "half_volume_radius": 32.0, "giant_fraction": 1.0},
                            "whole": {"local_d_s": 2.0, "half_volume_radius": 32.0, "giant_fraction": 1.0},
                            "damaged": {"local_d_s": 2.0 if near else 2.4, "half_volume_radius": 32.0 if near else 16.0,
                                        "giant_fraction": 1.0}}
    return record


def _made_up(words: dict) -> list[dict]:
    out = []
    for (law, start), (word, back) in words.items():
        for i, seed in enumerate((92601, 92602, 92603)):
            out.append(_record(law, start, seed, word, back=back, probe=i == 0,
                               control="P1" if law == "P1" else None))
    return out


def test_the_screen_is_judged_on_its_control_its_lottery_and_whether_any_keeper_mends():
    criterion = T.criterion()
    words = {("P1", "square"): (S.SPREADS, 0.0), ("aaaaaa", "square"): (S.SPREADS, 0.03), ("bbbbbb", "bcc"): (S.EASES, 0.0),
             ("cccccc", "cubic"): (S.CLEARS, 0.03), ("dddddd", "triangular"): (S.SPREADS, 0.12),
             ("eeeeee", "fcc"): (S.COLLAPSES, 0.3), ("ffffff", "triangular"): (S.FROZEN, 0.0)}
    found = S.judged(_made_up(words), criterion)
    assert found["holds"] == {"M1": True, "M2": True, "M3": True, "M4": True} and found["passes"], found["holds"]
    assert found["pairs"] == 6 and found["laws"] == 6 and found["menders"] == []
    assert found["counts"]["triangular"][S.SPREADS] == 1 and found["counts"]["triangular"][S.FROZEN] == 1
    assert found["counts"]["cubic"][S.CLEARS] == 1 and "P1" not in {row["label"] for row in found["nearest"]}
    assert found["reads_as_whole"] == {"read": 6, "as_whole": 1}
    assert [row["label"] for row in found["nearest"]][:2] == ["cccccc", "bbbbbb"], "the nearest first"
    assert found["back"] == {"without_triangles": 0.0312, "with_triangles": 0.2188}

    def failing(change: dict) -> list[str]:
        return S.judged(_made_up({**words, **change}), criterion)["failing"]
    assert failing({("P1", "square"): (S.CLEARS, 0.0)}) == ["M1"]
    assert failing({("aaaaaa", "square"): (S.SPREADS, 0.5), ("bbbbbb", "bcc"): (S.EASES, 0.5),
                    ("cccccc", "cubic"): (S.CLEARS, 0.5)}) == ["M2", "M3"]
    assert failing({("dddddd", "triangular"): (S.SPREADS, 0.0), ("eeeeee", "fcc"): (S.COLLAPSES, 0.0)}) == ["M3"]
    mender = S.judged(_made_up({**words, ("bbbbbb", "bcc"): (S.MENDS, 1.0)}), criterion)
    assert mender["failing"] == ["M4"] and mender["menders"] == [{"law": "bbbbbb", "label": "bbbbbb", "start": "bcc"}]
    bare = S.judged(_made_up({k: v for k, v in words.items() if k[0] != "P1"}), criterion)
    assert bare["not_read"] == ["M1"] and not bare["passes"], "a prediction not read is not a pass"
    text = T.render(found, criterion, "runs.json")
    assert "**Every prediction holds.** Of 6 pairs of a law and a lattice it keeps (6 laws), 0 mend." in text
    assert "| triangular | 2 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |" in text and "| all | 6 | 0 | 1 | 1 | 1 | 2 | 1 | 0 |" in text
    assert "| P1 (the control) | the control | square | spreads |" in text and "## The laws that mend" not in text
    assert "3.1% on the lattices without triangles (square, cubic, bcc, tesseract), 21.9% on those with" in text
    assert "on 1 of 6 pairs" in text and "| cccccc | cubic | clears | 0.50 |" in text
    said = T.render(mender, criterion, "runs.json")
    assert "**Failing: M4.**" in said and "## The laws that mend" in said and "* bbbbbb from bcc" in said


def test_the_criterion_names_its_keepers_its_seeds_its_words_and_its_bands_before_any_of_them_is_run():
    criterion = T.criterion()
    kept = T.kept_laws()
    assert hashlib.sha256(T.KEEPERS.read_bytes()).hexdigest() == criterion["keepers_sha256"], (
        "the laws the screen runs are the laws the criterion was committed with")
    assert len(kept["laws"]) == 150 and kept["pairs"] == 175 == sum(len(law["kept"]) for law in kept["laws"])
    assert kept["dex"] == "dex_183_2026-12-01T13-45-36Z" and len(kept["dex_json_sha256"]) == 64
    wanted = T.jobs(criterion, kept["laws"])
    assert len(wanted) == (175 + 1) * 3 == len({job[:3] for job in wanted}) and wanted[0][0] == "P1"
    assert sum(1 for job in wanted if job[3]) == 176, "the probes read the first seed of every pair"
    assert (criterion["n"], criterion["one_in"], criterion["sweeps"]) == (4096, 256, 250) and len(criterion["seeds"]) == 3
    assert tuple(criterion["predictions"]) == ("M1", "M2", "M3", "M4")
    assert set(criterion["words"]) == set(S.ORDER) | {"order"} == set(S.WORDS) | {"order"}
    assert set(criterion["without_triangles"]) | set(criterion["with_triangles"]) == set(T.LATTICES)
    assert set(criterion["bands"]) == {"kept_whole_at_least", "still_there_at_most", "others_at_most_of_the_damage",
                                       "back_within", "collapsed_below_of_whole", "lottery_back_at_most",
                                       "radius_at_least_of_whole", "d_s_within"}
    assert "seed 5" in criterion["committed_before"], "what was tried while the harness was written is said"
    assert T.control_law(criterion)["spec"] == P1 and all(len(law["law"]) == 64 for law in kept["laws"])


def test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree():
    criterion = T.criterion()
    records = json.loads((HELD / "mender_screen_1_runs.json").read_text(encoding="utf-8"))["records"]
    wanted = {job[:3] for job in T.jobs(criterion, T.kept_laws()["laws"])}
    assert {T.key_of(record) for record in records} == wanted and len(records) == 528, (
        "the file holds the criterion's runs, every one and no other")
    judged = S.judged(records, criterion)
    assert judged == json.loads((HELD / "mender_screen_1_judged.json").read_text(encoding="utf-8"))
    page = (ROOT / "docs" / "readings" / "mender_screen_1_judged.md").read_text(encoding="utf-8")
    assert page == T.render(judged, criterion, "mender_screen_1_runs.json")
    assert judged["passes"] and judged["menders"] == [] and judged["pairs"] == 175 and judged["laws"] == 150
    total = {word: sum(by[word] for by in judged["counts"].values()) for word in S.ORDER}
    assert total == {S.MENDS: 0, S.CLEARS: 3, S.EASES: 11, S.FROZEN: 0, S.SPREADS: 84, S.COLLAPSES: 77, S.LOSES: 0}
    assert judged["runs"]["unread"] == 0 and judged["runs"]["stopped_at_the_budget"] == 0
    kept = next(r for r in records if r["label"] == "P1" and r["seed"] == criterion["seeds"][1])
    again = T._one(("P1", "square", criterion["seeds"][1], False))
    assert {k: again[k] for k in ("whole", "damaged", "energy", "ended")} == {
        k: kept[k] for k in ("whole", "damaged", "energy", "ended")}, "a run of the file, run again, is the same"
