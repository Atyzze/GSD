from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

from graph_scale_dynamics.engine import engine as E
from graph_scale_dynamics.research import healing_screen as H
from graph_scale_dynamics.research import mender_screen as S

ROOT = Path(__file__).resolve().parents[2]
HELD = ROOT / "graph_scale_dynamics" / "resources" / "readings"
_spec = importlib.util.spec_from_file_location("healing_screen_tool", ROOT / "tools" / "healing_screen.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
P1 = next(law for law in json.loads((HELD / "positive_control_criterion.json").read_text(encoding="utf-8"))["laws"]
          if law["label"] == "P1")["spec"]
COLD = dict(P1, dynamics=dict(P1["dynamics"], zero_temperature=True))


def _zone(number: int, law: str, label: str | None, *, spec: dict | None = P1, codes=()) -> dict:
    starts = {"empty": {"state": "empty", "d": None, "flags": []}, "given": {"state": "dark", "d": 2.4, "flags": []},
              "square": {"state": "kept", "d": 2.0, "flags": []}}
    found = {"codes": list(codes), "conditions": {"n": 4096, "starts": starts}}
    if spec is not None:
        found["spec"] = spec
    return {"zone": number, "central": {"law": law, "label": label}, "laws": {law: found},
            "found": {"class": f"K{number}"}, "class": {"name": "keeps square"}, "dynamics": "zero temperature"}


def test_the_screen_runs_every_zone_s_central_law_that_has_a_spec_named_as_the_dex_names_it():
    dex = {"zones": [_zone(4, "b" * 64, "S2-C3-G9"), _zone(2, "a" * 64, "a" * 64, codes=["S1-C1-G4"]),
                     _zone(5, "c" * 64, "S3-C1-G1", spec=None), {"zone": 6, "central": {}, "laws": {}},
                     dict(_zone(7, "d" * 64, "S1-C1-G5"), central={"law": "e" * 64, "label": "S1-C1-G6"})]}
    found = H.central_laws(dex)
    assert [row["zone"] for row in found] == [2, 4], "a zone with no central law, or none with a spec, is not run"
    assert found[0]["label"] == "S1-C1-G4", "a hex label gives way to the law's own whole code"
    assert found[1] == {"law": "b" * 64, "zone": 4, "label": "S2-C3-G9", "codes": [], "found": "K4",
                        "class": "keeps square", "dynamics": "zero temperature", "spec": P1, "read_at": 4096,
                        "starts": {"empty": {"state": "empty", "d": None}, "given": {"state": "dark", "d": 2.4},
                                   "square": {"state": "kept", "d": 2.0}}}


def test_one_run_holds_the_lattice_whole_and_at_each_damage_and_each_damage_is_the_chain_it_would_be_alone():
    by_hand = H.run_law(COLD, "square", 256, 3, 40, [16, 4], simulate=E.run_simulation, engine="python")
    assert by_hand["edges"] == 512 and by_hand["whole_energy"] == -1024.0 and by_hand["whole_ended"] is None
    light, heavy = by_hand["damages"]["16"], by_hand["damages"]["4"]
    assert (light["rewired"], heavy["rewired"]) == (32, 128)
    assert light["whole"] == {"kept": 512, "other": 0, "of_the_removed_present": 32}
    assert heavy["whole"] == {"kept": 512, "other": 0, "of_the_removed_present": 128}
    assert 0 <= light["damaged"]["added_still_there"] <= 32 and 0 <= heavy["damaged"]["added_still_there"] <= 128
    found = H.run_law(COLD, "square", 256, 3, 40, [16, 4], probe=True)
    assert {k: v for k, v in found.items() if k not in ("engine", "probes")} == {
        k: v for k, v in by_hand.items() if k != "engine"}, "the engine the host resolves makes the Python engine's chains"
    assert set(found["probes"]) == {"plain", "whole", "damaged_16", "damaged_4"}
    alone = H.run_law(COLD, "square", 256, 3, 40, [16])
    assert alone["damages"]["16"] == light and set(alone["damages"]) == {"16"}
    flat = H.at_damage(dict(found, law="p", label="P1"), 4)
    assert flat["damaged"] == heavy["damaged"] and flat["rewired"] == 128 and flat["ended"] == {}
    assert flat["probes"][S.DAMAGED] == found["probes"]["damaged_4"] and flat["probes"][S.WHOLE] == found["probes"]["whole"]
    assert H.at_damage(dict(found, law="p"), 64) is None and H.at_damage(dict(found, law="p", unread="x"), 4) is None


EDGES = 8192


def _made(word: str, r: int) -> tuple[dict, dict]:
    whole = {"kept": EDGES, "other": 0, "of_the_removed_present": r}
    made = {S.MENDS: (0, r, EDGES, 0), S.CLEARS: (0, 1, EDGES - r, 0), S.EASES: (0, 1, EDGES - r, r // 2),
            S.SPREADS: (round(0.2 * r), 1, EDGES - round(1.25 * r), round(2.03 * r)),
            S.COLLAPSES: (0, 0, 300, 9000), S.FROZEN: (r, 0, EDGES - r, r)}
    if word == S.LOSES:
        return dict(whole, kept=3000), {"kept": 3000, "other": r, "added_still_there": r, "removed_back": 0}
    if word == H.FILLS:
        return dict(whole, other=5000), {"kept": EDGES - r, "other": 5000 + r // 2, "added_still_there": 0,
                                         "removed_back": 1}
    still, came, kept, other = made[word]
    return whole, {"kept": kept, "other": other, "added_still_there": still, "removed_back": came}


def _record(law: str, start: str, seed: int, words: dict, *, back: float = 0.0, control: str | None = None) -> dict:
    record = {"law": law, "label": law[:6], "zone": None if control else ord(law[0]) - 96, "class": "made up",
              "control": control, "start": start, "n": 4096, "seed": seed, "sweeps": 250, "engine": "made up",
              "edges": EDGES, "stopped_in": None, "damages": {}, "whole_energy": -1.0, "whole_sweeps": 250.0,
              "whole_ended": None}
    for one_in, word in words.items():
        r = EDGES // one_in
        whole, damaged = _made(word, r)
        if word not in (S.MENDS, S.FROZEN, S.LOSES):
            damaged["removed_back"] = max(damaged["removed_back"], round(back * r))
        record["damages"][str(one_in)] = {"edges": EDGES, "rewired": r, "whole": whole, "damaged": damaged,
                                          "energy": -0.9, "sweeps_made": 250.0, "ended": None}
    return record


def _runs(words: dict, backs: dict | None = None) -> list[dict]:
    return [_record(law, start, seed, by, back=(backs or {}).get((law, start), 0.0),
                    control="P1" if law == "P1" else None)
            for (law, start), by in words.items() for seed in (94001, 94002, 94003)]


def _laws(words: dict) -> list[dict]:
    named = sorted({law for law, _start in words if law != "P1"})
    return [{"law": law, "label": law[:6], "zone": ord(law[0]) - 96, "found": "K" + law[0], "class": "made up",
             "starts": {"empty": {"state": "empty", "d": None}, "given": {"state": "dark", "d": None}}}
            for law in named]


WORDS = {("P1", "square"): {256: S.SPREADS, 16: S.SPREADS},
         ("aaaaaa", "square"): {256: S.CLEARS, 16: S.EASES}, ("aaaaaa", "fcc"): {256: S.LOSES, 16: S.LOSES},
         ("aaaaaa", "cubic"): {256: S.EASES, 16: S.SPREADS},
         ("bbbbbb", "bcc"): {256: S.FROZEN, 16: S.FROZEN}, ("bbbbbb", "triangular"): {256: H.FILLS, 16: H.FILLS},
         ("cccccc", "tesseract"): {256: S.SPREADS, 16: S.COLLAPSES}, ("cccccc", "square"): {256: S.LOSES, 16: S.LOSES}}


def test_a_whole_lattice_the_law_fills_is_not_one_it_keeps():
    bands = T.criterion()["bands"]
    rows = H.rows_at(_runs(WORDS), 256, bands)
    by = {(row["label"], row["start"]): row["word"] for row in rows}
    assert by[("bbbbbb", "triangular")] == H.FILLS and by[("aaaaaa", "square")] == S.CLEARS
    assert by[("aaaaaa", "fcc")] == S.LOSES, "a lattice lost is lost, whatever fills it"
    capped = [dict(record, whole_ended=S.CAP) if record["start"] == "square" and record["seed"] == 94002 else record
              for record in _runs(WORDS)]
    again = {(row["label"], row["start"]): row for row in H.rows_at(capped, 16, bands)}
    assert again[("aaaaaa", "square")]["word"] == H.FILLS and again[("aaaaaa", "square")]["capped_whole"] == 1, (
        "a whole start that ends at the cap on any seed fills its lattice")
    assert again[("P1", "square")]["word"] == H.FILLS and again[("aaaaaa", "square")]["one_in"] == 16
    unread = [dict(record, unread="spent") if record["law"] == "cccccc" else record for record in _runs(WORDS)]
    gone = {(row["label"], row["start"]): row for row in H.rows_at(unread, 256, bands)}
    assert gone[("cccccc", "square")]["word"] is None and gone[("cccccc", "square")]["unread"] == 3


def test_the_central_laws_are_ranked_by_what_they_heal_and_judged_on_the_criterion_s_predictions():
    criterion = T.criterion()
    found = H.judged(_runs(WORDS), criterion, _laws(WORDS))
    assert found["holds"] == {name: True for name in ("H1", "H2", "H3", "H4", "H5", "H6")} and found["passes"]
    board = found["board"]
    assert [(row["label"], row["points"]) for row in board] == [("aaaaaa", 7), ("bbbbbb", 2), ("cccccc", 0)]
    first = board[0]
    assert first["heals"] == ["square"] and first["keeps"] == ["square", "cubic"] and first["rank"] == 1
    assert first["through"] == {"256": ["square", "cubic"], "16": ["square"]} and first["nearest"] == 0.499
    assert first["words"]["256"] == {"square": S.CLEARS, "fcc": S.LOSES, "cubic": S.EASES}
    assert first["from_empty"] == {"state": "empty", "d": None} and board[1]["keeps"] == ["bcc"]
    assert found["counts"]["256"]["triangular"][H.FILLS] == 1 and found["counts"]["16"]["tesseract"][S.COLLAPSES] == 1
    assert sum(found["counts"]["16"]["square"].values()) == 2, "the control is not counted"
    assert found["pairs"] == 7 and found["laws"] == 3 and found["runs"]["all"] == 24
    assert [(pair["label"], pair["start"], pair["one_in"], pair["nearer"]) for pair in found["healing"]] == [
        ("aaaaaa", "square", 256, True)] and found["healing"][0]["kept_of_whole"] == round(1 - 32 / EDGES, 4)

    def failing(change: dict, backs: dict | None = None) -> list[str]:
        words = {**WORDS, **change}
        return H.judged(_runs(words, backs), criterion, _laws(words))["failing"]
    assert failing({("bbbbbb", "bcc"): {256: S.MENDS, 16: S.FROZEN}}) == ["H1"]
    assert failing({("bbbbbb", "bcc"): {256: S.FROZEN, 16: S.MENDS}}) == ["H2"]
    assert failing({("aaaaaa", "cubic"): {256: S.SPREADS, 16: S.CLEARS}}) == ["H3"]
    assert failing({}, {("aaaaaa", "cubic"): 0.5, ("cccccc", "tesseract"): 0.5}) == ["H4"]
    assert failing({("P1", "square"): {256: S.SPREADS, 16: S.CLEARS}}) == ["H5"]
    assert failing({("cccccc", "square"): {256: S.SPREADS, 16: S.SPREADS}, **{
        ("cccccc", start): {256: S.EASES, 16: S.SPREADS} for start in ("triangular", "cubic", "bcc", "fcc")}}) == ["H6"]
    bare = H.judged(_runs({k: v for k, v in WORDS.items() if k[0] != "P1"}), criterion, _laws(WORDS))
    assert bare["not_read"] == ["H5"] and not bare["passes"], "a prediction not read is not a pass"
    laws = {"dex": "dex_made_up", "laws": [dict(law, zone=law["zone"]) for law in _laws(WORDS)]}
    text = T.render(found, criterion, laws, "runs.json")
    assert "**Every prediction holds.** 1 of 3 central laws heal (mend or clear) a lattice at either damage; 3 keep" in text
    assert "| 1 | 1 | aaaaaa | Ka made up | 7 | square | square, cubic | `C ? e ? - ?` | `e ? s ? - ?` | 0.50 | empty | dark |" in text
    assert "| 1 in 256 | triangular | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |" in text
    assert "| P1 (the control) |  | square | 1 in 16 | spreads |" in text
    assert "Of 1 pairs that heal, 1 clear and 0 mend; 1 end nearer the lattice than the damage put them. Read so, no law" in text
    assert "| aaaaaa | 1 | square | 1 in 256 | clears | 99.6% | 0.50 | yes | none / none | none / none | not read |" in text
    said = T.render(H.judged(_runs({**WORDS, ("P1", "square"): {256: S.CLEARS, 16: S.SPREADS}}), criterion,
                             _laws(WORDS)), criterion, laws, "runs.json")
    assert "**Failing: H5.**" in said


def test_the_criterion_names_its_laws_its_seeds_its_damages_and_its_bands_before_any_of_them_is_run():
    criterion = T.criterion()
    laws = T.central()
    assert hashlib.sha256(T.LAWS.read_bytes()).hexdigest() == criterion["laws_sha256"], (
        "the laws the screen runs are the laws the criterion was committed with")
    assert laws["dex"] == "dex_185_2026-12-02T17-40-40Z" and len(laws["laws"]) == 45
    assert len({law["zone"] for law in laws["laws"]}) == 45 and all(len(law["law"]) == 64 and law["spec"]
                                                                    for law in laws["laws"])
    wanted = T.jobs(criterion, laws["laws"])
    assert len(wanted) == (45 * 6 + 1) * 3 == len({job[:3] for job in wanted}) and wanted[0][0] == "P1"
    assert sum(1 for job in wanted if job[3]) == 45 * 6 + 1, "the probes read the first seed of every pair"
    assert (criterion["n"], criterion["damages"], criterion["sweeps"]) == (4096, [256, 16], 250)
    assert criterion["seeds"] == [94001, 94002, 94003]
    assert tuple(criterion["predictions"]) == ("H1", "H2", "H3", "H4", "H5", "H6")
    assert set(criterion["words"]) == set(H.ORDER) | {"order"} == set(H.WORDS) | {"order"}
    assert set(criterion["without_triangles"]) | set(criterion["with_triangles"]) == set(H.LATTICES)
    mender = json.loads((HELD / "mender_screen_criterion.json").read_text(encoding="utf-8"))["bands"]
    assert criterion["bands"] == dict(mender, fills_others_at_least=0.5), "926's bands, and one for a filled lattice"
    assert "seed 5" in criterion["committed_before"], "what was tried while the harness was written is said"
    assert T.control_law(criterion)["spec"] == P1


def test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree():
    criterion = T.criterion()
    laws = T.central()
    records = json.loads((HELD / "healing_screen_1_runs.json").read_text(encoding="utf-8"))["records"]
    wanted = {job[:3] for job in T.jobs(criterion, laws["laws"])}
    assert {T.key_of(record) for record in records} == wanted and len(records) == 813, (
        "the file holds the criterion's runs, every one and no other")
    judged = H.judged(records, criterion, laws["laws"])
    assert judged == json.loads((HELD / "healing_screen_1_judged.json").read_text(encoding="utf-8"))
    page = (ROOT / "docs" / "readings" / "healing_screen_1_judged.md").read_text(encoding="utf-8")
    assert page == T.render(judged, criterion, laws, "healing_screen_1_runs.json")
    assert judged["failing"] == ["H3", "H6"] and judged["not_read"] == [] and judged["pairs"] == 270
    total = {k: {word: sum(by[word] for by in judged["counts"][k].values()) for word in H.ORDER} for k in ("256", "16")}
    assert total["256"] == {S.MENDS: 0, S.CLEARS: 12, S.EASES: 27, S.FROZEN: 0, S.SPREADS: 83, S.COLLAPSES: 7,
                            H.FILLS: 41, S.LOSES: 100}
    assert total["16"] == {S.MENDS: 0, S.CLEARS: 10, S.EASES: 11, S.FROZEN: 0, S.SPREADS: 90, S.COLLAPSES: 18,
                           H.FILLS: 41, S.LOSES: 100}
    assert [row["label"] for row in judged["board"] if len(row["keeps"]) == 6] == ["S182-C5-G214", "S181-C5-G211"]
    nearer = {}
    for pair in judged["healing"]:
        if pair["nearer"]:
            nearer.setdefault(pair["label"], []).append(pair["start"])
    assert nearer["S184-Z21-G0"] == ["square", "bcc"] and len(nearer) == 6, (
        "read closer, one law clears more than one lattice")
    assert judged["runs"]["unread"] == 0 and judged["runs"]["stopped_at_the_budget"] == 0
    kept = next(r for r in records if r["label"] == "P1" and r["seed"] == criterion["seeds"][1])
    again = T._one(("P1", "square", criterion["seeds"][1], False))
    assert {k: again[k] for k in ("damages", "whole_energy", "whole_ended")} == {
        k: kept[k] for k in ("damages", "whole_energy", "whole_ended")}, "a run of the file, run again, is the same"
