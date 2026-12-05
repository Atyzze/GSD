from __future__ import annotations

import json

from graph_scale_dynamics.observability import rung_starts, two_chains
from graph_scale_dynamics.operations import register
from graph_scale_dynamics.reporting import study_tables


def _cell(mean: float, se: float) -> dict:
    return {"mean": mean, "se": se, "seed_sd": 0.1, "seeds": 3, "of": 3, "values": [mean] * 3}


def _side(degree: float, d_s: float | None) -> dict:
    cell = _cell
    out = {key: {"mean": None, "se": None, "seeds": 0, "of": 3, "values": []} for key in two_chains.QUANTITIES}
    out.update(mean_degree=cell(degree, 0.01), giant_fraction=cell(1.0, 0.0), reach=cell(5.0, 0.1),
               kappa=cell(-0.5, 0.02))
    if d_s is not None:
        out["d_s"] = dict(cell(d_s, 0.03), read=True)
    out.update(ended_at_cap={"seeds": 0}, moved={"mean": 0.1}, counted={"seeds": 3, "of": 3})
    return out


RUNG = {"n": 4096, "seeds": 3, "empty": _side(0.0, None), "given": _side(6.98, None),
        "more_given": {"tesseract": _side(7.07, 4.45), "bcc": _side(7.07, 3.0)}, "ends": {"held": 3}}


def test_a_rung_keeps_each_start_s_numbers_as_its_rung_readings_read_them():
    block = rung_starts.block(RUNG)
    assert block["starts_contract"] == rung_starts.CONTRACT
    assert sorted(block) == ["empty", "given", "more_given", "starts_contract"], "no count beside them"
    assert list(block["more_given"]) == ["bcc", "tesseract"]
    assert block["more_given"]["tesseract"]["d_s"] == {"mean": 4.45, "se": 0.03, "seeds": 3}
    assert "d_s" not in block["given"], "a probe no seed read is not kept"
    assert block["empty"]["mean_degree"] == {"mean": 0.0, "se": 0.01, "seeds": 3}


def test_each_start_s_numbers_ride_with_the_rung_row_the_dex_and_the_bundle_keep():
    summary = {"seeds": 3, "d_s": {"mean": None}, "mean_degree": {"mean": 0.0, "se": 0.0},
               **rung_starts.block(RUNG)}
    per_start = rung_starts.per_start_of(summary)
    assert sorted(per_start) == ["bcc", "empty", "given", "tesseract"]
    assert per_start["tesseract"]["d_s"] == [4.45, 0.03] and per_start["given"]["mean_degree"] == [6.98, 0.01]
    assert sorted(per_start["bcc"]) == ["d_s", "giant_fraction", "mean_degree", "reach"], "only what the law page draws"
    row = study_tables.rung_row("8", "a" * 64, 4096, "analysis-5.3.0", json.loads(json.dumps(summary)))
    assert row["per_start"] == per_start and row["mean_degree"] == 0.0
    assert "per_start" not in study_tables.rung_row("8", "a" * 64, 4096, "analysis-5.3.0", {"seeds": 3}), \
        "a summary written before 956 has none until it is filled"
    assert rung_starts.per_start_of({"empty": {"d_s": {"mean": 2.0}}}) is None, "only the block it was written as"


def _reading(**fields) -> dict:
    base = {"law": "a" * 64, "n": 4096, "seeds": 3, "seed_list": [0, 1, 2], "chains": 24, "starts": ["empty", "given"],
            "analysis_version": "analysis-5.3.0", "mean_degree": 0.0, "d_s": None, "connected_fraction": 0.00024,
            "probe_refusals": {"d_s": {"COMPONENT_BELOW_MEASURABLE_SIZE": 3}}, "zone": 4, "hosts": []}
    return {**base, **fields}


def test_an_imported_reading_takes_this_folder_s_numbers_only_where_it_is_the_same_reading():
    numbers = {"given": {"mean_degree": [6.98, 0.01]}}
    here = _reading(source="study 186's folder", campaign_id="8", here=True, per_start=numbers)
    same = _reading(source="study 183's folder", campaign_id="5", here=False, chains=48, via="dex_185")
    other_seeds = _reading(source="study 181's folder", campaign_id="6", here=False, seed_list=[3, 4, 5])
    unknown = _reading(source="study 178's folder", campaign_id="15", here=False, seed_list=[], chains=0, starts=[])
    apart = _reading(source="study 184's folder", campaign_id="11", here=False, connected_fraction=0.00031)
    other_size = _reading(source="study 183's folder", campaign_id="5", here=False, n=16384)
    rows = [here, same, other_seeds, unknown, apart, other_size]
    assert register.shared(rows) == 1
    assert same["per_start"] == numbers, "the same seeds read the same: this folder's numbers are its numbers"
    assert all("per_start" not in row for row in (other_seeds, unknown, apart, other_size)), \
        "other seeds, seeds not recorded, other numbers or another size take nothing"
    carried = _reading(source="study 185's folder", campaign_id="3", here=False,
                       per_start={"given": {"mean_degree": [6.5, 0.02]}})
    assert register.shared([here, carried]) == 0 and carried["per_start"]["given"]["mean_degree"] == [6.5, 0.02], \
        "numbers a reading already carries are kept"


class _Rows:
    def __init__(self, count: int):
        self.count = count

    def execute(self, _sql, _args=()):
        return self

    def fetchone(self):
        return {"c": self.count, "newest": "2026-12-04T00:00:00Z"}


class _Analyzed:
    def __init__(self, rows: list[dict]):
        self.rows, self.conn, self.written = rows, _Rows(len(rows)), None

    def measurements(self, _law, _version, _campaign):
        return [dict(row) for row in self.rows]

    def complete_candidate_evidence_rebuild(self, **written):
        self.written = written
        return "done"


def test_the_analyzer_writes_each_start_s_numbers_into_every_rung_summary_it_rebuilds():
    from pathlib import Path

    from graph_scale_dynamics.scaleflow.flow import rung_summary
    from graph_scale_dynamics.services.analyzer import main as analyzer
    root = Path(__file__).resolve().parents[2]
    documents = json.loads((root / "tests/fixtures/metrics_documents.json").read_text())["documents"]
    rows = [{"n": n, "seed": 0, "metrics": doc} for n, doc in zip((256, 1024, 64), documents, strict=True)]
    repo = _Analyzed(rows)
    assert analyzer._rebuild_candidate(repo, "8", "a" * 64, "owner", "token", None)
    summaries = repo.written["summaries"]
    assert sorted(summaries) == [64, 256, 1024]
    chains = {rung["n"]: rung for rung in two_chains.chains_per_rung(rows).get("rungs")}
    for n, doc in zip((256, 1024, 64), documents, strict=True):
        summary = summaries[n]
        assert summary["starts_contract"] == rung_starts.CONTRACT
        assert sorted(summary["more_given"]) == ["cubic", "square", "tesseract"]
        assert summary["empty"]["mean_degree"]["mean"] == chains[n]["empty"]["mean_degree"]["mean"]
        assert summary["more_given"]["square"]["mean_degree"]["mean"] == \
            chains[n]["more_given"]["square"]["mean_degree"]["mean"], "computed as the class computes it"
        plain = rung_summary([doc])
        assert {key: summary[key] for key in plain} == json.loads(json.dumps(plain)), "what it held is unchanged"


def test_the_dex_s_readings_carry_each_start_and_an_imported_one_run_the_same_here_takes_them():
    law, own = "c" * 64, "study 186's folder"
    numbers = {"square": {"d_s": [2.0, 0.02], "mean_degree": [4.0, 0.0]}}
    values = {"analysis_version": "analysis-5.3.0", "seeds": 3, "mean_degree": 0.0, "d_s": None, "d_s_se": None}
    chains = [{"law": law, "n": 4096, "seed": seed, "chain": chain, "source": "study 183's folder", "campaign_id": "5",
               "study": "183", "science": "f5", "via": "dex_185", "ran": True,
               "again": [{"source": own, "campaign_id": "8", "folder": "f186"}]}
              for seed in (0, 1, 2) for chain in ("empty", "square")]
    chains += [{"law": law, "n": 16384, "seed": 0, "chain": chain, "source": "study 183's folder", "campaign_id": "5",
                "study": "183", "science": "f5", "via": "dex_185", "ran": True} for chain in ("empty", "square")]
    dex = {"chains": chains, "rungs": [
        dict(values, law=law, n=4096, source=own, campaign_id="8", folder="f186", study="186", science="f5",
             per_start=numbers),
        dict(values, law=law, n=4096, source="study 183's folder", campaign_id="5", study="183", science="f5",
             via="dex_185"),
        dict(values, law=law, n=16384, source="study 183's folder", campaign_id="5", study="183", science="f5",
             via="dex_185")]}
    found = {(row["source"], row["n"]): row for row in register.reading_rows(dex, {law: 3}, own, "f186")}
    here, theirs, deeper = found[(own, 4096)], found[("study 183's folder", 4096)], found[("study 183's folder", 16384)]
    assert here["here"] and here["seed_list"] == [0, 1, 2] and here["per_start"] == numbers
    assert not theirs["here"] and theirs["seed_list"] == [0, 1, 2] and theirs["per_start"] == numbers, \
        "the record's reading this folder ran again to the bit carries this folder's numbers of each start"
    assert "per_start" not in deeper, "a size this folder has not run keeps the chain from empty alone"


def test_the_new_starts_run_beside_the_read_in_s_first_start_and_refuse_a_start_it_runs_already():
    import pytest

    from graph_scale_dynamics.operations import beside
    read_in = {"name": "study 186: the dex read in", "sampling_contract": {
        "given_starts": [{"name": "random", "family": "random_at_drawn_degree"},
                         {"name": "square", "family": "periodic_square_lattice"}], "lattice_chains_meet": False},
        "study_design": {"study": "186", "kind": "seed", "dex": True, "verify_to": 4096, "first_seed": 0}}
    spec = beside.spec_for(read_in, study="186", read_in="8")
    assert [s["name"] for s in spec["sampling_contract"]["given_starts"]] == ["random", "ladder", "ring"]
    assert spec["sampling_contract"]["lattice_chains_meet"] is False and spec["sampling_contract"]["seed_policy"] == "islands"
    assert spec["study_design"] == {"verify_to": 4096, "first_seed": 0, "kind": "beside",
                                    "beside": {"contract": beside.CONTRACT, "study": "186", "of": "8",
                                               "starts": ["ladder", "ring"]}}
    assert spec["name"] == "study 186: the ladder and the ring beside its read-in's laws, each to N=4,096, steering nothing"
    assert read_in["sampling_contract"]["given_starts"][1]["name"] == "square", "the read-in's spec is left as it was"
    with pytest.raises(ValueError, match="runs \\['square'\\] already"):
        beside.spec_for(read_in, study="186", read_in="8", starts=("square",))
