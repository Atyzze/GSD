from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}


def _science():
    from graph_scale_dynamics.reporting import science_contract
    return science_contract.science()[0]


def _law(beta: float, terms=None) -> tuple[str, dict]:
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize(dict(H12, dynamics=dict(H12["dynamics"], beta=beta), terms=terms or H12["terms"]))
    return dsl.fingerprint(spec), spec


def _dex(work: Path, folder: Path, laws, prints=None) -> Path:
    from graph_scale_dynamics.operations import dex as D
    bundle = work / "study_179_2026-11-28T17-41-49Z"
    (bundle / "tables").mkdir(parents=True)
    (bundle / "study.json").write_text(json.dumps({"study_id": "179", "built_utc": "2026-11-28T17:41:49Z",
                                                   "build_number": 908, "science": _science()}))
    with gzip.open(bundle / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for code, law, spec, score in laws:
            handle.write(json.dumps({"campaign_id": "8", "candidate_id": law, "code": code, "spec": spec,
                                     "top_n": 16384, "law_score": {"score": score, "top_n": 16384}}) + "\n")
    (bundle / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": []}))
    part = D.read_part(bundle)
    for law, found in (prints or {}).items():
        part["laws"][law]["fingerprint"] = found
    part["chains"] = [{"law": law, "n": 64, "seed": 0, "replicate": 0, "chain": "empty", "init": "empty",
                       "moves": 64 * 30, "ran": True, "accepted_moves": 9, "final_edges": 9, "peak_edges": 9,
                       "max_degree": 3, "work_units": 9, "termination": None, "science": _science()["sha256"],
                       "source": part["name"], "study": "179", "seed_ended": "completed", "certified": True,
                       "certified_under": "gsd-certified-3"} for _code, law, _spec, _score in laws]
    return D.write(D.merge([part], science=_science(), made_by={"study": "179", "build": 908}), folder, "179")


def _print(square, cubic=("moved", 6.0, None, None, None, None)) -> dict:
    def probe(value):
        return ({"trend": "none", "at": None, "points": 0, "values": [None, None, None], "since": None} if value is None
                else {"trend": "steady", "at": value, "points": 3, "values": [value, value, value], "since": 256})

    def cell(state, degree, d_s, d_V, d_B, d_w):
        lit = sum(1 for value in (d_s, d_V, d_B, d_w) if value is not None)
        return {"state": state, "degree": degree, "lit": [0, lit, lit, lit],
                "readout": None if d_s is None else {"d": d_s, "step": str(round(d_s))},
                "probes": {"d_s": probe(d_s), "d_V": probe(d_V), "d_B": probe(d_B), "d_w": probe(d_w)}}
    return {"contract": "gsd-fingerprint-2", "n": 4096, "sizes": [256, 1024, 4096], "ladder": [64, 256, 1024, 4096],
            "starts": {"empty": cell("empty", 0.0, None, None, None, None), "square": cell(*square), "cubic": cell(*cubic)}}


def _conditions(square, cubic=("dark", "thinned", "nothing")) -> dict:
    def cell(state, did, reads, d=None):
        return {"state": state, "did": did, "reads": reads, "flags": [], "d": d, "degree": 4.0, "moved": 0.0, "giant": 1.0}
    return {"contract": "gsd-conditions-1", "n": 4096,
            "starts": {"empty": cell("empty", "nothing", "nothing"), "square": cell(*square), "cubic": cell(*cubic)}}


def test_the_laws_of_a_dex_are_grouped_as_they_are_compared_and_their_fingerprints_go_into_the_next_dex(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_groups, focus, study, study_seed
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "180" / "main" / "var"
    folder = study.make_import_folder(var)
    one = H12["terms"][:1]
    a, a_spec = _law(0.188203)
    b, b_spec = _law(0.19)
    c, c_spec = _law(0.192)
    d, d_spec = _law(0.3, one)
    e, e_spec = _law(0.31, one)
    lattice = ("unmoved", 4.0, 2.0, 2.0, None, 2.0)
    recorded = {a: _print(lattice), b: _print(("unmoved", 4.0, 2.5, 2.0, None, 2.0)),
                c: dict(_print(lattice), contract="gsd-fingerprint-1")}
    _dex(tmp_path / "work", folder, [("S179-C8-G1", a, a_spec, 27), ("S179-C8-G2", b, b_spec, 27),
                                     ("S179-C8-G3", c, c_spec, 1), ("S179-C8-G4", d, d_spec, 38),
                                     ("S179-C8-G5", e, e_spec, 1)], recorded)
    here = {a: _print(lattice), b: _print(lattice), c: _print(("empty", 0.0, None, None, None, None)), d: _print(lattice)}
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: here.get(law))
    changed = _conditions(("kept", "untouched", "its own", 2.0), ("another", "thickened", "another", 3.6))
    classed = {a: changed, b: changed, c: _conditions(("empty", "emptied", "nothing"), ("empty", "emptied", "nothing")),
               d: changed}
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: classed.get(law))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="180", log=lambda *_a: None)
        home = study_seed.seeded_campaign(repo, "180")
        assert [str(camp["spec"]["study_design"]["kind"]) for camp in repo.all_campaigns()].count("seed") == 1, (
            "the dex makes one campaign: none to read a score again")
        assert dex_groups.keep(repo, var.parent, force=True) is None or focus.load(repo)["dex_groups"]["laws"] == 0, (
            "nothing compared yet: nothing grouped")
        from graph_scale_dynamics.operations import dex_check
        assert dex_check.note_scores(repo, focus.load(repo)) is True and dex_check.note_scores(repo, focus.load(repo)) is False
        known = dex_check.scores_recorded(repo)
        assert {law: (entry["score"], entry["verdict"], entry["code"]) for law, entry in known.items()} == {
            a: (27, None, "S179-C8-G1"), b: (27, None, "S179-C8-G2"), c: (1, None, "S179-C8-G3"),
            d: (38, None, "S179-C8-G4"), e: (1, None, "S179-C8-G5")}, (
            "every law's recorded score is known the moment the dex is read in, before any of it is run again")
        assert [str(row["candidate_id"]) for row in repo.conn.execute(
            "SELECT candidate_id FROM campaign_candidates WHERE campaign_id=? ORDER BY candidate_number",
            (home,)).fetchall()][0] == d, "and the law of 38 is the first put in to be run again"
        state = focus.load(repo)
        state["dex_check"] = dict(state.get("dex_check") or {}, laws={
            a: {"verdict": "confirmed", "code": "S179-C8-G1", "score": 27},
            b: {"verdict": "confirmed", "code": "S179-C8-G2", "score": 27}})
        focus.save(repo, state)
        found = dex_groups.keep(repo, var.parent, force=True)
        assert found == {"laws": 2, "zones": 1, "classes": 1, "alone": 0, "offered": 1, "parked": 0, "differs": 1,
                         "unread": 0}, "grouped as the check goes"
        assert dex_check.note_scores(repo, focus.load(repo)) is True, "a verdict moves what is told of a law's score"
        assert dex_check.scores_recorded(repo)[a]["verdict"] == "confirmed" and dex_check.scores_recorded(repo)[d]["verdict"] is None
        state = focus.load(repo)
        state["dex_check"]["laws"].update({c: {"verdict": "unmatched", "code": "S179-C8-G3", "score": 1},
                                           d: {"verdict": "denied", "code": "S179-C8-G4", "score": 38},
                                           e: {"verdict": "confirmed", "code": "S179-C8-G5", "score": 1}})
        state["dex_check"]["done_utc"] = "2026-11-28T21:00:00Z"
        focus.save(repo, state)
        found = dex_groups.keep(repo, var.parent, force=True)
        assert found == {"laws": 3, "zones": 2, "classes": 2, "alone": 0, "offered": 1, "parked": 1, "differs": 1,
                         "unread": 1}, (
            "a law denied is not grouped; one stopped below 4,096 has no reading to class it by; one no start of "
            "which reads is parked")
        assert dex_groups.keep(repo, var.parent, force=True) is None, "nothing new: not grouped again"
        held = focus.load(repo)["dex_groups"]
        first = held["zones"][0]
        assert first["laws"] == sorted([a, b]) and first["best"] == 27 and first["codes"][a] == "S179-C8-G1"
        assert (first["name"], first["role"], first["parked"]) == ("changes cubic, keeps square", "changes", None)
        assert ["cubic", "another", "thickened", "another", 3.6, []] in first["starts"]
        assert held["zones"][1]["parked"] == "no start reads: nothing to map" and held["offered"] == 1
        assert held["parked"] == {"zones": 1, "laws": 1, "classes": 1} and held["conditions"] == "gsd-conditions-1"
        assert [(entry["name"], entry["laws"], entry["parked"] is None) for entry in held["classes"]] == [
            ("changes cubic, keeps square", 2, True), ("no start reads", 1, False)]
        assert held["classes"][0]["code"] == "S179-C8-G2" and held["classes"][0]["term_sets"] == [
            "degree_cube_sum, square_edge_overlap"]
        assert dex_groups.parked(focus.load(repo)) == {c: "no start reads: nothing to map"}
        assert dex_groups.order_of(focus.load(repo)) == {a: 1, b: 1}
        assert dex_groups.class_of(focus.load(repo), c)["role"] == "dark"
        assert first["terms"] == ["degree_cube_sum", "square_edge_overlap"] and first["dynamics"] == "finite temperature"
        assert ["square", "unmoved", ["steady", 2.0], ["steady", 2.0], ["none", None], ["steady", 2.0]] in first["strip"]
        assert first["strip"][0][:2] == ["empty", "empty"] and held["sizes"] == [256, 1024, 4096]
        assert held["ladder"] == [64, 256, 1024, 4096] and ["square", "unmoved", [0, 3, 3, 3], 2.0, "2", None] in first["bar"], (
            "the same light by size: how many probes read at each of four sizes, then one number in a quarter step")
        assert first["bar"][0] == ["empty", "empty", [0, 0, 0, 0], None, None, None]
        assert dex_groups.zone_of(focus.load(repo)) == {a: 1, b: 1, c: 2}
        assert held["differs"] == [{"law": b, "code": "S179-C8-G2", "beyond": 1, "where": [
            {"start": "square", "what": "d_s", "recorded": 2.5, "read": 2.0}]}], (
            "where a law reads otherwise than recorded, and in how many numbers beyond the probes' tolerance")
        assert held["differs_beyond"] == 1
        assert held["compared"] == 2 and set(dex_groups.prints(repo)) == {a, b, c}, (
            "a fingerprint recorded under another rule is not compared")
        assert held["unread"] == [{"law": e, "code": "S179-C8-G5"}]
        shown = dex_groups.reading(focus.load(repo))
        assert [z["status"] for z in shown["zones"]] == ["waiting", "parked"] and shown["searched"] == 0
        assert shown["offered"] == 1
        state = focus.load(repo)
        state["current"] = {"law": a, "label": "S180-C8-G1", "of": home}
        state["zones"] = [{"centre": c, "stage": "mapped", "region": "Z1", "ended_utc": "2026-11-28T21:30:00Z",
                           "members": [], "central": {"law": "9" * 64, "of": "5", "label": "S180-C5-G9"}}]
        shown = dex_groups.reading(state)
        assert [(z["status"], z.get("region")) for z in shown["zones"]] == [("searching", None), ("searched", "Z1")]
        assert shown["zones"][1]["central"]["label"] == "S180-C5-G9" and shown["zones"][1]["alike"] == 1, (
            "a searched zone says its central law and how many of its laws read alike to its centre, the centre one")
        assert shown["searched"] == 1 and shown["searching"] == 1
        synced = dex_groups.sync(repo, focus.load(repo))
        check, grouped = synced["phases"]
        assert (check["key"], grouped["key"]) == ("check", "grouped") and [r["n"] for r in check["by_n"]] == [64, 256, 1024, 4096]
        assert grouped["done"] == 4 and grouped["of"] == 4 and grouped["unread"] == 1, "every law looked at: done"
        assert grouped["zones"] == 2 and grouped["differs"] == 1 and grouped["offered"] == 1
        assert grouped["parked"] == {"zones": 1, "laws": 1, "classes": 1}
        written = D.of_folder(repo, blobs=None, import_folder=folder)
        by = {entry["law"]: entry for entry in written["laws"]}
        assert by[a]["fingerprint"] == here[a] and by[c]["fingerprint"]["starts"]["square"]["state"] == "empty"
        assert by[b]["fingerprint"] == here[b], "this folder's reading, not the one it was handed"
        assert "fingerprint" not in by[d], "a law not grouped here carries none from here"
        assert D.document(written)["counts"]["fingerprints"] == 3 and D.document(written)["counts"]["conditions"] == 3
        assert by[a]["conditions"] == dict(changed, whole=True) and "conditions" not in by[d], (
            "and its conditions, its class's ground, marked as read once the probes of every seed had ended")
        flag = repo.get_flag(focus.FLAG, "")
        held = {row["key"] for row in repo.conn.execute("SELECT key FROM study_state").fetchall()}
        assert len(flag) <= 100_000 and not set(json.loads(flag)) & set(focus.ROWS), (
            "the flag keeps the fleet's steering; the study's readings and records are rows")
        assert {"dex_groups", "dex_check"} <= held
        loaded = focus.load(repo)
        for row in repo.conn.execute(
                "SELECT key, body_json FROM study_state WHERE key IN ('dex_groups','dex_check')").fetchall():
            assert json.loads(row["body_json"]) == loaded[row["key"]], row["key"]
