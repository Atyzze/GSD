from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

from graph_scale_dynamics.research import healing_longer as L
from graph_scale_dynamics.research import healing_screen as H
from graph_scale_dynamics.research import mender_screen as S

ROOT = Path(__file__).resolve().parents[2]
HELD = ROOT / "graph_scale_dynamics" / "resources" / "readings"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


T = _load("healing_longer_tool", ROOT / "tools" / "healing_longer.py")
MADE = _load("healing_screen_made_up", Path(__file__).with_name("test_the_central_laws_are_screened_for_healing.py"))
LIGHT_PAIRS = [("S178-C11-G520", "bcc"), ("S178-C15-G2194", "bcc"), ("S181-C5-94ec1d35", "bcc"), ("S182-C5-G229", "bcc"),
               ("S182-C5-G526", "square"), ("S182-C5-G571", "square"), ("S184-Z21-G0", "square"), ("S184-Z21-G0", "bcc")]


def test_the_pairs_are_every_clear_940_and_926_found_nearer_than_the_damage_put_it():
    pairs = L.chosen(T._read("healing"), T._read("mender"))
    assert [(p["label"], p["start"]) for p in pairs if p["light"]] == LIGHT_PAIRS
    assert [(p["label"], p["start"], p["cleared_at"]) for p in pairs if not p["light"]] == [
        ("S182-C5-G616", "triangular", [16])]
    assert next(p for p in pairs if p["label"] == "S178-C11-G520")["from"] == "940 and 926", (
        "926's keeper 934e7e6a is 940's central law of zone 37, held once")
    written = T.chosen()
    assert [{k: v for k, v in p.items() if k not in ("spec", "zone")} for p in written["pairs"]] == pairs
    assert hashlib.sha256(T.LAWS.read_bytes()).hexdigest() == T.criterion()["laws_sha256"]
    specs = {law["law"]: law["spec"] for law in T._read("keepers")["laws"]}
    specs.update({law["law"]: law["spec"] for law in T._read("central")["laws"]})
    assert all(pair["spec"] == specs[pair["law"]] for pair in written["pairs"])
    assert written["from"] == {f"graph_scale_dynamics/resources/readings/{path.name}":
                               hashlib.sha256(path.read_bytes()).hexdigest() for path in T.SOURCES.values()}


def test_the_criterion_names_its_arms_seeds_and_bands_before_any_of_them_is_run():
    found = T.criterion()
    assert [(a["name"], a["n"], a["sweeps"]) for a in found["arms"]] == [
        ("longer", 4096, 2500), ("larger", 16384, 250), ("both", 16384, 2500)]
    assert found["damages"] == [256, 16] and found["seeds"] == [94101, 94102, 94103]
    healing = json.loads((HELD / H.CRITERION).read_text(encoding="utf-8"))
    assert found["bands"] == healing["bands"] and found["words"] == healing["words"]
    assert found["control"] == healing["control"]
    assert tuple(found["predictions"]) == ("K1", "K2", "K3", "K4", "K5", "K6")
    assert "seed 5" in found["committed_before"], "the trial run while the harness was written is said"
    wanted = T.jobs(found, T.chosen()["pairs"])
    assert len(wanted) == 3 * 10 * 3 == len({job[:4] for job in wanted})
    assert sum(1 for job in wanted if job[4]) == 30, "the probes read the first seed of every pair in every arm"


def _records(change: dict | None = None, backs: dict | None = None, drop: tuple | None = None) -> list[dict]:
    found = T.criterion()
    out = []
    for arm in found["arms"]:
        for pair in [{"law": "P1", "label": "P1", "start": "square"}] + T.chosen()["pairs"]:
            words = {256: S.CLEARS if pair["label"] != "S182-C5-G616" else S.SPREADS, 16: S.SPREADS}
            if pair["law"] == "P1":
                words = {256: S.SPREADS, 16: S.SPREADS}
            words.update((change or {}).get((arm["name"], pair["label"], pair["start"]), {}))
            for seed in found["seeds"]:
                if drop == (arm["name"], pair["label"], pair["start"]):
                    continue
                record = MADE._record(pair["law"], pair["start"], seed, words,
                                      back=(backs or {}).get((arm["name"], pair["label"], pair["start"]), 0.0),
                                      control="P1" if pair["law"] == "P1" else None)
                record.update(arm=arm["name"], label=pair["label"])
                out.append(record)
    return out


def _judged(records: list[dict]) -> dict:
    pairs = [{k: v for k, v in p.items() if k != "spec"} for p in T.chosen()["pairs"]]
    return L.judged(records, T.criterion(), pairs, {})


def test_the_six_predictions_are_judged_arm_by_arm():
    found = _judged(_records())
    assert found["passes"] and found["failing"] == [] and found["not_read"] == []
    cell = next(c for c in found["cells"] if (c["arm"], c["label"], c["start"], c["one_in"]) ==
                ("both", "S184-Z21-G0", "bcc", 256))
    assert cell["word"] == S.CLEARS and cell["nearer"] and cell["apart_of_put"] == 0.499 and not cell["control"]
    assert len(found["cells"]) == 3 * 10 * 2 and found["runs"]["larger"]["all"] == 30
    assert found["lottery"]["longer"] == {"256": round(1 / 32, 4), "16": round(1 / 512, 4)}
    assert _judged(_records({("larger", "S182-C5-G616", "triangular"): {16: S.MENDS}}))["failing"] == ["K1"]
    assert _judged(_records(backs={("both", label, start): 0.5 for label, start in LIGHT_PAIRS}))["failing"] == ["K2"]
    assert _judged(_records({("longer", "S182-C5-G229", "bcc"): {256: S.SPREADS}}))["failing"] == ["K3"]
    assert _judged(_records({("both", "S182-C5-G571", "square"): {256: S.EASES}}))["failing"] == ["K4"]
    assert _judged(_records({("larger", "P1", "square"): {16: S.CLEARS}}))["failing"] == ["K5"]
    assert _judged(_records({("longer", "S184-Z21-G0", "square"): {16: S.CLEARS}}))["failing"] == ["K6"]
    assert _judged(_records({("longer", "S182-C5-G616", "triangular"): {16: S.CLEARS}}))["passes"], (
        "the pair that cleared only the heavy damage is not one of the eight")
    lost = _judged(_records(drop=("both", "S184-Z21-G0", "bcc")))
    assert lost["holds"]["K4"] is None and lost["holds"]["K6"] is None and not lost["passes"]

    def spent(records: list[dict]) -> list[dict]:
        for record in records:
            if (record["arm"], record["label"]) == ("both", "S178-C15-G2194"):
                record["damages"]["16"] = {"unread": "the seed's budget of work was spent before it began"}
        return records
    unread = _judged(spent(_records()))
    assert unread["not_read"] == ["K1", "K6"] and unread["failing"] == [], "a damaged start that never began is not read"
    cell = next(c for c in unread["cells"] if (c["arm"], c["label"], c["one_in"]) == ("both", "S178-C15-G2194", 16))
    assert cell["word"] is None and cell["nearer"] is None and cell["unread"] == 3
    both = _judged(spent(_records({("longer", "S184-Z21-G0", "square"): {16: S.CLEARS}})))
    assert both["failing"] == ["K6"] and both["not_read"] == ["K1"], "one pair against it fails it, whatever is not read"


def test_the_page_sets_each_arm_beside_what_940_and_926_read():
    found = T.criterion()
    pairs = T.chosen()["pairs"]
    held = {(p["law"], p["start"]) for p in pairs} | {("P1", "square")}
    earlier = {k: v for k, v in L.before(T._read("healing"), T._read("mender")).items()
               if tuple(k.split("|")[:2]) in held}
    judged = L.judged(_records(), found, [{k: v for k, v in p.items() if k != "spec"} for p in pairs], earlier)
    text = T.render(judged, found, "runs.json")
    assert "**Every prediction holds.**" in text
    assert ("| S184-Z21-G0 | 22 | bcc | 1 in 256 | clears 0.56, 1.6% back, read whole (940) | clears 0.50, 3.1% back | "
            "clears 0.50, 3.1% back | clears 0.50, 3.1% back |") in text
    assert "| S178-C15-G2194 |  | bcc | 1 in 256 | clears 0.55, 0.0% back, read whole (926) |" in text
    assert "| S178-C15-G2194 |  | bcc | 1 in 16 | not run |" in text
    assert "| P1 (the control) |  | square | 1 in 16 | spreads " in text and "(940) | spreads 1.64" in text


def test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree():
    found = T.criterion()
    pairs = T.chosen()["pairs"]
    records = json.loads((HELD / "healing_longer_1_runs.json").read_text(encoding="utf-8"))["records"]
    assert {L.key_of(record) for record in records} == {job[:4] for job in T.jobs(found, pairs)} and len(records) == 90
    page = ROOT / "docs" / "readings" / "healing_longer_1_judged.md"
    written = json.loads((HELD / "healing_longer_1_judged.json").read_text(encoding="utf-8"))
    assert T.main(["judge", str(HELD / "healing_longer_1_runs.json"), "--out", "/dev/null"]) == 0
    held = {(p["law"], p["start"]) for p in pairs} | {("P1", "square")}
    earlier = {k: v for k, v in L.before(T._read("healing"), T._read("mender")).items()
               if tuple(k.split("|")[:2]) in held}
    judged = L.judged(records, found, [{k: v for k, v in p.items() if k != "spec"} for p in pairs], earlier)
    assert judged == written and page.read_text(encoding="utf-8") == T.render(judged, found, "healing_longer_1_runs.json")
    assert judged["failing"] == ["K3", "K4", "K6"] and judged["not_read"] == ["K1"]
    read = [cell for cell in judged["cells"] if cell["word"] is not None]
    assert len(read) == 56 and not any(cell["word"] == S.MENDS for cell in read), "no cell read mends"
    assert all(cell["word"] == S.SPREADS for cell in judged["cells"] if cell["control"])
    assert max(v for by in judged["lottery"].values() for v in by.values()) == 0.125
    every = [(p["label"], p["start"]) for p in pairs if p["light"] and all(
        c["word"] in H.HEALS and c["nearer"] for c in judged["cells"]
        if (c["law"], c["start"], c["one_in"]) == (p["law"], p["start"], L.LIGHT))]
    assert every == [("S182-C5-G571", "square"), ("S184-Z21-G0", "bcc")], "two pairs clear a light damage in every arm"
    heavy = sorted(c["label"] for c in judged["cells"] if c["one_in"] == L.HEAVY and c["nearer"] and not c["control"]
                   and c["label"] != "S182-C5-G616")
    assert heavy == ["S182-C5-G526", "S182-C5-G571", "S184-Z21-G0"]
    kept = next(r for r in records if (r["arm"], r["label"], r["seed"]) == ("larger", "P1", 94102))
    again = T._one(("larger", "P1", "square", 94102, False))
    assert {k: again[k] for k in ("damages", "whole_energy", "whole_ended")} == {
        k: kept[k] for k in ("damages", "whole_energy", "whole_ended")}, "a run of the file, run again, is the same"
