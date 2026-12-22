from __future__ import annotations

from tools import study_195_reading as T

LAW, OTHER, ARCHIVED = "a" * 64, "q" * 64, "z" * 64
MEMBERS, ARCHIVE = {LAW: {}}, {ARCHIVED: {}}


def _chain(**more) -> dict:
    counts = {"edges": 4096, "kept": 4091, "least": 4091, "least_sweeps": 60, "points": 2, "end_edges": 4094,
              "lost_nodes": 9, "lost_most": 2, "new_nodes": 6, "new_most": 1, "late_lost": 0, "late_back": 0}
    return dict({"candidate_id": LAW, "campaign_id": "1", "n": 1024, "seed": 3, "chain": "bcc", "ran": True, "job_id": "job-1",
                 "artifact": "art-1", "moves": 9000, "accepted_moves": 5, "final_edges": 4094,
                 "accepted_by_kind": {"add": 1, "delete": 3, "swap": 1}, "start_counts": counts}, **more)


def _reading(seed: int, d_s: float, **more) -> dict:
    return dict({"candidate_id": LAW, "campaign_id": "1", "n": 1024, "seed": seed, "start": "bcc", "d_s": d_s,
                 "input_artifact": f"art-{seed}"}, **more)


def test_a_chain_whose_counts_fit_its_moves_breaks_no_identity():
    assert T.identities_broken(_chain()) == []
    frozen = _chain(accepted_moves=0, final_edges=4096, accepted_by_kind={"add": 0, "delete": 0, "swap": 0},
                    start_counts={"edges": 4096, "kept": 4096})
    assert T.identities_broken(frozen) == []
    grown = _chain(accepted_moves=7, final_edges=4103, accepted_by_kind={"add": 7, "delete": 0, "swap": 0},
                   start_counts={"edges": 4096, "kept": 4096})
    assert T.identities_broken(grown) == [], "a start that only grew keeps every edge it began with"
    empty = _chain(chain="empty", accepted_moves=12, final_edges=6, accepted_by_kind={"add": 9, "delete": 3, "swap": 0},
                   start_counts={"edges": 0, "kept": 0})
    assert T.identities_broken(empty) == [], "the start from empty has no edge to lose"


def test_each_identity_names_the_count_that_breaks_it():
    said = T.IDENTITIES
    assert T.identities_broken(_chain(accepted_moves=6)) == [said[0]]
    assert T.identities_broken(_chain(final_edges=4095, start_counts={"edges": 4096, "kept": 4092})) == [said[1]]
    lost_more = T.identities_broken(_chain(start_counts={"edges": 4096, "kept": 4090}))
    assert said[2] in lost_more and said[3] in lost_more, "an edge lost beyond its moves is an edge gained beyond them"
    still = _chain(accepted_moves=0, final_edges=4096, accepted_by_kind={"add": 0, "delete": 0, "swap": 0},
                   start_counts={"edges": 4096, "kept": 4095})
    assert said[4] in T.identities_broken(still), "a chain that accepted no move and lost an edge"
    swapped = _chain(accepted_moves=3, final_edges=4096, accepted_by_kind={"add": 0, "delete": 0, "swap": 3},
                     start_counts={"edges": 4096, "kept": 4089})
    assert T.identities_broken(swapped) == [said[2], said[3], said[5]], "three double swaps lose at most six edges"
    assert T.identities_broken(_chain(start_counts=None)) == [], "a chain with no counts is missing, not broken"


def test_t7_holds_where_every_chain_carries_its_counts_and_every_reading_names_one_run():
    chains = [_chain(), _chain(chain="fcc", start_counts=dict(_chain()["start_counts"], edges=4096))]
    found = T.t7(chains, [_reading(1, 2.9, input_artifact="art-1")], MEMBERS, ARCHIVE)
    assert found["holds"] is True and found["chains"] == 2 and found["counts"] == {"missing": 0, "broken": 0, "extra": 0, "unlinked": 0,
                                                                                     "in_flight": 0}
    assert T.t7([], [], MEMBERS, ARCHIVE)["holds"] is None, "nothing ran yet: not judged"


def test_t7_fails_on_a_chain_without_its_counts_one_that_breaks_an_identity_a_law_outside_the_list_and_a_reading_of_no_one_run():
    missing = T.t7([_chain(start_counts=None)], [], MEMBERS, ARCHIVE)
    assert missing["holds"] is False and missing["missing"] == [f"{LAW[:12]} N=1024 seed 3 bcc"]
    assert T.t7([_chain(accepted_by_kind=None)], [], MEMBERS, ARCHIVE)["counts"]["missing"] == 1
    broken = T.t7([_chain(accepted_moves=6)], [], MEMBERS, ARCHIVE)
    assert broken["holds"] is False and broken["broken"] == [f"{LAW[:12]} N=1024 seed 3 bcc: {T.IDENTITIES[0]}"]
    extra = T.t7([_chain(), _chain(candidate_id=OTHER)], [], MEMBERS, ARCHIVE)
    assert extra["holds"] is False and extra["extra"] == [OTHER]
    assert T.t7([_chain(), _chain(candidate_id=ARCHIVED)], [], MEMBERS, ARCHIVE)["holds"] is True, "an archived law that ran is T2's"
    assert T.t7([_chain()], [_reading(1, 2.9, input_artifact=None)], MEMBERS, ARCHIVE)["counts"]["unlinked"] == 1
    assert T.t7([_chain()], [_reading(1, 2.9, input_artifact="art-9")], MEMBERS, ARCHIVE)["holds"] is False
    two_jobs = [_chain(), _chain(job_id="job-2")]
    assert T.t7(two_jobs, [_reading(1, 2.9, input_artifact="art-1")], MEMBERS, ARCHIVE)["counts"]["unlinked"] == 1, (
        "an artifact two jobs made is no one run")
    past = T.t7([_chain(n=262144, start_counts=None)], [], MEMBERS, ARCHIVE)
    assert past["holds"] is None and past["chains"] == 0, "past 65,536 no start is counted, and none is owed"


def test_t8_sets_each_stored_mean_and_error_against_its_seeds():
    rungs = [{"candidate_id": LAW, "campaign_id": "1", "n": 1024, "per_start": {"bcc": {"d_s": [3.0, 0.05774], "d_V": [None, None]}}}]
    readings = [_reading(1, 2.9), _reading(2, 3.0), _reading(3, 3.1)]
    found = T.t8(rungs, readings, [], MEMBERS)
    assert found["holds"] is True and found["cells"] == 1 and found["differ"] == 0
    rungs[0]["per_start"]["bcc"]["d_s"] = [3.01, 0.05774]
    apart = T.t8(rungs, readings, [], MEMBERS)
    assert apart["holds"] is False and apart["named"] == [f"{LAW[:12]} N=1024 bcc d_s: stored 3.01, its 3 seeds give 3.0"]
    rungs[0]["per_start"]["bcc"]["d_s"] = [3.0, 0.06]
    assert T.t8(rungs, readings, [], MEMBERS)["holds"] is False, "the error is judged too"
    one = [{"candidate_id": LAW, "campaign_id": "1", "n": 1024, "per_start": {"bcc": {"d_s": [2.9, None]}}}]
    assert T.t8(one, readings[:1], [], MEMBERS)["holds"] is True, "one seed gives a mean and no error"
    assert T.t8([dict(rungs[0], candidate_id=OTHER)], readings, [], MEMBERS)["holds"] is None, "only a member is judged"


def test_a_seed_read_at_two_lengths_is_judged_on_its_longer_run_and_left_unjudged_where_the_runs_cannot_be_told_apart():
    rungs = [{"candidate_id": LAW, "campaign_id": "1", "n": 1024, "per_start": {"bcc": {"d_s": [3.0, 0.05774]}}}]
    readings = [_reading(1, 2.9), _reading(2, 3.0), _reading(3, 3.1), _reading(3, 3.6, input_artifact="art-3-short")]
    chains = [_chain(seed=3, artifact="art-3", moves=9000), _chain(seed=3, artifact="art-3-short", moves=4500, job_id="job-0")]
    found = T.t8(rungs, readings, chains, MEMBERS)
    assert found["holds"] is True and found["unjudged"] == 0, "the longer run is the seed's reading"
    blind = T.t8(rungs, [dict(row, input_artifact=None) for row in readings], [], MEMBERS)
    assert blind["holds"] is None and blind["unjudged"] == 1, "a bundle of before 1107 names no run"


def test_a_progress_reading_sets_apart_what_was_still_being_read_when_the_bundle_was_made_and_a_whole_one_does_not():
    late = _reading(1, 2.9, input_artifact="art-new")
    going = T.t7([_chain()], [late], MEMBERS, ARCHIVE, whole=False)
    assert going["holds"] is True and going["counts"]["in_flight"] == 1 and going["in_flight"] == [f"{LAW[:12]} N=1024 seed 1 bcc"], (
        "a reading of a run whose chain rows the bundle had not yet taken")
    assert T.t7([_chain()], [late], MEMBERS, ARCHIVE, whole=True)["holds"] is False, "the whole reading sets nothing apart"
    twice = [_chain(), _chain(job_id="job-2")]
    assert T.t7(twice, [_reading(1, 2.9, input_artifact="art-1")], MEMBERS, ARCHIVE, whole=False)["holds"] is False, (
        "a reading of two runs is no timing")
    rungs = [{"candidate_id": LAW, "campaign_id": "1", "n": 1024, "seeds": 1, "per_start": {"bcc": {"d_s": [2.9, None]}}}]
    readings = [_reading(1, 2.9), _reading(2, 3.0)]
    chains = [_chain(seed=1, artifact="art-1"), _chain(seed=2, artifact="art-2"), _chain(seed=3, artifact="art-3")]
    behind = T.t8(rungs, readings, chains, MEMBERS, whole=False)
    assert behind["holds"] is None and behind["set_apart"] == 1 and behind["in_flight"] == [
        f"{LAW[:12]} N=1024 bcc: its summary over 1 of the 3 seeds run"]
    assert T.t8(rungs, readings, chains, MEMBERS, whole=True)["holds"] is False, "judged as before once every member has ended"
    caught_up = [dict(rungs[0], seeds=3, per_start={"bcc": {"d_s": [2.95, 0.05]}})]
    assert T.t8(caught_up, readings, chains, MEMBERS, whole=False)["set_apart"] == 0
    after = T.t8([dict(rungs[0], seeds=3)], readings + [_reading(3, 3.1, input_artifact="art-late")], chains, MEMBERS, whole=False)
    assert after["set_apart"] == 1 and "read after the bundle took the chains" in after["in_flight"][0]
