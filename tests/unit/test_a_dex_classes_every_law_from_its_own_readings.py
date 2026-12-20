from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.observability import conditions as C
from graph_scale_dynamics.observability import rung_starts
from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import dex_groups as G
from graph_scale_dynamics.operations import names

ROOT = Path(__file__).resolve().parents[2]
EMPTY = {"giant_fraction": [6.10352e-05, 0.0], "mean_degree": [0.0, 0.0]}
REACH = {1024: 13.0, 4096: 26.0, 16384: 52.0}


def _spec(beta: float) -> dict:
    return dsl.normalize({"dsl_version": 1, "init": "empty",
                          "dynamics": {"kind": "equilibrium", "beta": beta, "sweeps": 30,
                                       "move_mix": {"add": 0.4, "delete": 0.4, "swap": 0.2}},
                          "terms": [{"op": "degree_anchor", "params": {"k": 4}, "coeff": {"c0": 1.0, "scale": "one"}}]})


def _kept_triangular(n: int) -> dict:
    return {"d_B": [1.939, 0.0078], "d_V": [1.9999, 0.0], "d_s": [1.971, 0.0096], "d_w": [2.0056, 0.018],
            "giant_fraction": [1.0, 0.0], "mean_degree": [6.0, 0.0], "reach": [REACH[n], 0.0]}


def _reading(law: str, n: int, kept: bool) -> dict:
    per = {start: dict(EMPTY) for start in C.ORDER}
    if kept:
        per["triangular"] = _kept_triangular(n)
    return {"law": law, "n": n, "per_start": per, "seeds": 3, "here": True, "source": "a folder", "campaign_id": "1"}


def _chain(law: str, n: int, seed: int, **verdict) -> dict:
    return {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": 0, "init": "empty", "ran": True,
            "source": "a folder", "recorded_utc": f"2026-12-07T1{seed}:00:00Z", **verdict}


def _dex(kept_at_the_top: bool = True, history: dict | None = None, top: bool = True,
         registry: dict | None = None) -> tuple[dict, str, str]:
    frozen, kept = dsl.fingerprint(_spec(1.0)), dsl.fingerprint(_spec(2.0))
    laws = {law: {"law": law, "spec": spec, "codes": [], "seen": [], "verified": [],
                  **({"classes": history[law]} if history and law in history else {})}
            for law, spec in ((frozen, _spec(1.0)), (kept, _spec(2.0)))}
    sizes = (1024, 4096, 16384)
    rungs = [_reading(frozen, n, False) for n in sizes]
    rungs += [_reading(kept, n, n < 16384 or kept_at_the_top) for n in sizes if top or n < 16384]
    chains = [_chain(law, n, seed, certified=True) for law in laws for n in sizes for seed in (0, 1, 2)]
    part = {"name": "a part", "kind": D.DEX, "laws": laws, "chains": chains, "rungs": rungs, "regions": [],
            "lucky": [], "sources": [], "science": {}}
    made = D.merge([part], science={}, made_by={"study": "1", "folder": "a folder"})
    if registry is not None:
        made[names.KEY] = json.loads(json.dumps(registry))
    return made, frozen, kept


def test_a_reading_s_starts_go_back_to_the_shape_the_class_reader_takes():
    side = {"mean_degree": {"mean": 6.0, "se": 0.0, "seeds": 3}, "d_s": {"mean": 1.971234, "se": 0.009619}}
    block = rung_starts.block({"empty": side, "given": side, "more_given": {"square": side}})
    per = rung_starts.per_start_of(block)
    back = rung_starts.sides_of_per_start(per)
    assert sorted(back) == ["empty", "given", "more_given"] and sorted(back["more_given"]) == ["square"]
    assert back["empty"]["mean_degree"] == {"mean": 6.0, "se": 0.0}
    assert back["more_given"]["square"]["d_s"] == {"mean": 1.97123, "se": 0.009619}, "as the dex keeps it, 6 digits"
    assert rung_starts.sides_of_per_start(None) == {} and rung_starts.sides_of_per_start({"x": [1]}) == {}


def test_a_law_s_class_is_read_from_its_own_readings_at_4096_and_16384():
    made, frozen, kept = _dex()
    specs = {law: entry["spec"] for law, entry in ((e["law"], e) for e in made["laws"])}
    read = G.read_from_readings(made["rungs"], specs)
    assert set(read) == {frozen, kept}
    assert {start: cell["state"] for start, cell in read[frozen]["starts"].items()} == {s: "empty" for s in C.ORDER}
    assert read[kept]["starts"]["triangular"]["state"] == "kept" and read[kept]["above"]["states"]["triangular"] == "kept"
    assert read[kept]["from"] == read[kept]["above"]["from"] == G.FROM_READINGS
    assert read[kept]["n"] == C.AT_N and read[kept]["above"]["n"] == G.SECOND_N
    only_low = [row for row in made["rungs"] if row["n"] < 16384]
    assert G.read_from_readings(only_low, specs) == {}, "a law not read at 16,384 is not classed"


def test_a_law_s_trail_counts_its_seeds_by_their_verdict_at_each_size():
    rows = [_chain("l", 64, 0, certified=True), _chain("l", 64, 1, certified=False, refused="AT_CEILING"),
            _chain("l", 64, 2), dict(_chain("l", 64, 2), chain=1), _chain("l", 256, 0, certified=True),
            dict(_chain("l", 256, 1), ran=False)]
    trail = D.trail_of(rows)
    assert trail["contract"] == D.TRAIL_CONTRACT
    assert trail["sizes"]["64"] == {"seeds": 3, "certified": 1, "refused": {"AT_CEILING": 1}, "unjudged": 1,
                                    "first_utc": "2026-12-07T10:00:00Z", "last_utc": "2026-12-07T12:00:00Z",
                                    "sources": ["a folder"]}
    assert trail["sizes"]["256"]["seeds"] == 1, "a chain that did not run is no seed of the trail"


def test_every_law_is_classed_into_the_table_and_holds_when_it_joined():
    made, frozen, kept = _dex()
    D.with_classes(D.with_trails(made))
    table = made["classes"]["table"]
    assert table["contract"] == D.CLASS_TABLE_CONTRACT and table["not_classed"]["laws"] == 0
    rows = {tuple(row["members"]): row for row in table["classes"]}
    assert set(rows) == {(frozen,), (kept,)}
    assert rows[(kept,)]["words"]["triangular"] == "kept" and set(rows[(frozen,)]["words"].values()) == {"empty"}
    numbers = made["classes"]["numbers"]
    assert {rows[(frozen,)]["number"], rows[(kept,)]["number"]} == {numbers[frozen], numbers[kept]}
    document = D.document(made)
    entries = {law: entry for zone in document["zones"] for law, entry in zone["laws"].items()}
    assert entries[kept]["trail"]["sizes"]["16384"]["certified"] == 3
    joined = entries[kept]["classes"]
    assert joined == [{"number": numbers[kept], "name": f"C{numbers[kept]}", "words": rows[(kept,)]["words"],
                       "since": made["made_utc"], "by": "a folder"}]
    assert document["classes"]["table"] == table, "the table is written in the dex beside its zones"
    D.with_classes(made)
    assert {law: entry["classes"] for law, entry in
            ((e["law"], e) for e in made["laws"])}[kept] == joined, "written again, a law in the same class holds one line"


def test_a_law_that_moves_or_leaves_its_class_says_so_in_its_trail():
    first, frozen, kept = _dex()
    D.with_classes(D.with_trails(first))
    held = {e["law"]: e["classes"] for e in first["laws"] if e.get("classes")}
    moved, _frozen, _kept = _dex(kept_at_the_top=False, history=held, registry=first[names.KEY])
    D.with_classes(D.with_trails(moved))
    trail = {e["law"]: e["classes"] for e in moved["laws"]}[kept]
    assert len(trail) == 2 and trail[0] == held[kept][0] and trail[1]["words"]["triangular"] == "unsettled", (
        "kept at 4,096 and gone at 16,384: another class, both in the law's trail")
    gone, _frozen, _kept = _dex(history=held, top=False, registry=first[names.KEY])
    D.with_classes(D.with_trails(gone))
    table = gone["classes"]["table"]
    assert table["not_classed"]["members"] == [kept] and kept not in gone["classes"]["numbers"]
    trail = {e["law"]: e["classes"] for e in gone["laws"]}[kept]
    assert [one["name"] for one in trail] == [held[kept][0]["name"], D.NOT_CLASSED] and trail[-1]["words"] is None
    fresh, _frozen, _kept = _dex(top=False)
    D.with_classes(D.with_trails(fresh))
    assert "classes" not in {e["law"]: e for e in fresh["laws"]}[kept], "a law never classed holds no line: it is not classed"


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")
def test_the_dex_tool_reads_a_dex_s_classes(tmp_path):
    made, frozen, kept = _dex()
    D.with_classes(D.with_trails(made))
    path = D.write(made, tmp_path, "1")
    out = tmp_path / "classes.json"
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "dex.py"), "classes", str(path), "--json", str(out)],
                          capture_output=True, text=True, timeout=300, cwd=ROOT)
    assert done.returncode == 0, done.stderr[-2000:]
    assert "2 laws, 2 classed into 2 classes, 0 not classed" in done.stdout and "triangular kept" in done.stdout
    assert json.loads(out.read_text())["contract"] == D.CLASS_TABLE_CONTRACT


def test_each_law_carries_its_tags_beside_its_class_and_no_class_moves_by_them():
    made, frozen, kept = _dex()
    for row in made["rungs"]:
        if row["law"] == kept and "giant_fraction" in (row["per_start"].get("triangular") or {}):
            row["per_start"]["triangular"]["kappa"] = [0.333333, 0.0]
    D.with_classes(D.with_trails(made))
    table = made["classes"]["table"]
    rows = {tuple(row["members"]): row for row in table["classes"]}
    entries = {e["law"]: e for e in made["laws"]}
    assert entries[kept][D.TAGS] == ["triangular: triangled"], "a kept lattice holds its shape beside its word; the empty starts nothing"
    assert entries[frozen][D.TAGS] == [], "a law empty from every start carries no tag"
    assert rows[(kept,)][D.TAGS] == {tag: 1 for tag in entries[kept][D.TAGS]}, "a class counts its members' tags"
    assert table["tags_rule"] == D.TAGS_RULE and "never in its key" in D.TAGS_RULE
    from graph_scale_dynamics.research import richer_words as W
    conditions = D.conditions_of(made)
    assert entries[kept][D.TAGS] == W.searchable(W.of_conditions(conditions[kept])), "the tags are the reader's of 1110"
    assert rows[(kept,)]["words"]["triangular"] == "kept", "the class's words are as before"
    shown = D.class_rows(made)
    assert {row["name"]: row[D.TAGS] for row in shown["classes"]}[rows[(kept,)]["name"]] == rows[(kept,)][D.TAGS]
    assert shown["tags_rule"] == D.TAGS_RULE
