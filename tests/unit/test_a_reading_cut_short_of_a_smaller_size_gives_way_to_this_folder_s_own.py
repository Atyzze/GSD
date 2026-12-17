from __future__ import annotations

from graph_scale_dynamics.operations import dex_export, dex_law, register

LAW, OTHER = "a" * 64, "b" * 64
THEIRS, OURS = "study 193's folder", "study 194's folder"


def _chain(law, n, moves_a_node, source, *, campaign="3", start="empty", **more):
    return {"law": law, "n": n, "chain": start, "moves": moves_a_node * n, "ran": True, "seed": 0, "source": source,
            "campaign_id": campaign, "seed_ended": "completed", "certified": True, **more}


def _row(law, n, source, *, campaign="3", here=False):
    return {"law": law, "n": n, "source": source, "campaign_id": campaign, "here": here, "per_start": {"empty": {}}, "seeds": 3}


def test_a_reading_whose_run_was_shorter_than_a_smaller_size_s_is_cut_short_and_one_that_ended_by_its_rule_is_not():
    chains = [_chain(LAW, 64, 9000, THEIRS), _chain(LAW, 1024, 480, THEIRS), _chain(LAW, 4096, 480, THEIRS),
              _chain(LAW, 65536, 30, THEIRS), _chain(OTHER, 1024, 480, THEIRS),
              _chain(OTHER, 4096, 30, THEIRS, seed_ended="frozen"), _chain(OTHER, 16384, 30, THEIRS, ended_at_cap=True),
              _chain(OTHER, 1024, 10, THEIRS, start="given", termination="mean_degree_cap"),
              _chain(OTHER, 4096, 9, THEIRS, start="given", termination="mean_degree_cap")]
    short, longest = register.cut_short(chains, 1024)
    assert short == {(LAW, 65536, THEIRS, "3", None)}, "64 is below the size the floor starts at"
    assert longest[(LAW, 65536, THEIRS, "3", None)] == 30 and longest[(LAW, 4096, THEIRS, "3", None)] == 480
    again = [dict(chains[3], again=[{"source": "study 192's folder", "campaign_id": "7", "folder": "x"}])]
    assert (LAW, 65536, "study 192's folder", "7", "x") in register.cut_short(chains[:3] + again, 1024)[0]


def test_a_start_run_longer_at_a_smaller_size_than_it_needed_cuts_no_larger_size_short():
    chains = [_chain(LAW, 1024, 960, THEIRS), _chain(LAW, 1024, 9600, THEIRS, campaign="31"), _chain(LAW, 4096, 7680, THEIRS),
              _chain(LAW, 16384, 960, THEIRS), _chain(OTHER, 1024, 960, THEIRS, certified=False), _chain(OTHER, 1024, 1920, THEIRS),
              _chain(OTHER, 4096, 960, THEIRS)]
    assert register.cut_short(chains, 1024)[0] == {(LAW, 16384, THEIRS, "3", None), (OTHER, 4096, THEIRS, "3", None)}, (
        "a healing run ten times longer is no floor; a run that was refused and needed twice the length is")


def test_it_gives_way_where_this_folder_read_that_size_and_is_marked_where_it_did_not():
    chains = [_chain(LAW, 1024, 480, THEIRS), _chain(LAW, 16384, 30, THEIRS), _chain(LAW, 65536, 30, THEIRS),
              _chain(LAW, 1024, 480, OURS, campaign="2"), _chain(LAW, 16384, 480, OURS, campaign="2")]
    rows = [_row(LAW, n, THEIRS) for n in (1024, 16384, 65536)] + [_row(LAW, n, OURS, campaign="2", here=True) for n in (1024, 16384)]
    kept, said = register.on_the_floor(rows, chains, 1024)
    assert [(row["n"], row["source"], row.get("cut_short", False)) for row in kept] == [
        (1024, THEIRS, False), (65536, THEIRS, True), (1024, OURS, False), (16384, OURS, False)]
    assert (said["replaced"], said["marked"], said["from_n"]) == (1, 1, 1024)
    assert register.on_the_floor(rows, chains, 0) == (rows, None), "a study that names no size keeps every reading as it came"
    words = dex_export.words({"cut_short": said})
    assert len(words) == 1 and words[0].startswith("1 reading read in from runs cut short") and "1 kept and marked" in words[0]
    assert dex_law._reading(kept[1])["cut_short"] is True and "cut_short" not in dex_law._reading(kept[0])


def test_it_stays_where_this_folder_s_own_run_was_shorter_still_and_goes_where_the_two_ran_alike():
    chains = [_chain(LAW, 1024, 1920, "study 192's folder", campaign="9"), _chain(LAW, 4096, 960, THEIRS),
              _chain(LAW, 4096, 960, OURS, campaign="2"), _chain(LAW, 16384, 960, THEIRS), _chain(LAW, 16384, 480, OURS, campaign="2")]
    rows = [_row(LAW, n, source, campaign=campaign, here=source == OURS) for n in (4096, 16384)
            for source, campaign in ((THEIRS, "3"), (OURS, "2"))]
    kept, said = register.on_the_floor(rows, chains, 1024)
    assert [(row["n"], row["source"], row.get("cut_short", False)) for row in kept] == [
        (4096, OURS, False), (16384, THEIRS, True), (16384, OURS, False)]
    assert (said["replaced"], said["marked"]) == (1, 1)


def test_a_reading_of_this_folder_is_never_left_out():
    chains = [_chain(LAW, 1024, 480, OURS), _chain(LAW, 4096, 30, OURS)]
    rows = [_row(LAW, 4096, OURS, here=True)]
    assert register.on_the_floor(rows, chains, 1024)[0] == rows
