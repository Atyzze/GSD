from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest

pytestmark = [pytest.mark.usefixtures("isolated_postgres_schema"),
              pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd is not installed")]
CURVED = {"coeff": {"c0": -0.0208333333333, "scale": "one"}, "op": "ollivier_curvature", "params": {}}
ANCHOR = {"coeff": {"c0": 1.0, "scale": "one"}, "op": "degree_anchor", "params": {"k": 6}}

ROOT = Path(__file__).resolve().parents[2]
SURVEY = json.loads((ROOT / "graph_scale_dynamics/resources/configs/campaign_engine_survey.json").read_text())
DYNAMICS = {"beta": 0.188203, "kind": "equilibrium", "locality": 0.357622,
            "move_mix": {"add": 0.025633, "delete": 0.025633, "swap": 0.948734}, "sweeps": 30}
CUBE = {"coeff": {"c0": 1.22227, "scale": "one"}, "op": "degree_cube_sum", "params": {}}
GRADIENT = {"coeff": {"c0": -0.0113247, "scale": "one"}, "op": "degree_neighbor_gradient", "params": {}}
OVERLAP = {"coeff": {"c0": -1.76001, "scale": "one"}, "op": "square_edge_overlap", "params": {}}
UP, DOWN = 0.57, 0.33


def _science():
    from graph_scale_dynamics.reporting import science_contract
    return science_contract.science()[0]


def _law(terms: list[dict], beta: float) -> tuple[str, dict]:
    from graph_scale_dynamics.dsl import dsl
    spec = dsl.normalize({"dsl_version": 1, "init": "empty", "dynamics": dict(DYNAMICS, beta=beta), "terms": terms})
    return dsl.fingerprint(spec), spec


def _dex(work: Path, folder: Path, laws) -> Path:
    from graph_scale_dynamics.operations import dex as D
    bundle = work / "study_177_2026-11-26T19-33-48Z"
    (bundle / "tables").mkdir(parents=True)
    (bundle / "study.json").write_text(json.dumps({"study_id": "177", "built_utc": "2026-11-26T19:33:48Z",
                                                   "build_number": 885, "science": _science()}))
    with gzip.open(bundle / "tables" / "laws.ndjson.gz", "wt", encoding="utf-8") as handle:
        for i, (code, law, spec) in enumerate(laws):
            handle.write(json.dumps({"campaign_id": "12", "candidate_id": law, "code": code, "spec": spec,
                                     "law_score": {"score": 1}, "graph": i + 1}) + "\n")
    (bundle / "focus.json").write_text(json.dumps({"contract": "gsd-focus-1", "regions": []}))
    part = D.read_part(bundle)
    part["chains"] = [{"law": law, "n": 64, "seed": 0, "replicate": 0, "chain": 0, "init": "empty", "moves": 64000,
                       "ran": True, "accepted_moves": 9, "final_edges": 9, "peak_edges": 9, "max_degree": 3,
                       "work_units": 9, "termination": "certified",
                       "seed_ended": "completed", "certified": True, "certified_under": "gsd-certified-3",
                       "science": _science()["sha256"],
                       "source": part["name"], "study": "177"} for _c, law, _s in laws]
    return D.write(D.merge([part], science=_science(), made_by={"study": "177", "build": 885}), folder, "177")


class _Quiet:
    def write(self, *_a, **_k):
        return None


def _started(repo, tmp_path, monkeypatch, more=()):
    from graph_scale_dynamics.operations import dex as D
    from graph_scale_dynamics.operations import dex_check, study, zone_choice, zone_search
    from graph_scale_dynamics.research import perturb as P
    var = tmp_path / "178" / "main" / "var"
    first = [("S176-C12-G1", *_law([CUBE, GRADIENT, OVERLAP], 0.188203)),
             ("S176-C12-G2", *_law([CUBE, GRADIENT, OVERLAP], 0.19)),
             ("S176-C12-G3", *_law([CUBE, GRADIENT, OVERLAP], 0.192))]
    second = [("S177-C12-G7", *_law([CUBE, OVERLAP], 0.188203)), ("S177-C12-G8", *_law([CUBE, OVERLAP], 0.19))]
    dropped = _dex(tmp_path / "work", study.make_import_folder(var), first + second + list(more))
    reference = {3: first[1][2], 2: second[0][2]}
    study.start_study(repo, json.loads(json.dumps(SURVEY)), var=var, tree=ROOT, study="178", log=lambda *_a: None)
    recorded = D.read_part(dropped)["chains"]
    monkeypatch.setattr(dex_check, "decided", lambda *_a: True)
    monkeypatch.setattr(zone_choice, "KNOWN_FIRST", ())
    monkeypatch.setattr(dex_check, "chains_here", lambda repo, campaign_id, blobs, wanted, **_k: [
        dict(row, source="study 178's folder") for row in recorded if row["law"] in wanted])
    assert dex_check.keep(repo, var.parent, blobs=None, force=True)["chosen"] == "S176-C12-G2"

    def kind(campaign, law, n):
        spec = (repo.candidate(law, campaign) or {}).get("spec") or {}
        ref = reference.get(len(spec.get("terms") or []))
        if ref is None or zone_search.signature_of(spec) != zone_search.signature_of(ref):
            return {"kind": "moved", "curves": {}}
        for path in P.parameters(ref):
            change = (P.value_of(spec, path) - P.value_of(ref, path)) / P.value_of(ref, path)
            if not -DOWN < change < UP:
                return {"kind": "moved", "curves": {}}
        return {"kind": "made", "curves": {}}

    monkeypatch.setattr(zone_search, "reading", lambda repo, campaign, law, n: kind(campaign, law, n))
    return first, second


def _stepped_until(repo, zones: int, most: int = 80) -> dict:
    from graph_scale_dynamics.operations import focus
    state = focus.load(repo)
    for _ in range(most):
        focus.step(repo, force=True)
        state = focus.load(repo)
        if len(state.get("zones") or []) >= zones:
            break
    return state


def test_a_law_of_the_dex_that_this_folder_cannot_run_is_said_so_and_the_zoning_ends_with_nothing_started_after_it(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.decision_store import DecisionStore
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.observability import score_board
    from graph_scale_dynamics.operations import dex_check, focus, step_parts, study_seed, zoning
    from graph_scale_dynamics.services.controller import engine_campaign
    init_db(isolated_postgres_schema.dsn)
    curved = ("S176-C15-G7", *_law([ANCHOR, CURVED], 4.0))
    with Repo(isolated_postgres_schema.dsn) as repo:
        _started(repo, tmp_path, monkeypatch, more=[curved])
        assert list(dex_check.cannot(focus.load(repo))) == [curved[1]], "it is named when the first zone is chosen"
        state = _stepped_until(repo, 2)
        assert [z["stage"] for z in state["zones"]] == [focus.MAPPED, focus.MAPPED]
        said = dex_check.cannot(state)
        assert list(said) == [curved[1]] and "ollivier_curvature" in said[curved[1]], (
            "the law whose term this study's design leaves out is named, with the engine's own reason")
        dex_campaign = str(study_seed.campaign_of(state))
        engine_campaign._stop(DecisionStore(repo, _Quiet(), repo.campaign(dex_campaign)), dex_campaign, curved[1],
                              "invalid_spec", said[curved[1]], {"problems": [said[curved[1]]]})
        assert focus.verdict(repo, dex_campaign, curved[1], 16384) == "stopped: invalid_spec", (
            "the engine stopped it with no size: study 183's focus failed on this line from 2026-12-02 00:02")
        assert focus.stopped_words({"rule": "ceiling", "at_n": 16384}) == "stopped: ceiling at 16,384"
        assert focus.stopped_words(None) == "stopped"
        centrals = {z["central"]["law"]: {"score": 9 - i} for i, z in enumerate(state["zones"])}
        monkeypatch.setattr(score_board, "board", lambda repo, campaign_id: {
            "scores": centrals if str(campaign_id) == str(state["campaigns"][focus.NEIGHBOURS]) else {}})
        assert focus.best(repo, "178"), "laws score here, as they did on the host"
        for _ in range(3):
            assert focus.step(repo, force=True) is not None
        state = focus.load(repo)
        assert state["current"] is None and not state.get("aside"), (
            "no zone is left and nothing is started in its place: a zoning study does not go back to the ring method")
        assert focus.failing(repo) is None and not step_parts.failing(state)
        assert state["lists"][focus.FOCUS_LIST] == [], "the focus has no law to take next"
        assert state["zoning"]["by"][zoning.CANNOT] == 1 and zoning.of_laws(state)[curved[1]] == zoning.CANNOT
        assert any(e.get("cannot_run") == curved[1][:12] for e in state["events"]), "said once, as an event"
        over = dex_check.searched(repo, state)
        assert over[curved[1]].startswith("cannot run here: "), "and no zone is ever drawn around it"
        state["plan"]["search"]["after_zones"] = "score"
        chosen = focus._chosen(repo, state, None, focus.best(repo, "178"))
        assert chosen is None or chosen["candidate_id"] != curved[1], "nor is it taken where a design asks for the score"


def test_a_zone_that_ends_is_saved_though_choosing_the_next_law_fails_and_the_failure_says_where(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, lifecycle_recovery, step_parts
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        _started(repo, tmp_path, monkeypatch)
        _stepped_until(repo, 1)
        real = focus._chosen

        def broken(*_a, **_k):
            raise TypeError("int() argument must be a string, a bytes-like object or a real number, not 'NoneType'")

        monkeypatch.setattr(focus, "_chosen", broken)
        state = _stepped_until(repo, 2, most=40)
        for _ in range(2):
            assert focus.step(repo, force=True) is not None, "the step passes: one part of it fails"
        state = focus.load(repo)
        assert [z["stage"] for z in state["zones"]] == [focus.MAPPED, focus.MAPPED], (
            "the zone that ended is in the saved state: on the host zone 25 never was")
        assert focus.failing(repo) is None, "the whole step did not fail"
        held = step_parts.failing(state)[step_parts.NEXT]
        assert held["times"] >= 2 and held["error"].startswith("TypeError: int() argument must be")
        assert held["where"].startswith("operations/focus_step.py, choose, line "), held["where"]
        doing = focus.reading(repo)["doing"]
        assert doing.startswith(f"{step_parts.NEXT} has failed ") and " at operations/focus_step.py, " in doing, doing
        alerts = lifecycle_recovery.focus_failing_alerts(focus.failing(repo), focus.parts_failing(repo))
        assert [a["code"] for a in alerts] == ["FOCUS_STEP_FAILING"] and alerts[0]["severity"] == "error"
        assert step_parts.NEXT in alerts[0]["headline"] and "operations/focus_step.py" in alerts[0]["headline"]
        monkeypatch.setattr(focus, "_chosen", real)
        assert focus.step(repo, force=True) is not None
        state = focus.load(repo)
        assert not step_parts.failing(state) and focus.parts_failing(repo) == {}, "a part that passes is cleared"
        assert lifecycle_recovery.focus_failing_alerts(focus.failing(repo), focus.parts_failing(repo)) == []


def test_a_search_that_fails_on_every_step_is_given_up_after_its_wait_and_the_next_zone_is_searched(
        isolated_postgres_schema, tmp_path, monkeypatch):
    from graph_scale_dynamics.db.repo import Repo, init_db
    from graph_scale_dynamics.operations import focus, step_parts, zone_search
    init_db(isolated_postgres_schema.dsn)
    with Repo(isolated_postgres_schema.dsn) as repo:
        first, _second = _started(repo, tmp_path, monkeypatch)
        real = zone_search.advance

        def broken(repo, state, current):
            if current["law"] == first[1][1]:
                raise KeyError("central")
            return real(repo, state, current)

        monkeypatch.setattr(zone_search, "advance", broken)
        for _ in range(4):
            assert focus.step(repo, force=True) is not None
        state = focus.load(repo)
        part = next(iter(step_parts.failing(state)))
        assert part.startswith(step_parts.ZONE) and step_parts.failing(state)[part]["times"] == 3, (
            "the first step began the search; each of the three after it failed in it")
        assert state["current"]["law"] == first[1][1] and not state.get("zones"), "it is tried again, not dropped"
        monkeypatch.setattr(step_parts, "hours_failing", lambda entry: 2.5)
        state = _stepped_until(repo, 2, most=60)
        assert [z["stage"] for z in state["zones"]] == [focus.UNCONFIRMED, focus.MAPPED], [z.get("why") for z in state["zones"]]
        why = state["zones"][0]["why"]
        assert why.startswith("its search failed ") and "KeyError: 'central'" in why and "given up after 2 h" in why, why
        assert not step_parts.failing(state), "nothing is failing once the search is given up"
