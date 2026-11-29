from __future__ import annotations

import gzip
import json
from pathlib import Path

from graph_scale_dynamics.observability import conditions as C
from tools import study_182_reading as R

COLUMNS = ["n", "d_s", "d_V", "d_B", "d_w", "reach", "mean_degree", "giant_fraction", "triangles_per_node",
           "squares_per_node", "kappa", "moved"]
KEEPER, CHANGER, GROWN = "k" * 64, "c" * 64, "g" * 64
PARKED = C.PARKED_WHOLE[C.KEEPS]


def _values(n: int, d: float | None, degree: float, moved: float) -> list:
    return [n, d, d, None, None, 10.0, degree, 1.0, 0.0, 0.0, None, moved]


def _report(root: Path, campaign: str, laws: dict[str, dict]) -> None:
    folder = root / f"campaign_{campaign}_reports_2026-11-30T08-00-00Z_abcdef01"
    folder.mkdir(parents=True)
    (folder / "28-decision-engine.json").write_text(json.dumps(
        {"body": {"every_chain": {"value_columns": COLUMNS, "laws": {law: {"values": values} for law, values in laws.items()}}}}))


def _bundle(root: Path, *, keepers: int = 139, offered: int = 42, parked_stepped: bool = False, held: int = 9,
            edges: int = 12, blind_other: int = 20, zones_left: bool = False, blind_graphs: int = 40,
            grown_holds: bool = False, classed: bool = True) -> Path:
    (root / "tables").mkdir(parents=True)
    classes = [{"number": 1, "name": "changes tesseract, keeps bcc", "role": C.CHANGES, "laws": 230 - keepers - 10},
               {"number": 2, "name": "makes a line from every start", "role": C.MAKES_LINE, "laws": 10},
               {"number": 3, "name": "keeps bcc", "role": C.KEEPS, "laws": keepers, "parked": PARKED}]
    zones = [{"number": 1, "class": 1, "role": C.CHANGES, "laws": [CHANGER], "parked": None},
             {"number": 2, "class": 3, "role": C.KEEPS, "laws": [KEEPER], "parked": PARKED}]
    mapped = {"label": "S182-C8-G7", "centre": CHANGER, "of": "8", "stage": "mapped", "members": [],
              "class": {"name": "changes tesseract, keeps bcc", "role": C.CHANGES, "parked": None}, "steps": 100,
              "judges": {"steps": 100, "both": 98, "agree": 70, "curves_alike_conditions_other": blind_other,
                         "curves_other_conditions_alike": 8},
              "edges": {f"term {i} c0 +": {"held": i < held, "changed": i < held + 1, "curves": i < 4} for i in range(edges)},
              "cost": {"core_hours": 2.5}}
    control = {"label": "S182-C6-G1", "centre": "p" * 64, "of": "6", "stage": "mapped" if parked_stepped else "parked",
               "class": {"name": "keeps square", "role": C.KEEPS, "parked": PARKED}, "steps": 12 if parked_stepped else 0,
               "edges": {}, "judges": {"steps": 0, "both": 0}}
    groups = {"laws": 230, "zones": zones, "classes": classes, "alone": 35}
    if classed:
        groups.update(offered=offered, parked={"zones": 55, "laws": keepers + 4, "classes": 10})
    focus = {"study": "182", "began_utc": "2026-11-29T10:00:00Z", "campaigns": {"N": "5", "S": "6", "E": "10"},
             "dex_check": {"campaign": "8", "counts": {"confirmed": 248, "unmatched": 1, "owed": 0},
                           "done_utc": "2026-11-29T11:00:00Z", "laws": {}},
             "dex_groups": groups, "zones": [control, mapped],
             "zone_chosen": {"chosen": {"centre": "n" * 64} if zones_left else None, "at": "2026-11-30T01:00:00Z"},
             "current": {"label": "S182-C8-G9", "search": {"lines": {}}} if zones_left else None,
             "pushed": [{"law": "m" * 64, "by": "zone S182-C8-G7"}]
             + ([{"law": "q" * 64, "by": "zone S182-C6-G1"}] if parked_stepped else []), "pushed_done": []}
    (root / "focus.json").write_text(json.dumps(focus))
    (root / "study.json").write_text(json.dumps({
        "build_number": 913, "built_utc": "2026-11-30T08:00:00Z",
        "campaigns": [{"campaign_id": "1", "graphs": blind_graphs, "study_design": {"kind": "blind"}},
                      {"campaign_id": "8", "graphs": 900, "study_design": {"kind": "seed"}}]}))
    with gzip.open(root / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for campaign, law, code in (("8", KEEPER, "S182-C8-G1"), ("8", CHANGER, "S182-C8-G7"), ("10", GROWN, "S182-C10-G50")):
            handle.write(json.dumps({"campaign_id": campaign, "candidate_id": law, "code": code, "spec": {}}) + "\n")
    with gzip.open(root / "tables" / "chains.ndjson.gz", "wt", encoding="utf-8") as handle:
        handle.write(json.dumps({"campaign_id": "8", "candidate_id": KEEPER, "chain": "bcc", "n": 4096, "seed": 0,
                                 "ran": True, "accepted_moves": 0, "final_edges": 16384}) + "\n")
    lit = {"empty": [_values(4096, None, 0.0, None)], "bcc": [_values(4096, 2.96, 8.0, 0.0)]}
    _report(root, "8", {KEEPER: lit, CHANGER: lit})
    _report(root, "10", {GROWN: {"empty": [_values(4096, 2.1, 4.0, 3.0), _values(16384, 2.1 if grown_holds else None, 4.0, 3.0)],
                                 "bcc": [_values(4096, 2.96, 8.0, 0.0), _values(16384, 2.99, 8.0, 0.0)]}})
    return root


def test_a_bundle_where_the_keepers_are_parked_and_the_edges_hold_passes_its_seven_predictions(tmp_path):
    found = R.read(_bundle(tmp_path / "b"))
    p = found["predictions"]
    assert [p[name]["holds"] for name in R.PREDICTED] == [True] * 7, {name: p[name]["read"] for name in R.PREDICTED}
    assert p["P1"]["read"].startswith("139 of 230 laws classed keep a lattice, 60% (54% to 67% predicted)")
    assert p["P1"]["by_role"] == {C.CHANGES: 81, C.MAKES_LINE: 10, C.KEEPS: 139}
    assert p["P2"]["read"].startswith("42 zones offered to the search (30 to 55 predicted, against 112 in 181); 55 zones "
                                      "holding 143 laws parked in 10 classes")
    assert "1 centres read, classed and parked with no step (S182-C6-G1)" in p["P3"]["read"]
    assert "0 of 1 laws on the push list parked or put there by a parked zone" in p["P3"]["read"]
    assert p["P4"]["read"].startswith("9 of 12 edges found at N=4,096 held at 16,384, 75% (70% predicted")
    assert "a start's condition still differs across 10; the curves alone would have held 4" in p["P4"]["read"]
    assert p["P5"]["read"].startswith("98 of 100 steps carry both judges' verdicts (95% predicted); on 20 of them")
    assert p["P6"]["read"].startswith("no zone is left 14.0 hours after the check's end (20 predicted): 1 zones mapped of 42")
    assert "the blind draw has run 40 graphs since" in p["P6"]["read"]
    assert p["P7"]["how"] == R.FROM_THE_TABLES and "of 3 laws read to N=4,096, 1 read above a line" in p["P7"]["read"]
    assert p["P7"]["above"][0]["code"] == "S182-C10-G50" and p["P7"]["held"] == [], "read above a line at 4,096, dark at 16,384"
    assert found["beyond"]["lattice_control"] == {"label": "S182-C6-G1", "stage": "parked", "class": "keeps square"}
    assert found["beyond"]["zones"] == {"changes, mapped": 1, "keeps, parked": 1}
    text = R.render(found)
    assert text.startswith("Study 182 on build 913 at 2026-11-30T08:00:00Z: by study 182's criterion it passes (7 of 7 hold")
    assert "S182-C10-G50 (campaign 10): the empty start reads 2.1 at N=4,096" in text


def test_each_prediction_fails_on_what_it_names(tmp_path):
    p = R.read(_bundle(tmp_path / "a", keepers=165, offered=97, parked_stepped=True, held=5, blind_other=3,
                       blind_graphs=0, grown_holds=True))["predictions"]
    assert [p[name]["holds"] for name in R.PREDICTED] == [False] * 7, {name: p[name]["read"] for name in R.PREDICTED}
    assert "165 of 230" in p["P1"]["read"] and "97 zones offered" in p["P2"]["read"]
    assert p["P3"]["read"].startswith("1 zones stepped or mapped around a centre of a parked class (S182-C6-G1)")
    assert "1 of 2 laws on the push list parked or put there by a parked zone" in p["P3"]["read"]
    assert "5 of 12 edges" in p["P4"]["read"] and "on 3 of them" in p["P5"]["read"]
    assert "the blind draw has run 0 graphs since" in p["P6"]["read"]
    assert p["P7"]["held"][0]["d_at_16384"] == 2.1 and "1 still do at 16,384" in p["P7"]["read"], (
        "the one prediction the study would be glad to see fail")
    late = R.read(_bundle(tmp_path / "b", zones_left=True))["predictions"]["P6"]
    assert late["holds"] is False and late["read"].startswith("zones are still being searched 21.0 hours after")


def test_what_a_bundle_cannot_say_yet_is_not_judged(tmp_path):
    early = R.read(_bundle(tmp_path / "a", edges=4, held=4))
    assert early["predictions"]["P4"]["holds"] is None and "judged from 10 edges" in early["predictions"]["P4"]["read"]
    assert R.verdict(early) == "is not judged yet" and "(6 of 7 hold, 0 fail, 1 not yet)" in R.render(early)
    older = R.read(_bundle(tmp_path / "b", classed=False))["predictions"]
    assert [older[name]["holds"] for name in ("P2", "P3")] == [None, None], "a bundle of a build before 913 carries no parking"
    assert older["P2"]["read"] == older["P3"]["read"] == "the dex is not classed yet"
