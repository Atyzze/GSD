from __future__ import annotations

from graph_scale_dynamics.operations import dex_groups as G

STARTS = [{"name": "random"}, {"name": "square"}]
OTHER_STARTS = [{"name": "random"}, {"name": "ladder"}, {"name": "ring"}]


def _campaign(campaign: str, study: str | None, starts: list) -> dict:
    design = {"study_design": {"study": study}} if study else {}
    return {"campaign_id": campaign, "spec": dict(design, sampling_contract={"given_starts": starts})}


def _row(campaign: str, n: int, seed: int, sweeps: int, start: str = "empty") -> dict:
    return {"campaign_id": campaign, "n": n, "seed": seed, "start": start,
            "metrics": {"health": {"equilibration": {"sweeps_multiplier": sweeps}},
                        "chain_probes": {start: {"run": f"{campaign}/{n}/{seed}/{sweeps}"}}}}


def _taken(rows) -> dict:
    return {(row["n"], row["seed"]): {start: found["run"] for start, found in row["metrics"]["chain_probes"].items()} for row in rows}


class Repo:
    def __init__(self, campaigns: list[dict], rows: list[dict]):
        self.campaigns = {c["campaign_id"]: c for c in campaigns}
        self.rows = rows

    def campaign(self, campaign_id):
        return self.campaigns.get(str(campaign_id))

    def all_campaigns(self):
        return list(self.campaigns.values())

    def runs(self, law, version, campaign_id):
        return [row for row in self.rows if row["campaign_id"] == str(campaign_id)]

    def measurement_keys(self, version, campaign_ids, laws):
        return [{"candidate_id": "L", "campaign_id": row["campaign_id"], "n": row["n"], "seed": row["seed"]}
                for row in self.rows if row["campaign_id"] in campaign_ids]


def _186() -> Repo:
    campaigns = [_campaign("8", "186", STARTS), _campaign("5", "186", STARTS), _campaign("12", "186", OTHER_STARTS),
                 _campaign("3", "185", STARTS)]
    rows = ([_row("8", 4096, seed, 16) for seed in (0, 1, 2)]
            + [_row("5", 4096, 0, 128), _row("5", 4096, 1, 16), _row("5", 4096, 3, 128), _row("12", 4096, 1, 256),
               _row("3", 4096, 2, 64)])
    return Repo(campaigns, rows)


def test_each_start_of_a_seed_is_read_from_its_longest_run_in_the_study():
    repo = _186()
    assert set(G.alike(repo, "8")) == {"8", "5"}, "the same study and the very same starts"
    repo.rows += [_row("8", 4096, seed, 16, "square") for seed in (0, 1, 2)] + [_row("5", 4096, 2, 64, "square")]
    assert _taken(G.rows_of(repo, "8", "L")) == {
        (4096, 0): {"empty": "5/4096/0/128", "square": "8/4096/0/16"},
        (4096, 1): {"empty": "8/4096/1/16", "square": "8/4096/1/16"},
        (4096, 2): {"empty": "8/4096/2/16", "square": "5/4096/2/64"}}, (
        "the zone campaign's longer run of one start stands beside the campaign's own runs of the others, a tie its own")


def test_a_campaign_reads_its_own_seeds_only_never_another_study_s_or_other_starts_runs():
    repo = _186()
    rows = G.runs_of(repo, "8", "L")
    assert {row["campaign_id"] for row in rows} == {"8", "5"} and {row["seed"] for row in rows} == {0, 1, 2}
    assert rows[-3:] == [row for row in repo.rows if row["campaign_id"] == "8"], "its own last, so a tie is its own"
    assert G.runs_of(repo, "12", "L") == [row for row in repo.rows if row["campaign_id"] == "12"]
    alone = Repo([_campaign("1", None, STARTS)], [_row("1", 64, 0, 16)])
    assert G.alike(alone, "1") == ["1"] and len(G.rows_of(alone, "1", "L")) == 1, "no study named: read alone"


def test_a_law_s_reading_is_read_again_once_a_longer_run_of_one_of_its_seeds_lands():
    repo = _186()
    before = G.bases(repo, "8", ["L"])
    assert before == {"L": 5}, "its three runs and the zone campaign's two of the same seeds"
    entry = {G.BASIS: before["L"], G.WHOLE: True}
    assert not G.stale(entry, before, "L")
    repo.rows.append(_row("5", 4096, 2, 128))
    after = G.bases(repo, "8", ["L"])
    assert after == {"L": 6} and G.stale(entry, after, "L")
    assert G.stale({G.WHOLE: True}, after, "L"), "a reading kept with no basis is read again once"
    assert not G.stale({G.WHOLE: True}, None, "L"), "where the store cannot say what it holds, nothing moves"


def test_the_dimension_rule_gives_no_kind_to_a_start_it_has_no_band_for():
    from graph_scale_dynamics.research import dimension_rule as D
    cal = D.calibration()
    judged = {"verdict": "dimensional", "d": 1.02, "sizes": [1024, 4096]}
    assert D.kind_of("ladder", dict(judged), cal) is None and D.kind_of("ring", dict(judged), cal) is None
    assert D.kind_of("empty", dict(judged), cal) == "grown"
    assert D.kind_of("square", dict(judged, d=2.0), cal) in D.KINDS


def test_an_error_the_code_makes_stops_its_law_in_a_minute_one_from_outside_waits_the_hour():
    from graph_scale_dynamics.db import decision_store as S
    store = S.DecisionStore.__new__(S.DecisionStore)
    errors = {"fixed": "KeyError: 'ring' at research/dimension_rule.py:65 in own_d",
              "outside": "OSError: [Errno 28] No space left on device"}
    for law, error in errors.items():
        for _ in range(S.UNDECIDABLE_PASSES):
            store.count_failure("c", law, error)
        assert store.undecidable("c", law) is None, "not on its first passes"
        S._FAILING[("c", law)]["since"] -= S.FIXED_ERROR_SECONDS + 1
    assert "passes over 1 min: KeyError" in store.undecidable("c", "fixed")
    assert store.undecidable("c", "outside") is None, "the disk, the database: given the hour"
    S._FAILING[("c", "outside")]["since"] -= S.UNDECIDABLE_SECONDS
    assert "passes over 1.0 h: OSError" in store.undecidable("c", "outside")
    for law in errors:
        S._FAILING.pop(("c", law), None)


def test_another_campaign_s_runs_are_kept_only_at_a_size_and_seed_the_campaign_holds():
    rows = [{"campaign_id": "8", "candidate_id": "L", "n": 4096, "seed": seed} for seed in (0, 1)] + [
        {"campaign_id": "5", "candidate_id": "L", "n": 4096, "seed": 0},
        {"campaign_id": "5", "candidate_id": "L", "n": 4096, "seed": 3},
        {"campaign_id": "5", "candidate_id": "L", "n": 16384, "seed": 0},
        {"campaign_id": "5", "candidate_id": "M", "n": 4096, "seed": 1}]
    kept = [(row["campaign_id"], row["candidate_id"], row["n"], row["seed"]) for row in G.at_own_pairs(rows, "8")]
    assert kept == [("8", "L", 4096, 0), ("8", "L", 4096, 1), ("5", "L", 4096, 0)]


def test_a_longer_run_the_study_already_holds_is_not_bought_again():
    from graph_scale_dynamics.operations import dex_check
    record = [{"law": "L", "n": 4096, "seed": seed, "chain": "empty", "sweeps_multiplier": 128, "ran": True} for seed in (0, 1, 2)]
    here = [{"law": "L", "campaign_id": "8", "candidate_id": "L", "n": 4096, "seed": seed, "chain": "empty", "sweeps_multiplier": 16,
             "ran": True} for seed in (0, 1, 2)]
    zone = [{"law": "L", "campaign_id": "5", "candidate_id": "L", "n": 4096, "seed": seed, "chain": "empty", "sweeps_multiplier": 128,
             "ran": True} for seed in (0, 1, 2)]
    owed = dex_check.longer_owed(record, G.at_own_pairs(here, "8"), ["L"], 4096)
    assert owed["L"][4096]["empty"]["seeds"] == [0, 1, 2], "the campaign alone owes the record's run"
    assert dex_check.longer_owed(record, G.at_own_pairs(here + zone, "8"), ["L"], 4096) == {}, (
        "the zone campaign ran the same seeds at the record's length, so nothing is bought again")


def test_every_reader_of_a_law_s_conditions_takes_its_rows_from_the_one_rule(monkeypatch):
    from graph_scale_dynamics.operations import dex_claims, focus, study_map
    called = []

    def rule(repo, campaign_id, law):
        called.append((str(campaign_id), str(law)))
        return []

    monkeypatch.setattr(G, "rows_of", rule)
    repo = _186()
    focus._rows(repo, "8", "L")
    study_map.kinds_of(repo, "8", "L")
    dex_claims._PROBES_FROM.clear()
    dex_claims.probes_of_law(repo, "8", "L")
    assert called == [("8", "L")] * 3


def test_the_law_page_reads_a_law_at_its_campaign_s_sizes_by_the_one_rule():
    from graph_scale_dynamics.observability.seed_of_starts import joined
    from graph_scale_dynamics.services.api import readings_route
    repo = _186()
    assert _taken(joined(readings_route._runs(repo, "8", "L"))) == _taken(G.rows_of(repo, "8", "L")), (
        "the page's chains are the classes' chains")
