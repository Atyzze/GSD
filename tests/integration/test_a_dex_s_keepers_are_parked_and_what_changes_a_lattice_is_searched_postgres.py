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
KEEPS = {"dsl_version": 1, "init": "empty",
         "dynamics": {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
                      "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30},
         "terms": [{"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                   {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}]}
CHANGES = dict(KEEPS, terms=[{"coeff": {"c0": 0.9, "scale": "one"}, "op": "degree_cube_sum", "params": {}},
                             {"coeff": {"c0": -0.7, "scale": "one"}, "op": "triangle_edge_overlap", "params": {}}])
UP, DOWN = 0.57, 0.33


def _science():
    from graph_scale_dynamics.reporting import science_contract
    return science_contract.science()[0]


def _law(base: dict, beta: float) -> tuple[str, dict]:
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize(dict(base, dynamics=dict(base["dynamics"], beta=beta)))
    return dsl.fingerprint(spec), spec


def _dex(work: Path, folder: Path, laws) -> Path:
    from graph_scale_dynamics.operations import dex as D
    bundle = work / "study_181_2026-11-29T07-16-17Z"
    (bundle / "tables").mkdir(parents=True)
    (bundle / "study.json").write_text(json.dumps({"study_id": "181", "built_utc": "2026-11-29T07:16:17Z",
                                                   "build_number": 910, "science": _science()}))
    with gzip.open(bundle / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for i, (code, law, spec, score) in enumerate(laws):
            handle.write(json.dumps({"campaign_id": "8", "candidate_id": law, "code": code, "spec": spec,
                                     "law_score": {"score": score}, "graph": i + 1}) + "\n")
    (bundle / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": []}))
    part = D.read_part(bundle)
    part["chains"] = [{"law": law, "n": 64, "seed": 0, "replicate": 0, "chain": 0, "init": "empty", "moves": 64000,
                       "ran": True, "accepted_moves": 9, "final_edges": 9, "peak_edges": 9, "max_degree": 3,
                       "work_units": 9, "termination": "certified",
                       "seed_ended": "completed", "certified": True, "certified_under": "gsd-certified-3",
                       "science": _science()["sha256"],
                       "source": part["name"], "study": "181"} for _c, law, _s, _score in laws]
    return D.write(D.merge([part], science=_science(), made_by={"study": "181", "build": 910}), folder, "181")


def _conditions(n: int = 4096, **starts) -> dict:
    def cell(state):
        return {"state": state, "did": "thinned", "reads": "nothing", "flags": [], "d": None, "degree": 7.0,
                "moved": 0.1, "giant": 1.0}
    return {"contract": "gsd-conditions-1", "n": n, "starts": {name: cell(state) for name, state in starts.items()}}


def _print() -> dict:
    probe = {"trend": "none", "at": None, "points": 0, "values": [None, None, None], "since": None}
    cell = {"state": "moved", "degree": 7.0, "lit": [0, 0, 0, 0], "readout": None,
            "probes": {name: dict(probe) for name in ("d_s", "d_V", "d_B", "d_w")}}
    return {"contract": "gsd-fingerprint-2", "n": 4096, "sizes": [256, 1024, 4096], "ladder": [64, 256, 1024, 4096],
            "starts": {"empty": dict(cell), "bcc": dict(cell), "tesseract": dict(cell)}}


def test_keepers_get_no_zone_and_no_push_the_changer_s_zone_is_searched_by_the_condition_of_its_starts(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, dex_groups, focus, push, study, zone_choice, zone_search
    from graph_scale_dynamics.research import perturb as P
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "182" / "main" / "var"
    k1, k1_spec = _law(KEEPS, 0.188203)
    k2, k2_spec = _law(KEEPS, 0.19)
    c1, c1_spec = _law(CHANGES, 0.2)
    c2, c2_spec = _law(CHANGES, 0.21)
    laws = [("S176-C12-G1", k1, k1_spec, 27), ("S176-C12-G2", k2, k2_spec, 27), ("S176-C11-G7", c1, c1_spec, 1),
            ("S176-C11-G8", c2, c2_spec, 1)]
    dropped = _dex(tmp_path / "work", study.make_import_folder(var), laws)
    keeper = _conditions(empty="empty", bcc="kept", tesseract="dark")
    changer = _conditions(empty="empty", bcc="kept", tesseract="another")
    classed = {k1: keeper, k2: keeper, c1: changer, c2: _conditions(empty="empty", bcc="kept", tesseract="another")}
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: _print())
    monkeypatch.setattr(dex_groups, "conditions_of",
                        lambda _repo, _campaign, law, at_n=4096, chains=None: classed.get(law))
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="178", log=lambda *_a: None)
        recorded = D.read_part(dropped)["chains"]
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            dict(row, source="study 178's folder") for row in recorded if row["law"] in wanted])
        checked = dex_check.keep(repo, var.parent, blobs=None, force=True)
        state = focus.load(repo)
        groups = state["dex_groups"]
        assert groups["laws"] == 4 and groups["offered"] == 1 and groups["parked"] == {"zones": 1, "laws": 2, "classes": 1}, (
            "the dex is classed before its first zone is chosen")
        assert dex_groups.parked(state) == {k1: "a lattice kept: no zone drawn, no search, no central law, no push",
                                            k2: "a lattice kept: no zone drawn, no search, no central law, no push"}
        zone = state["zone_chosen"]
        assert checked["chosen"] in ("S176-C11-G7", "S176-C11-G8") and zone["chosen"]["candidate"] == 1, (
            "the two laws of 27 keep a lattice: the zone chosen is the changers', whatever their score")
        assert zone["parked"] == 2 and "2 laws parked by class, no zone drawn for them" in zone["why"]
        assert sorted(zone["chosen"]["members"]) == sorted([c1, c2])
        centre = {"spec": None}

        def reading(_repo, campaign, law, n):
            spec = (repo.candidate(law, campaign) or {}).get("spec") or {}
            if centre["spec"] is None or len(spec.get("terms") or []) != len(centre["spec"]["terms"]):
                return {"kind": "moved", "curves": {}, "conditions": _conditions(n, empty="empty", bcc="dark", tesseract="dark")}
            for path in P.parameters(centre["spec"]):
                if path[0] != "terms":
                    continue
                was, now = P.value_of(centre["spec"], path), P.value_of(spec, path)
                if not -DOWN < (now - was) / was < UP:
                    return {"kind": "moved", "curves": {},
                            "conditions": _conditions(n, empty="empty", bcc="kept", tesseract="dark")}
            return {"kind": "moved", "curves": {}, "conditions": _conditions(n, empty="empty", bcc="kept", tesseract="another")}

        monkeypatch.setattr(zone_search, "reading", reading)
        focus.step(repo, force=True)
        current = focus.load(repo)["current"]
        centre["spec"] = focus._spec_of(repo, current["of"], current["law"])
        assert sorted(current["search"]["lines"]) == ["term 1 c0 +", "term 1 c0 -", "term 2 c0 +", "term 2 c0 -"], (
            "no line on beta, locality or the swap share")
        for _ in range(40):
            focus.step(repo, force=True)
            state = focus.load(repo)
            if state.get("current") is None or state["current"].get("stage") in focus.ENDED:
                focus.step(repo, force=True)
                state = focus.load(repo)
                break
        done = state["done"][-1]
        assert done["stage"] == focus.MAPPED, done.get("why")
        search = done["search"]
        assert search["class"]["name"] == "changes tesseract, keeps bcc" and search["class"]["parked"] is None
        other = c2 if done["law"] == c1 else c1
        assert search["members"][other]["verdict"] == "alike", (
            "the candidate zone's other law is compared with its centre from what the check read, with no run")
        lines = search["lines"]
        assert (lines["term 1 c0 +"]["lo"], lines["term 1 c0 +"]["hi"]) == (0.55, 0.6), (
            "the edge is where the tesseract start stops reading another dimension")
        assert (lines["term 1 c0 -"]["lo"], lines["term 1 c0 -"]["hi"]) == (0.325, 0.35)
        step = lines["term 1 c0 +"]["steps"]["0.8"]
        assert step["verdict"] == "other" and step["why"] == "the tesseract start is another on one and dark on the other"
        assert step["curves"] == {"alike": True, "why": "its kind (moved); no curve locked in by both",
                                  "judged_by": "conditions", "scheme": "913"} and step["law"], (
            "a reading that names no scheme is judged by 913's")
        from graph_scale_dynamics.observability import schemes as S
        assert S.here(repo) == "915" == search["scheme"] == state["dex_groups"]["scheme"]["name"], (
            "the plan names the scheme in force; the folder's flag, the dex's grouping and each search carry it")
        assert state["dex_groups"]["scheme"]["parts"]["judge"]["name"] == "margin"

        def read(word, degree):
            found = dict(_conditions(empty="empty", bcc="kept", tesseract=word),
                         numbers={"tesseract": {"mean_degree": [degree, None], "giant_fraction": [0.01, None]}})
            return zone_search.with_numbers(repo, {"kind": "moved", "curves": {}, "conditions": found})

        here = read("another", 2.60)
        assert here["scheme"] == "915" and here["numbers"]["starts"]["tesseract"]["mean_degree"] == [2.6, None]
        verdict, why = zone_search.judged(here, read("dark", 2.65))
        assert verdict == "alike" and "tesseract another to dark in word only" in why, (
            "a reading made in this folder is judged by 915's: a word that differs on numbers inside their margins "
            "is no edge")
        assert zone_search.judged(here, read("dark", 1.2))[0] == "other", "numbers apart: an edge"
        assert zone_search.beside(here, read("dark", 1.2))["judged_by"] == "margin"
        zoning = state["zoning"]
        assert zoning["done"] and zoning["done_utc"] and zoning["by"]["parked"] == 2 and zoning["by"]["mapped"] == 2, (
            "916: every law of the dex is parked or in a mapped zone: the zoning says it is done, and when")
        assert zoning["zones"] == {"offered": 1, "searched": 1, "mapped": 1, "left": 0, "passed_over": 0, "searching": 0, "waiting": 0}
        assert any(event.get("zoning") == "done" for event in state["events"])
        edge = search["edges"]["term 1 c0 +"]
        assert edge["told"]["from_n"] == 4096 and edge["told"]["at_n"] == 16384, "what 4,096 foretold, kept beside 16,384"
        assert edge["told"]["starts"] == 6 == edge["told"]["right"] and "forecast" not in edge, (
            "three starts of the inside law and three of the outside, each as told; the summary keeps the tally only")
        assert search["forecast"]["starts"] == search["forecast"]["right"] > 0 and search["forecast"]["late"] == 0
        assert state["zones"][-1]["forecast"] == search["forecast"], "and the zone carries it into the dex"
        from graph_scale_dynamics.operations import paper_shadow
        on_paper = paper_shadow.tick(repo, force=True)
        assert on_paper["contract"] == "gsd-paper-shadow-1" and "nothing acts on it" in on_paper["said"] or on_paper["starts"] == 0
        assert focus.load(repo)["paper"]["at_n"] == 1024 and paper_shadow.kept(repo), (
            "the paper's word for the dex's laws is read a little each pass and kept beside the runs")
        edge = search["edges"]["term 1 c0 +"]
        assert edge["held"] is True and edge["changed"] is True and edge["curves"] is False, (
            "held at 16,384 by the same judge; the curves, blind to the lattice starts, see no edge")
        judges = search["benchmark"]["judges"]
        assert judges["steps"] == judges["both"] > 0 and judges["curves_alike_conditions_other"] > 0
        zone = state["zones"][-1]
        assert zone["class"]["role"] == "changes" and zone["steps"] == judges["steps"] and zone["judges"] == judges
        central = search["central"]["law"]
        assert push.laws(state)[-1] == central, "a zone that is searched pushes its central law"
        assert state["zone_chosen"]["chosen"] is None and "no zone to choose" in state["zone_chosen"]["why"], (
            "the keepers are parked and the changers' zone is searched once: nothing is left, the blind draw can run")
        assert not {k1, k2} & set(push.laws(state)) and not {k1, k2} & {z["centre"] for z in state["zones"]}
        assert state["current"] is None, "and the ring method takes no law the dex's zones hold: the focus rests"
        shown = dex_groups.reading(state)
        assert [(z["status"], len(z["laws"])) for z in shown["zones"]] == [("searched", 2), ("parked", 2)]
        assert shown["searched"] == 1 and shown["offered"] == 1


def test_the_hand_fed_lattice_law_is_read_classed_a_keeper_and_parked_with_no_step_and_no_push(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, dex_groups, focus, push, study, zone_search
    init_db(isolated_postgres_schema.dsn)
    var = tmp_path / "182" / "main" / "var"
    k1, k1_spec = _law(KEEPS, 0.188203)
    folder = study.make_import_folder(var)
    dropped = _dex(tmp_path / "work", folder, [("S176-C12-G1", k1, k1_spec, 27)])
    from graph_scale_dynamics.operations import hand_fed
    shutil.copyfile(hand_fed.KNOWN_ANSWERS, folder / "known_answers.json")
    monkeypatch.setattr(dex_groups, "print_of", lambda _repo, _campaign, law, at_n=4096: _print())
    monkeypatch.setattr(dex_groups, "conditions_of", lambda _repo, _campaign, law, at_n=4096, chains=None: _conditions(
        empty="empty", bcc="kept", tesseract="dark") if law == k1 else None)
    with Repo(isolated_postgres_schema.dsn) as repo:
        study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="178", log=lambda *_a: None)
        recorded = D.read_part(dropped)["chains"]
        monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
        monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
            dict(row, source="study 178's folder") for row in recorded if row["law"] in wanted])
        assert dex_check.keep(repo, var.parent, blobs=None, force=True)["chosen"] == "P1"
        monkeypatch.setattr(zone_search, "reading", lambda _repo, campaign, law, n: {
            "kind": "still", "curves": {}, "conditions": _conditions(n, empty="dark", given="dark", square="kept")})
        before = len(push.laws(focus.load(repo)))
        for _ in range(3):
            focus.step(repo, force=True)
        state = focus.load(repo)
        done = state["done"][-1]
        assert done["stage"] == focus.PARKED and done["label"] and done["why"].startswith("keeps square at N=4,096: "), done
        assert done["search"]["class"]["role"] == "keeps" and not any(
            line["steps"] for line in done["search"]["lines"].values()), "read and classed, never stepped"
        assert state["campaigns"].get(zone_search.EDGES) is None, "no campaign of steps was made for it"
        assert len(push.laws(state)) == before and done["search"]["central"] is None, "a parked centre pushes nothing"
        assert state["zones"][-1]["stage"] == "parked" and not state.get("regions"), "and no region is drawn"
        assert state["zone_chosen"]["chosen"] is None and state["current"] is None, (
            "the dex's one law is a keeper too: no zone is left")
