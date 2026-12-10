from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
H12 = {"dsl_version": 1, "init": "empty",
       "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                    "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
       "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                 {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}
SCIENCE = {"contract": "gsd-science-contract-2", "sha256": "5c" * 32}
HERE, THERE = "study 183's folder", "study 182's folder"


def _law(beta: float, terms=None) -> tuple[str, dict]:
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize(dict(H12, dynamics=dict(H12["dynamics"], beta=beta), terms=terms or H12["terms"]))
    return dsl.fingerprint(spec), spec


def _chain(law: str, n: int, seed: int, source: str, *, start: str = "empty", campaign: str = "8", **more) -> dict:
    return {"law": law, "n": n, "seed": seed, "replicate": 0, "chain": start, "init": start, "moves": 1000 * n,
            "ran": True, "accepted_moves": n, "final_edges": 2 * n, "peak_edges": 2 * n, "max_degree": 6,
            "work_units": 5 * n, "termination": "certified",
            "seed_ended": "completed", "certified": True, "certified_under": "gsd-certified-3",
            "science": SCIENCE["sha256"], "source": source,
            "study": source.split()[1].rstrip("'s"), "campaign_id": campaign, "seconds": 0.01 * n, **more}


def _rung(law: str, n: int, source: str, *, campaign: str = "8", **more) -> dict:
    return {"law": law, "n": n, "source": source, "campaign_id": campaign, "science": SCIENCE["sha256"],
            "study": source.split()[1].rstrip("'s"), "seeds": 3, "d_s": 2.01, "d_s_se": 0.01, "d_V": 2.0,
            "mean_degree": 4.0, **more}


def _entry(law: str, spec: dict, code: str, **more) -> dict:
    return {"law": law, "spec": spec, "codes": [code], "seen": [], "verified": [], **more}


def _seen(code: str, score: int) -> dict:
    return {"source": "study_176_2026-11-26T10-38-46Z", "study": "176", "code": code, "score": score, "top_n": 4096,
            "science": SCIENCE["sha256"], "campaign": "11"}


def _search(centre: str, central: str, *, stage: str = "mapped") -> dict:
    return {"contract": "gsd-zone-1", "centre": centre, "of": "8", "label": "S176-C11-G7", "stage": stage,
            "kind": "moved", "members": [], "box": {"term 1 c0": {"down": 0.3, "up": 0.5, "from": 0.9, "path": ["terms", 0, "c0"]}},
            "edges": {"term 1 c0 +": {"param": "term 1 c0", "sign": 1, "lo": 0.5, "hi": 0.55, "held": True},
                      "term 1 c0 -": {"param": "term 1 c0", "sign": -1, "lo": 0.3, "hi": 0.35, "held": False,
                                      "changed": False}},
            "held_to": None, "confirm_n": 16384, "central": {"law": central, "label": "S182-Z1-G0", "of": "5"},
            "ended_utc": "2026-11-30T01:00:00Z", "region": "Z1"}


def _made():
    from graph_scale_dynamics.operations import dex as D
    keeper, keeper_spec = _law(0.188203)
    centre, centre_spec = _law(0.2, H12["terms"][:1])
    member, member_spec = _law(0.21, H12["terms"][:1])
    central, central_spec = _law(0.205, H12["terms"][:1])
    alone, alone_spec = _law(0.4)
    unread, unread_spec = _law(0.5, H12["terms"][1:])
    region = {"number": 1, "name": "Z1", "study": "182", "kind": "moved", "laws": [centre, member], "holders": [centre, member],
              "labels": ["S176-C11-G7"], "ranges": {}, "boundaries": [], "joined": [], "zones": [_search(centre, central)],
              "source": THERE}
    read_in = {"name": "dex_182_2026-12-01T10-03-37Z", "kind": D.DEX, "study": "182", "science": SCIENCE,
               "laws": {keeper: _entry(keeper, keeper_spec, "S176-C12-G1"), centre: _entry(centre, centre_spec, "S176-C11-G7"),
                        member: _entry(member, member_spec, "S176-C11-G8"), central: _entry(central, central_spec, "S182-Z1-G0"),
                        alone: _entry(alone, alone_spec, "S177-C12-G9"), unread: _entry(unread, unread_spec, "S176-C15-G7")},
               "regions": [region], "lucky": [{"law": alone, "label": "S177-C12-G9", "kind": "moved", "study": "178"}],
               "hosts": {"0ffb4c1e3a1e": {"cpu": "a host"}},
               "chains": [_chain(law, n, seed, THERE, host="0ffb4c1e3a1e") for law in (keeper, centre, member, alone)
                          for n in (64, 4096) for seed in (0, 1, 2)]
               + [_chain(central, n, seed, THERE, campaign="5", host="0ffb4c1e3a1e")
                  for n in (64, 4096, 65536, 1048576) for seed in (0, 1, 2)],
               "rungs": [_rung(law, n, THERE) for law in (keeper, centre, member, alone) for n in (64, 4096)]
               + [_rung(central, n, THERE, campaign="5") for n in (64, 4096, 65536, 1048576)],
               "sources": [{"name": "dex_182_2026-12-01T10-03-37Z", "kind": D.DEX}]}
    own = {"name": HERE, "kind": D.OWN, "study": "183", "science": SCIENCE, "folder": "f" * 32,
           "laws": {centre: _entry(centre, centre_spec, "S176-C11-G7")}, "regions": [], "lucky": [], "hosts": {},
           "chains": [_chain(centre, n, seed, HERE, campaign="10", folder="f" * 32, host="0ffb4c1e3a1e")
                      for n in (64, 4096) for seed in (0, 1, 2)]
           + [_chain(centre, 16384, 0, HERE, campaign="10", folder="f" * 32, host="0ffb4c1e3a1e")],
           "rungs": [_rung(centre, n, HERE, campaign="10", folder="f" * 32) for n in (64, 4096, 16384)],
           "sources": [{"name": HERE, "kind": D.OWN}]}
    dex = D.merge([read_in, own], science=SCIENCE,
                  made_by={"study": "183", "build": 918, "folder": HERE, "folder_id": "f" * 32})
    state = {"dex_groups": {"scheme": {"name": "916"}, "found": {"zone_class": {"2": "K1"}},
                            "zones": [{"number": 1, "class": 1, "name": "keeps bcc", "role": "keeps", "laws": [keeper],
                                       "parked": "a lattice kept: no zone drawn, no search, no central law, no push",
                                       "terms": ["degree_cube_sum", "square_edge_overlap"], "dynamics": "finite temperature"},
                                      {"number": 2, "class": 2, "name": "keeps bcc; the rest another dimension",
                                       "role": "changes", "parked": None, "laws": [centre, member],
                                       "terms": ["degree_cube_sum"], "dynamics": "finite temperature"}]}}
    return D, dex, state, {"keeper": keeper, "centre": centre, "member": member, "central": central, "alone": alone,
                           "unread": unread}


def test_a_register_is_zones_and_nothing_beside_them_every_law_read_inside_one():
    from graph_scale_dynamics.operations import register as R
    D, dex, state, law = _made()
    dex["register"] = R.of(dex, state, dex.get("zones_read_in"))
    document = D.document(dex)
    assert document["contract"] == "gsd-dex-2" and not {"laws", "regions", "lucky", "top", "chains", "rungs"} & set(document)
    zones = document["zones"]
    assert sorted(inside for zone in zones for inside in zone["laws"]) == sorted(law.values()), (
        "every law is in exactly one zone: a law is a reading inside a zone, no entry of its own")
    by_status = {zone["status"]: zone for zone in zones}
    assert sorted(zone["status"] for zone in zones) == ["mapped", "one reading", "one reading", "parked"]
    mapped = by_status["mapped"]
    assert set(mapped["laws"]) == {law["centre"], law["member"], law["central"]}, (
        "the zone's central law is one of its readings, not a zone of its own")
    assert {inside: entry["role"] for inside, entry in mapped["laws"].items()} == {
        law["centre"]: "centre", law["member"]: "member", law["central"]: "central"}
    assert mapped["class"] == {"name": "keeps bcc; the rest another dimension", "role": "changes", "parked": None,
                               "scheme": "916"} and mapped["found"] == {"class": "K1"}
    assert mapped["terms"] == ["degree_cube_sum"] and mapped["centre"] == law["centre"]
    assert mapped["central"]["law"] == law["central"] and mapped["mapped_in"] == "182" and mapped["origin"] == R.GROUPED
    assert mapped["edges"]["4096"]["found"] == 2 and mapped["edges"]["16384"] == {
        "read": 2, "held": 1, "edges": [{"param": "term 1 c0", "sign": 1, "held": True},
                                        {"param": "term 1 c0", "sign": -1, "held": False, "changed": False}]}, (
        "its edges at each size: where they were found, and how many held where they were read again")
    assert mapped["region"]["name"] == "Z1" and mapped["region"]["zones"][0]["centre"] == law["centre"]
    assert by_status["parked"]["class"]["parked"] and set(by_status["parked"]["laws"]) == {law["keeper"]}
    lone = {next(iter(zone["laws"])): zone for zone in zones if zone["status"] == "one reading"}
    assert set(lone) == {law["alone"], law["unread"]} and lone[law["alone"]]["lucky"][0]["label"] == "S177-C12-G9", (
        "a lucky hit or a law alone is a zone of one reading, not yet mapped")
    assert lone[law["unread"]]["sizes"] == {} and lone[law["unread"]]["deepest"] is None
    assert document["counts"]["zones"] == 4 and document["counts"]["laws"] == 6
    assert (document["counts"]["mapped"], document["counts"]["parked"], document["counts"]["one_reading"],
            document["counts"]["not_mapped"]) == (1, 1, 2, 0)


def test_every_reading_says_its_size_its_seeds_its_host_and_whether_it_was_run_here_or_imported_and_from_where():
    from graph_scale_dynamics.operations import register as R
    D, dex, state, law = _made()
    dex["register"] = found = R.of(dex, state, dex.get("zones_read_in"))
    rows = found["readings"]
    assert all({"zone", "law", "n", "source", "here", "seed_list", "starts", "chains", "hosts"} <= set(row) for row in rows)
    ours = [row for row in rows if row["here"]]
    assert sorted((row["law"], row["n"], row["campaign_id"]) for row in ours) == sorted(
        (law["centre"], n, "10") for n in (64, 4096, 16384)), "what this folder ran is marked run here"
    assert all(row["via"] is None and row["source"] == HERE and row["folder"] == "f" * 32 for row in ours)
    at_16384 = next(row for row in ours if row["n"] == 16384)
    assert at_16384["seed_list"] == [0] and at_16384["chains"] == 1 and at_16384["hosts"] == ["0ffb4c1e3a1e"]
    again = next(row for row in ours if row["n"] == 4096)
    assert again["seed_list"] == [0, 1, 2] and again["chains"] == 3, (
        "a chain run here to the same bits as one recorded is one row of chains, and still a reading run here")
    brought = [row for row in rows if not row["here"]]
    assert brought and all(row["via"] == "dex_182_2026-12-01T10-03-37Z" and row["source"] == THERE for row in brought), (
        "an imported reading says the folder that ran it and the file it came in by")
    deep = [row for row in brought if row["n"] == 1048576]
    assert len(deep) == 1 and deep[0]["law"] == law["central"] and deep[0]["seed_list"] == [0, 1, 2], (
        "a reading at N=1,048,576 the register read in is kept")
    mapped = next(zone for zone in found["zones"] if zone["status"] == "mapped")
    assert mapped["sizes"]["4096"] == {"readings": 4, "here": 1, "imported": 3, "seeds": 3, "laws": 3, "from": [THERE]}
    assert mapped["sizes"]["16384"]["here"] == 1 and mapped["sizes"]["1048576"]["imported"] == 1
    assert mapped["deepest"] == 1048576 and mapped["readings"] == {"all": 11, "here": 3, "imported": 8}
    assert found["counts"]["here"] == 3 and found["counts"]["imported"] == len(rows) - 3
    kept = [row for row in dex["chains"] if row["law"] == law["centre"] and row["n"] == 4096]
    assert len(kept) == 3 and all(row["source"] == THERE and row["again"] == [
        {"source": HERE, "campaign_id": "10", "host": "0ffb4c1e3a1e", "folder": "f" * 32}] for row in kept)


def test_two_folders_of_one_study_are_told_apart_by_the_folder_not_by_its_name():
    from graph_scale_dynamics.operations import register as R
    row = {"source": HERE, "folder": "a" * 32}
    assert R.ran_here(row, HERE, "a" * 32) and not R.ran_here(row, HERE, "b" * 32)
    assert not R.ran_here(dict(row, via="dex_183_2026-12-01T13-45-36Z"), HERE, "b" * 32)
    assert R.ran_here({"source": HERE}, HERE, "b" * 32) and not R.ran_here({"source": HERE, "via": "a dex"}, HERE, None)
    assert not R.ran_here({"source": THERE}, HERE, None) and not R.ran_here(row, None, None)
    check = {"by": HERE, "folder": "a" * 32, "agree": 96, "differ": 0}
    assert R.here_by(check, HERE, "a" * 32) and not R.here_by(check, HERE, "b" * 32) and R.here_by({"by": HERE}, HERE, "b" * 32)


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")
def test_written_and_read_back_the_register_gives_every_law_region_hit_chain_and_reading_again(tmp_path):
    from graph_scale_dynamics.operations import register as R
    D, dex, state, law = _made()
    dex["register"] = R.of(dex, state, dex.get("zones_read_in"))
    path = D.write(dex, tmp_path, "183")
    names = set(D.files(path))
    assert names == {D.NAME, D.CHAINS, D.READINGS, D.STARTS}, (
        "its readings by size are a table of their own, each start's beside them (contract 4); there is no rungs table")
    part = D.read_part(path)
    assert part["contract"] == "gsd-dex-2" and set(part["laws"]) == set(law.values())
    for entry in dex["laws"]:
        back = part["laws"][entry["law"]]
        assert back["spec"] == entry["spec"] and back["codes"] == entry["codes"] and "role" not in back
    assert [region["name"] for region in part["regions"]] == ["Z1"] and part["regions"][0]["zones"][0]["central"]["law"] == law["central"]
    assert [hit["law"] for hit in part["lucky"]] == [law["alone"]]
    assert len(part["chains"]) == len(dex["chains"]) and all(row["zone"] for row in part["chains"])
    assert sorted((row["law"], row["n"], row["source"], row["campaign_id"]) for row in part["rungs"]) == sorted(
        (row["law"], row["n"], row["source"], row["campaign_id"]) for row in dex["rungs"])
    assert not any("seed_list" in row or "here" in row for row in part["rungs"]), "a rung read back is a rung again"
    assert [zone["status"] for zone in part["zones"]] == [zone["status"] for zone in D.document(dex)["zones"]]
    seeded = D.seeding(part)
    assert seeded["contract"] == "gsd-dex-2" and seeded["hosts"] == ["0ffb4c1e3a1e"] and seeded["recorded"] == []
    onward = D.merge([part], science=SCIENCE, made_by={"study": "184", "build": 918, "folder": "study 184's folder"})
    onward["register"] = R.of(onward, None, onward.get("zones_read_in"))
    carried = D.document(onward)["zones"]
    assert [(zone["status"], zone["origin"], sorted(zone["laws"])) for zone in carried] == [
        (zone["status"], R.CARRIED_ZONE, sorted(zone["laws"])) for zone in D.document(dex)["zones"]], (
        "a folder that has grouped nothing itself carries the zones as the register read in drew them")
    assert all(not row["here"] and row["via"] == D.name_of(path) for row in onward["register"]["readings"])
    assert D.document(onward)["counts"]["here"] == 0


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")
def test_an_older_dex_its_laws_first_is_read_as_before(tmp_path):
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import register as R
    first, first_spec = _law(0.188203)
    second, second_spec = _law(0.3)
    folder = tmp_path / "dex_178_2026-11-28T15-41-02Z"
    folder.mkdir()
    region = {"number": 1, "name": "Z1", "study": "178", "laws": [first], "holders": [first], "zones": []}
    (folder / D.NAME).write_text(json.dumps({
        "contract": "gsd-dex-1", "made_utc": "2026-11-28T15:41:02Z", "made_by": {"study": "178", "build": 907},
        "science": SCIENCE, "regions": [region], "lucky": [{"law": second, "label": "S178-C15-G1"}], "verify_to": 16384,
        "laws": [dict(_entry(first, first_spec, "S176-C12-G1"), score=27, rank=1, seen=[_seen("S176-C12-G1", 27)]),
                 dict(_entry(second, second_spec, "S176-C11-G7"), score=1, rank=2, seen=[_seen("S176-C11-G7", 1)])],
        "top": [first, second]}))
    for name, rows in ((D.CHAINS, [_chain(first, 64, 0, "study 178's folder")]),
                       (D.RUNGS, [_rung(first, 64, "study 178's folder")])):
        with gzip.open(folder / name, "wt", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row) + "\n")
    part = D.read_part(folder)
    assert part["contract"] == "gsd-dex-1" and list(part["laws"]) == [first, second] and part["zones"] == []
    assert part["regions"] == [region] and part["lucky"][0]["label"] == "S178-C15-G1" and part["verify_to"] == 16384
    assert len(part["chains"]) == 1 and len(part["rungs"]) == 1 and part["rungs"][0]["d_s"] == 2.01
    seeded = D.seeding(part)
    assert seeded["recorded"] == [] and seeded["hosts"] == [] and [e["law"] for e in seeded["scoring"]] == [first, second]
    found = R.mode_for(same_science=True, hosts=seeded["hosts"], recorded=len(seeded["recorded"]), here="aaaaaaaaaaaa")
    assert found["mode"] == R.EVERY_LAW and "an older dex" in found["why"], "it holds no reading to carry: every law runs"
    with pytest.raises(ValueError, match="not a dex of contract gsd-dex-1 or gsd-dex-2"):
        (folder / D.NAME).write_text(json.dumps({"contract": "gsd-dex-0", "laws": []}))
        D.read_part(folder)


def test_how_a_register_is_taken_depends_on_its_science_its_host_and_what_it_recorded():
    from graph_scale_dynamics.operations import register as R
    here = "0ffb4c1e3a1e"
    assert R.mode_for(same_science=True, hosts=[here], recorded=288, here=here)["mode"] == R.AS_RECORDED
    other = R.mode_for(same_science=True, hosts=["ffffffffffff"], recorded=288, here=here)
    assert other["mode"] == R.ONE_A_ZONE and "ffffffffffff" in other["why"] and here in other["why"]
    assert R.mode_for(same_science=True, hosts=[here, "ffffffffffff"], recorded=288, here=here)["mode"] == R.ONE_A_ZONE, (
        "a register that names another host beside this one is not taken on trust")
    assert R.mode_for(same_science=True, hosts=[], recorded=288, here=here)["mode"] == R.ONE_A_ZONE
    assert R.mode_for(same_science=False, hosts=[here], recorded=288, here=here)["mode"] == R.EVERY_LAW
    assert R.mode_for(same_science=True, hosts=[here], recorded=0, here=here)["mode"] == R.EVERY_LAW
    asked = R.mode_for(same_science=True, hosts=[here], recorded=288, here=here, asked=R.EVERY_LAW)
    assert asked["mode"] == R.EVERY_LAW and "the study's plan asks for it" in asked["why"]
    assert R.mode_for(same_science=True, hosts=[here], recorded=288, here=here, asked=R.ONE_A_ZONE)["mode"] == R.ONE_A_ZONE
    assert R.mode_for(same_science=False, hosts=[here], recorded=288, here=here, asked=R.AS_RECORDED)["mode"] == R.EVERY_LAW, (
        "a plan cannot ask another science's readings to be carried")
    assert R.host_here() == R.host_here() and len(R.host_here()) == 12
    assert R.has_reading({"conditions": {"starts": {"empty": {}}, "numbers": {"empty": {}}}, "fingerprint": {}})
    assert not R.has_reading({"conditions": {"starts": {"empty": {}}}, "fingerprint": {}}) and not R.has_reading(None)


def _print(**starts) -> dict:
    def probe(value):
        return {"trend": "steady", "at": value, "points": 3, "values": [value] * 3, "since": 256}
    return {"contract": "gsd-fingerprint-2", "n": 4096,
            "starts": {name: {"state": state, "probes": {"d_s": probe(d_s), "d_V": probe(d_V), "d_B": probe(None),
                                                         "d_w": probe(None)}}
                       for name, (state, d_s, d_V) in starts.items()}}


def test_a_reading_here_matches_the_record_within_the_probes_tolerances_or_is_one_more_reading_of_the_range():
    from graph_scale_dynamics.observability import fingerprint as F
    from graph_scale_dynamics.operations import register as R
    recorded = _print(bcc=("moved", 3.0, 3.2), empty=("empty", None, None))
    assert R.reads_as(recorded, recorded) == []
    inside = _print(bcc=("moved", 3.0 * (1 + 0.9 * F.tolerance("d_s")), 3.2), empty=("empty", None, None))
    assert R.reads_as(recorded, inside) == [] and F.differs(recorded, inside), (
        "not the same to the last digit, and the same as far as the instrument can tell")
    outside = _print(bcc=("moved", 3.0 * (1 + 1.5 * F.tolerance("d_s")), 3.2), empty=("empty", None, None))
    apart = R.reads_as(recorded, outside)
    assert [(found["start"], found["what"]) for found in apart] == [("bcc", "d_s")] and apart[0]["tolerance"] == F.tolerance("d_s")
    lost = R.reads_as(recorded, _print(bcc=("unmoved", None, 3.2), empty=("empty", None, None)))
    assert [(found["start"], found["what"]) for found in lost] == [("bcc", "state"), ("bcc", "d_s")]
    assert R.verdict_of({"agree": 96, "differ": 0}, apart) == R.TO_THE_BIT, "the same chain to the bit is the stronger form"
    assert R.verdict_of({"agree": 90, "differ": 6}, []) == R.WITHIN_TOLERANCE and R.verdict_of(None, apart) == R.OTHERWISE
    assert R.verdict_of(None, None) is None
    state: dict = {}
    assert R.note(state, "a" * 64, check=None, recorded=recorded, ours=outside, campaign="10", n=4096)["here"] is False
    assert R.note(state, "b" * 64, check={"agree": 96, "differ": 0}, recorded=recorded, ours=inside, campaign="8", n=4096)["here"]
    shown = R.reading(dict(state, register=dict(state["register"], mode=R.AS_RECORDED, why="because")))
    assert shown["verified"] == {R.TO_THE_BIT: 1, R.WITHIN_TOLERANCE: 0, R.OTHERWISE: 1, R.INSUFFICIENT: 0}
    assert shown["otherwise"][0]["law"] == "a" * 64 and shown["otherwise"][0]["where"][0]["what"] == "d_s", (
        "a reading that does not match is listed with where it differs: never an error, nothing recorded is rewritten")
    assert R.reading({}) is None


def test_the_copies_kept_are_the_newest_of_each_hour_day_and_the_month_before():
    from graph_scale_dynamics.operations import dex as D
    stamps = [(2026, 12, 20, hour, minute, 0) for hour in range(24) for minute in (5, 35)]
    stamps += [(2026, 12, day, 12, 0, 0) for day in range(1, 20)] + [(2026, 11, day, 12, 0, 0) for day in range(1, 31)]
    kept = D.kept_of(stamps)
    assert len(kept) == 24 + 6 + 1 and (2026, 11, 30, 12, 0, 0) in kept and (2026, 12, 13, 12, 0, 0) not in kept
    assert D.kept_of([]) == set() and D.kept_of([(2026, 12, 1, 13, 45, 36)]) == {(2026, 12, 1, 13, 45, 36)}
    assert D.stamp_of(Path("dex_183_2026-12-01T13-45-36Z.tar.zst")) == (2026, 12, 1, 13, 45, 36)
    assert D.stamp_of(Path("dex_183.tar.zst")) is None


def test_a_reading_is_of_one_seed_when_no_number_of_any_start_carries_a_standard_error():
    from graph_scale_dynamics.operations import register
    whole = {"fingerprint": {"starts": {}}, "conditions": {"starts": {"empty": {"state": "a line"}}, "numbers": {
        "empty": {"d_s": [1.0, 0.004], "d_w": [1.96, None]}, "bcc": {"d_s": [2.9, 0.01]}}}}
    thin = {"fingerprint": {"starts": {}}, "conditions": {"starts": {"empty": {"state": "a line"}}, "numbers": {
        "empty": {"d_s": [1.0, None], "d_w": [1.96, None]}, "bcc": {"d_s": [2.9, None]}}}}
    assert register.has_reading(whole) and not register.one_seed(whole), "a probe that read on one seed is not a partial reading"
    assert register.has_reading(thin) and register.one_seed(thin)
    assert not register.one_seed({"conditions": thin["conditions"]}) and not register.one_seed(None)


def test_the_top_page_s_register_is_every_zone_by_its_deepest_reading_in_the_record_and_here_with_its_coordinates():
    from graph_scale_dynamics.operations import register as R
    D, dex, state, law = _made()
    state["register"] = {"contract": R.CONTRACT, "mode": R.AS_RECORDED, "verifying": {}, "verified": {
        law["centre"]: {"how": R.WITHIN_TOLERANCE, "here": True, "where": []},
        law["keeper"]: {"how": R.OTHERWISE, "here": False, "where": [
            {"start": "bcc", "what": "d_s", "recorded": 2.91, "read": 2.48, "tolerance": 0.05}]}}}
    dex["register"] = R.of(dex, state, dex.get("zones_read_in"))
    found = R.top(D.document(dex), state, "8")
    assert found["contract"] == R.TOP_CONTRACT and found["home"] == "8" and found["of"] == len(found["zones"]) == 4
    assert found["science"]["sha256"] == SCIENCE["sha256"] and found["counts"]["zones"] == 4
    first = found["zones"][0]
    assert (first["law"], first["central"], first["label"]) == (law["central"], True, "S182-Z1-G0"), (
        "the zone read deepest stands first, shown by its central law")
    assert (first["deepest"], first["recorded_to"], first["here_to"]) == (1048576, 1048576, 16384), (
        "a zone read to 1,048,576 in the record and to 16,384 here")
    assert (first["recorded_by"], first["here_by"]) == (law["central"], law["centre"]), (
        "each of those sizes names the law that reached it, so the Top page opens its reading")
    assert first["verified"] == {"here": True, "how": R.WITHIN_TOLERANCE} and first["otherwise"] == []
    assert [term["op"] for term in first["terms"]] == ["degree_cube_sum"] and first["terms"][0]["coeff"]["c0"] is not None, (
        "its coordinates: the terms of the law shown, each with its coupling")
    assert first["status"] == R.MAPPED and first["edges"] is not None and first["box"] is not None
    kept = next(zone for zone in found["zones"] if zone["law"] == law["keeper"])
    assert kept["verified"] == {"here": False, "how": None} and kept["here_to"] is None and kept["recorded_to"] == 4096
    assert kept["otherwise"] == [{"law": law["keeper"], "code": "S176-C12-G1", "where": [
        {"start": "bcc", "what": "d_s", "recorded": 2.91, "read": 2.48, "tolerance": 0.05}]}], (
        "a zone a run here read otherwise says which law and where, the record left as it was")
    depths = [int(zone["deepest"] or 0) for zone in found["zones"]]
    assert depths == sorted(depths, reverse=True) and depths[-1] == 0, "a zone no law of which was read stands last"
    assert len(R.top(D.document(dex), state, "8", limit=2)["zones"]) == 2 and R.top(D.document(dex), state, "8", limit=2)["of"] == 4

    class Flags:
        def __init__(self):
            self.kept = {}

        def set_flag(self, key, value):
            self.kept[key] = value

        def get_flag(self, key, default=""):
            return self.kept.get(key, default)

    repo = Flags()
    assert R.top_of(repo) is None, "a folder that has written no dex has no register to show"
    R.note_top(repo, D.document(dex), state, "8")
    assert R.top_of(repo)["zones"][0]["law"] == law["central"] and R.top_of(repo)["home"] == "8"
    repo.set_flag(R.TOP_FLAG, "{not json")
    assert R.top_of(repo) is None


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")
def test_a_law_s_readings_in_the_dex_are_read_by_source_beside_this_folder_s_own(tmp_path):
    import json as J

    from graph_scale_dynamics.operations import dex_law
    from graph_scale_dynamics.operations import register as R
    D, dex, state, law = _made()
    dex["register"] = R.of(dex, state, dex.get("zones_read_in"))
    path = D.write(dex, tmp_path, "183")
    made = dex_law.held(path)
    assert dex_law.held(path) is made, "a dex is read once while it stands unchanged"
    central = dex_law.of_law(made, law["central"])
    assert (central["readings"], central["imported"], central["here"], central["to_n"]) == (4, 4, 0, 1048576)
    assert central["central"] and central["zone"] == 2 and central["codes"] == ["S182-Z1-G0"] and central["spec"]
    [there] = central["sources"]
    assert (there["source"], there["campaign_id"], there["here"]) == (THERE, "5", False)
    assert [row["n"] for row in there["rows"]] == [64, 4096, 65536, 1048576] and there["rows"][-1]["d_s"] == 2.01
    assert there["rows"][-1]["seeds"] == 3 and there["rows"][-1]["d_s_se"] == 0.01
    centre = dex_law.of_law(made, law["centre"][:12])
    assert centre["law"] == law["centre"], "a law is found by the first characters of its id"
    assert [(g["here"], g["source"], [r["n"] for r in g["rows"]]) for g in centre["sources"]] == [
        (True, HERE, [64, 4096, 16384]), (False, THERE, [64, 4096])], "this folder's own first, then each source"
    assert (centre["imported"], centre["here"]) == (2, 3)
    nothing = dex_law.of_law(made, "ff" * 32)
    assert nothing["readings"] == 0 and nothing["sources"] == []

    class Repo:
        flags = {}

        def get_flag(self, key, default=""):
            return self.flags.get(key, default)

    repo = Repo()
    assert dex_law.reading(repo, law["central"])["dex"] is None, "a folder that has written no dex says so"
    repo.flags[D.FLAG] = J.dumps({"path": str(path)})
    assert dex_law.reading(repo, law["central"])["imported"] == 4
