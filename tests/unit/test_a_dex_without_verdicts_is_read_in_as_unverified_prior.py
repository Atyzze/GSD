from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest

from graph_scale_dynamics.dsl import dsl
from graph_scale_dynamics.operations import dex as D
from graph_scale_dynamics.operations import dex_check, imports, prior, register, study_seed
from graph_scale_dynamics.operations import zone_choice as Z
from graph_scale_dynamics.scaleflow import certified

SCIENCE = {"contract": "gsd-science-contract-2", "sha256": "a" * 64, "engine": "0.875.0"}
H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}
CONDITIONS = {"contract": "gsd-conditions-1", "n": 4096,
              "starts": {"empty": {"state": "empty"}, "bcc": {"state": "kept"}},
              "numbers": {"empty": {"mean_degree": [0.0, 0.0]}, "bcc": {"mean_degree": [8.0, 0.0]}}}


def _law(beta: float) -> tuple[str, dict]:
    spec = dsl.normalize(dict(H12, dynamics=dict(H12["dynamics"], beta=beta)))
    return dsl.fingerprint(spec), spec


def _row(law: str, n: int, seed: int, *, verdict: bool | None = None, run: str | None = None) -> dict:
    row = {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": "empty", "init": "empty", "ran": True,
           "moves": 30 * n, "accepted_moves": 9, "final_edges": 9, "peak_edges": 9, "max_degree": 3,
           "work_units": 900, "termination": None, "science": SCIENCE["sha256"], "source": "study 187's folder",
           "study": "187", **({"run": run} if run else {})}
    if verdict is not None:
        row.update(seed_ended="completed" if verdict else "budget", certified=verdict,
                   certified_under=certified.CONTRACT)
    return row


def _entry(law: str, spec: dict, score: int) -> dict:
    return {"law": law, "spec": spec, "codes": [f"S187-Z13-G{score}"],
            "seen": [{"source": "dex_187", "study": "187", "code": f"S187-Z13-G{score}", "score": score}],
            "verified": [{"agree": 3, "build": 969}], "conditions": dict(CONDITIONS), "fingerprint": {"n": 4096},
            "scores": {"makes": {"score": 0.2}}}


def _part() -> tuple[dict, str, str]:
    a, a_spec = _law(0.188203)
    b, b_spec = _law(0.3)
    chains = [_row(law, 4096, seed, run=f"r{law[:4]}{seed}") for law in (a, b) for seed in (3, 4, 5)]
    part = {"name": "dex_187_2026-12-06T21-43-59Z", "kind": D.DEX, "build": 969, "study": "187",
            "laws": {a: _entry(a, a_spec, 30), b: _entry(b, b_spec, 12)}, "chains": chains,
            "rungs": [{"law": a, "n": 4096, "d_s": 2.0}, {"law": b, "n": 4096, "d_s": 1.1}],
            "zones": [{"zone": 13, "laws": {a: {}, b: {}}}], "regions": [{"holders": [a]}, {"holders": [b]}],
            "lucky": [{"law": b}], "classes": {"found": {"classes": 2}},
            "executions": {row["run"]: {"key": row["run"]} for row in chains}}
    return part, a, b


def test_a_run_has_a_verdict_only_where_it_names_the_rule_that_judged_it():
    a = "a" * 64
    assert prior.verdict(_row(a, 64, 3, verdict=True)) == prior.CERTIFIED
    assert prior.verdict(_row(a, 64, 3, verdict=False)) == prior.REFUSED
    assert prior.verdict(_row(a, 64, 3)) is None and prior.prior_chain(_row(a, 64, 3))
    assert prior.verdict(dict(_row(a, 64, 3), certified=True)) is None, "a verdict without its rule is no verdict"


def test_every_reading_of_a_dex_without_verdicts_is_kept_apart_and_each_law_keeps_only_its_name():
    part, a, b = _part()
    assert prior.laws_of(part) == {a, b}
    kept = prior.kept_apart(part)
    assert kept["prior_laws"] == sorted([a, b])
    assert kept["chains"] == [] and kept["rungs"] == [] and kept["zones"] == [] and kept["regions"] == []
    assert kept["lucky"] == [] and kept["executions"] == {} and kept["classes"] is None
    entry = kept["laws"][a]
    assert set(entry) == {"law", "spec", "codes", "seen", "verified", "prior"} and entry["verified"] == []
    assert entry["seen"][0]["score"] is None and entry["seen"][0]["prior_score"] == 30, (
        "a prior score is no score: it is kept apart, for the order its law is run in")
    assert kept["prior"] == {"contract": prior.CONTRACT, "why": prior.WHY, "laws": 2, "chains": 6, "rungs": 2,
                             "zones": 1, "regions": 2}
    assert part["laws"][a]["conditions"] == CONDITIONS and len(part["chains"]) == 6, "the record itself is untouched"
    assert prior.words(kept["prior"])[0].startswith("2 laws read in as unverified prior: 6 chains, 2 readings")


def _judged(part: dict, laws: set[str]) -> dict:
    return dict(part, chains=[dict(row, **({"certified": True, "certified_under": certified.CONTRACT}
                                          if row["law"] in laws else {})) for row in part["chains"]])


def test_a_law_with_verdicts_passes_whole_beside_a_law_without_them():
    part, a, b = _part()
    kept = prior.kept_apart(_judged(part, {a}))
    assert kept["prior_laws"] == [b]
    assert kept["laws"][a]["conditions"] == CONDITIONS and kept["laws"][b].get("conditions") is None
    assert {row["law"] for row in kept["chains"]} == {a} and [row["law"] for row in kept["rungs"]] == [a]
    assert [set(zone["laws"]) for zone in kept["zones"]] == [{a}] and kept["regions"] == [{"holders": [a]}]
    assert sorted(kept["executions"]) == sorted(row["run"] for row in kept["chains"])
    whole = _judged(part, {a, b})
    assert prior.kept_apart(whole) == dict(whole, prior_laws=[]), "a dex whose every run has its verdict is read whole"


def test_an_old_run_of_a_law_read_since_is_kept_apart_and_the_law_is_not():
    part, a, b = _part()
    part["chains"] += [dict(row, source="study 188's folder", certified=True, certified_under=certified.CONTRACT)
                       for row in part["chains"]]
    kept = prior.kept_apart(part)
    assert kept["prior_laws"] == [] and kept["prior"]["chains"] == 6
    assert all(row["source"] == "study 188's folder" for row in kept["chains"]), "only the runs that carry a verdict"


def test_the_register_reads_a_prior_dex_as_unverified_prior_whatever_the_plan_asks():
    taken = register.mode_for(same_science=True, hosts=["h"], recorded=2, here="h", prior=376)
    assert taken["mode"] == register.PRIOR and taken["prior"] == 376
    assert "376 laws with readings are unverified prior data" in taken["why"]
    asked = register.mode_for(same_science=True, hosts=["h"], recorded=2, here="h", asked=register.AS_RECORDED,
                              prior=1)
    assert asked["mode"] == register.PRIOR, "no plan takes a prior reading as recorded"
    assert register.runs_every_law(register.PRIOR) and register.runs_every_law(register.EVERY_LAW)
    assert not register.runs_every_law(register.AS_RECORDED)
    assert register.mode_for(same_science=True, hosts=["h"], recorded=2, here="h")["mode"] == register.AS_RECORDED


def test_a_law_run_here_beside_its_prior_record_is_read_never_denied():
    apart = dex_check.beside_prior({"verdict": Z.DENIED, "agree": 1, "differ": 2})
    assert apart["verdict"] == Z.READ and apart["prior"] is True
    same = dex_check.beside_prior({"verdict": Z.CONFIRMED, "agree": 3, "differ": 0})
    assert same["verdict"] == Z.CONFIRMED, "the same run to the bit as its record: confirmed"
    assert dex_check.beside_prior({"verdict": Z.UNMATCHED, "agree": 0, "differ": 0})["verdict"] == Z.READ
    assert Z.READ in Z.STANDING and Z.counts({"x": {"verdict": Z.READ}})[Z.READ] == 1


def _gz(path: Path, rows) -> None:
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")
def test_a_prior_dex_written_and_read_again_is_kept_apart_on_its_way_in_and_whole_as_a_record(tmp_path):
    part, a, b = _part()
    made = D.merge([part], science=SCIENCE, made_by={"study": "187", "build": 969})
    folder = tmp_path / "main" / "import"
    path = D.write(made, folder, "187")
    raw = D.read_part(path)
    assert set(raw["laws"]) == {a, b} and len(raw["chains"]) == 6 and raw["laws"][a].get("conditions")
    taken = D.read_in(path)
    assert taken["prior_laws"] == sorted([a, b]) and taken["chains"] == [] and not taken["laws"][a].get("conditions")
    view = study_seed.read(path)
    assert view["prior_laws"] == sorted([a, b]) and view["scoring"] == [] and view["recorded"] == []
    assert view["regions"] == [] and view["laws_only"] == [a, b], "its laws in the order of their prior scores"
    listed = imports.listing(folder, seeded=[], ours=SCIENCE)["bundles"]
    assert listed[0]["prior"] == 2 and listed[0]["scoring"] == 0


def test_a_study_bundle_made_before_the_verdicts_seeds_laws_alone():
    view = {"name": "study_187_x", "build": 969, "scoring": [{"law": "b", "score": 30}, {"law": "a", "score": 5}],
            "laws_only": ["c"], "regions": [{"holders": ["b"]}]}
    seeded = prior.bundle_seeding(view)
    assert seeded["scoring"] == [] and seeded["laws_only"] == ["b", "a", "c"] and seeded["regions"] == []
    assert seeded["prior_laws"] == ["a", "b"] and seeded["prior_scores"] == {"b": 30, "a": 5}
    later = prior.bundle_seeding(dict(view, build=996))
    assert later["scoring"] == view["scoring"] and later["prior_laws"] == []


def test_the_dex_a_folder_writes_says_what_it_kept_apart():
    part, _a, _b = _part()
    found = prior.total([prior.kept_apart(part), {"name": "study 997's folder"}])
    assert found["laws"] == 2 and found["chains"] == 6 and found["parts"] == ["dex_187_2026-12-06T21-43-59Z"]
    assert prior.total([{"name": "study 997's folder"}]) is None and prior.words(None) == []


def test_a_law_the_dex_only_ranks_and_never_ran_is_not_prior_and_the_dex_reads_as_recorded():
    part, a, b = _part()
    judged = _judged(part, {a, b})
    never, never_spec = _law(0.41)
    judged["laws"][never] = {"law": never, "spec": never_spec, "codes": ["S191-Z544-G1"], "rank": 477, "score": None,
                             "seen": [{"source": "study 191's folder", "study": "191", "score": None}],
                             "sizes": [], "verified": [], "trail": {"law": never}}
    assert prior.laws_of(judged) == set(), "a rank is the dex's order, not a reading: a law never run is no prior record"
    kept = prior.kept_apart(judged)
    assert kept["prior_laws"] == [] and never in kept["laws"]
    taken = register.mode_for(same_science=True, hosts=["0ffb4c1e3a1e"], recorded=2, here="0ffb4c1e3a1e",
                              prior=len(kept["prior_laws"]))
    assert taken["mode"] == register.AS_RECORDED, taken
    judged["laws"][never]["score"] = 3
    assert prior.laws_of(judged) == {never}, "a law with a reading and no verdicted run is still prior"
