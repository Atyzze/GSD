from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest

from tests.integration import test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres as T
from tests.integration import test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres as R

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]

ROOT = Path(__file__).resolve().parents[2]


def _dex_with_a_law_never_run(work: Path, folder: Path, ran, never, classed: dict, host: str) -> Path:
    from graph_scale_dynamics.operations import dex as D
    bundle = work / "study_191_2026-12-09T18-56-03Z"
    (bundle / "tables").mkdir(parents=True)
    (bundle / "study.json").write_text(json.dumps({"study_id": "191", "built_utc": "2026-12-09T18:56:03Z",
                                                   "build_number": 1027, "science": T._science()}))
    with gzip.open(bundle / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for i, (code, law, spec, score) in enumerate(ran):
            handle.write(json.dumps({"campaign_id": "8", "candidate_id": law, "code": code, "spec": spec,
                                     "law_score": {"score": score}, "graph": i + 1}) + "\n")
    (bundle / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": []}))
    part = D.read_part(bundle)
    part["chains"] = [{"law": law, "n": 64, "seed": 0, "replicate": 0, "chain": 0, "init": "empty", "moves": 64000,
                       "ran": True, "accepted_moves": 9, "final_edges": 9, "peak_edges": 9, "max_degree": 3,
                       "work_units": 9, "termination": "certified", "seed_ended": "completed", "certified": True,
                       "certified_under": "gsd-certified-3", "science": T._science()["sha256"],
                       "source": part["name"], "study": "191", "host": host} for _c, law, _s, _score in ran]
    for _code, law, _spec, _score in ran:
        part["laws"][law]["fingerprint"] = T._print()
        part["laws"][law]["conditions"] = R._recorded(classed[law])
    code, law, spec, _score = never
    part["laws"][law] = {"law": law, "spec": spec, "codes": [code], "verified": [],
                         "seen": [{"source": part["name"], "study": "191", "code": code, "score": None}]}
    part["hosts"] = {host: {"contract": "gsd-host-1", "cpu": "a test host"}}
    made = D.merge([part], science=T._science(), made_by={"study": "191", "build": 1027, "folder": "study 191's folder"})
    entry = next(entry for entry in made["laws"] if entry["law"] == never[1])
    assert entry.get("rank") is not None and not entry.get("conditions"), "ranked as dex 191 ranks a law it never ran"
    return D.write(made, folder, "191")


def test_192_draws_blind_from_an_empty_folder_and_reads_a_dex_with_a_law_it_never_ran_as_recorded(
        isolated_postgres_schema, tmp_path):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import focus, register, study_seed
    from graph_scale_dynamics.operations import study_design as SD
    init_db(isolated_postgres_schema.dsn)
    design = SD.design_for(ROOT, "192")
    k1, k1_spec = T._law(T.KEEPS, 0.188203)
    c1, c1_spec = T._law(T.CHANGES, 0.2)
    n1, n1_spec = T._law(T.CHANGES, 0.41)
    ran = [("S191-Z13-G0", k1, k1_spec, 27), ("S191-Z13-G1", c1, c1_spec, 3)]
    classed = {k1: T._conditions(empty="empty", bcc="kept", tesseract="dark"),
               c1: T._conditions(empty="empty", bcc="kept", tesseract="another")}
    folder = tmp_path / "import"
    folder.mkdir()
    with Repo(isolated_postgres_schema.dsn) as repo:
        SD.start(repo, design, json.loads(json.dumps(T.SURVEY)), tree=ROOT, log=lambda *_a: None)
        kinds = sorted((c["spec"]["study_design"]["kind"], c["spec"]["study_design"]["group"])
                       for c in repo.all_campaigns())
        assert kinds.count(("blind", "A")) == 4 and ("seed", "N") not in kinds, (
            "four blind batches and no dex campaign: the folder starts empty")
        blind = next(c for c in repo.all_campaigns() if c["spec"]["study_design"]["kind"] == "blind")
        assert blind["spec"]["study_design"]["first_seed"] == 12
        assert study_seed.records(focus.load(repo)) == [], "nothing read in before the upload"
        dropped = _dex_with_a_law_never_run(tmp_path / "work", folder, ran, ("S191-Z544-G1", n1, n1_spec, None),
                                            classed, register.host_here())
        found = D.absorb(repo, folder)
        assert [f["bundle"] for f in found] == [D.name_of(dropped)]
        state = focus.load(repo)
        taken = register.latest(state)
        assert taken["mode"] == register.AS_RECORDED, (
            f"a law the dex only ranks, never run, does not make the dex unverified prior: {taken}")
        seeded = repo.campaign(study_seed.campaign_of(state))
        assert seeded["spec"]["study_design"]["verify_to"] == 16384
