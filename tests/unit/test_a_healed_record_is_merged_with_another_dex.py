from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import heal as H
from graph_scale_dynamics.operations import names
from graph_scale_dynamics.operations import zone_choice as Z

ROOT = Path(__file__).resolve().parents[2]
EMPTY = {"giant_fraction": [6.10352e-05, 0.0], "mean_degree": [0.0, 0.0]}
REACH = {1024: 13.0, 4096: 26.0, 16384: 52.0}


def _spec(beta: float) -> dict:
    return dsl.normalize({"dsl_version": 1, "init": "empty",
                          "dynamics": {"kind": "equilibrium", "beta": beta, "sweeps": 30,
                                       "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}},
                          "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}]})


L = {name: dsl.fingerprint(_spec(beta)) for name, beta in (("a", 1.0), ("b", 1.5), ("c", 2.5), ("d", 3.5))}
NAMED = {law: name for name, law in L.items()}


def _row(name: str, moves: int = 6400, *, study: str, n: int = 64, **more) -> dict:
    return {"law": L[name], "n": n, "seed": 0, "replicate": 0, "chain": "empty", "ran": True, "moves": moves,
            "accepted_moves": 40, "final_edges": 120, "peak_edges": 130, "max_degree": 6, "work_units": 900,
            "seconds": 2.0, "study": study, "source": f"study {study}", **more}


def _entry(name: str, **more) -> dict:
    beta = {"a": 1.0, "b": 1.5, "c": 2.5, "d": 3.5}[name]
    return {"law": L[name], "spec": _spec(beta), "codes": [f"S-{name}"], "seen": [{"source": "x", "score": 5}],
            "verified": [], **more}


def _record_and_folder() -> tuple[dict, dict]:
    record = {"name": "dex_187", "study": "187", "kind": D.DEX,
              "laws": {L[name]: _entry(name, conditions={"read": "in 187"}) for name in "abcd"},
              "chains": [_row(name, study="187", run=f"r-{name}") for name in "abcd"],
              "rungs": [{"law": L[name], "n": 64, "study": "187"} for name in "abcd"]}
    folder = {"name": "dex_191", "study": "191", "kind": D.DEX,
              "laws": {L[name]: _entry(name, conditions={"read": "in 191"}) for name in "abc"},
              "chains": [_row("a", study="191", certified=True), _row("b", 3200, study="191", certified=True),
                         _row("c", study="191", certified=True, final_edges=121),
                         _row("a", 25600, study="191", n=256, certified=True)],
              "rungs": [{"law": L[name], "n": 64, "study": "191"} for name in "abc"]}
    return record, folder


def test_the_heal_applied_takes_the_readings_made_here_and_keeps_the_record_s_rows_beside_them():
    record, folder = _record_and_folder()
    found = H.applied(record, folder)
    log = found["heals"]
    assert log["contract"] == H.APPLIED and (log["record"], log["folder"]) == ("dex_187", "dex_191")
    assert log["by_size"] == {"64": {H.VERIFIED: 1, H.HEALED: 1, H.DIFFERS: 1, H.REFUSED: 0, H.UNREAD: 1}}
    assert {NAMED[law]: row["verdict"] for law, row in log["laws"].items()} == {
        "a": Z.CONFIRMED, "b": Z.CONFIRMED, "c": Z.DENIED, "d": Z.UNMATCHED}
    assert log["law_verdicts"] == {Z.CONFIRMED: 2, Z.DENIED: 1, Z.UNMATCHED: 1} and log["denied"] == [L["c"]]
    laws = {NAMED[law]: entry for law, entry in found["laws"].items()}
    assert laws["a"]["conditions"] == {"read": "in 191"}, "a law verified here takes its reading here"
    assert laws["c"]["prior"] is True and "conditions" not in laws["c"], (
        "a law with a seed that differs takes no reading, here or in the record")
    assert laws["d"]["prior"] is True and laws["d"]["seen"][0]["prior_score"] == 5, (
        "a law not read here keeps the record's entry as unverified prior")
    assert sorted(NAMED[row["law"]] for row in found["rungs"]) == ["a", "b"]
    assert {row["study"] for row in found["rungs"]} == {"191"}
    here = {(NAMED[row["law"]], row["n"]): (row["heal"], row["taken"]) for row in found["chains"] if row["study"] == "191"}
    assert here == {("a", 64): (H.VERIFIED, True), ("b", 64): (H.HEALED, True), ("c", 64): (H.DIFFERS, False),
                    ("a", 256): (None, True)}, "a size the record never ran is read here by the folder's own rules"
    theirs = {NAMED[row["law"]]: (row["heal"], row["taken"]) for row in found["chains"] if row["study"] == "187"}
    assert theirs == {"a": (H.VERIFIED, False), "b": (H.HEALED, False), "c": (H.DIFFERS, False),
                      "d": (H.UNREAD, False)}, "the record's rows stay beside, never taken as a reading"
    made = D.merge([found], science={}, made_by={"study": "191", "folder": "tools/dex.py"})
    assert made["heals"] == [log] and D.document(made)["heals"] == [log], "the heal is written into the dex"


def test_a_merge_keeps_the_first_part_s_class_numbers_and_matches_the_rest_by_their_words():
    def part(name: str, numbered: dict) -> dict:
        register = dict(names.empty(), **{names.NUMBERED: dict(numbered)})
        return {"name": name, "kind": D.DEX, "laws": {}, "chains": [], "rungs": [], "regions": [], "lucky": [],
                "sources": [], "science": {}, names.KEY: register}
    first = part("dex_189", {"kept|empty": 1, "grown|empty": 2})
    healed = part("dex_187_healed", {"grown|empty": 1, "kept|kept": 2})
    made = D.merge([first, healed], science={}, made_by={"study": "189_191", "folder": "tools/dex.py"})
    assert made[names.KEY][names.NUMBERED] == {"kept|empty": 1, "grown|empty": 2, "kept|kept": 3}
    from tools.dex import matched
    assert matched([first], healed) == (1, 1)


def _reading(law: str, n: int) -> dict:
    per = {start: dict(EMPTY) for start in C.ORDER}
    per["triangular"] = {"d_B": [1.939, 0.0078], "d_V": [1.9999, 0.0], "d_s": [1.971, 0.0096], "d_w": [2.0056, 0.018],
                         "giant_fraction": [1.0, 0.0], "mean_degree": [6.0, 0.0], "reach": [REACH[n], 0.0]}
    return {"law": law, "n": n, "per_start": per, "seeds": 3, "here": True, "source": "a folder", "campaign_id": "1"}


def _classed(betas) -> tuple[dict, dict[float, str]]:
    laws = {beta: dsl.fingerprint(_spec(beta)) for beta in betas}
    entries = {law: {"law": law, "spec": _spec(beta), "codes": [], "seen": [], "verified": []}
               for beta, law in laws.items()}
    sizes = (1024, 4096, 16384)
    part = {"name": "a part", "kind": D.DEX, "laws": entries, "regions": [], "lucky": [], "sources": [],
            "science": {}, "rungs": [_reading(law, n) for law in entries for n in sizes],
            "chains": [{"law": law, "n": n, "seed": seed, "replicate": 0, "chain": 0, "init": "empty", "ran": True,
                        "source": "a folder", "certified": True} for law in entries for n in sizes for seed in (0, 1, 2)]}
    made = D.merge([part], science={}, made_by={"study": "1", "folder": "a folder"})
    return D.with_classes(D.with_trails(made)), laws


def test_each_class_has_its_centre_and_the_bounds_of_its_laws():
    made, laws = _classed((2.0, 2.1, 2.2, 3.0))
    table = made["classes"]["table"]
    assert table["centre_rule"] == D.CENTRE_RULE and table["radius"] == 0.1
    (row,) = table["classes"]
    assert sorted(row["members"]) == sorted(laws.values())
    (group,) = row["groups"]
    assert row["centre"] == group["centre"] == laws[2.1], "the law with the most others within the radius"
    assert group["laws"] == 4 and group["near"] == 3 and group["terms"] == ["degree_anchor k=4"]
    assert group["bounds"]["beta"] == [2.0, 3.0] and group["bounds"]["term 1 c0"] == [1.0, 1.0]
    assert 0 < group["mean"] <= group["widest"]
    alone = D.class_groups([laws[2.0]], {laws[2.0]: _spec(2.0)}, 0.1)
    assert alone[0]["centre"] == laws[2.0] and alone[0]["near"] == 1 and alone[0]["widest"] == 0.0


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")
def test_a_dex_s_register_is_read_back_and_the_tool_merges_a_healed_record_after_the_parts_named(tmp_path):
    made, laws = _classed((2.0, 2.1))
    written = D.write(made, tmp_path / "189", "189")
    part = D.read_part(written)
    assert part[names.KEY][names.NUMBERED] == made[names.KEY][names.NUMBERED], "a dex's class numbers come back"
    record, folder = _record_and_folder()
    paths = []
    for one, label in ((record, "187"), (folder, "191")):
        whole = D.merge([one], science={}, made_by={"study": label, "folder": "a folder"})
        for row in whole["chains"]:
            row.pop("via", None)
        paths.append(D.write(whole, tmp_path / label, label))
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "dex.py"), "make", str(written), "--heal",
                           *map(str, paths), "--out", str(tmp_path / "merged"), "--label", "189_191"],
                          capture_output=True, text=True, timeout=300, cwd=ROOT)
    assert done.returncode == 0, done.stderr[-2000:]
    assert "healed by" in done.stdout and "1 verified, 1 healed, 1 differs, 0 refused, 1 unread" in done.stdout
    assert "1 taking no reading until read again" in done.stdout and "each with its centre and bounds" in done.stdout
    merged = D.read_part(next((tmp_path / "merged").glob("dex_189_191_*")))
    assert merged[names.KEY][names.NUMBERED] == made[names.KEY][names.NUMBERED], "the part named first keeps its numbers"
    held = json.loads(D.files(next((tmp_path / "merged").glob("dex_189_191_*")))[D.NAME])
    assert held["heals"][0]["contract"] == H.APPLIED and held["heals"][0]["denied"] == [L["c"]]
    verdicts = {row.get("heal") for row in merged["chains"] if row.get("study") in ("187", "191")}
    assert verdicts >= {H.VERIFIED, H.HEALED, H.DIFFERS, H.UNREAD}


def test_the_heal_read_at_a_write_holds_back_the_law_that_differs_and_says_each_seed_s_verdict():
    record, folder = _record_and_folder()
    log = H.at_write(record, folder)
    assert log["contract"] == H.APPLIED and log["rule"] == H.WRITE_RULE
    assert log["by_size"] == {"64": {H.VERIFIED: 1, H.HEALED: 1, H.DIFFERS: 1, H.REFUSED: 0, H.UNREAD: 1}}
    assert log["denied"] == [L["c"]] and log["law_verdicts"] == {Z.CONFIRMED: 2, Z.DENIED: 1, Z.UNMATCHED: 1}
    assert H.write_words(log) == ("dex_187 healed at this write: 4 seeds of the record, 1 verified, 1 healed, "
                                  "1 differs, 0 refused, 1 unread; 1 law with a seed that differs held back until "
                                  "read again")


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")
def test_the_press_keeps_a_prior_record_apart_as_a_folder_does_and_classes_none_of_it(tmp_path):
    made, laws = _classed((2.0, 2.1))
    for row in made["chains"]:
        row["certified_under"] = "gsd-certified-3"
    first = D.write(made, tmp_path / "190", "190")
    record, _folder = _record_and_folder()
    whole = D.merge([record], science={}, made_by={"study": "187", "folder": "a folder"})
    for row in whole["chains"]:
        row.pop("via", None)
    prior_dex = D.write(whole, tmp_path / "187", "187")
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "dex.py"), "make", str(prior_dex), str(first),
                           "--out", str(tmp_path / "pressed"), "--label", "187_190"],
                          capture_output=True, text=True, timeout=300, cwd=ROOT)
    assert done.returncode == 0, done.stderr[-2000:]
    assert "4 laws read in as unverified prior: 4 chains" in done.stdout and "1 classes" in done.stdout, done.stdout
    path = next((tmp_path / "pressed").glob("dex_187_190_*"))
    pressed = D.read_part(path)
    assert pressed[names.KEY][names.NUMBERED] == made[names.KEY][names.NUMBERED], (
        "the classes of the dex with verdicts keep their numbers, whichever part is named first")
    for name in "abcd":
        entry = pressed["laws"][L[name]]
        assert not entry.get("conditions") and not entry.get("classes") and entry.get("score") is None, (
            "a law of the prior record takes no reading and no class in the press")
        assert entry["seen"][0]["prior_score"] == 5, "its record's score is kept as a prior score, never as a score"
    assert not [row for row in pressed["chains"] if row.get("study") == "187"], "the record's runs are kept apart"
    held = json.loads(D.files(path)[D.NAME])
    assert held["held_back"]["prior"]["laws"] == 4 and held["held_back"]["prior"]["chains"] == 4


def test_each_unread_seed_of_a_record_says_why_it_is_unread():
    record = {"name": "dex_187", "study": "187", "kind": D.DEX, "laws": {L[name]: _entry(name) for name in "ad"},
              "chains": [_row("a", study="187", seed=seed) for seed in (0, 1, 2, 3)]
                        + [_row("a", 25600, study="187", n=256), _row("a", 102400, study="187", n=1024),
                           _row("d", study="187")]}
    folder = {"name": "dex_191", "study": "191", "kind": D.DEX, "laws": {L["a"]: _entry("a")},
              "chains": [_row("a", study="191", seed=seed, certified=True) for seed in (0, 1, 2)]}
    found = H.unread_why(record, folder, level=256, seeds=3, ended={L["a"]})
    assert found["by_size"] == {
        "64": {H.STOPPED_BELOW: 0, H.ABOVE_LEVEL: 0, H.BEYOND_SEEDS: 1, H.NOT_RUN: 1, H.TO_COME: 0},
        "256": {H.STOPPED_BELOW: 1, H.ABOVE_LEVEL: 0, H.BEYOND_SEEDS: 0, H.NOT_RUN: 0, H.TO_COME: 0},
        "1024": {H.STOPPED_BELOW: 0, H.ABOVE_LEVEL: 1, H.BEYOND_SEEDS: 0, H.NOT_RUN: 0, H.TO_COME: 0}}
    assert H.unread_why(record, folder, level=256, seeds=3, ended=set())["reasons"][H.TO_COME] == 1, (
        "a law still climbing here reads its next size later")
    log = H.at_write(record, folder, level=256, seeds=3, ended={L["a"]})
    assert log["unread"]["reasons"] == {H.STOPPED_BELOW: 1, H.ABOVE_LEVEL: 1, H.BEYOND_SEEDS: 1, H.NOT_RUN: 1,
                                        H.TO_COME: 0}
    assert "unread" not in H.at_write(record, folder), "a press with no folder to ask says no reasons"
    said = D.heal_said(dict(log, denied=["x"], at="now"))
    assert said["unread"] == log["unread"] and said["denied"] == 1 and said["record"] == "dex_187"
