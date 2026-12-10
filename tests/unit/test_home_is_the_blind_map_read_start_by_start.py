from __future__ import annotations

from graph_scale_dynamics.observability import fleet_order as F
from graph_scale_dynamics.observability import start_table as T


def _cell(start, n, chains, empty, median, p90, total, moves, edges):
    return {"start": start, "n": n, "chains": chains, "empty": empty, "seconds_median": median, "seconds_p90": p90,
            "seconds_total": total, "moves_median": moves, "edges_median": edges}


class _Campaigns:
    def __init__(self, campaigns):
        self.campaigns = campaigns

    def all_campaigns(self):
        return self.campaigns


def test_each_start_is_a_row_and_each_size_a_column_in_the_order_the_starts_are_said():
    cells = [_cell("square", 64, 10, 0, 1.2, 2.5, 13.0, 6400, 128), _cell("empty", 64, 10, 3, 0.42, 1.5, 9.1, 6400, 80),
             _cell("square", 256, 4, 0, 12.0, 20.0, 50.0, 25600, 513), _cell("wheel", 64, 2, 2, 0.1, 0.1, 0.2, 640, 0),
             _cell(None, 64, 1, 0, 1.0, 1.0, 1.0, 1, 1), _cell("given", 1024, 0, 0, None, None, None, None, None)]
    memory = [{"n": 64, "seeds": 10, "median_bytes": 52_000_000, "most_bytes": 60_000_000},
              {"n": 4096, "seeds": 3, "median_bytes": 900_000_000, "most_bytes": 1_000_000_000}]
    found = T.table_of(cells, memory)
    assert found["contract"] == T.CONTRACT and found["starts"] == ["empty", "square", "wheel"], (
        "the starts in the order the runs give them, one the language does not know after them, and no row of none")
    assert found["sizes"] == [64, 256, 4096], "a size with a seed's memory and no chain read yet is a column too"
    assert found["cells"]["empty"]["64"] == {"chains": 10, "empty_share": 0.3, "seconds_median": 0.42,
                                             "seconds_p90": 1.5, "seconds_total": 9.1, "moves_median": 6400,
                                             "mean_degree_median": 2.5}
    assert found["cells"]["square"]["256"]["mean_degree_median"] == round(2 * 513 / 256, 3)
    assert "256" not in found["cells"]["empty"], "a start not run at a size has no cell there, not a cell of nought"
    assert found["memory"] == {"64": {"seeds": 10, "median_bytes": 52_000_000, "most_bytes": 60_000_000},
                               "4096": {"seeds": 3, "median_bytes": 900_000_000, "most_bytes": 1_000_000_000}}
    assert "blind" in found["said"] and "run by run" in found["said"]
    assert T.ORDER[:2] == ("empty", "given") and T.table_of(cells, memory)["names"] == {}
    assert T.table_of([_cell("given", 64, 1, 0, 1.0, 1.0, 1.0, 1, 1)], [])["names"] == {"given": "random"}, (
        "the given start is the random graph at the drawn degree, said as the dex pages say it")


def test_home_draws_no_start_table_and_asks_for_the_fleet_s_hour_alone():
    from graph_scale_dynamics.services.api import readings_route as R
    from graph_scale_dynamics.services.web import main as W
    assert ["api", "starts"] not in R.PREFIXES and ["api", "fleet-order"] in R.PREFIXES, (
        "1008: the start table left Home at the operator's word; the fleet's hour stays")
    assert not R.handles(["api", "starts"]) and R.handles(["api", "fleet-order"])
    routes = dict(W.SLOW_ROUTES)
    assert "/api/starts" not in routes and routes["/api/fleet-order"] >= 10.0
    assert not hasattr(T, "reading") and not hasattr(T, "CELLS"), (
        "the folder's grouped reading served Home alone; a bundle is read by of_bundle")


def test_the_fleet_s_hour_reads_the_runs_of_that_hour_alone(monkeypatch):
    from graph_scale_dynamics.operations import rows
    from graph_scale_dynamics.scheduling import pressed
    from graph_scale_dynamics.services.api import readings_route as R
    asked = {}

    def runs(repo, *, since=None):
        asked["since"] = since
        return [{"job_id": "b1", "campaign_id": "1", "status": "done", "requested_by": None,
                 "created_utc": "2026-12-08T09:30:00Z", "number": 1, "started_utc": "2026-12-08T09:30:00Z",
                 "finished_utc": "2026-12-08T09:40:00Z", "wall_seconds": 600.0, "error_class": None},
                {"job_id": "p1", "campaign_id": "6", "status": "done", "requested_by": pressed.BY,
                 "created_utc": "2026-12-08T09:50:00Z", "number": 1, "started_utc": "2026-12-08T09:50:00Z",
                 "finished_utc": "2026-12-08T09:55:00Z", "wall_seconds": 300.0, "error_class": None}]

    monkeypatch.setattr(rows, "runs", runs)
    repo = _Campaigns([{"campaign_id": "1", "spec": {"study_design": {"kind": "blind"}}},
                       {"campaign_id": "6", "spec": {"study_design": {"kind": "focus", "focus": {"part": "N"}}}}])
    found = R.fleet_order_now(repo, now="2026-12-08T10:00:00Z")
    assert asked["since"] == "2026-12-08T09:00:00Z", "the runs are asked from the hour's start, not the folder's first"
    assert found["from"] == "2026-12-08T09:00:00Z" and found["to"] == "2026-12-08T10:00:00Z"
    assert found["core_seconds"] == {F.PRESS: 300.0, F.PUSH: 0.0, F.CLASS: 0.0, F.BLIND: 600.0}
    assert found["idle_minutes"] == []


def test_the_study_s_map_counts_its_blind_batches_apart():
    from graph_scale_dynamics.services.api import study_scope as S

    def body(cid, group, measured):
        return {"campaign_id": cid, "group": group, "revision": f"r{cid}", "generated_utc": "2026-12-08T10:00:00Z",
                "counts": {"measured_candidates": measured, "refused_candidates": 1}, "dimension_points": [],
                "top_candidates": []}

    merged = S.merge_landscapes([body("1", "A", 10), body("2", "A", 5), body("6", "N", 7), body("9", None, 1)])
    assert merged["counts"]["measured_candidates"] == 23
    assert merged["blind_counts"] == {"measured_candidates": 15, "refused_candidates": 2}
    assert merged["blind_batches"] == ["1", "2"]


def test_the_blind_draw_keeps_its_own_top_rows_when_the_dex_s_laws_fill_the_study_s_hundred():
    from graph_scale_dynamics.services.api import study_scope as S

    def row(law, score):
        return {"candidate_id": law, "law_score": {"score": score}}

    def body(cid, group, rows):
        return {"campaign_id": cid, "group": group, "revision": f"r{cid}", "generated_utc": "2026-12-09T13:00:00Z",
                "counts": {}, "dimension_points": [], "top_candidates": rows}

    dex = [row(f"d{i:03d}", 50) for i in range(S.TOP)]
    merged = S.merge_landscapes([body("1", "A", [row("a", 0), row("b", 2)]), body("7", "N", dex)])
    assert {r["candidate_id"] for r in merged["top_candidates"]} == {r["candidate_id"] for r in dex}, (
        "the study's hundred is the dex's laws, which is why the Home page went empty")
    assert [r["candidate_id"] for r in merged["blind_top_candidates"]] == ["b", "a"]
    assert all(r["campaign_id"] == "1" for r in merged["blind_top_candidates"])
    assert S.merge_landscapes([])["blind_top_candidates"] == []


def _chain(campaign, job, n, start, seconds, edges, moves=640, *, ran=True, memory=None):
    return {"campaign_id": campaign, "job_id": job, "n": n, "chain": start, "ran": ran, "seconds": seconds,
            "final_edges": edges, "moves": moves, "seed_peak_memory_bytes": memory}


CHAINS = [_chain("1", "j1", 64, "empty", 0.4, 0, memory=50), _chain("1", "j1", 64, "square", 1.0, 128, memory=50),
          _chain("1", "j2", 64, "empty", 0.2, 30, memory=70), _chain("1", "j2", 64, "square", 3.0, 128, memory=70),
          _chain("2", "j3", 64, "empty", 0.9, 40, memory=60), _chain("2", "j3", 64, "square", None, None, ran=False),
          _chain("5", "j4", 64, "bcc", 99.0, 256, memory=900)]
CAMPAIGNS = [{"campaign_id": "1", "study_design": {"kind": "blind", "group": "A"}},
             {"campaign_id": "2", "study_design": {"kind": "blind", "group": "A"}},
             {"campaign_id": "5", "study_design": {"kind": "focus", "group": "N"}}]


def test_a_bundle_s_blind_chains_give_the_table_the_folder_gives():
    assert T.disc([3, 1, 2, 4], 0.5) == 2 and T.disc([3, 1, 2], 0.5) == 2 and T.disc(range(1, 11), 0.9) == 9, (
        "the lower of two middle values, as percentile_disc gives it")
    assert T.disc([None, None], 0.5) is None
    found = T.of_bundle(CHAINS, CAMPAIGNS)
    assert found["campaigns"] == ["1", "2"] and found["starts"] == ["empty", "square"], (
        "the focus's campaign 5 and its bcc chain are not the blind draw's, and a chain not run is no cell")
    assert found["cells"]["empty"]["64"] == {"chains": 3, "empty_share": round(1 / 3, 4), "seconds_median": 0.4,
                                             "seconds_p90": 0.9, "seconds_total": 1.5, "moves_median": 640,
                                             "mean_degree_median": round(2 * 30 / 64, 3)}
    assert found["cells"]["square"]["64"]["chains"] == 2
    assert found["memory"] == {"64": {"seeds": 3, "median_bytes": 60, "most_bytes": 70}}, "a seed's memory once a seed"


def test_the_reader_prints_a_bundle_s_table_start_by_start(tmp_path, capsys):
    import gzip
    import json
    from tools import start_table as tool
    root = tmp_path / "study_190_2026-12-08T10-00-00Z"
    (root / "tables").mkdir(parents=True)
    (root / "study.json").write_text(json.dumps({"study_id": "190", "built_utc": "2026-12-08T10:00:00Z",
                                                 "campaigns": CAMPAIGNS}), encoding="utf-8")
    (root / "tables" / "chains.ndjson.gz").write_bytes(gzip.compress(
        "".join(json.dumps(row) + "\n" for row in CHAINS).encode("utf-8")))
    assert tool.main([str(root), "--measure", "all", "--json", str(tmp_path / "table.json")]) == 0
    out = capsys.readouterr().out
    assert "the blind campaigns 1, 2" in out and "seconds_median" in out and "0.40s" in out and "33%" in out
    assert json.loads((tmp_path / "table.json").read_text())["cells"]["square"]["64"]["seconds_total"] == 4.0
